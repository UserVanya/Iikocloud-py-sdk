"""Recover one journalled demo cancellation, checking ownership and final POS state."""

import json
from typing import Literal, cast
from uuid import UUID

from iikocloud_client import (
    CancelOrderRequest,
    CorrelationIdResponse,
    CreationStatus,
    ErrorCode,
    ErrorCommandStatus,
    GetCommandStatusRequest,
    OrderInfo,
    OrdersByDeliveryDateAndFilterRequest,
    OrdersByIdRequest,
    OrdersResponse,
    OrdersWithRevisionResponse,
    SuccessCommandStatus,
)

from ..errors import PendingOrderCancellation
from ..mutations import MutationJournal, pending_pickup_targets
from .generated import CUSTOMER_MARKER_PHONE, GeneratedCallResult, GeneratedLiveSdk
from .profile import ResolvedLiveProfile
from .read_case import GeneratedReadBinding
from .stop_list_cleanup import COMMAND

SEARCH = GeneratedReadBinding(
    api_module="iikocloud_client.api.deliveries_retrieve_api",
    api_class="DeliveriesRetrieveApi",
    method_name="search_deliveries_with_http_info",
    request_module="iikocloud_client.models.orders_by_delivery_date_and_filter_request",
    request_class="OrdersByDeliveryDateAndFilterRequest",
    request_keyword="orders_by_delivery_date_and_filter_request",
)
BY_ID = GeneratedReadBinding(
    api_module="iikocloud_client.api.deliveries_retrieve_api",
    api_class="DeliveriesRetrieveApi",
    method_name="get_deliveries_by_id_with_http_info",
    request_module="iikocloud_client.models.orders_by_id_request",
    request_class="OrdersByIdRequest",
    request_keyword="orders_by_id_request",
)


def owned_order(rows, order_id, organization_id, terminal_group_id):
    if len(rows) != 1:
        raise PendingOrderCancellation("expected_one_owned_order")
    row = rows[0]
    if row.id != order_id or row.organization_id != organization_id:
        raise PendingOrderCancellation("order_identity_mismatch")
    if row.creation_status != "Success" or row.error_info is not None:
        raise PendingOrderCancellation("order_creation_unconfirmed")
    if row.order is None or row.order.terminal_group_id != terminal_group_id:
        raise PendingOrderCancellation("order_terminal_mismatch")
    if row.order.phone != CUSTOMER_MARKER_PHONE:
        raise PendingOrderCancellation("order_marker_mismatch")
    return row.order


def _uncreated_order(rows: list[OrderInfo], order_id: UUID, org: UUID) -> bool:
    if len(rows) != 1:
        return False
    row = rows[0]
    return (
        isinstance(row, OrderInfo)
        and row.id == order_id
        and row.organization_id == org
        and row.creation_status is CreationStatus.ERROR
        and row.error_info is not None
        and row.error_info.code is ErrorCode.INTERNALSERVERERROR
        and row.order is None
    )


def _unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Ambiguous structured error")
    return fields


def _machine_order_not_found(status: object) -> bool:
    """A diagnostic message or stack trace cannot prove that compensation is unnecessary."""
    if not isinstance(status, ErrorCommandStatus) or status.state != "Error":
        return False
    approved = ("OrderNotFound", "ORDER_NOT_FOUND")
    seen = status.error_reason in approved
    if status.error_reason is not None and not seen:
        return False
    pending: list[tuple[object, int]] = [(status.exception, 0)]
    inspected = 0
    while pending:
        value, depth = pending.pop()
        inspected += 1
        if depth > 4 or inspected > 24:
            return False
        if isinstance(value, str) and value.lstrip().startswith("{"):
            if len(value) > 8192:
                return False
            try:
                value = json.loads(value, object_pairs_hook=_unique_fields)
            except (ValueError, RecursionError):
                return False
        if not isinstance(value, dict):
            continue
        for key in ("code", "Code", "errorCode", "ErrorCode", "errorReason", "ErrorReason"):
            reason = value.get(key)
            if reason is not None:
                if reason not in approved:
                    return False
                seen = True
        for key in (
            "exception",
            "Exception",
            "innerException",
            "InnerException",
            "errorInfo",
            "ErrorInfo",
            "additionalData",
            "AdditionalData",
        ):
            if value.get(key) is not None:
                pending.append((value[key], depth + 1))
    return seen


