from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import UUID, uuid4

import pytest

from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_applications import prices_for_organization
from tests.integration.write._support import demo_workflow_observer, workflow_checkpoint
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import CUSTOMER_MARKER_PHONE, GeneratedCallFailure
from tools.openapi_pipeline.live.order_cleanup import owned_order
from tools.openapi_pipeline.live.profile import ResolvedLiveProfile

if TYPE_CHECKING:
    from tools.openapi_pipeline.live.generated import GeneratedLiveSdk
    from tools.openapi_pipeline.mutations import MutationJournal


def _find_product_price(value: Any, product_id: str) -> float | None:
    if isinstance(value, dict):
        identifiers = [
            child
            for key, child in value.items()
            if key in {"itemId", "productId", "id"} and isinstance(child, str)
        ]
        if product_id in identifiers:
            return _price_in_subtree(value)
        for child in value.values():
            found = _find_product_price(child, product_id)
            if found is not None:
                return found
    if isinstance(value, list):
        for child in value:
            found = _find_product_price(child, product_id)
            if found is not None:
                return found
    return None


def _price_in_subtree(value: Any) -> float | None:
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "price" and type(child) in {int, float}:
                return float(child)
            found = _price_in_subtree(child)
            if found is not None:
                return found
    if isinstance(value, list):
        for child in value:
            found = _price_in_subtree(child)
            if found is not None:
                return found
    return None


def require_order_card(
    rows, *, order_id, organization_id, terminal_group_id, product_id, price, cancelled
):
    """Check the business values returned for exactly the order this run created."""
    try:
        order = owned_order(rows, order_id, organization_id, terminal_group_id)
    except SafetyError as error:
        raise AssertionError(str(error)) from None
    if cancelled:
        assert order.status == "Cancelled", "order_cancellation_unconfirmed"
    else:
        assert order.status != "Cancelled" and order.is_deleted is not True, (
            "order_already_cancelled"
        )
        assert len(order.items) == 1, "order_items_mismatch"
        item = order.items[0]
        assert (
            item.type == "Product"
            and getattr(item, "product", None) is not None
            and item.product.id == product_id
            and item.deleted is None
            and item.amount == 1
            and item.price == price
            and order.sum == price
        ), "order_contents_or_total_mismatch"


