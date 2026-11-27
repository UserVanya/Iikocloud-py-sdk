"""Inspect one demo organization's stop lists without a terminal filter."""
from functools import partial
from uuid import UUID

import pytest

from iikocloud_client import (
    GetOrganizationsRequest,
    GetOrganizationsResponse,
    StopListsRequest,
    StopListsResponse,
)
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_production_application_reads import require_reviewed_batch
from tests.integration.write.test_stop_list import inspect_scope
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.io import write_json_atomic
from tools.openapi_pipeline.paths import RepoPaths


class DemoStopListScopePlan:
    targets = ("get_stop_lists",)
    steps = ("get_organizations", *targets)


@pytest.fixture(scope="session", autouse=True)
def demo_stop_list_budget(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, DemoStopListScopePlan)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_demo_stop_list_scope(live_sdk, demo_read_scope):
    if live_sdk.profile is not demo_read_scope or demo_read_scope.name != "write-server":
        raise SafetyError("Stop-list scope check requires the configured demo profile")
    org = UUID(demo_read_scope.organization_id)
    terminal = UUID(demo_read_scope.terminal_group_id)
    product = UUID(demo_read_scope.write_product_id)
    base = RepoPaths.discover().root / "build/method-verification/demo-read"
    destination = base / f"stop-list-scope-{live_sdk.receipt.run_id}"
    destination.mkdir(parents=True, exist_ok=False)
    save = partial(write_json_atomic, destination / "summary.json")
    report = {
        "profile": "write-server",
        "target": "stop-list-scope",
        "terminal_filter_supplied": False,
        "organization_confirmed": False,
        "operations": [],
        "outcome": "running",
    }

    async def read(operation, request, expected_type):
        entry = {"operation_id": operation, "http_status": None}
        report["operations"].append(entry)
        save(report)
        try:
            reply = await live_sdk.call_bound_read(
                operation, FULL_READ_PLAN.case_for(operation).binding, request
            )
        except SafetyError as error:
            status = getattr(error, "status_code", None)
            if type(status) is int and 100 <= status <= 599:
                entry["http_status"] = status
            report["outcome"] = "failed"
            save(report)
            raise
        entry["http_status"] = reply.status_code
        if reply.status_code != 200 or type(reply.data) is not expected_type:
            report["outcome"] = "unexpected_response"
            save(report)
            pytest.fail("Unexpected stop-list diagnostic response", pytrace=False)
        return reply.data

    organizations = await read(
        "get_organizations",
        GetOrganizationsRequest(
            organizationIds=[org], includeDisabled=False, returnAdditionalInfo=False
        ),
        GetOrganizationsResponse,
    )
    if [row.id for row in organizations.organizations] != [org]:
        report["outcome"] = "organization_mismatch"
        save(report)
        pytest.fail("The organization check did not confirm the exact demo scope", pytrace=False)
    report["organization_confirmed"] = True
    response = await read(
        "get_stop_lists",
        StopListsRequest(organizationIds=[org], returnSize=True),
        StopListsResponse,
    )
    reason, counts, _ = inspect_scope(response, (org, terminal, product))
    confirmed_group = reason in {"selected_product_absent", "dedicated_product_present"}
    report.update(
        outcome="completed",
        scope_result=reason,
        counts=counts,
        configured_group_empty=(counts["entries_in_group"] == 0 if confirmed_group else None),
    )
    save(report)