async def _command_status(
    sdk: GeneratedLiveSdk, org: UUID, correlation: UUID
) -> GeneratedCallResult[object]:
    query = GetCommandStatusRequest(organizationId=org, correlationId=correlation)
    return await sdk.call_bound_read("get_command_status", COMMAND, query)


async def _order_by_id(
    sdk: GeneratedLiveSdk, org: UUID, order_id: UUID
) -> GeneratedCallResult[object]:
    query = OrdersByIdRequest(organizationId=org, orderIds=[order_id])
    return await sdk.call_bound_read("get_deliveries_by_id", BY_ID, query)


async def recover_order(
    sdk: GeneratedLiveSdk, profile: ResolvedLiveProfile, payload: object, journal: MutationJournal
) -> Literal["pos_order_never_created"] | None:
    request = CancelOrderRequest.model_validate(payload)
    org = UUID(profile.organization_id)
    if (
        profile.name != "write-server"
        or org != request.organization_id
        or not profile.terminal_group_id
    ):
        raise PendingOrderCancellation("Order cleanup requires the matching demo organization")
    terminal = UUID(profile.terminal_group_id)
    order_id = request.order_id
    prior = journal.order_cancel_state(order_id)
    search = OrdersByDeliveryDateAndFilterRequest(
        organizationIds=[org], terminalGroupIds=[terminal], orderIds=[order_id], rowsCount=1
    )
    search_result = await sdk.call_bound_read("search_deliveries", SEARCH, search)
    response = search_result.data
    groups = cast(OrdersWithRevisionResponse, response).orders_by_organizations
    if len(groups) != 1 or groups[0].organization_id != org:
        raise PendingOrderCancellation("The journal order has no unique matching organization")
    if isinstance(response, OrdersWithRevisionResponse) and _uncreated_order(
        groups[0].orders, order_id, org
    ):
        entries = pending_pickup_targets(
            journal.path.parent.parent,
            profile_fingerprint=profile.fingerprint,
            organization_id=org,
            run_id=journal.run_id,
        )
        if (
            search_result.status_code != 200
            or len(entries) != 1
            or entries[0].order_id != order_id
            or entries[0].cancel_correlation is None
            or str(entries[0].cancel_correlation) != prior
        ):
            raise PendingOrderCancellation("uncreated_order_has_no_unique_registered_cancellation")
        command_result = await _command_status(sdk, org, entries[0].cancel_correlation)
        if command_result.status_code != 200 or not _machine_order_not_found(command_result.data):
            raise PendingOrderCancellation("pos_order_absence_not_proved_by_machine_code")
        verification = await _order_by_id(sdk, org, order_id)
        if (
            verification.status_code != 200
            or not isinstance(verification.data, OrdersResponse)
            or not _uncreated_order(verification.data.orders, order_id, org)
        ):
            raise PendingOrderCancellation("pos_order_absence_not_confirmed_by_id")
        return "pos_order_never_created"

    order = owned_order(groups[0].orders, order_id, org, terminal)
    if order.status != "Cancelled" and prior == "ready":
        if order.is_deleted is True or not any(
            getattr(getattr(item, "product", None), "id", None) == UUID(profile.write_product_id)
            and item.type == "Product"
            and item.deleted is None
            for item in order.items
        ):
            raise PendingOrderCancellation(
                "The pending active order does not contain the dedicated demo product"
            )
        journal.set_order_cancel_state(order_id, "submitting")
        result = await sdk.execute_write(
            "cancel_delivery_order",
            request.model_dump(mode="json", by_alias=True, exclude_none=True),
        )
        command = cast(GeneratedCallResult[object], result).data
        if not isinstance(command, CorrelationIdResponse) or not command.correlation_id.int:
            raise PendingOrderCancellation("Cancellation has no verifiable command ID")
        prior = str(command.correlation_id)
        journal.set_order_cancel_state(order_id, prior)
    if prior not in (None, "ready", "submitting"):
        status = (await _command_status(sdk, org, UUID(prior))).data
        if not isinstance(status, SuccessCommandStatus) or status.state != "Success":
            raise PendingOrderCancellation("The existing cancellation command has not succeeded")
    elif order.status != "Cancelled":
        raise PendingOrderCancellation(
            "Cancellation may already have been submitted; journal retained"
        )
    final = (await _order_by_id(sdk, org, order_id)).data
    orders = cast(OrdersResponse, final).orders
    if owned_order(orders, order_id, org, terminal).status != "Cancelled":
        raise PendingOrderCancellation("The marked order has no confirmed cancellation")
    return None
