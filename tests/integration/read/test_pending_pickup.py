"""Diagnose one journalled demo pickup with existing order and cancellation identifiers."""

import json
import os
import re
from uuid import UUID

import pytest

from iikocloud_client import (
    CreationStatus,
    DeliveryStatus,
    ErrorCode,
    ErrorCommandStatus,
    GetCommandStatusRequest,
    GetCommandStatusResponse,
    GetOrganizationsRequest,
    OrdersByIdRequest,
    OrdersResponse,
)
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_production_application_reads import require_reviewed_batch
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.io import write_json_atomic
from tools.openapi_pipeline.live.generated import CUSTOMER_MARKER_PHONE, GeneratedCallFailure
from tools.openapi_pipeline.mutations import pending_pickup_targets
from tools.openapi_pipeline.paths import RepoPaths


class PendingPickupPlan:
    targets = ("get_deliveries_by_id", "get_command_status")
    steps = ("get_organizations", *targets)


# Compare complete diagnostic clauses and machine reasons, never return iiko's free text.
_REASON_CLAUSES = {
    "cash register is closed": "cash_shift_closed",
    "cash register shift is closed": "cash_shift_closed",
    "cash shift is closed": "cash_shift_closed",
    "cash shift is not open": "cash_shift_closed",
    "кассовая смена закрыта": "cash_shift_closed",
    "кассовая смена не открыта": "cash_shift_closed",
    "cash_register_is_closed": "cash_shift_closed",
    "cash_shift_closed": "cash_shift_closed",
    "order_not_found": "order_not_found",
    "ordernotfound": "order_not_found",
    "order not found": "order_not_found",
    "заказ не найден": "order_not_found",
    "product_not_found": "product_not_found",
    "productnotfound": "product_not_found",
    "product not found": "product_not_found",
    "товар не найден": "product_not_found",
}


# Match a complete iikoFront message. Labels are bounded, never captured or returned.
_MENU_REFERENCE = (
    r"""(?:'[^'?!;\n]{1,120}'|"[^"?!;\n]{1,120}"|«[^»?!;\n]{1,120}»"""
    r"|\([^()?!;\n]{1,120}\)|\[[^\[\]?!;\n]{1,120}\]|\{[a-f0-9-]{36}\}"
    r"|(?!no\b|not\b|never\b|if\b|only\b|unless\b|maybe\b|might\b|may\b|could\b"
    r"|is\b|was\b|that\b|would\b|when\b|but\b)[\w-]{1,80})"
)
_PRODUCT_EXCLUDED = re.compile(
    rf"product(?: {_MENU_REFERENCE}){{0,2}} is excluded from menu"
    rf"(?: for order table:?(?: {_MENU_REFERENCE}){{0,2}})?\.?"
)
_GUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
_FRONT_PRODUCT_EXCLUDED = re.compile(
    rf"""product (?:“[^”?!;\n]{{1,120}}”|"[^"?!;\n]{{1,120}}") \({_GUID}\) """
    rf"is excluded from menu for order['’]s table [0-9]{{1,9}} \({_GUID}\)\.?"
)
_REASON_CLAUSES["doesn't have cooking place type"] = "cooking_place_type_missing"
_AFFIRMATIVE_POS = (
    (
        re.compile(r"invalid group amount(?: for (?:item|group) [^!?;]{1,120})?"),
        "modifier_group_amount_invalid",
    ),
    (
        re.compile(r"product size must be specified(?: for [^!?;]{1,120})?"),
        "product_size_required",
    ),
    (re.compile(r"creation timeout expired(?: for [^!?;]{1,120})?"), "creation_timeout_expired"),
    (
        re.compile(
            r"""product (?:'[^']{1,100}'|"[^"]{1,100}"|[\w-]{1,80})"""
            " doesn't have cooking place type"
        ),
        "cooking_place_type_missing",
    ),
)
# Machine codes may use snake case or the OpenAPI spelling. Only reviewed members map
# to an existing public enum/code. Unknown identifiers never become output.
_MACHINE_REASONS = {
    "ordernotfound": "order_not_found",
    "productnotfound": "product_not_found",
    "cashregisterisclosed": "cash_shift_closed",
    "cashshiftclosed": "cash_shift_closed",
    **{
        code.value.casefold(): code.value
        for code in (
            ErrorCode.DUPLICATEDORDERID,
            ErrorCode.INVALIDPHONE,
            ErrorCode.ILLEGALDELIVERYSTATUS,
            ErrorCode.ORDERTYPENOTFOUND,
            ErrorCode.PAYMENTTYPENOTFOUND,
            ErrorCode.PRODUCTSIZENOTFOUND,
            ErrorCode.TERMINALGROUPDISABLED,
            ErrorCode.TERMINALGROUPUNREGISTERED,
            ErrorCode.TERMINALGROUPIDNOTDETERMINED,
            ErrorCode.ORGANIZATIONDISABLED,
            ErrorCode.ORDERSERVICETYPEDOESNOTMATCHSELFSERVICEMODE,
            ErrorCode.REQUESTPRODUCTPRICEISNOTEQUALTOFRONTPRICE,
            ErrorCode.WRONGDELIVERYSTATUS,
        )
    },
}


