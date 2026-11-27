"""Read one month of reviewed inventory and finance documents via the READ profile."""

from __future__ import annotations

import json
import os
from collections import Counter
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import mkdtemp
from uuid import UUID

import pytest

from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_profile import (
    production_read_scope as production_read_scope,
)
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.read_case import (
    ContextView,
    ReadAssertionFailure,
    ReadCapability,
    build_generated_request,
)
from tools.openapi_pipeline.paths import RepoPaths

# Keep the list explicit. A future registered document family can be reviewed independently.
DOCUMENT_DETAILS = (
    "get_inventory_disassemble_document",
    "get_inventory_incoming_invoice",
    "get_inventory_incoming_returned_invoice",
    "get_inventory_internal_transfer",
    "get_inventory_outgoing_invoice",
    "get_inventory_production_document",
    "get_inventory_returned_invoice",
    "get_inventory_sales_document",
    "get_inventory_transformation_document",
    "get_inventory_writeoff_document",
    "get_finance_incoming_service",
    "get_finance_outgoing_service",
)
CANARY = "get_organizations"


def _document_pairs():
    pairs = []
    for operation_id in DOCUMENT_DETAILS:
        detail = FULL_READ_PLAN.case_for(operation_id)
        if len(detail.depends_on) != 1:
            raise SafetyError("Document card has no unique reviewed source")
        listing = FULL_READ_PLAN.case_for(detail.depends_on[0])
        if (
            listing.depends_on != (CANARY,)
            or listing.capability is not ReadCapability.PUBLIC_API_INVOICE_PROCESSING
            or detail.capability is not listing.capability
            or detail.requires != ("organization_id", listing.provides[0])
        ):
            raise SafetyError("Document pair does not match its reviewed dependencies")
        pairs.append((listing, detail))
    return pairs


def previous_empty_window(report):
    """Use the previous month for registered document families with a proven empty list."""
    if report.get("profile") != "read" or report.get("outcome") != "completed":
        raise ValueError("A completed production document report is required")
    start = date.fromisoformat(report["from_inclusive"])
    end = date.fromisoformat(report["to_exclusive"])
    if end - start != timedelta(days=30):
        raise ValueError("The source report must cover 30 days")
    rows = {r["operation_id"]: r for r in report["operations"]}
    if len(rows) != len(report["operations"]):
        raise ValueError("Duplicate document results")
    empty = []
    for listing, detail in _document_pairs():
        source = rows.get(listing.operation_id, {})
        target = rows.get(detail.operation_id, {})
        if (
            source.get("status") == "confirmed"
            and source.get("http_status") == 200
            and type(source.get("returned")) is int
            and source["returned"] == 0
            and target.get("status") == "skipped_no_document"
        ):
            empty.append(detail.operation_id)
    return start - timedelta(days=1), tuple(empty)


@pytest.fixture(scope="session", autouse=True)
def document_window(production_read_scope):
    today = datetime.now(timezone.utc).date()
    source = os.environ.get("IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT")
    if source is None:
        return today, DOCUMENT_DETAILS
    try:
        root = RepoPaths.discover().root / "build/method-verification/production-read"
        path = Path(source).resolve(strict=True)
        if path.parent.parent != root or not path.parent.name.startswith("documents-"):
            raise ValueError("Unexpected report directory")
        if path.name != "summary.json":
            raise ValueError("Unexpected report name")
        last_day, selected = previous_empty_window(json.loads(path.read_bytes()))
        if last_day >= today:
            raise ValueError("Expected a past period")
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        pytest.fail("Cannot read the previous production document period", pytrace=False)
    if not selected:
        pytest.skip("Every document list in the previous report already had rows")
    return last_day, selected


def _uuid(value: object) -> UUID | None:
    if not isinstance(value, (str, UUID)):
        return None
    try:
        result = UUID(str(value))
    except ValueError:
        return None
    return result if result.int else None


def _check_organization(item, org: UUID) -> None:
    # List/get request bodies contain organizationId. Some iiko responses also repeat
    # their organization in extra fields not modeled in the published response.
    for key in (
        "organizationId",
        "organization_id",
        "organizationID",
        "organization",
        "organizationIds",
        "organization_ids",
    ):
        value = item.additional_properties.get(key)
        if value is None:
            continue
        if key == "organization" and isinstance(value, dict):
            value = value.get("id", value.get("organizationId"))
        values = value if isinstance(value, list) else [value]
        if not values or any(_uuid(member) != org for member in values):
            raise ReadAssertionFailure()


def _eligible(items, org, start, end, listing, context):
    counts = Counter(_uuid(item.document_id) for item in items)
    ids = []
    for item in items:
        _check_organization(item, org)
        uid = _uuid(item.document_id)
        if uid is None or counts[uid] != 1:
            continue
        if item.var_date is not None:
            try:
                observed = datetime.fromisoformat(item.var_date.replace("Z", "+00:00")).date()
            except ValueError:
                continue
            if not start <= observed < end:
                continue
        if item.additional_properties.get("status") not in (None, "NEW", "PROCESSED"):
            continue
        # The registered per-family extractor verifies active/deleted on this exact row.
        if listing.extract([item], context).get(listing.provides[0]) == str(uid):
            ids.append(str(uid))
    return ids


