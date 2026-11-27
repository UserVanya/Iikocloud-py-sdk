from types import SimpleNamespace as NS
from uuid import UUID

import pytest

from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.order_cleanup import recover_order
from tools.openapi_pipeline.mutations import MutationJournal

ORG, TERM, PRODUCT, ORDER, CORR = (UUID(int=i) for i in range(1, 6))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode",
    [
        "success",
        "already",
        "legacy_active",
        "legacy_cancelled",
        "wrong_org",
        "wrong_phone",
        "wrong_id",
        "lost_reply",
        "pending_command",
        "rejected",
        "false_final",
        "limit",
    ],
)
async def test_journal_is_removed_only_for_proved_owned_cancelled_orders(tmp_path, mode):
    from iikocloud_client import CancelOrderRequest, CorrelationIdResponse, SuccessCommandStatus
    from tools.openapi_pipeline.live.generated import CUSTOMER_MARKER_PHONE, GeneratedCallFailure
    from tools.openapi_pipeline.live.read_case import ReadFailureCode

    payload = CancelOrderRequest(
        order_id=ORDER, organization_id=ORG, cancel_comment="sdk-write-probe cleanup"
    )
    state = tmp_path / ".state"
    journal = MutationJournal.create(state, "test-order", "f" * 64)
    journal.register(
        "cancel_delivery_order",
        payload.model_dump(mode="json", by_alias=True, exclude_none=True),
        track_cancel=not mode.startswith("legacy"),
    )
    calls = []
    profile = NS(
        name="write-server",
        organization_id=str(ORG),
        terminal_group_id=str(TERM),
        write_product_id=str(PRODUCT),
    )

    def row(cancelled):
        return NS(
            id=CORR if mode == "wrong_id" else ORDER,
            organization_id=TERM if mode == "wrong_org" else ORG,
            creation_status="Success",
            error_info=None,
            order=NS(
                terminal_group_id=TERM,
                phone="other" if mode == "wrong_phone" else CUSTOMER_MARKER_PHONE,
                items=[NS(product=NS(id=PRODUCT), type="Product", deleted=None)],
                is_deleted=False,
                status="Cancelled" if cancelled else "Unconfirmed",
            ),
        )

    class Sdk:
        async def call_bound_read(self, name, binding, request):
            assert name not in calls and binding.method_name == name + "_with_http_info"
            calls.append(name)
            if name == "search_deliveries":
                assert request.order_ids == [ORDER] and request.organization_ids == [ORG]
                return NS(
                    data=NS(
                        orders_by_organizations=[
                            NS(
                                organization_id=ORG,
                                orders=[row(mode in {"already", "legacy_cancelled"})],
                            )
                        ]
                    )
                )
            if name == "get_command_status":
                assert request.correlation_id == CORR and request.organization_id == ORG
                if mode == "limit":
                    raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429)
                return NS(
                    data=NS(state="Error" if mode == "rejected" else "InProgress")
                    if mode in {"rejected", "pending_command"}
                    else SuccessCommandStatus(state="Success")
                )
            assert (
                name == "get_deliveries_by_id"
                and request.order_ids == [ORDER]
                and request.organization_id == ORG
            )
            return NS(data=NS(orders=[row(mode != "false_final")]))

        async def execute_write(self, name, values):
            assert name == "cancel_delivery_order" and name not in calls
            assert UUID(values["orderId"]) == ORDER and UUID(values["organizationId"]) == ORG
            assert MutationJournal.load(journal.path).order_cancel_state(ORDER) == "submitting"
            calls.append(name)
            if mode == "lost_reply":
                raise GeneratedCallFailure(ReadFailureCode.TRANSPORT_ERROR)
            return NS(data=CorrelationIdResponse(correlation_id=CORR))

    async def guarded(j, v):
        await recover_order(Sdk(), profile, v, j)

    async def forbidden(*args):
        pytest.fail("unexpected generic executor")

    if mode in {"success", "already", "legacy_cancelled"}:
        await journal.cleanup(forbidden, execute_order=guarded)
        assert not journal.path.exists()
        assert calls[-1] == "get_deliveries_by_id"
        assert calls.count("cancel_delivery_order") == (mode == "success")
    else:
        with pytest.raises(SafetyError):
            await journal.cleanup(forbidden, execute_order=guarded)
        assert journal.path.exists()
        recovered = MutationJournal.load(journal.path)
        if mode in {"lost_reply", "pending_command", "rejected", "false_final", "limit"}:
            assert recovered.order_cancel_state(ORDER) == (
                "submitting" if mode == "lost_reply" else str(CORR)
            )
            calls.clear()
            with pytest.raises(SafetyError):
                await recovered.cleanup(forbidden, execute_order=guarded)
        assert "cancel_delivery_order" not in calls