async def run_pickup(
    live_sdk, mutation_journal, live_profile, *, observer=None, report=lambda status: None
):
    from iikocloud_client import (
        CancelOrderRequest,
        CreateOrderRequest,
        CreateOrderSettings,
        DeliveryOrder,
        DeliveryOrderCreateProductItem,
        GetCommandStatusRequest,
        GetOrganizationsRequest,
        MenuRequest,
        OrdersByDeliveryDateAndFilterRequest,
        OrdersByIdRequest,
        OrderTypesRequest,
        TerminalGroupsIsAliveRequest,
    )

    org = UUID(live_profile.organization_id)
    terminal = UUID(live_profile.terminal_group_id)
    product = UUID(live_profile.write_product_id)
    observations = []
    report_failed = False

    def record(stage):
        nonlocal report_failed
        try:
            report(stage)
        except OSError:
            report_failed = True

    failed_live_call = False

    async def read(name, request):
        nonlocal failed_live_call
        try:
            result = await live_sdk.call_bound_read(
                name, FULL_READ_PLAN.case_for(name).binding, request
            )
        except GeneratedCallFailure:
            failed_live_call = True
            raise
        observations.append((name, request, result.data))
        return result.data

    async def write(name, request):
        from pydantic_core import to_jsonable_python

        result = await live_sdk.execute_write(name, to_jsonable_python(request.to_dict()))
        observations.append((name, request, result.data))
        return result.data

    record("checking_organization")
    organizations = await read(
        "get_organizations",
        GetOrganizationsRequest(
            organizationIds=[org], returnAdditionalInfo=False, includeDisabled=False
        ),
    )
    assert [row.id for row in organizations.organizations] == [org], (
        "demo_organization_unavailable"
    )
    record("checking_terminal")
    alive = await read(
        "check_terminal_groups_availability",
        TerminalGroupsIsAliveRequest(organizationIds=[org], terminalGroupIds=[terminal]),
    )
    assert (
        any(
            row.organization_id == org
            and row.terminal_group_id == terminal
            and row.is_alive is True
            for row in alive.is_alive_status
        )
        and len(alive.is_alive_status) == 1
    ), "demo_terminal_offline_or_mismatched"

    record("checking_menu_and_price")
    menu = await read(
        "get_external_menu_by_id",
        MenuRequest(
            asyncMode=False, externalMenuId=live_profile.external_menu_id, organizationIds=[org]
        ),
    )
    prices = [
        (size, price)
        for item, size, price in prices_for_organization(
            menu.actual_instance, live_profile.external_menu_id, org
        )
        if item == product and price > 0
    ]
    assert prices, "demo_product_has_no_visible_scoped_price"
    size, price = prices[0]
    record("checking_pickup_type")
    types = await read("get_delivery_order_types", OrderTypesRequest(organizationIds=[org]))
    pickup = next(
        (
            item.id
            for group in types.order_types
            if group.organization_id == org
            for item in group.items
            if item.order_service_type == "DeliveryPickUp" and not item.is_deleted
        ),
        None,
    )
    assert pickup, "demo_pickup_order_type_unavailable"

    order_id = uuid4()
    args = dict(
        order_id=order_id,
        organization_id=org,
        terminal_group_id=terminal,
        product_id=product,
        price=price,
    )
    request = CreateOrderRequest(
        organizationId=org,
        terminalGroupId=terminal,
        createOrderSettings=CreateOrderSettings(checkStopList=True),
        order=DeliveryOrder(
            id=order_id,
            phone=CUSTOMER_MARKER_PHONE,
            orderTypeId=pickup,
            comment="sdk-write-probe",
            items=[
                DeliveryOrderCreateProductItem(
                    type="Product", productId=product, productSizeId=size, price=price, amount=1
                )
            ],
        ),
    )
    cancel = CancelOrderRequest(
        orderId=order_id, organizationId=org, cancelComment="sdk-write-probe cleanup"
    )
    # Register the client-generated ID before sending the single creation request.
    mutation_journal.register(
        "cancel_delivery_order", cancel.model_dump(mode="json", by_alias=True, exclude_none=True),
        track_cancel=True,
    )
    accepted = False
    try:
        record("creating_order")
        created = await write("create_delivery_order", request)
        info = created.order_info
        assert info.id == order_id and info.organization_id == org, (
            "create_returned_a_different_order"
        )
        accepted = True
        assert info.creation_status in ("InProgress", "Success") and info.error_info is None, (
            "create_rejected"
        )
        record("verifying_items_and_total")
        found = await read(
            "search_deliveries",
            OrdersByDeliveryDateAndFilterRequest(
                orderIds=[order_id],
                organizationIds=[org],
                terminalGroupIds=[terminal],
                rowsCount=1,
            ),
        )
        groups = found.orders_by_organizations
        assert len(groups) == 1 and groups[0].organization_id == org, (
            "search_organization_mismatch"
        )
        require_order_card(groups[0].orders, **args, cancelled=False)
        record("items_and_total_confirmed")
    finally:
        if accepted and not failed_live_call:
            record("cancelling_owned_order")
            mutation_journal.set_order_cancel_state(order_id, "submitting")
            result = await write("cancel_delivery_order", cancel)
            assert result.correlation_id is not None, "cancel_missing_command_id"
            mutation_journal.set_order_cancel_state(order_id, str(result.correlation_id))
            record("checking_cancel_command")
            command = await read(
                "get_command_status",
                GetCommandStatusRequest(correlationId=result.correlation_id, organizationId=org),
            )
            record("reading_final_order")
            final = await read(
                "get_deliveries_by_id", OrdersByIdRequest(organizationId=org, orderIds=[order_id])
            )
            require_order_card(final.orders, **args, cancelled=True)
            assert command.state == "Success", "cancel_command_unconfirmed"
            mutation_journal.complete("cancel_delivery_order")
            record("cancellation_confirmed")
    if observer is not None:
        for name, request, response in observations:
            await observer(name, request, response)
    record("completed")
    if report_failed:
        raise OSError("The demo diagnostic report could not be persisted")


@pytest.mark.live_write
@pytest.mark.write_scenario("delivery_order")
@pytest.mark.audit_residue
@pytest.mark.asyncio(loop_scope="session")
async def test_delivery_order_create_and_cancel(
    live_sdk: GeneratedLiveSdk,
    mutation_journal: MutationJournal,
    live_profile: ResolvedLiveProfile,
    pytestconfig,
) -> None:
    """Create, read and cancel exactly one marked pickup on the configured demo."""
    report = workflow_checkpoint("pickup")
    try:
        await run_pickup(
            live_sdk,
            mutation_journal,
            live_profile,
            observer=demo_workflow_observer(pytestconfig),
            report=report,
        )
    except GeneratedCallFailure as error:
        code = error.status_code
        report(f"http_{code}" if type(code) is int else "sdk_call_failed")
        raise
    except AssertionError as error:
        known = {
            "demo_organization_unavailable",
            "demo_terminal_offline_or_mismatched",
            "demo_product_has_no_visible_scoped_price",
            "demo_pickup_order_type_unavailable",
            "create_returned_a_different_order",
            "create_rejected",
            "search_organization_mismatch",
            "expected_one_owned_order",
            "order_identity_mismatch",
            "order_creation_unconfirmed",
            "order_terminal_mismatch",
            "order_marker_mismatch",
            "order_cancellation_unconfirmed",
            "order_already_cancelled",
            "order_items_mismatch",
            "order_contents_or_total_mismatch",
            "cancel_missing_command_id",
            "cancel_command_unconfirmed",
        }
        reason = str(error).partition("\n")[0]
        report(reason if reason in known else "business_check_failed")
        raise