async def _request(sdk, case, values, expected, row):
    view = ContextView({key: values[key] for key in case.requires})
    fields = case.build_values(view)
    if fields != expected:
        raise SafetyError("Bounded request did not match the selected organization or period")
    request = build_generated_request(case.binding, fields)
    response = await sdk.call_bound_read(case.operation_id, case.binding, request)
    row["http_status"] = response.status_code
    if type(response.status_code) is not int or not 200 <= response.status_code < 300:
        raise ReadAssertionFailure()
    case.validate_response(response.data, view)
    return view, response.data


async def read_documents(
    sdk, profile, today: date, checkpoint: Callable | None = None, *, details=DOCUMENT_DETAILS
) -> dict:
    """Issue one list per family and at most one detail, using IDs only in memory."""
    if profile.name != "amato" or profile.allow_write is not False:
        raise SafetyError("A read-only production profile is required")
    org = _uuid(profile.organization_id)
    if org is None or org not in {_uuid(value) for value in profile.allowed_organization_ids}:
        raise SafetyError("Document organization is outside the read profile")
    start, end = today - timedelta(days=29), today + timedelta(days=1)
    if (
        not details
        or not set(details) <= set(DOCUMENT_DETAILS)
        or len(set(details)) != len(details)
    ):
        raise SafetyError("Unknown or repeated document family")
    pairs = [pair for pair in _document_pairs() if pair[1].operation_id in details]
    names = [CANARY, *(case.operation_id for pair in pairs for case in pair)]
    if len(set(names)) != len(names):
        raise SafetyError("A document operation would repeat within one run")
    rows = {name: {"operation_id": name, "status": "not_run"} for name in names}
    report = {
        "profile": "read",
        "outcome": "running",
        "from_inclusive": start.isoformat(),
        "to_exclusive": end.isoformat(),
        "operations": list(rows.values()),
    }
    values = {
        "profile_organization_id": org,
        "organization_id": org,
        "period_from_yyyy_mm_dd": start.isoformat(),
        "period_to_yyyy_mm_dd": end.isoformat(),
    }
    row = rows[CANARY]
    try:
        if checkpoint:
            checkpoint(report)
        _, canary = await _request(
            sdk,
            FULL_READ_PLAN.case_for(CANARY),
            values,
            {
                "organization_ids": [org],
                "include_disabled": False,
                "return_additional_info": False,
            },
            row,
        )
        if len(canary.organizations) != 1 or canary.organizations[0].id != org:
            raise ReadAssertionFailure()
        row.update(status="confirmed", reason="organization_matches")
        for listing, detail in pairs:
            if checkpoint:
                checkpoint(report)
            row = rows[listing.operation_id]
            if listing.capability in profile.disabled_read_capabilities:
                row.update(status="not_run", reason="invoice_processing_unavailable")
                rows[detail.operation_id]["reason"] = "invoice_processing_unavailable"
                continue
            context, items = await _request(
                sdk,
                listing,
                values,
                {
                    "organization_id": str(org),
                    "var_from": start.isoformat(),
                    "to": end.isoformat(),
                },
                row,
            )
            row["returned"] = len(items)
            candidates = _eligible(items, org, start, end, listing, context)
            row.update(status="confirmed", eligible=len(candidates), reason="scoped_list")
            row = rows[detail.operation_id]
            if not candidates:
                row.update(status="skipped_no_document", reason="no_eligible_document")
                continue
            if checkpoint:
                checkpoint(report)
            document_id = candidates[0]
            values[listing.provides[0]] = document_id
            _, document = await _request(
                sdk,
                detail,
                values,
                {"organization_id": str(org), "document_id": document_id},
                row,
            )
            _check_organization(document, org)
            if document.status not in (None, "NEW", "PROCESSED"):
                raise ReadAssertionFailure()
            row.update(status="confirmed", reason="id_matches_scoped_list")
    except GeneratedCallFailure as exc:
        if exc.status_code is not None:
            row["http_status"] = exc.status_code
        status = (
            "http_error"
            if exc.status_code is not None and exc.status_code >= 400
            else "unconfirmed"
        )
        row.update(status=status, reason=exc.code.value)
        report["outcome"] = "stopped"
    except (ReadAssertionFailure, SafetyError):
        row.update(
            status="unconfirmed" if "http_status" in row else "stopped",
            reason="contract_or_scope_mismatch",
        )
        report["outcome"] = "stopped"
    else:
        report["outcome"] = "completed"
    if checkpoint:
        checkpoint(report)
    return report


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_read_production_documents(live_sdk, production_read_scope, document_window):
    base = RepoPaths.discover().root / "build/method-verification/production-read"
    base.mkdir(parents=True, exist_ok=True)
    directory = Path(mkdtemp(prefix="documents-", dir=base))

    def checkpoint(report):
        staging = directory / "summary.tmp"
        staging.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        staging.replace(directory / "summary.json")

    last_day, details = document_window
    result = await read_documents(
        live_sdk, production_read_scope, last_day, checkpoint, details=details
    )
    if result["outcome"] != "completed":
        pytest.fail(
            "Guarded production document read stopped. See its public summary.", pytrace=False
        )