def test_lost_pickup_prevents_a_second_create_only_for_that_profile_and_org(tmp_path):
    from tools.openapi_pipeline.mutations import require_no_pending_pickup

    root = tmp_path / ".state"
    fingerprint = "a" * 64
    payload = {"organizationId": str(ORG), "orderId": str(ORDER)}
    legacy = MutationJournal.create(root, "older", fingerprint)
    legacy.register("cancel_delivery_order", payload)
    require_no_pending_pickup(root, fingerprint, str(ORG))
    new = MutationJournal.create(root, "newer", fingerprint)
    new.register("cancel_delivery_order", payload, track_cancel=True)
    for stage in ("ready", "submitting", str(CORR)):
        if stage != "ready":
            new.set_order_cancel_state(ORDER, stage)
        with pytest.raises(SafetyError, match="pending demo pickup"):
            require_no_pending_pickup(root, fingerprint, str(ORG))
        require_no_pending_pickup(root, "b" * 64, str(ORG))
        require_no_pending_pickup(root, fingerprint, str(TERM))
    new.complete("cancel_delivery_order")
    require_no_pending_pickup(root, fingerprint, str(ORG))


class FailedCreationSdk:
    """Only allow the three scoped reads and record any forbidden attempt to write."""

    def __init__(self, mode, org=ORG, terminal=TERM):
        self.mode, self.org, self.terminal = mode, org, terminal
        self.calls = []

    def rows(self, source):
        from iikocloud_client import DeliveryOrderResponsePayload, OrderInfo

        mode = self.mode
        state = "InProgress" if mode == f"{source}_progress" else "Error"
        row = OrderInfo.model_validate(
            {
                "id": str(PRODUCT if mode == f"{source}_wrong_id" else ORDER),
                "organizationId": str(PRODUCT if mode == f"{source}_wrong_org" else self.org),
                "creationStatus": state,
                "timestamp": 1,
                "errorInfo": {
                    "code": "Common" if mode == f"{source}_common" else "InternalServerError"
                },
            }
        )
        if mode == f"{source}_card":
            row.order = DeliveryOrderResponsePayload.model_construct(
                terminal_group_id=self.terminal
            )
        if mode == f"{source}_empty":
            return []
        return [row, row] if mode == f"{source}_duplicate" else [row]

    def command(self):
        from iikocloud_client import (
            ErrorCommandStatus,
            InProgressCommandStatus,
            SuccessCommandStatus,
        )

        fields = {
            "root_code": {"errorReason": "ORDER_NOT_FOUND"},
            "nested_code": {"exception": {"InnerException": {"ErrorCode": "OrderNotFound"}}},
            "serialized_code": {
                "exception": '{"Code":"ORDER_NOT_FOUND","Message":"private response"}'
            },
            "free_message": {"exception": {"message": "ORDER_NOT_FOUND"}},
            "free_exception": {"exception": "ORDER_NOT_FOUND"},
            "sentence": {"errorReason": "Order not found"},
            "other_machine": {"errorReason": "ProductNotFound"},
            "unknown_key": {"exception": {"customer": {"errorReason": "OrderNotFound"}}},
            "conflict": {"errorReason": "ProductNotFound", "exception": {"code": "OrderNotFound"}},
            "duplicate_key": {"exception": '{"code":"Other","code":"OrderNotFound"}'},
        }.get(self.mode, {"exception": {"errorReason": "ORDER_NOT_FOUND"}})
        if self.mode == "successful_command":
            return SuccessCommandStatus(state="Success")
        if self.mode == "pending_command":
            return InProgressCommandStatus(state="InProgress")
        return ErrorCommandStatus.model_validate({"state": "Error", **fields})

    async def execute_write(self, name, payload):
        self.calls.append(name)
        pytest.fail("The unresolved order must never receive another write")

    async def call_bound_read(self, name, binding, request):
        from iikocloud_client import (
            OrdersByOrganization,
            OrdersResponse,
            OrdersWithRevisionResponse,
        )
        from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
        from tools.openapi_pipeline.live.read_case import ReadFailureCode

        assert name not in self.calls and binding.method_name == name + "_with_http_info"
        self.calls.append(name)
        if self.mode == f"429_{name}":
            raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429)
        if name == "search_deliveries":
            assert request.order_ids == [ORDER] and request.organization_ids == [self.org]
            assert request.terminal_group_ids == [self.terminal] and request.rows_count == 1
            section = OrdersByOrganization(organizationId=self.org, orders=self.rows("search"))
            groups = [section, section] if self.mode == "extra_org" else [section]
            data = OrdersWithRevisionResponse.model_construct(orders_by_organizations=groups)
        elif name == "get_command_status":
            assert request.organization_id == self.org and request.correlation_id == CORR
            data = self.command()
        else:
            assert name == "get_deliveries_by_id" and request.organization_id == self.org
            assert request.order_ids == [ORDER]
            data = OrdersResponse.model_construct(orders=self.rows("final"))
        return GeneratedCallResult(data, 200, 1)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode",
    [
        "root_code",
        "nested_code",
        "serialized_code",
        "unknown_key",
        "free_message",
        "free_exception",
        "sentence",
        "other_machine",
        "conflict",
        "duplicate_key",
        "successful_command",
        "pending_command",
        "legacy",
        "ready",
        "submitting",
        "profile_mismatch",
        "extra_org",
        "search_progress",
        "search_common",
        "search_card",
        "search_empty",
        "search_duplicate",
        "search_wrong_id",
        "search_wrong_org",
        "final_progress",
        "final_common",
        "final_card",
        "final_empty",
        "final_duplicate",
        "final_wrong_id",
        "final_wrong_org",
        "429_search_deliveries",
        "429_get_command_status",
        "429_get_deliveries_by_id",
    ],
)
async def test_never_created_order_cleanup_needs_two_terminal_rows_and_strict_machine_code(
    tmp_path, mode
):
    root = tmp_path / ".state"
    journal = MutationJournal.create(root, "previous", "f" * 64)
    payload = {"organizationId": str(ORG), "orderId": str(ORDER)}
    journal.register("cancel_delivery_order", payload, track_cancel=mode != "legacy")
    if mode not in ("legacy", "ready"):
        journal.set_order_cancel_state(ORDER, "submitting")
        if mode != "submitting":
            journal.set_order_cancel_state(ORDER, str(CORR))
    profile = NS(
        name="write-server",
        fingerprint=("e" if mode == "profile_mismatch" else "f") * 64,
        organization_id=str(ORG),
        terminal_group_id=str(TERM),
        write_product_id=str(PRODUCT),
    )
    sdk = FailedCreationSdk(mode)
    before = journal.path.read_bytes()
    outcomes = []

    async def guarded(j, value):
        outcomes.append(await recover_order(sdk, profile, value, j))

    async def forbidden(*args):
        pytest.fail("Unexpected write")

    if mode in ("root_code", "nested_code", "serialized_code"):
        await journal.cleanup(forbidden, execute_order=guarded)
        assert not journal.path.exists()
        assert outcomes == ["pos_order_never_created"]
        assert sdk.calls == ["search_deliveries", "get_command_status", "get_deliveries_by_id"]
    else:
        with pytest.raises(SafetyError):
            await journal.cleanup(forbidden, execute_order=guarded)
        assert journal.path.read_bytes() == before and outcomes == []
    reads = ["search_deliveries", "get_command_status", "get_deliveries_by_id"]
    if mode.startswith("search_") or mode in {
        "legacy",
        "ready",
        "submitting",
        "profile_mismatch",
        "extra_org",
        "429_search_deliveries",
    }:
        reads = reads[:1]
    elif not (
        mode.startswith("final_")
        or mode
        in {
            "root_code",
            "nested_code",
            "serialized_code",
            "429_get_deliveries_by_id",
        }
    ):
        reads = reads[:2]
    assert sdk.calls == reads


