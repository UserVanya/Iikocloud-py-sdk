"""Reconcile a pending demo entry after an ambiguous stop-list command."""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from iikocloud_client import (
    CorrelationIdResponse,
    GetCommandStatusRequest,
    RemoveProductsFromStopListRequest,
    StopListsRequest,
    StopListsResponse,
    SuccessCommandStatus,
)

from ..errors import SafetyError
from .profile import ResolvedLiveProfile
from .read_case import GeneratedReadBinding

if TYPE_CHECKING:
    from .generated import GeneratedLiveSdk

STOP_LIST = GeneratedReadBinding(
    api_module="iikocloud_client.api.menu_api",
    api_class="MenuApi",
    method_name="get_stop_lists_with_http_info",
    request_module="iikocloud_client.models.stop_lists_request",
    request_class="StopListsRequest",
    request_keyword="stop_lists_request",
)
COMMAND = GeneratedReadBinding(
    api_module="iikocloud_client.api.operations_api",
    api_class="OperationsApi",
    method_name="get_command_status_with_http_info",
    request_module="iikocloud_client.models.get_command_status_request",
    request_class="GetCommandStatusRequest",
    request_keyword="get_command_status_request",
)


async def recover_stop_list_entry(
    sdk: GeneratedLiveSdk,
    profile: ResolvedLiveProfile,
    payload: object,
) -> None:
    if (
        profile.name != "write-server"
        or not profile.terminal_group_id
        or not profile.write_product_id
    ):
        raise SafetyError("Stop-list recovery requires the dedicated demo profile")
    org, group, product = (
        UUID(profile.organization_id),
        UUID(profile.terminal_group_id),
        UUID(profile.write_product_id),
    )
    try:
        removal = RemoveProductsFromStopListRequest.model_validate(payload)
    except ValueError:
        raise SafetyError("The journal does not describe a single demo stop-list entry") from None
    if (
        removal.organization_id != org
        or removal.terminal_group_id != group
        or len(removal.items) != 1
        or removal.items[0].product_id != product
    ):
        raise SafetyError("The journal does not describe the dedicated demo stop-list entry")
    size = removal.items[0].size_id
    request = StopListsRequest(organizationIds=[org], terminalGroupsIds=[group], returnSize=True)
    snapshot = (await sdk.call_bound_read("get_stop_lists", STOP_LIST, request)).data
    if not isinstance(snapshot, StopListsResponse):
        raise SafetyError("Cannot identify the pending stop-list entry")
    groups = [
        item
        for section in snapshot.terminal_group_stop_lists
        if section.organization_id == org
        for item in section.items
        if item.terminal_group_id == group
    ]
    if len(groups) != 1:
        raise SafetyError("Cannot identify the group containing the pending stop-list entry")
    rows = [
        item
        for item in groups[0].items
        if item.product_id == product and (size is None or item.size_id == size)
    ]
    if len(rows) != 1 or rows[0].balance != 0 or rows[0].size_id != size:
        # Absence after a lost ADD reply can also mean the command is still in flight.
        raise SafetyError("The pending zero-balance entry was not observed; journal retained")
    result = await sdk.execute_write(
        "remove_products_from_stop_list",
        removal.model_dump(mode="json", by_alias=True, exclude_none=True),
    )
    receipt = getattr(result, "data", None)
    if not isinstance(receipt, CorrelationIdResponse):
        raise SafetyError("Stop-list removal did not return a command ID")
    status_query = GetCommandStatusRequest(
        organizationId=org, correlationId=receipt.correlation_id
    )
    status = (await sdk.call_bound_read("get_command_status", COMMAND, status_query)).data
    if not isinstance(status, SuccessCommandStatus):
        raise SafetyError("Stop-list removal was not confirmed; journal retained")
