"""Read the default terminal directory before choosing a group for a demo order."""

from functools import partial
from uuid import UUID

import pytest

from iikocloud_client import GetOrganizationsRequest, TerminalGroupsRequest
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_demo_terminal_readiness import _group_memberships
from tests.integration.read.test_production_application_reads import require_reviewed_batch
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.io import write_json_atomic
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.paths import RepoPaths


class DemoTerminalAccessPlan:
    targets = ("get_terminal_groups",)
    steps = ("get_organizations", *targets)


def _section_counts(memberships, kind, configured):
    return {
        "rows": sum(states.count(kind) for states in memberships.values()),
        "unique_groups": sum(kind in states for states in memberships.values()),
        "configured_rows": memberships.get(configured, ()).count(kind),
    }


async def inspect_terminal_access(sdk, *, persist_failure=lambda report: None):
    if sdk.profile.name != "write-server":
        raise SafetyError("Terminal access check requires the demo order profile")
    org = UUID(sdk.profile.organization_id)
    configured = UUID(sdk.profile.terminal_group_id)
    report = {
        "profile": "write-server",
        "target": "terminal-access",
        "organization_confirmed": False,
        "include_disabled": False,
    }

    async def read(name, request):
        try:
            reply = await sdk.call_bound_read(name, FULL_READ_PLAN.case_for(name).binding, request)
        except GeneratedCallFailure as error:
            status = error.status_code
            persist_failure(
                {
                    **report,
                    "outcome": "failed",
                    "failed_operation": name,
                    "http_status": status if status is not None and 100 <= status <= 599 else None,
                }
            )
            raise
        return reply.data

    organizations = await read(
        "get_organizations",
        GetOrganizationsRequest(
            organizationIds=[org], includeDisabled=False, returnAdditionalInfo=False
        ),
    )
    report["organization_confirmed"] = [row.id for row in organizations.organizations] == [org]
    if not report["organization_confirmed"]:
        return {**report, "outcome": "organization_mismatch"}

    directory = await read(
        "get_terminal_groups", TerminalGroupsRequest(organizationIds=[org], includeDisabled=False)
    )
    memberships, invalid = _group_memberships(directory, org)
    return {
        **report,
        "outcome": "completed",
        "listed": _section_counts(memberships, "listed", configured),
        "sleeping": _section_counts(memberships, "sleeping", configured),
        "unique_groups": len(memberships),
        "duplicate_groups": sum(len(states) > 1 for states in memberships.values()),
        "foreign_or_invalid_rows": invalid,
    }


@pytest.fixture(scope="session", autouse=True)
def demo_terminal_access_plan(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, DemoTerminalAccessPlan)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_demo_terminal_access(live_sdk, demo_read_scope):
    if live_sdk.profile is not demo_read_scope:
        raise SafetyError("Demo terminal access profile mismatch")
    base = RepoPaths.discover().root / "build/method-verification/demo-read"
    destination = base / f"terminal-access-{live_sdk.receipt.run_id}"
    destination.mkdir(parents=True, exist_ok=False)
    save = partial(write_json_atomic, destination / "summary.json")
    report = await inspect_terminal_access(live_sdk, persist_failure=save)
    save(report)
    if not report["organization_confirmed"]:
        pytest.fail("Demo organization was not confirmed", pytrace=False)