@pytest.mark.asyncio
async def test_command_exposes_fixed_never_created_outcome_after_cleanup_only(
    tmp_path, monkeypatch
):
    from dataclasses import replace

    from tests.pipeline.test_orphan_cleanup import _harness, _operation_contract, _profile
    from tools.openapi_pipeline.live.session import LiveOperation
    from tools.openapi_pipeline.orphan_cleanup import (
        _LazyGeneratedCleanupExecutor,
        cleanup_orphans_command,
    )

    profile = _profile()
    org, terminal = UUID(profile.organization_id), UUID(profile.terminal_group_id)
    sdk = FailedCreationSdk("nested_code", org, terminal)
    operations = _operation_contract()
    operations.update(
        {
            "cancel_delivery_order": LiveOperation(
                "cleanup", None, "POST", "/api/1/deliveries/cancel"
            ),
            "search_deliveries": LiveOperation(
                "read",
                None,
                "POST",
                "/api/1/deliveries/by_delivery_date_and_source_key_and_filter",
            ),
            "get_deliveries_by_id": LiveOperation("read", None, "POST", "/api/1/deliveries/by_id"),
        }
    )
    harness = _harness(tmp_path, [], operation_contract=operations)
    journal = MutationJournal.create(tmp_path / ".state", "test-run", profile.fingerprint)
    journal.register(
        "cancel_delivery_order",
        {"organizationId": str(org), "orderId": str(ORDER)},
        track_cancel=True,
    )
    journal.set_order_cancel_state(ORDER, "submitting")
    journal.set_order_cancel_state(ORDER, str(CORR))

    async def adapter(self):
        return sdk

    def emit(line):
        if "pos_order_never_created" in line:
            assert not journal.path.exists()
        harness.output.append(line)

    monkeypatch.setattr(_LazyGeneratedCleanupExecutor, "_get_adapter", adapter)
    assert (
        await cleanup_orphans_command(
            live_profile="write-server",
            env_file=".env",
            dependencies=replace(harness.dependencies, emit=emit),
        )
        == 1
    )
    assert "pickup_compensation=pos_order_never_created" in harness.output
    assert not journal.path.exists() and not harness.cleanup_calls
    assert all(str(value) not in " ".join(harness.output) for value in (org, ORDER, CORR))
