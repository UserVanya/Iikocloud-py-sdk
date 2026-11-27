"""Read back only a previously registered demo order, using synthetic SDK replies."""

import json
import subprocess
from types import SimpleNamespace
from uuid import UUID, uuid4

import pytest

from iikocloud_client import ErrorCommandStatus, OrderInfo, OrdersResponse
from tests.integration.read.test_pending_pickup import inspect_pending_pickup
from tools import check_production_reads as cli
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
from tools.openapi_pipeline.live.read_case import ReadFailureCode
from tools.openapi_pipeline.mutations import MutationJournal, pending_pickup_targets


def journal(root, run, org, order, *, profile="demo", track=True, command=None):
    result = MutationJournal.create(root, run, profile)
    result.register(
        "cancel_delivery_order",
        {"organizationId": str(org), "orderId": str(order)},
        track_cancel=track,
    )
    if command:
        result.set_order_cancel_state(order, "submitting")
        result.set_order_cancel_state(order, str(command))
    return result


def selected(root, org, run=None):
    return pending_pickup_targets(
        root, profile_fingerprint="demo", organization_id=org, run_id=run
    )


def test_select_one_scoped_tracked_entry_without_modifying_journal(tmp_path):
    state = tmp_path / "state"
    org, order, command = uuid4(), uuid4(), uuid4()
    actual = journal(state, "one", org, order, command=command)
    journal(state, "foreign", uuid4(), uuid4())
    journal(state, "production", org, uuid4(), profile="production")
    journal(state, "legacy", org, uuid4(), track=False)
    journal(state, "finished", org, uuid4()).complete("cancel_delivery_order")
    before = actual.path.read_bytes()
    targets = selected(state, org)
    assert len(targets) == 1
    assert (targets[0].organization_id, targets[0].order_id, targets[0].cancel_correlation) == (
        org,
        order,
        command,
    )
    assert actual.path.read_bytes() == before
    assert selected(state, org, "legacy") == selected(state, org, "missing") == ()
    assert selected(state, org, "production") == selected(state, org, "foreign") == ()
    journal(state, "two", org, uuid4())
    assert len(selected(state, org)) == 2
    assert selected(state, org, "one") == targets
    with pytest.raises(SafetyError):
        selected(state, org, "../one")


def row(org, order, state="Error", code="Common", reason=None, message="private reply"):
    value = {"id": str(order), "organizationId": str(org), "creationStatus": state, "timestamp": 1}
    if state == "Error":
        value["errorInfo"] = {"code": code, "errorReason": reason, "message": message}
    return OrderInfo.model_validate(value)


class ReadOnlySdk:
    def __init__(self, org, expected, responses):
        self.profile = SimpleNamespace(
            name="write-server", organization_id=str(org), terminal_group_id=str(uuid4())
        )
        self.org, self.expected, self.responses = org, expected, responses
        self.calls = []

    async def call_bound_read(self, operation, binding, request):
        self.calls.append(operation)
        assert operation not in self.calls[:-1]
        if operation == "get_organizations":
            assert request.organization_ids == [self.org]
        elif operation == "get_deliveries_by_id":
            assert request.organization_id == self.org and request.order_ids == [
                self.expected.order_id
            ]
        elif operation == "get_command_status":
            assert request.organization_id == self.org
            assert request.correlation_id == self.expected.cancel_correlation
        reply = self.responses[operation]
        if isinstance(reply, Exception):
            raise reply
        return GeneratedCallResult(reply, 200, 1)


