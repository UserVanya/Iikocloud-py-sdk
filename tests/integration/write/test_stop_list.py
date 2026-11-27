"""A single-product demo stop-list change, with a second read after cleanup."""

from __future__ import annotations

import os
from collections.abc import Awaitable, Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any
from uuid import UUID

import pytest

from iikocloud_client import (
    AddProductsToStopListItem,
    AddProductsToStopListRequest,
    CheckStopListRequest,
    CorrelationIdResponse,
    DeliveryOrderCreateProductItem,
    GetCommandStatusRequest,
    GetOrganizationsRequest,
    RemoveProductsFromStopListItem,
    RemoveProductsFromStopListRequest,
    StopListItem,
    StopListsRequest,
    StopListsResponse,
    SuccessCommandStatus,
)
from tests.integration.write._support import call_read, demo_workflow_observer, workflow_checkpoint
from tools.openapi_pipeline.io import (
    canonical_json_bytes,
    load_json,
    sha256_bytes,
    write_json_atomic,
)
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.lock import (
    ensure_private_directory,
    validate_private_regular_file,
)
from tools.openapi_pipeline.live.profile import ResolvedLiveProfile

if TYPE_CHECKING:
    from tools.openapi_pipeline.live.generated import GeneratedLiveSdk
    from tools.openapi_pipeline.mutations import MutationJournal

Observer = Callable[[str, object, object], Awaitable[None]]
ADD = "add_products_to_stop_list"
REMOVE = "remove_products_from_stop_list"


def _scope(profile: ResolvedLiveProfile) -> tuple[UUID, UUID, UUID]:
    if (
        profile.name != "write-server"
        or not profile.terminal_group_id
        or not profile.write_product_id
    ):
        raise AssertionError(
            "The stop-list workflow requires the dedicated demo product and group"
        )
    return (
        UUID(profile.organization_id),
        UUID(profile.terminal_group_id),
        UUID(profile.write_product_id),
    )


async def _read(sdk: GeneratedLiveSdk, operation: str, api: str, request: Any) -> Any:
    model = type(request)
    keyword = model.__module__.rsplit(".", 1)[1]
    return (
        await call_read(
            sdk,
            operation,
            api_module=f"iikocloud_client.api.{api.lower()}_api",
            api_class=f"{api}Api",
            request_module=keyword,
            request_class=model.__name__,
            request_keyword=keyword,
            request=request,
        )
    ).data


async def _snapshot(
    sdk: GeneratedLiveSdk,
    scope: tuple[UUID, UUID, UUID],
    observations: list[tuple[str, object, object]],
    record: Callable[[str], None],
) -> str:
    org, group, product = scope
    canary = GetOrganizationsRequest(
        organizationIds=[org], returnAdditionalInfo=False, includeDisabled=False
    )
    record("checking_organization")
    organizations = await _read(sdk, "get_organizations", "Organizations", canary)
    if [item.id for item in organizations.organizations] != [org]:
        record("demo_organization_mismatch")
        raise AssertionError("The demo organization was not positively identified")
    observations.append(("get_organizations", canary, organizations))
    record("organization_confirmed")
    request = StopListsRequest(organizationIds=[org], terminalGroupsIds=[group], returnSize=True)
    record("checking_stop_list")
    state: StopListsResponse = await _read(sdk, "get_stop_lists", "Menu", request)
    reason, _counts, rows = inspect_scope(state, scope)
    if reason != "selected_product_absent":
        record(reason)
        raise AssertionError(reason)
    observations.append(("get_stop_lists", request, state))
    # Bind the comparison to the same selection regardless of the order returned by iiko.
    normalized = sorted(
        canonical_json_bytes(row.model_dump(mode="json", by_alias=True)) for row in rows
    )
    return sha256_bytes(org.bytes + group.bytes + product.bytes + b"".join(normalized))


