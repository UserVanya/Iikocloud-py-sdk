import json
from types import SimpleNamespace as NS
from uuid import UUID

import pytest

from tests.integration.write.test_delivery_order import require_order_card

ORG, TERM, PRODUCT, ORDER = (UUID(int=n) for n in range(1, 5))


def card():
    line = NS(type="Product", product=NS(id=PRODUCT), amount=1, price=42.5, deleted=None)
    order = NS(
        phone="+70000000042",
        items=[line],
        sum=42.5,
        terminal_group_id=TERM,
        status="Unconfirmed",
        is_deleted=False,
    )
    return NS(
        id=ORDER, organization_id=ORG, creation_status="Success", order=order, error_info=None
    )


@pytest.mark.parametrize(
    "defect",
    [
        "",
        "other-order",
        "other-org",
        "other-product",
        "quantity",
        "sum",
        "terminal",
        "not-created",
        "other-phone",
        "cancelled",
        "not-cancelled",
    ],
)
def test_card_proves_same_owned_order_with_correct_items_and_state(defect):
    row = card()
    target = UUID(int=9)
    if defect == "other-order":
        row.id = target
    if defect == "other-org":
        row.organization_id = target
    if defect == "other-product":
        row.order.items[0].product.id = target
    if defect == "quantity":
        row.order.items[0].amount = 2
    if defect == "sum":
        row.order.sum = 43.5
    if defect == "terminal":
        row.order.terminal_group_id = target
    if defect == "not-created":
        row.creation_status = "InProgress"
    if defect == "other-phone":
        row.order.phone = "+79999999999"
    if defect == "cancelled":
        row.order.status = "Cancelled"
    options = dict(
        order_id=ORDER,
        organization_id=ORG,
        terminal_group_id=TERM,
        product_id=PRODUCT,
        price=42.5,
        cancelled=defect == "not-cancelled",
    )
    if defect:
        with pytest.raises(AssertionError):
            require_order_card([row], **options)
    else:
        require_order_card([row], **options)
        row.order.status = "Cancelled"
        require_order_card([row], **{**options, "cancelled": True})


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode",
    [
        "ok",
        "offline",
        "missing_price",
        "missing_pickup",
        "ambiguous_create",
        "wrong_create_id",
        "wrong_sum",
        "search_429",
        "cancel_error",
        "final_unconfirmed",
        "report_failure",
    ],
)
async def test_full_roundtrip_mutates_only_the_generated_id_and_retains_unverified_cleanup(
    monkeypatch, mode
):
    from tests.integration.write import test_delivery_order as pickup
    from tools.openapi_pipeline.live.generated import GeneratedCallFailure
    from tools.openapi_pipeline.live.read_case import ReadFailureCode

    def result(data):
        return NS(data=data)

    order_type = NS(
        organization_id=ORG,
        items=[NS(id=UUID(int=7), order_service_type="DeliveryPickUp", is_deleted=False)],
    )
    log = []
    completed = []
    journal = []

    class Sdk:
        async def call_bound_read(self, name, binding, request):
            assert binding.method_name == name + "_with_http_info" and name not in log
            log.append(name)
            if name == "get_organizations":
                return result(NS(organizations=[NS(id=ORG)]))
            if name == "check_terminal_groups_availability":
                return result(
                    NS(
                        is_alive_status=[
                            NS(
                                organization_id=ORG,
                                terminal_group_id=TERM,
                                is_alive=mode != "offline",
                            )
                        ]
                    )
                )
            if name == "get_external_menu_by_id":
                return result(NS(actual_instance=object()))
            if name == "get_delivery_order_types":
                return result(NS(order_types=[] if mode == "missing_pickup" else [order_type]))
            if name == "search_deliveries":
                assert (
                    request.order_ids == [self.id]
                    and request.organization_ids == [ORG]
                    and request.rows_count == 1
                )
                if mode == "search_429":
                    raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429)
                row = card()
                row.id = self.id
                if mode == "wrong_sum":
                    row.order.sum = 9
                return result(NS(orders_by_organizations=[NS(organization_id=ORG, orders=[row])]))
            if name == "get_command_status":
                assert (
                    request.correlation_id == self.correlation and request.organization_id == ORG
                )
                return result(NS(state="Error" if mode == "cancel_error" else "Success"))
            if name == "get_deliveries_by_id":
                assert request.order_ids == [self.id] and request.organization_id == ORG
                row = card()
                row.id = self.id
                row.order.status = "Unconfirmed" if mode == "final_unconfirmed" else "Cancelled"
                return result(NS(orders=[row]))
            pytest.fail("Unexpected operation")

        async def execute_write(self, name, payload):
            assert name not in log
            log.append(name)
            if name == "create_delivery_order":
                self.id = UUID(str(payload["order"]["id"]))
                assert payload["order"]["items"][0]["amount"] == 1
                assert UUID(str(payload["order"]["items"][0]["productId"])) == PRODUCT
                assert journal == [("cancel_delivery_order", self.id)]
                if mode == "ambiguous_create":
                    raise GeneratedCallFailure(ReadFailureCode.TRANSPORT_ERROR)
                return result(
                    NS(
                        order_info=NS(
                            id=ORDER if mode == "wrong_create_id" else self.id,
                            organization_id=ORG,
                            creation_status="InProgress",
                            error_info=None,
                        )
                    )
                )
            assert name == "cancel_delivery_order" and UUID(str(payload["orderId"])) == self.id
            self.correlation = UUID(int=72)
            return result(NS(correlation_id=self.correlation))

    sdk = Sdk()
    tracker = NS(
        register=lambda name, body, *, track_cancel: journal.append(
            (name, UUID(json.loads(json.dumps(body))["orderId"]))
        ),
        set_order_cancel_state=lambda *_: None,
        complete=completed.append,
    )
    profile = NS(
        organization_id=str(ORG),
        terminal_group_id=str(TERM),
        write_product_id=str(PRODUCT),
        external_menu_id="12",
    )
    monkeypatch.setattr(
        pickup,
        "prices_for_organization",
        lambda *a: [] if mode == "missing_price" else [(PRODUCT, None, 42.5)],
    )
    seen = []

    async def observe(n, _, __):
        seen.append(n)

    if mode == "ok":
        await pickup.run_pickup(sdk, tracker, profile, observer=observe)
        assert seen == log
    elif mode == "report_failure":

        def unavailable(stage):
            if stage == "cancelling_owned_order":
                raise OSError("unwritable diagnostic")

        with pytest.raises(OSError, match="diagnostic report"):
            await pickup.run_pickup(sdk, tracker, profile, observer=observe, report=unavailable)
        assert seen == log
    else:
        with pytest.raises((AssertionError, GeneratedCallFailure)):
            await pickup.run_pickup(sdk, tracker, profile, observer=observe)
    if mode in {"offline", "missing_price", "missing_pickup"}:
        assert not journal and "create_delivery_order" not in log
    else:
        assert log.count("create_delivery_order") == 1
        assert completed == (
            ["cancel_delivery_order"] if mode in {"ok", "wrong_sum", "report_failure"} else []
        )
        if mode in {"ambiguous_create", "wrong_create_id", "search_429"}:
            assert "cancel_delivery_order" not in log
        else:
            assert log[-3:] == [
                "cancel_delivery_order",
                "get_command_status",
                "get_deliveries_by_id",
            ]