def fake(org, target, orders, *, canary_org=None, command=None):
    return ReadOnlySdk(
        org,
        target,
        {
            "get_organizations": SimpleNamespace(
                organizations=[SimpleNamespace(id=canary_org or org)]
            ),
            "get_deliveries_by_id": (
                OrdersResponse.model_construct(orders=orders)
                if isinstance(orders, list)
                else orders
            ),
            "get_command_status": command
            or ErrorCommandStatus.model_validate(
                {
                    "state": "Error",
                    "errorReason": "ORDER_NOT_FOUND",
                    "exception": "private exception",
                }
            ),
        },
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("state", "code", "message", "reason"),
    (
        ("Error", "Common", "Кассовая смена закрыта. private reply", "cash_shift_closed"),
        ("Error", "Common", "private reply", "unclassified"),
        (
            "Error",
            "InternalServerError",
            "Product 'private item' is excluded from menu for order table: 'private table'.",
            "product_excluded_from_menu",
        ),
        ("Error", "ProductNotFound", "private reply", None),
        ("InProgress", None, "private reply", None),
    ),
)
async def test_reports_creation_separately_from_previous_cancel(
    tmp_path, state, code, message, reason
):
    org, order, command = uuid4(), uuid4(), uuid4()
    actual = journal(tmp_path / "state", "one", org, order, command=command)
    (target,) = selected(tmp_path / "state", org)
    before = actual.path.read_bytes()
    sdk = fake(org, target, [row(org, order, state, code, message=message)])
    result = await inspect_pending_pickup(sdk, target)
    assert result["outcome"] == "completed"
    assert result["creation"]["state"] == state
    assert result["creation"]["error_code"] == code
    assert result["creation"]["reason"] == reason
    assert result["creation"]["identity_matches"] is True
    assert result["cancellation"] == {
        "stage": "accepted",
        "http_status": 200,
        "state": "Error",
        "reason": "order_not_found",
        "details_present": {
            "error_reason": True,
            "exception": True,
            "structured": False,
            "nested_exception": False,
            "structured_reason": False,
            "structured_message": False,
        },
    }
    assert sdk.calls == ["get_organizations", "get_deliveries_by_id", "get_command_status"]
    assert actual.path.read_bytes() == before
    assert all(
        v not in json.dumps(result) for v in (str(org), str(order), str(command), "private")
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", ["empty", "duplicate", "wrong_org", "wrong_order"])
async def test_no_foreign_or_ambiguous_card_state_exposed(tmp_path, kind):
    org, order = uuid4(), uuid4()
    journal(tmp_path / "state", "one", org, order, command=uuid4())
    (target,) = selected(tmp_path / "state", org)
    rows = {
        "empty": [],
        "duplicate": [row(org, order), row(org, order)],
        "wrong_org": [row(uuid4(), order)],
        "wrong_order": [row(org, uuid4())],
    }[kind]
    result = await inspect_pending_pickup(fake(org, target, rows), target)
    assert result["creation"]["row_count"] == len(rows)
    assert result["creation"]["identity_matches"] is False
    assert result["creation"]["state"] is None and result["creation"]["error_code"] is None
    assert result["cancellation"]["state"] == "Error"


@pytest.mark.asyncio
async def test_stops_on_429_or_wrong_org_and_never_guesses_unsubmitted_command(tmp_path):
    org, order = uuid4(), uuid4()
    journal(tmp_path / "state", "one", org, order)
    (target,) = selected(tmp_path / "state", org)
    sdk = fake(org, target, [row(org, order)])
    report = await inspect_pending_pickup(sdk, target)
    assert sdk.calls == ["get_organizations", "get_deliveries_by_id"]
    assert report["cancellation"]["stage"] == "ready" and report["cancellation"]["state"] is None
    sdk = fake(org, target, [], canary_org=uuid4())
    report = await inspect_pending_pickup(sdk, target)
    assert sdk.calls == ["get_organizations"] and report["outcome"] == "organization_mismatch"
    journal(tmp_path / "state", "known", org, order, command=uuid4())
    (known,) = selected(tmp_path / "state", org, "known")
    failure = GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429, {"message": "private reply"})
    for operation in ("get_deliveries_by_id", "get_command_status"):
        sdk = fake(org, known, [row(org, order)])
        sdk.responses[operation] = failure
        report = await inspect_pending_pickup(sdk, known)
        assert sdk.calls[-1] == operation and report["outcome"] == "request_failed"
        assert (
            report[
                {"get_deliveries_by_id": "creation", "get_command_status": "cancellation"}[
                    operation
                ]
            ]["http_status"]
            == 429
        )
        assert "private" not in json.dumps(report)


def test_cli_routes_to_demo_and_scrubs_inherited_selector(monkeypatch):
    values = []
    monkeypatch.setenv("IIKO_PENDING_PICKUP_RUN_ID", "untrusted")

    def run(command, *, cwd, env, check):
        values.append((command, env))
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", run)
    assert cli.main(["--suite", "pending-pickup", "--run-id", "one"]) == 0
    command, env = values[-1]
    assert command[command.index("--live-profile") + 1] == "write-server"
    assert env.get("IIKO_PENDING_PICKUP_RUN_ID") == "one"
    assert "--allow-live-write" not in command
    assert cli.main(["--suite", "pending-pickup"]) == 0
    assert "IIKO_PENDING_PICKUP_RUN_ID" not in values[-1][1]
    for argv in (
        ["--suite", "orders", "--run-id", "one"],
        ["--suite", "pending-pickup", "--run-id", "../other"],
    ):
        with pytest.raises(SystemExit):
            cli.main(argv)


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Invalid group amount for item private-id", "modifier_group_amount_invalid"),
        ("Product size must be specified for private item", "product_size_required"),
        ("Product private doesn't have cooking place type", "cooking_place_type_missing"),
        ("Product private excluded from menu", "unclassified"),
        ("Creation timeout expired for private order", "creation_timeout_expired"),
        ("Item is not excluded from menu", "unclassified"),
        ("private unknown", "unclassified"),
        ("Invalid group amount. Creation timeout expired.", "unclassified"),
    ],
)
def test_only_known_pos_errors_become_fixed_categories(message, expected):
    from tests.integration.read.test_pending_pickup import _fixed_reason

    assert _fixed_reason(message) == expected