def inspect_scope(
    state: StopListsResponse,
    scope: tuple[UUID, UUID, UUID],
) -> tuple[str, dict[str, int], list[StopListItem]]:
    org, group, product = scope
    sections = [
        section for section in state.terminal_group_stop_lists if section.organization_id == org
    ]
    groups = [item for section in sections for item in section.items]
    matched = [item for item in groups if item.terminal_group_id == group]
    unassigned = [item for item in groups if item.terminal_group_id is None]
    rows = [row for item in matched for row in item.items]
    product_rows = [row for row in rows if row.product_id == product]
    counts = {
        "organizations": len(state.terminal_group_stop_lists),
        "matching_organizations": len(sections),
        "groups_in_organization": len(groups),
        "groups_without_id": len(unassigned),
        "entries_without_group_id": sum(len(item.items) for item in unassigned),
        "matching_groups": len(matched),
        "entries_in_group": len(rows),
        "entries_for_product": len(product_rows),
    }
    if not sections:
        reason = "stop_list_organization_absent"
    elif len(sections) > 1:
        reason = "stop_list_organization_ambiguous"
    elif len(matched) > 1 or counts["entries_without_group_id"] > 0:
        # A row without a terminal ID can contain stock for the selected terminal.
        reason = "stop_list_group_ambiguous"
    elif not matched:
        reason = "stop_list_group_absent"
    elif product_rows:
        reason = "dedicated_product_present"
    else:
        reason = "selected_product_absent"
    return reason, counts, rows


async def run_stop_list_cycle(
    sdk: GeneratedLiveSdk,
    journal: MutationJournal,
    profile: ResolvedLiveProfile,
    observer: Observer | None = None,
    baseline_file: Path | None = None,
) -> str:
    record = workflow_checkpoint("stop-list")
    record("checking_demo_profile")
    try:
        scope = _scope(profile)
    except (AssertionError, ValueError):
        record("demo_profile_target_missing")
        raise
    org, group, product = scope
    observations: list[tuple[str, object, object]] = []
    try:
        baseline = await _snapshot(sdk, scope, observations, record)
    except GeneratedCallFailure as error:
        record(f"http_{error.status_code}" if type(error.status_code) is int else error.code.value)
        raise
    if baseline_file is not None:
        write_json_atomic(baseline_file, baseline, mode=0o600)
    record("initial_absence")
    add = AddProductsToStopListRequest(
        organizationId=org,
        terminalGroupId=group,
        items=[AddProductsToStopListItem(productId=product, balance=0)],
    )
    remove = RemoveProductsFromStopListRequest(
        organizationId=org,
        terminalGroupId=group,
        items=[RemoveProductsFromStopListItem(productId=product)],
    )
    check = CheckStopListRequest(
        organizationId=org,
        terminalGroupId=group,
        items=[
            DeliveryOrderCreateProductItem(type="Product", productId=product, amount=1, price=0)
        ],
    )
    remove_payload = remove.model_dump(mode="json", by_alias=True, exclude_none=True)
    checkpoint_error: OSError | None = None

    def after_write(stage: str) -> None:
        # An auxiliary report must not interrupt a known compensation.
        nonlocal checkpoint_error
        if checkpoint_error is None:
            try:
                record(stage)
            except OSError as error:
                checkpoint_error = error

    async def tracked(pending: Awaitable[Any]) -> Any:
        try:
            return await pending
        except GeneratedCallFailure as error:
            after_write(
                f"http_{error.status_code}" if type(error.status_code) is int else error.code.value
            )
            raise

    journal.register(REMOVE, remove_payload)
    # A lost reply may hide an accepted command. Keep its journal and never replay a mutation here.
    added = await tracked(
        sdk.execute_write(ADD, add.model_dump(mode="json", by_alias=True, exclude_none=True))
    )
    after_write("addition_accepted")
    observations.append((ADD, add, added.data))
    rejected = await tracked(_read(sdk, "check_products_in_stop_list", "Menu", check))
    items = rejected.rejected_items or []
    if (
        len(items) != 1
        or items[0].product_id != product
        or items[0].size_id is not None
        or items[0].balance != 0
    ):
        after_write("dedicated_product_rejection_unconfirmed")
        raise AssertionError(
            "The requested zero-balance entry was not confirmed; targeted cleanup remains pending"
        )
    observations.append(("check_products_in_stop_list", check, rejected))
    after_write("product_rejected")
    removed = await tracked(sdk.execute_write(REMOVE, remove_payload))
    if not isinstance(removed.data, CorrelationIdResponse):
        after_write("removal_receipt_missing")
        raise AssertionError(
            "The targeted removal returned no command ID; cleanup remains pending"
        )
    observations.append((REMOVE, remove, removed.data))
    after_write("removal_accepted")
    status_request = GetCommandStatusRequest(
        organizationId=org, correlationId=removed.data.correlation_id
    )
    status = await tracked(_read(sdk, "get_command_status", "Operations", status_request))
    if not isinstance(status, SuccessCommandStatus):
        after_write("removal_not_confirmed")
        raise AssertionError(
            "The targeted removal command did not report Success; cleanup remains pending"
        )
    journal.complete(REMOVE)
    after_write("removal_confirmed")
    if checkpoint_error is not None:
        raise checkpoint_error
    if not isinstance(added.data, CorrelationIdResponse):
        raise AssertionError("The addition returned no command ID")
    observations.append(("get_command_status", status_request, status))
    if observer is not None:
        for operation, request, response in observations:
            await observer(operation, request, response)
    return baseline


