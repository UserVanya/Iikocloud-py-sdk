from types import SimpleNamespace as NS

import pytest

from tests.integration.read.production_applications import DemoOrders, ProductionApplications
from tests.integration.read.production_profile import require_demo_profile
from tests.integration.read.test_production_delivery_reads import WeeklyDeliveries
from tests.live_support.test_production_document_protocol import make_profile
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.order_scope import demo_order_path


def test_all_order_reads_and_demonstration_dependencies_route_to_demo():
    from pathlib import Path

    from tools.openapi_pipeline.live.session import load_operation_contract

    operations = load_operation_contract(Path("contracts/live-operations.yaml"))
    order_reads = {
        k for k, v in operations.items() if v.kind == "read" and demo_order_path(v.path)
    }
    assert {
        "search_deliveries",
        "get_deliveries_by_id",
        "get_delivery_draft_by_id",
        "get_reserve_available_organizations",
        "get_table_orders_by_table",
    } <= order_reads
    assert not set(ProductionApplications.steps) & order_reads
    assert "get_personal_session_info" in ProductionApplications.steps
    assert {"get_customer_info", "get_loyalty_counters"} <= set(ProductionApplications.steps)
    assert {
        "search_deliveries",
        "get_delivery_draft_by_id",
        "get_reserve_statuses_by_id",
        "get_table_orders_by_id",
    } <= set(DemoOrders.steps)
    assert DemoOrders.profile_name == WeeklyDeliveries.profile_name == "write-server"
    assert ProductionApplications.profile_name == "amato"
    assert not demo_order_path("/api/1/deliveries/order_types")
    assert not demo_order_path("/api/purchasing/v1/workflows/list")


@pytest.mark.parametrize("endpoint", ["get", "list", "task_status", "products/add"])
def test_purchasing_orders_are_confined_to_demo_before_read_cases_are_registered(endpoint):
    assert demo_order_path(f"/api/purchasing/v1/orders/{endpoint}")


def test_demo_identity_matches_credentials_organization_terminal_and_dedicated_product():
    from uuid import UUID

    org, term, prod = (str(UUID(int=n)) for n in (1, 2, 3))
    settings = dict(
        organization_id=org,
        api_key="demo-key",  # pragma: allowlist secret
        app_id="app",
        client_secret="secret",  # pragma: allowlist secret
        terminal_group_id=term,
        product_id=prod,
        menu_id="12",
    )
    config = {"read": {"api_key": "read"}, "write": settings}  # pragma: allowlist secret
    profile = make_profile(
        name="write-server",
        organization_id=org,
        allowed_organization_ids=(org,),
        allow_write=True,
        api_login="demo-key",
        app_id="app",
        client_secret="secret",  # pragma: allowlist secret
        terminal_group_id=term,
        write_product_id=prod,
        external_menu_id="12",
    )
    require_demo_profile(profile, config)
    for attribute in (
        "name",
        "allow_write",
        "api_login",
        "app_id",
        "client_secret",
        "organization_id",
        "allowed_organization_ids",
        "terminal_group_id",
        "write_product_id",
        "external_menu_id",
    ):
        with pytest.raises(SafetyError):
            require_demo_profile(NS(**{**vars(profile), attribute: None}), config)
    with pytest.raises(SafetyError):
        # pragma: allowlist nextline secret
        require_demo_profile(profile, {**config, "read": {"api_key": "demo-key"}})


@pytest.mark.asyncio
async def test_full_and_selected_reader_skip_order_before_any_request_and_allow_other_reads():
    from tests.live_support.test_read_runner import _case, _FakeContext, _FakeSdk
    from tools.openapi_pipeline.live.read_case import NoLiveTargetCode
    from tools.openapi_pipeline.live.read_report import ReadStatus
    from tools.openapi_pipeline.live.read_runner import _run_case
    from tools.openapi_pipeline.live.session import LiveOperation

    sdk = _FakeSdk()
    sdk.profile.name = "amato"
    context = _FakeContext({})
    case = _case("search_deliveries")
    order = LiveOperation(
        "read", None, "POST", "/api/1/deliveries/by_delivery_date_and_source_key_and_filter"
    )
    outcome, stop = await _run_case(case, order, context=context, sdk=sdk)
    assert stop is None and outcome.status is ReadStatus.NO_LIVE_TARGET
    assert outcome.reason == NoLiveTargetCode.DEMO_ORDER_PROFILE.value and not sdk.calls
    organization = _case("get_organizations")
    outcome, stop = await _run_case(
        organization,
        LiveOperation("read", None, "POST", "/api/1/organizations"),
        context=context,
        sdk=sdk,
    )
    assert stop is None and outcome.status is ReadStatus.PASSED
    assert [name for name, _ in sdk.calls] == ["get_organizations"]
    sdk.profile.name = "write-server"
    outcome, stop = await _run_case(case, order, context=context, sdk=sdk)
    assert stop is None and outcome.status is ReadStatus.PASSED
    assert [name for name, _ in sdk.calls] == ["get_organizations", "search_deliveries"]


def test_demo_cli_plan_and_write_flags_precede_configuration_or_subprocess(monkeypatch, tmp_path):
    from tools import check_demo_workflows as cli

    monkeypatch.setattr(cli, "ROOT", tmp_path / "empty")
    monkeypatch.setattr(
        cli.subprocess, "run", lambda *a, **kw: pytest.fail("Unexpected subprocess")
    )
    assert cli.main(["--workflow", "pickup", "--plan"]) == 0
    for flags in ([], ["--allow-live-write"], ["--allow-audit-residue"]):
        with pytest.raises(SystemExit) as stopped:
            cli.main(["--workflow", "pickup", *flags])
        assert stopped.value.code == 2