@pytest.mark.parametrize("count", [0, 2])
def test_pre_auth_fixture_fails_and_publishes_only_the_count_for_non_unique_selection(
    monkeypatch, tmp_path, count
):
    from tests.integration.read import test_pending_pickup as workflow

    organization = uuid4()
    for i in range(count):
        journal(tmp_path / ".state", f"journal-{i}", organization, uuid4(), command=uuid4())
    profile = SimpleNamespace(fingerprint="demo", organization_id=str(organization))
    environment = SimpleNamespace(
        preflight=None, context=SimpleNamespace(receipt=SimpleNamespace(run_id="synthetic"))
    )
    monkeypatch.setattr(workflow.RepoPaths, "discover", lambda: SimpleNamespace(root=tmp_path))
    monkeypatch.setattr(workflow, "require_reviewed_batch", lambda p, b: None)
    monkeypatch.delenv("IIKO_PENDING_PICKUP_RUN_ID", raising=False)
    with pytest.raises(pytest.fail.Exception, match="Expected one matching"):
        workflow.pending_pickup_plan.__wrapped__(profile, environment)
    (path,) = (tmp_path / "build/method-verification/demo-read").glob("*/summary.json")
    assert json.loads(path.read_bytes()) == {
        "outcome": "no_unique_pending_pickup",
        "pending_count": count,
    }


@pytest.mark.asyncio
async def test_internal_server_error_and_cancellation_only_report_safe_structured_evidence(
    tmp_path,
):
    org, order = uuid4(), uuid4()
    actual = journal(tmp_path / "state", "one", org, order, command=uuid4())
    (target,) = selected(tmp_path / "state", org)
    before = actual.path.read_bytes()
    card = row(org, order, state="Error", code="InternalServerError", message=None)
    card.error_info.additional_data = {
        "Exception": {"InnerException": {"Message": "Creation timeout expired for private order"}},
        "Customer": {"Message": "Product private excluded from menu"},
        "StackTrace": "private trace",
    }
    cancellation = ErrorCommandStatus.model_validate(
        {
            "state": "Error",
            "errorReason": "private outer reason",
            "exception": {
                "InnerException": {"ErrorCode": "TERMINAL_GROUP_DISABLED", "Data": "private"}
            },
        }
    )
    result = await inspect_pending_pickup(fake(org, target, [card], command=cancellation), target)
    creation = result["creation"]
    assert result["outcome"] == "completed" and creation["state"] == "Error"
    assert (
        creation["error_code"] == "InternalServerError"
        and creation["reason"] == "creation_timeout_expired"
    )
    assert creation["terminal_matches"] is None and creation["order_marker_matches"] is None
    assert creation["details_present"] == {
        "error_reason": False,
        "message": False,
        "description": False,
        "additional_data": True,
        "structured": True,
        "nested_exception": True,
        "structured_reason": False,
        "structured_message": True,
    }
    assert result["cancellation"]["reason"] == "TerminalGroupDisabled"
    assert result["cancellation"]["details_present"] == {
        "error_reason": True,
        "exception": True,
        "structured": True,
        "nested_exception": True,
        "structured_reason": True,
        "structured_message": False,
    }
    assert actual.path.read_bytes() == before
    assert all(secret not in json.dumps(result) for secret in ("private", str(org), str(order)))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("terminal_matches", "phone_matches"),
    ((False, True), (True, False), (False, False), (True, True)),
)
async def test_nested_card_has_to_match_demo_terminal_and_customer_marker(
    tmp_path, terminal_matches, phone_matches
):
    from iikocloud_client import DeliveryOrderResponsePayload, DeliveryStatus
    from tools.openapi_pipeline.live.generated import CUSTOMER_MARKER_PHONE

    org, order = uuid4(), uuid4()
    journal(tmp_path / "state", "one", org, order, command=uuid4())
    (target,) = selected(tmp_path / "state", org)
    card = row(org, order, state="Success")
    sdk = fake(org, target, [card])
    card.order = DeliveryOrderResponsePayload.model_construct(
        terminal_group_id=UUID(sdk.profile.terminal_group_id) if terminal_matches else uuid4(),
        phone=CUSTOMER_MARKER_PHONE if phone_matches else "private phone",
        status=DeliveryStatus.CANCELLED,
    )
    result = await inspect_pending_pickup(sdk, target)
    observed = result["creation"]
    assert observed["identity_matches"] is True
    assert (observed["terminal_matches"], observed["order_marker_matches"]) == (
        terminal_matches,
        phone_matches,
    )
    if not terminal_matches or not phone_matches:
        assert result["outcome"] == "card_ownership_mismatch"
        assert all(
            observed[key] is None
            for key in ("state", "order_status", "error_code", "reason", "details_present")
        )
    else:
        assert result["outcome"] == "completed" and observed["order_status"] == "Cancelled"
    assert result["cancellation"]["state"] == "Error"
    assert "private" not in json.dumps(result)