async def verify_restored(
    sdk: GeneratedLiveSdk,
    profile: ResolvedLiveProfile,
    baseline: str,
    observer: Observer | None = None,
) -> None:
    observations: list[tuple[str, object, object]] = []
    record = workflow_checkpoint("stop-list-readback")
    if await _snapshot(sdk, _scope(profile), observations, record) != baseline:
        record("other_entries_changed")
        raise AssertionError("Other stop-list entries changed between the two reads")
    record("restored")
    if observer is not None:
        for operation, request, response in observations:
            await observer(operation, request, response)


def _baseline_path() -> Path | None:
    directory = os.environ.get("IIKO_DEMO_WORKFLOW_DIR")
    if directory is None:
        return None
    root = Path(directory)
    ensure_private_directory(root)
    return root / "stop-list-baseline.json"


@pytest.mark.live_write
@pytest.mark.write_scenario("stop_list_product")
@pytest.mark.audit_residue
@pytest.mark.asyncio(loop_scope="session")
async def test_stop_list_add_is_accepted_and_removed(
    live_sdk: GeneratedLiveSdk,
    mutation_journal: MutationJournal,
    live_profile: ResolvedLiveProfile,
    pytestconfig: pytest.Config,
) -> None:
    await run_stop_list_cycle(
        live_sdk,
        mutation_journal,
        live_profile,
        demo_workflow_observer(pytestconfig),
        _baseline_path(),
    )


@pytest.mark.live_write
@pytest.mark.write_scenario("stop_list_product")
@pytest.mark.audit_residue
@pytest.mark.skipif(
    not os.environ.get("IIKO_DEMO_WORKFLOW_DIR"), reason="Separate guarded read-back phase"
)
@pytest.mark.asyncio(loop_scope="session")
async def test_stop_list_restored(
    live_sdk: GeneratedLiveSdk,
    live_profile: ResolvedLiveProfile,
    pytestconfig: pytest.Config,
) -> None:
    path = _baseline_path()
    if path is None:
        pytest.skip(
            "The separate read-back runs with tools/check_demo_workflows.py --workflow stop-list"
        )
    validate_private_regular_file(path, label="Stop-list baseline")
    await verify_restored(
        live_sdk, live_profile, load_json(path), demo_workflow_observer(pytestconfig)
    )
