"""Offline checks for the demo's organization-wide stop-list diagnostic."""

import json
from types import SimpleNamespace
from uuid import UUID

import pytest

from iikocloud_client import GetOrganizationsResponse, StopListsResponse
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.test_demo_stop_list_scope import test_demo_stop_list_scope as run_scope
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.read_case import ReadFailureCode

ORG, TILL, PRODUCT, FOREIGN, OTHER, CORRELATION = (UUID(int=i) for i in range(1, 7))
OPERATIONS = ["get_organizations", "get_stop_lists"]


def section(org, terminal, products):
    return {
        "organizationId": org,
        "items": [
            {
                "terminalGroupId": terminal,
                "items": [
                    {"productId": item, "balance": 0, "sku": "private-sku"} for item in products
                ],
            }
        ],
    }


class FakeSdk:
    def __init__(self, sections=(), organizations=(ORG,), failure=None):
        self.profile = SimpleNamespace(
            name="write-server",
            organization_id=str(ORG),
            terminal_group_id=str(TILL),
            write_product_id=str(PRODUCT),
        )
        self.receipt = SimpleNamespace(run_id="synthetic")
        self.organizations = organizations
        self.sections = sections
        self.failure = failure
        self.calls = []

    async def call_bound_read(self, name, binding, request):
        assert name == OPERATIONS[len(self.calls)]
        self.calls.append(name)
        assert binding is FULL_READ_PLAN.case_for(name).binding
        wire = json.loads(request.to_json())
        if name == "get_organizations":
            assert wire == {
                "organizationIds": [str(ORG)],
                "includeDisabled": False,
                "returnAdditionalInfo": False,
            }
            result = GetOrganizationsResponse.model_validate(
                {
                    "correlationId": CORRELATION,
                    "organizations": [
                        {"id": org, "name": "private-name", "responseType": "Simple"}
                        for org in self.organizations
                    ],
                }
            )
        else:
            assert wire == {"organizationIds": [str(ORG)], "returnSize": True}
            result = StopListsResponse.model_validate(
                {
                    "correlationId": CORRELATION,
                    "terminalGroupStopLists": self.sections,
                }
            )
        if self.failure and name == self.failure[0]:
            raise self.failure[1]
        return SimpleNamespace(data=result, status_code=200)


@pytest.fixture
def report_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    return tmp_path / "build/method-verification/demo-read/stop-list-scope-synthetic/summary.json"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "sections,reason,orgs,groups,entries,empty",
    [
        ([], "stop_list_organization_absent", 0, 0, 0, None),
        ([section(FOREIGN, TILL, [PRODUCT])], "stop_list_organization_absent", 0, 0, 0, None),
        ([section(ORG, None, [])], "stop_list_group_absent", 1, 0, 0, None),
        ([section(ORG, OTHER, [PRODUCT])], "stop_list_group_absent", 1, 0, 0, None),
        ([section(ORG, TILL, [])], "selected_product_absent", 1, 1, 0, True),
        ([section(ORG, TILL, [OTHER])], "selected_product_absent", 1, 1, 1, False),
        (
            [section(FOREIGN, TILL, []), section(ORG, TILL, [PRODUCT])],
            "dedicated_product_present",
            1,
            1,
            1,
            False,
        ),
        (
            [section(ORG, TILL, []), section(ORG, TILL, [])],
            "stop_list_organization_ambiguous",
            2,
            2,
            0,
            None,
        ),
    ],
)
async def test_unfiltered_demo_stop_list_counts_only_the_configured_scope(
    report_path, sections, reason, orgs, groups, entries, empty
):
    sdk = FakeSdk(sections)
    await run_scope(sdk, sdk.profile)
    assert sdk.calls == OPERATIONS
    body = report_path.read_text()
    private_values = (
        ORG,
        TILL,
        PRODUCT,
        FOREIGN,
        OTHER,
        CORRELATION,
        "private-name",
        "private-sku",
    )
    for private in private_values:
        assert str(private) not in body
    report = json.loads(body)
    assert report["profile"] == "write-server" and report["organization_confirmed"] is True
    assert report["outcome"] == "completed" and report["scope_result"] == reason
    assert report["configured_group_empty"] is empty
    assert report["counts"]["matching_organizations"] == orgs
    assert report["counts"]["matching_groups"] == groups
    assert report["counts"]["entries_in_group"] == entries
    assert report["operations"] == [{"operation_id": op, "http_status": 200} for op in OPERATIONS]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "unassigned,reason,empty",
    [
        ([], "selected_product_absent", True),
        ([PRODUCT], "stop_list_group_ambiguous", None),
        ([OTHER], "stop_list_group_ambiguous", None),
    ],
)
async def test_unassigned_items_cannot_prove_the_configured_group_empty(
    report_path, unassigned, reason, empty
):
    target = section(ORG, TILL, [])
    target["items"].extend(section(ORG, None, unassigned)["items"])
    sdk = FakeSdk([target, section(FOREIGN, None, [PRODUCT])])
    await run_scope(sdk, sdk.profile)
    report = json.loads(report_path.read_text())
    assert report["scope_result"] == reason
    assert report["configured_group_empty"] is empty
    assert report["counts"]["groups_without_id"] == 1
    assert report["counts"]["entries_without_group_id"] == len(unassigned)
    assert report["counts"]["matching_groups"] == 1
    assert report["counts"]["entries_in_group"] == 0


@pytest.mark.asyncio
async def test_foreign_organization_canary_prevents_stop_list_read(report_path):
    sdk = FakeSdk(organizations=(ORG, FOREIGN))
    with pytest.raises(pytest.fail.Exception):
        await run_scope(sdk, sdk.profile)
    assert sdk.calls == ["get_organizations"]
    report = json.loads(report_path.read_text())
    assert report["outcome"] == "organization_mismatch" and "counts" not in report


@pytest.mark.asyncio
@pytest.mark.parametrize("failed", OPERATIONS)
async def test_guarded_failure_has_no_retry_or_private_error_text(report_path, failed):
    error = GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429, {"message": "private-message"})
    sdk = FakeSdk(failure=(failed, error))
    with pytest.raises(GeneratedCallFailure) as caught:
        await run_scope(sdk, sdk.profile)
    assert caught.value is error
    assert sdk.calls == OPERATIONS[: OPERATIONS.index(failed) + 1]
    body = report_path.read_text()
    report = json.loads(body)
    assert "private-message" not in body and "counts" not in report
    assert report["outcome"] == "failed"
    assert report["operations"][-1] == {"operation_id": failed, "http_status": 429}


@pytest.mark.asyncio
async def test_wrong_profile_stops_before_reading(report_path):
    sdk = FakeSdk()
    sdk.profile.name = "amato"
    with pytest.raises(SafetyError):
        await run_scope(sdk, sdk.profile)
    assert not sdk.calls and not report_path.exists()