@pytest.mark.asyncio
async def test_internal_error_recognizes_only_reviewed_fields_and_machine_codes(tmp_path):
    org, order = uuid4(), uuid4()
    journal(tmp_path / "state", "one", org, order, command=uuid4())
    (target,) = selected(tmp_path / "state", org)
    for additional, reason in [
        ({"innerException": {"errorReason": "ORDER_NOT_FOUND"}}, "order_not_found"),
        ('{"innerException":{"ErrorReason":"ORDER_NOT_FOUND"}}', "order_not_found"),
        (
            {"errorReason": "NEW_UNREVIEWED_CODE", "clientData": {"message": "order not found"}},
            "unclassified",
        ),
        ({"message": "No items were excluded from menu."}, "unclassified"),
        (None, "unclassified"),
    ]:
        card = row(org, order, code="InternalServerError", message=None)
        card.error_info.additional_data = additional
        result = await inspect_pending_pickup(fake(org, target, [card]), target)
        assert result["creation"]["reason"] == reason
        assert result["creation"]["details_present"]["additional_data"] is (additional is not None)


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("No items were excluded from menu.", "unclassified"),
        ("If a product is excluded from menu, try a different item.", "unclassified"),
        ("Several private items might be excluded from menu.", "unclassified"),
        ("We didn't see creation timeout expired in this order.", "unclassified"),
        ("Product 'private item' is excluded from menu.", "product_excluded_from_menu"),
        ("Product is excluded from menu", "product_excluded_from_menu"),
        (
            "Product is excluded from menu for order table 'private table'.",
            "product_excluded_from_menu",
        ),
        (
            "Product 'private item' is excluded from menu for order table 'private table'.",
            "product_excluded_from_menu",
        ),
        (
            "Product (12345678-1234-4234-8234-123456789abc) "
            "is excluded from menu for order table 4.",
            "product_excluded_from_menu",
        ),
        ("Product is not excluded from menu.", "unclassified"),
        ("Product is excluded from menu for order table 4?", "unclassified"),
        ("Product is excluded from menu for order table only if prices expire.", "unclassified"),
        ("Product that might be excluded from menu is excluded from menu.", "unclassified"),
        ("Someone says the product is excluded from menu for order table 4.", "unclassified"),
        ("A user wrote: Product is excluded from menu.", "unclassified"),
        ("A user wrote. Product is excluded from menu.", "unclassified"),
        ("Product is excluded from menu for order table.", "product_excluded_from_menu"),
        ("excluded from menu", "product_excluded_from_menu"),
    ],
)
def test_only_affirmative_pos_diagnostic_formulations(message, expected):
    from tests.integration.read.test_pending_pickup import _fixed_reason

    assert _fixed_reason(message) == expected


@pytest.mark.asyncio
async def test_exclusion_message_from_front_emits_only_fixed_reason(tmp_path):
    org, order = uuid4(), uuid4()
    journal(tmp_path / "state", "one", org, order, command=uuid4())
    (target,) = selected(tmp_path / "state", org)
    product, table = uuid4(), uuid4()
    message = (
        f"Product “private pizza” ({product}) is excluded from menu for order's table 1 ({table})."
    )
    card = row(org, order, code="InternalServerError", message=message)
    result = await inspect_pending_pickup(fake(org, target, [card]), target)
    assert result["creation"]["reason"] == "product_excluded_from_menu"
    assert all(
        text not in json.dumps(result) for text in ("private pizza", str(product), str(table))
    )
    from tests.integration.read.test_pending_pickup import _fixed_reason

    assert _fixed_reason(message.replace(str(table), "not-an-id")) == "unclassified"
    assert _fixed_reason(message.replace(" is excluded", " is not excluded")) == "unclassified"
