"""Read till availability and scoped product stop lists in one guarded demo session."""

import os
import re
from collections import defaultdict
from uuid import UUID

import pytest

from iikocloud_client import (
    GetOrganizationsRequest,
    StopListsRequest,
    TerminalGroupsIsAliveRequest,
    TerminalGroupsRequest,
)
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_production_application_reads import require_reviewed_batch
from tests.integration.write.test_stop_list import inspect_scope
from tools.openapi_pipeline.io import write_json_atomic
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.lock import ensure_private_directory
from tools.openapi_pipeline.paths import RepoPaths


class DemoTerminalPlan:
    targets = ("get_terminal_groups", "check_terminal_groups_availability", "get_stop_lists")
    steps = ("get_organizations", *targets)


def _group_memberships(response, org):
    memberships = defaultdict(list)
    foreign = 0
    for kind, sections in (
        ("listed", response.terminal_groups),
        ("sleeping", response.terminal_groups_in_sleep),
    ):
        for section in sections:
            for row in section.items:
                if section.organization_id != org or row.organization_id != org:
                    foreign += 1
                    continue
                if not isinstance(row.id, UUID) or not row.id.int:
                    foreign += 1
                    continue
                disabled = any(
                    getattr(row, flag, False) is True for flag in ("is_disabled", "is_deleted")
                )
                memberships[row.id].append("disabled" if disabled else kind)
    return memberships, foreign


def _name_matches(organization, terminals, comparable, configured, expected):
    names = {
        "organization": (organization.name or "").strip().casefold(),
        "configured": "",
        "alternative": "",
    }
    compared = 0
    for section in (*terminals.terminal_groups, *terminals.terminal_groups_in_sleep):
        if section.organization_id != organization.id:
            continue
        for group in section.items:
            if group.id in comparable and group.organization_id == organization.id:
                label = "configured" if group.id == configured else "alternative"
                names[label] = group.name.strip().casefold()
                compared += 1
    return {
        "name_matches": {
            **{label: name == expected for label, name in names.items()},
            "groups_compared": compared,
        },
        "name_word_matches": {
            label: expected in re.findall(r"\w+", name) for label, name in names.items()
        },
    }


def save_candidate(path, organization, pinned, selected):
    ensure_private_directory(path.parent)
    if path.exists():
        raise ValueError("A fresh private selection path is required")
    write_json_atomic(
        path,
        {
            "organization_id": str(organization),
            "previous_terminal_group_id": str(pinned),
            "terminal_group_id": str(selected),
        },
        mode=0o600,
    )


async def inspect_terminals(sdk, *, terminal_name=None, persist=lambda report: None):
    assert sdk.profile.name == "write-server", "readiness_requires_demo"
    org = UUID(sdk.profile.organization_id)
    pinned = UUID(sdk.profile.terminal_group_id)
    product = UUID(sdk.profile.write_product_id)
    expected = terminal_name.strip().casefold() if terminal_name is not None else None
    if expected == "":
        raise ValueError("Terminal comparison requires a nonempty name")
    report = {"profile": "write-server", "target": "terminals", "operations": [], "groups": {}}

    async def read(name, request):
        entry = {"operation_id": name, "status": "running"}
        report["operations"].append(entry)
        persist(report)
        try:
            result = await sdk.call_bound_read(
                name, FULL_READ_PLAN.case_for(name).binding, request
            )
        except GeneratedCallFailure as error:
            entry.update(status="failed", http_status=error.status_code)
            persist(report)
            raise
        entry.update(status="received", http_status=result.status_code)
        persist(report)
        return result.data

    organizations = await read(
        "get_organizations",
        GetOrganizationsRequest(
            organizationIds=[org], includeDisabled=False, returnAdditionalInfo=False
        ),
    )
    assert [row.id for row in organizations.organizations] == [org], "demo_organization_mismatch"
    terminals = await read(
        "get_terminal_groups", TerminalGroupsRequest(organizationIds=[org], includeDisabled=True)
    )
    membership, foreign = _group_memberships(terminals, org)
    report.update(listed_groups=len(membership), foreign_or_invalid_rows=foreign)
    others = set(membership) - {pinned}
    ambiguous = bool(
        foreign
        or pinned not in membership
        or len(others) != 1
        or any(len(states) != 1 for states in membership.values())
    )
    report["ambiguous_directory"] = ambiguous
    # The previously approved pair is pinned plus the single other group proved to be in this org.
    selected = [pinned] if pinned in membership else []
    if not ambiguous:
        selected.extend(others)
    if expected is not None:
        comparable = {group for group in selected if len(membership[group]) == 1}
        report.update(
            _name_matches(organizations.organizations[0], terminals, comparable, pinned, expected)
        )
    if not selected:
        return report, None
    availability = await read(
        "check_terminal_groups_availability",
        TerminalGroupsIsAliveRequest(organizationIds=[org], terminalGroupIds=selected),
    )
    stopped = await read(
        "get_stop_lists",
        StopListsRequest(organizationIds=[org], terminalGroupsIds=selected, returnSize=True),
    )
    rows = availability.is_alive_status
    health_scope = all(
        row.organization_id == org and row.terminal_group_id in selected for row in rows
    )
    report["availability_scope_matches"] = health_scope
    for group in selected:
        states = membership[group]
        kind = states[0] if len(states) == 1 else "ambiguous"
        compared = [r for r in rows if r.organization_id == org and r.terminal_group_id == group]
        alive = compared[0].is_alive if len(compared) == 1 else None
        reason, counts, _ = inspect_scope(stopped, (org, group, product))
        shown = {
            k: counts[k]
            for k in (
                "groups_without_id",
                "matching_groups",
                "entries_in_group",
                "entries_for_product",
            )
        }
        eligible = (
            not ambiguous
            and health_scope
            and kind == "listed"
            and alive is True
            and reason == "selected_product_absent"
        )
        report["groups"]["configured" if group == pinned else "alternative"] = {
            "directory": kind,
            "is_alive": alive,
            "availability_rows": len(compared),
            "stop_list": reason,
            **shown,
            "eligible": eligible,
        }
    alternative = report["groups"].get("alternative", {})
    if not report["groups"]["configured"]["eligible"] and alternative.get("eligible"):
        return report, next(iter(others))
    return report, None


@pytest.fixture(scope="session", autouse=True)
def demo_terminal_plan(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, DemoTerminalPlan)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_demo_terminal_readiness(live_sdk, demo_read_scope):
    assert live_sdk.profile is demo_read_scope
    root = RepoPaths.discover().root
    run_id = live_sdk.receipt.run_id
    destination = root / "build/method-verification/demo-read" / f"terminals-{run_id}"
    destination.mkdir(parents=True, exist_ok=False)
    summary = destination / "summary.json"
    report, choice = await inspect_terminals(
        live_sdk,
        terminal_name=os.environ.get("IIKO_DEMO_TERMINAL_NAME"),
        persist=lambda value: write_json_atomic(summary, value),
    )
    if choice is not None:
        private = root / ".state/terminal-choices" / f"{run_id}.json"
        save_candidate(
            private,
            UUID(demo_read_scope.organization_id),
            UUID(demo_read_scope.terminal_group_id),
            choice,
        )
    report.update(outcome="completed", candidate_saved=choice is not None)
    write_json_atomic(summary, report)
