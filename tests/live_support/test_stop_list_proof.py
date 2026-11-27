"""Exercise the guarded stop-list lifecycle without opening any network connection."""

from types import SimpleNamespace
from uuid import UUID

import pytest

from iikocloud_client import (
    CheckStopListResponse,
    CorrelationIdResponse,
    GetOrganizationsResponse,
    OrganizationInfo,
    RmsTerminalGroupStopListItemsResponse,
    StopListItem,
    StopListsResponse,
    SuccessCommandStatus,
    TerminalGroupStopList,
)
from tests.integration.write import test_stop_list as scenario

ORG, GROUP, PRODUCT, OTHER, COMMAND = [UUID(int=i) for i in range(1, 6)]
PROFILE = SimpleNamespace(
    name="write-server",
    organization_id=str(ORG),
    terminal_group_id=str(GROUP),
    write_product_id=str(PRODUCT),
)
ADD = "add_products_to_stop_list"
REMOVE = "remove_products_from_stop_list"


class Journal:
    def __init__(self):
        self.pending = False

    def register(self, operation, payload):
        assert operation == REMOVE and payload["items"] == [{"productId": str(PRODUCT)}]
        self.pending = True

    def complete(self, operation):
        assert operation == REMOVE and self.pending
        self.pending = False


class Stand:
    def __init__(self, journal, *, problem=None):
        self.journal = journal
        self.problem = problem
        self.calls = []
        self.rows = [StopListItem(productId=OTHER, balance=4, sku="untouched")]

    async def call_bound_read(self, operation, _binding, request):
        self.calls.append(operation)
        if operation == "get_organizations":
            assert request.organization_ids == [ORG]
            data = GetOrganizationsResponse(
                correlationId=COMMAND,
                organizations=[OrganizationInfo(id=ORG, name=None, responseType="Simple")],
            )
        elif operation == "get_stop_lists":
            assert request.organization_ids == [ORG] and request.terminal_groups_ids == [GROUP]
            groups = (
                []
                if self.problem == "missing_group"
                else [TerminalGroupStopList(terminalGroupId=GROUP, items=list(self.rows))]
            )
            if self.problem == "unassigned_items":
                groups = [
                    TerminalGroupStopList(terminalGroupId=GROUP, items=[]),
                    TerminalGroupStopList(items=list(self.rows)),
                ]
            data = StopListsResponse(
                correlationId=COMMAND,
                terminalGroupStopLists=[
                    RmsTerminalGroupStopListItemsResponse(organizationId=ORG, items=groups)
                ],
            )
        elif operation == "check_products_in_stop_list":
            assert request.organization_id == ORG and request.terminal_group_id == GROUP
            assert [item.product_id for item in request.items] == [PRODUCT]
            data = CheckStopListResponse(
                correlationId=COMMAND,
                rejectedItems=[row for row in self.rows if row.product_id == PRODUCT],
            )
        else:
            assert operation == "get_command_status" and request.correlation_id == COMMAND
            assert request.organization_id == ORG
            data = SuccessCommandStatus(state="Success")
        return SimpleNamespace(data=data)

    async def execute_write(self, operation, payload):
        self.calls.append(operation)
        assert self.journal.pending
        assert payload["organizationId"] == str(ORG) and payload["terminalGroupId"] == str(GROUP)
        (item,) = payload["items"]
        assert item["productId"] == str(PRODUCT)
        if operation == ADD:
            assert item["balance"] == 0
            self.rows.append(StopListItem(productId=PRODUCT, balance=0))
        else:
            assert operation == REMOVE
            self.rows = [row for row in self.rows if row.product_id != PRODUCT]
        if self.problem == operation:
            raise TimeoutError("lost response")
        return SimpleNamespace(data=CorrelationIdResponse(correlationId=COMMAND))


async def test_confirmed_cycle_checks_added_item_cleanup_command_and_final_rows():
    journal = Journal()
    stand = Stand(journal)
    baseline = await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    await scenario.verify_restored(stand, PROFILE, baseline)
    assert stand.calls == [
        "get_organizations",
        "get_stop_lists",
        ADD,
        "check_products_in_stop_list",
        REMOVE,
        "get_command_status",
        "get_organizations",
        "get_stop_lists",
    ]
    assert [(r.product_id, r.balance) for r in stand.rows] == [(OTHER, 4)]
    assert not journal.pending
    stand.rows[0].balance = 8
    with pytest.raises(AssertionError, match="changed"):
        await scenario.verify_restored(stand, PROFILE, baseline)


@pytest.mark.parametrize("problem", ["already_listed", "missing_group"])
async def test_skips_mutation_when_real_absence_is_unproven(problem):
    journal = Journal()
    stand = Stand(journal, problem=problem)
    if problem == "already_listed":
        stand.rows.append(StopListItem(productId=PRODUCT, balance=3, sizeId=OTHER))
    with pytest.raises(AssertionError):
        await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    assert stand.calls == ["get_organizations", "get_stop_lists"]
    assert not journal.pending