def _fixed_reason(*fields):
    observed = set()
    for value in fields:
        if not isinstance(value, str) or len(value) > 8192:
            continue
        for line in value.casefold().splitlines():
            complete = " ".join(line.split())
            if (
                complete in ("excluded from menu", "excluded from menu.")
                or _PRODUCT_EXCLUDED.fullmatch(complete)
                or _FRONT_PRODUCT_EXCLUDED.fullmatch(complete)
            ):
                observed.add("product_excluded_from_menu")
        for clause in re.split(r"[.!;\n\r]", value.casefold()):
            normalized = " ".join(clause.split())
            reason = _REASON_CLAUSES.get(normalized)
            if reason is None and re.fullmatch(r"[a-z0-9_-]{1,80}", normalized):
                reason = _MACHINE_REASONS.get(re.sub("[-_]", "", normalized))
            if reason is not None:
                observed.add(reason)
            for pattern, category in _AFFIRMATIVE_POS:
                if pattern.fullmatch(normalized):
                    observed.add(category)
    return observed.pop() if len(observed) == 1 else "unclassified"


# Only named error metadata is considered. Ignore arbitrary API data, including customer
# fields and stack traces, and bound work on nested or serialized .NET exceptions.
_STRUCTURED_TEXT = {
    "errorCode": "structured_reason",
    "code": "structured_reason",
    "errorReason": "structured_reason",
    "message": "structured_message",
    "description": "structured_message",
    "errorDescription": "structured_message",
}
_STRUCTURED_OBJECTS = ("exception", "innerException", "errorInfo", "additionalData")


def _structured_details(details):
    texts = []
    fields = dict(
        structured=False, nested_exception=False, structured_reason=False, structured_message=False
    )
    pending = [(details, 0)]
    for _ in range(24):
        if not pending:
            break
        value, depth = pending.pop()
        if isinstance(value, str):
            if len(value) > 8192:
                continue
            if not value.lstrip().startswith("{"):
                texts.append(value)
                continue
            try:
                value = json.loads(value)
            except (ValueError, RecursionError):
                continue
        if not isinstance(value, dict):
            continue
        fields["structured"] = True
        for key, flag in _STRUCTURED_TEXT.items():
            for alias in (key, key[0].upper() + key[1:]):
                text = value.get(alias)
                if isinstance(text, str) and text.strip():
                    fields[flag] = True
                    texts.append(text)
        if depth >= 4:
            continue
        for key in _STRUCTURED_OBJECTS:
            for alias in (key, key[0].upper() + key[1:]):
                child = value.get(alias)
                if child is not None:
                    if key in ("exception", "innerException"):
                        fields["nested_exception"] = True
                    pending.append((child, depth + 1))
    return fields, texts


def _command_error(cancellation, status):
    fields, texts = _structured_details(status.exception)
    cancellation["details_present"] = {
        "error_reason": bool(status.error_reason and status.error_reason.strip()),
        "exception": status.exception is not None,
        **fields,
    }
    cancellation["reason"] = _fixed_reason(status.error_reason, *texts)


def _card(creation, response, target, terminal):
    if not isinstance(response, OrdersResponse):
        return
    rows = response.orders
    creation["row_count"] = len(rows)
    matches = [
        r for r in rows if r.id == target.order_id and r.organization_id == target.organization_id
    ]
    creation["matching_rows"] = len(matches)
    if len(matches) != 1 or len(rows) != 1:
        return
    row = matches[0]
    creation["identity_matches"] = True
    if row.order is not None:
        creation["terminal_matches"] = row.order.terminal_group_id == terminal
        creation["order_marker_matches"] = row.order.phone == CUSTOMER_MARKER_PHONE
        if not (creation["terminal_matches"] and creation["order_marker_matches"]):
            return
        if isinstance(row.order.status, DeliveryStatus):
            creation["order_status"] = row.order.status.value
    if isinstance(row.creation_status, CreationStatus):
        creation["state"] = row.creation_status.value
    info = row.error_info
    if info is not None and isinstance(info.code, ErrorCode):
        creation["error_code"] = info.code.value
        fields, texts = _structured_details(info.additional_data)
        creation["details_present"] = {
            "error_reason": bool(info.error_reason and info.error_reason.strip()),
            "message": bool(info.message and info.message.strip()),
            "description": bool(info.description and info.description.strip()),
            "additional_data": info.additional_data is not None,
            **fields,
        }
        if info.code in (ErrorCode.COMMON, ErrorCode.INTERNALSERVERERROR):
            creation["reason"] = _fixed_reason(
                info.error_reason, info.message, info.description, *texts
            )


