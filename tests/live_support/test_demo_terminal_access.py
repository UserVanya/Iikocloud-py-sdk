import json
from types import SimpleNamespace as NS
from uuid import UUID

import pytest

from tests.integration.read.test_demo_terminal_access import (
    inspect_terminal_access,
)
from tests.integration.read.test_demo_terminal_access import (
    test_demo_terminal_access as run_terminal_access,
)
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.read_case import ReadFailureCode

ORG, PINNED, OTHER, FOREIGN = (UUID(int=value) for value in range(1, 5))


def section(org, ids):
    return NS(
        organization_id=org,
        items=[NS(organization_id=org, id=value, name="private-test-label") for value in ids],
    )


class DemoSdk:
    def __init__(self, listed=(), sleeping=(), organizations=(ORG,), profile="write-server"):
        self.profile = NS(name=profile, organization_id=str(ORG), terminal_group_id=str(PINNED))
        self.organizations = organizations
        self.groups = NS(terminal_groups=listed, terminal_groups_in_sleep=sleeping)
        self.calls = []

    async def call_bound_read(self, name, binding, request):
        self.calls.append(name)
        assert binding.method_name == name + "_with_http_info"
        assert request.organization_ids == [ORG]
        assert request.include_disabled is False
        if name == "get_organizations":
            assert request.return_additional_info is False
            return NS(data=NS(organizations=[NS(id=value) for value in self.organizations]))
        assert name == "get_terminal_groups"
        return NS(data=self.groups)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "listed,sleeping,expected_listed,expected_sleeping,unique,duplicates",
    [
        ([], [], (0, 0, 0), (0, 0, 0), 0, 0),
        ([OTHER], [], (1, 1, 0), (0, 0, 0), 1, 0),
        ([PINNED, OTHER], [], (2, 2, 1), (0, 0, 0), 2, 0),
        ([OTHER], [PINNED], (1, 1, 0), (1, 1, 1), 2, 0),
        ([PINNED, PINNED], [PINNED, OTHER], (2, 1, 2), (2, 2, 1), 2, 1),
    ],
)
async def test_default_directory_reports_scoped_counts_and_configured_membership(
    listed, sleeping, expected_listed, expected_sleeping, unique, duplicates
):
    sdk = DemoSdk([section(ORG, listed)], [section(ORG, sleeping)])
    report = await inspect_terminal_access(sdk)
    assert sdk.calls == ["get_organizations", "get_terminal_groups"]
    keys = ("rows", "unique_groups", "configured_rows")
    assert report == {
        "profile": "write-server",
        "target": "terminal-access",
        "outcome": "completed",
        "organization_confirmed": True,
        "include_disabled": False,
        "listed": dict(zip(keys, expected_listed, strict=True)),
        "sleeping": dict(zip(keys, expected_sleeping, strict=True)),
        "unique_groups": unique,
        "duplicate_groups": duplicates,
        "foreign_or_invalid_rows": 0,
    }
    encoded = json.dumps(report)
    assert all(str(value) not in encoded for value in (ORG, PINNED, OTHER, FOREIGN))
    assert "private-test-label" not in encoded


@pytest.mark.asyncio
async def test_foreign_and_zero_identifiers_never_count_as_visible():
    local = section(ORG, [UUID(int=0), OTHER])
    local.items.append(section(FOREIGN, [PINNED]).items[0])
    sdk = DemoSdk([section(FOREIGN, [PINNED]), local])
    report = await inspect_terminal_access(sdk)
    assert report["foreign_or_invalid_rows"] == 3
    assert report["unique_groups"] == 1
    assert report["listed"] == {"rows": 1, "unique_groups": 1, "configured_rows": 0}


@pytest.mark.asyncio
async def test_invalid_demo_identity_stops_before_reading_the_directory():
    wrong_org = DemoSdk(organizations=(ORG, FOREIGN))
    report = await inspect_terminal_access(wrong_org)
    assert report["organization_confirmed"] is False
    assert report["outcome"] == "organization_mismatch"
    assert wrong_org.calls == ["get_organizations"] and "listed" not in report

    wrong_profile = DemoSdk(profile="amato")
    with pytest.raises(SafetyError):
        await inspect_terminal_access(wrong_profile)
    assert wrong_profile.calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "operation,status_code,http_status",
    [
        ("get_organizations", 403, 403),
        ("get_terminal_groups", 429, 429),
        ("get_terminal_groups", None, None),
        ("get_terminal_groups", 0, None),
    ],
)
async def test_guarded_failure_is_recorded_and_propagated(
    tmp_path, monkeypatch, operation, status_code, http_status
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    failure = GeneratedCallFailure(
        ReadFailureCode.HTTP_ERROR, status_code, {"message": "private-test-detail"}
    )

    class FailingSdk(DemoSdk):
        async def call_bound_read(self, name, binding, request):
            if name == operation:
                self.calls.append(name)
                raise failure
            return await super().call_bound_read(name, binding, request)

    sdk = FailingSdk()
    sdk.receipt = NS(run_id="synthetic")
    with pytest.raises(GeneratedCallFailure) as raised:
        await run_terminal_access(sdk, sdk.profile)
    assert raised.value is failure
    confirmed = operation == "get_terminal_groups"
    assert sdk.calls == (["get_organizations", operation] if confirmed else [operation])
    summary = (
        tmp_path / "build/method-verification/demo-read/terminal-access-synthetic/summary.json"
    )
    assert json.loads(summary.read_text()) == {
        "profile": "write-server",
        "target": "terminal-access",
        "outcome": "failed",
        "include_disabled": False,
        "organization_confirmed": confirmed,
        "failed_operation": operation,
        "http_status": http_status,
    }