@pytest.mark.parametrize("operation", [ADD, REMOVE])
async def test_lost_response_preserves_journal_and_never_retries_mutation(operation):
    journal = Journal()
    stand = Stand(journal, problem=operation)
    with pytest.raises(TimeoutError, match="lost response"):
        await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    assert stand.calls[-1] == operation and stand.calls.count(operation) == 1
    assert journal.pending


async def test_failed_manager_replay_happens_after_confirmed_cleanup():
    journal = Journal()
    stand = Stand(journal)

    async def failed_replay(*args):
        assert not journal.pending
        raise RuntimeError("replay mismatch")

    with pytest.raises(RuntimeError, match="replay mismatch"):
        await scenario.run_stop_list_cycle(stand, journal, PROFILE, failed_replay)
    assert not journal.pending and [(r.product_id, r.balance) for r in stand.rows] == [(OTHER, 4)]


@pytest.mark.parametrize("observed", [False, True])
async def test_uncertain_add_checks_and_removes_only_selected_item(observed):
    from tools.openapi_pipeline.live.stop_list_cleanup import recover_stop_list_entry

    journal = Journal()
    journal.pending = True
    stand = Stand(journal)
    if observed:
        stand.rows.append(StopListItem(productId=PRODUCT, balance=0))
    payload = {
        "organizationId": str(ORG),
        "terminalGroupId": str(GROUP),
        "items": [{"productId": str(PRODUCT)}],
    }
    if observed:
        await recover_stop_list_entry(stand, PROFILE, payload)
        assert stand.calls == ["get_stop_lists", REMOVE, "get_command_status"]
        assert [row.product_id for row in stand.rows] == [OTHER]
    else:
        with pytest.raises(Exception, match="entry"):
            await recover_stop_list_entry(stand, PROFILE, payload)
        assert stand.calls == ["get_stop_lists"]


@pytest.mark.parametrize("new_balance,new_size", [(8, None), (0, OTHER)])
async def test_pending_add_only_removes_observed_entry(new_balance, new_size):
    from tools.openapi_pipeline.live.stop_list_cleanup import recover_stop_list_entry

    journal = Journal()
    journal.pending = True
    stand = Stand(journal)
    stand.rows.append(StopListItem(productId=PRODUCT, balance=new_balance, sizeId=new_size))
    with pytest.raises(Exception, match="entry"):
        await recover_stop_list_entry(
            stand,
            PROFILE,
            {
                "organizationId": str(ORG),
                "terminalGroupId": str(GROUP),
                "items": [{"productId": str(PRODUCT)}],
            },
        )
    assert stand.calls == ["get_stop_lists"] and journal.pending


async def test_limited_add_stops_without_more_requests(monkeypatch):
    from iikocloud_client.exceptions import ApiException

    journal = Journal()
    stand = Stand(journal)

    async def limited(op, payload):
        assert op == ADD
        stand.calls.append(op)
        raise ApiException(status=429)

    monkeypatch.setattr(stand, "execute_write", limited)
    with pytest.raises(ApiException) as caught:
        await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    assert caught.value.status == 429
    assert stand.calls == ["get_organizations", "get_stop_lists", ADD] and journal.pending


async def test_default_misc_lifecycle_never_clears_shared_stop_list():
    from pathlib import Path

    import yaml

    registry = yaml.safe_load(Path("contracts/write-lifecycles.yaml").read_bytes())
    assert all(
        step["operation"] != "clear_stop_list"
        for scenario in registry["scenarios"].values()
        if scenario["enabled"]
        for step in scenario["steps"]
    )


@pytest.mark.parametrize(
    "problem,reason",
    [
        ("missing_group", "stop_list_group_absent"),
        ("already_listed", "dedicated_product_present"),
        ("unassigned_items", "stop_list_group_ambiguous"),
    ],
)
async def test_preflight_records_a_public_reason_before_any_write(
    problem, reason, tmp_path, monkeypatch
):
    import json

    monkeypatch.setenv("IIKO_DEMO_WORKFLOW_DIR", str(tmp_path))
    journal = Journal()
    stand = Stand(journal, problem=problem)
    if problem == "already_listed":
        stand.rows.append(StopListItem(productId=PRODUCT, balance=0, sizeId=OTHER))
    with pytest.raises(AssertionError):
        await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    summary = json.loads((tmp_path / "stop-list.json").read_bytes())
    assert summary["stages"][-1] == reason
    assert not journal.pending and stand.calls == ["get_organizations", "get_stop_lists"]
    assert all(
        str(identifier) not in (tmp_path / "stop-list.json").read_text()
        for identifier in (ORG, GROUP, PRODUCT)
    )


async def test_ancillary_checkpoint_error_does_not_strand_test_product(monkeypatch):
    journal = Journal()
    stand = Stand(journal)

    def bad_checkpoint(step):
        if step == "addition_accepted":
            raise OSError("disk error")

    monkeypatch.setattr(scenario, "workflow_checkpoint", lambda name: bad_checkpoint)
    with pytest.raises(OSError):
        await scenario.run_stop_list_cycle(stand, journal, PROFILE)
    assert not journal.pending and [row.product_id for row in stand.rows] == [OTHER]
    assert stand.calls[-1] == "get_command_status"