async def inspect_pending_pickup(sdk, target, *, persist=lambda report: None):
    org = target.organization_id
    if sdk.profile.name != "write-server" or UUID(sdk.profile.organization_id) != org:
        raise SafetyError("Pending pickup requires its matching demo organization")
    report = {
        "profile": "write-server",
        "target": "pending-pickup",
        "pending_count": 1,
        "outcome": "started",
        "organization": {"http_status": None, "matches": False},
        "creation": {
            "http_status": None,
            "row_count": None,
            "matching_rows": None,
            "identity_matches": False,
            "state": None,
            "error_code": None,
            "reason": None,
            "details_present": None,
            "order_status": None,
            "terminal_matches": None,
            "order_marker_matches": None,
        },
        "cancellation": {
            "stage": target.cancel_stage,
            "http_status": None,
            "state": None,
            "reason": None,
            "details_present": None,
        },
    }

    async def read(section, operation, request):
        result = await sdk.call_bound_read(
            operation, FULL_READ_PLAN.case_for(operation).binding, request
        )
        report[section]["http_status"] = result.status_code
        return result.data

    section = "organization"
    persist(report)
    try:
        organizations = await read(
            section,
            "get_organizations",
            GetOrganizationsRequest(
                organizationIds=[org], includeDisabled=False, returnAdditionalInfo=False
            ),
        )
        if [r.id for r in organizations.organizations] != [org]:
            report["outcome"] = "organization_mismatch"
            return report
        report[section]["matches"] = True
        persist(report)
        section = "creation"
        response = await read(
            section,
            "get_deliveries_by_id",
            OrdersByIdRequest(organizationId=org, orderIds=[target.order_id]),
        )
        _card(report[section], response, target, UUID(sdk.profile.terminal_group_id))
        persist(report)
        if target.cancel_correlation is not None:
            section = "cancellation"
            status = await read(
                section,
                "get_command_status",
                GetCommandStatusRequest(
                    organizationId=org, correlationId=target.cancel_correlation
                ),
            )
            if isinstance(status, GetCommandStatusResponse) and status.state in (
                "Success",
                "Error",
                "InProgress",
            ):
                report[section]["state"] = status.state
            if isinstance(status, ErrorCommandStatus) and status.state == "Error":
                _command_error(report[section], status)
        creation = report["creation"]
        if creation["terminal_matches"] is False or creation["order_marker_matches"] is False:
            report["outcome"] = "card_ownership_mismatch"
        elif creation["state"] is None or (
            creation["state"] == "Success" and creation["order_status"] is None
        ):
            report["outcome"] = "card_unconfirmed"
        elif target.cancel_correlation is not None and report["cancellation"]["state"] is None:
            report["outcome"] = "command_unconfirmed"
        else:
            report["outcome"] = "completed"
    except GeneratedCallFailure as error:
        report[section]["http_status"] = error.status_code
        report["outcome"] = "request_failed"
    except SafetyError:
        report["outcome"] = "guard_refused"
    finally:
        persist(report)
    return report


@pytest.fixture(scope="session", autouse=True)
def pending_pickup_plan(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, PendingPickupPlan)
    root = RepoPaths.discover().root
    run_id = _live_environment.context.receipt.run_id
    destination = root / "build/method-verification/demo-read" / f"pending-pickup-{run_id}"
    destination.mkdir(parents=True, exist_ok=False)
    summary = destination / "summary.json"
    args = {
        "profile_fingerprint": demo_read_scope.fingerprint,
        "organization_id": UUID(demo_read_scope.organization_id),
        "run_id": os.environ.get("IIKO_PENDING_PICKUP_RUN_ID"),
    }
    try:
        matches = pending_pickup_targets(root / ".state", **args)
    except (OSError, SafetyError):
        write_json_atomic(summary, {"outcome": "invalid_journal", "pending_count": None})
        pytest.fail("Cannot validate pending pickup journal", pytrace=False)
    if len(matches) != 1:
        write_json_atomic(
            summary, {"outcome": "no_unique_pending_pickup", "pending_count": len(matches)}
        )
        pytest.fail("Expected one matching pending pickup", pytrace=False)
    return matches[0], summary, root / ".state", args


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_pending_pickup(live_sdk, demo_read_scope, pending_pickup_plan):
    assert live_sdk.profile is demo_read_scope
    target, summary, state_root, args = pending_pickup_plan
    report = await inspect_pending_pickup(
        live_sdk, target, persist=lambda r: write_json_atomic(summary, r)
    )
    report["journal_unchanged"] = pending_pickup_targets(state_root, **args) == (target,)
    write_json_atomic(summary, report)
    if report["outcome"] != "completed" or report["journal_unchanged"] is not True:
        pytest.fail("Pending pickup diagnostic is incomplete. See summary.json.", pytrace=False)
