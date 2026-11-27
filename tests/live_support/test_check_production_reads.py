import json
import os
import subprocess
import sys
from types import SimpleNamespace

import pytest

from tools import check_production_reads as checks


@pytest.mark.parametrize("exit_code", [0, 1])
def test_production_series_stops_after_an_unsuccessful_check(monkeypatch, exit_code):
    seen = []
    monkeypatch.setenv("PYTEST_ADDOPTS", "--allow-live-write")

    def run(command, *, cwd, env, check):
        assert cwd == checks.ROOT
        assert "PYTEST_ADDOPTS" not in env
        profile = command[command.index("--live-profile") + 1]
        assert profile == ("write-server" if command[-1] == checks.CHECKS["orders"] else "amato")
        assert "--allow-live-write" not in command
        assert "--capture-http" not in command
        seen.append(command[-1])
        return SimpleNamespace(returncode=exit_code)

    monkeypatch.setattr(checks.subprocess, "run", run)
    assert checks.main([]) == exit_code
    expected = [checks.CHECKS["documents"]]
    if not exit_code:
        expected.extend([checks.CHECKS["applications"], checks.CHECKS["orders"]])
    assert seen == expected


def test_manager_comparison_uses_only_the_application_session(tmp_path, monkeypatch):
    sdk = tmp_path / "sdk"
    plugin = tmp_path / "Iikocloud-manager/tools/iikocloud_manager_read_replay.py"
    plugin.parent.mkdir(parents=True)
    plugin.touch()
    monkeypatch.setattr(checks, "ROOT", sdk)
    monkeypatch.setattr(checks.sys, "version_info", (3, 12, 0))
    monkeypatch.delenv("PYTHONPATH", raising=False)
    calls = []

    def collect(command, *, cwd, env, check):
        calls.append((command, env))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(checks.subprocess, "run", collect)
    assert checks.main(["--plan", "--with-manager"]) == 0
    documents, applications, orders = calls
    assert orders[0][orders[0].index("--live-profile") + 1] == "write-server"
    assert "-p" not in documents[0] and documents[1]["PYTHONPATH"] == str(sdk / "src")
    assert applications[0][applications[0].index("-p") + 1] == plugin.stem
    assert applications[1]["PYTHONPATH"].split(os.pathsep) == [
        str(plugin.parent),
        str(sdk / "src"),
    ]
    assert all("--setup-plan" in command for command, _ in calls)


def test_older_python_reports_manager_requirement_before_live_calls(monkeypatch):
    monkeypatch.setattr(checks.sys, "version_info", (3, 10, 0))
    monkeypatch.setattr(checks.subprocess, "run", lambda *a, **kw: pytest.fail("Unexpected call"))
    with pytest.raises(SystemExit) as stopped:
        checks.main(["--with-manager"])
    assert stopped.value.code == 2


def test_previous_empty_checks_only_documents(tmp_path, monkeypatch):
    report = tmp_path / "summary.json"
    called = []

    def collect(command, *, cwd, env, check):
        assert env["IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT"] == str(report)
        called.append(command[-1])
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(checks.subprocess, "run", collect)
    assert checks.main(["--previous-empty", str(report)]) == 0
    assert called == [checks.CHECKS["documents"]]


def test_terminal_name_is_forwarded_only_when_explicit(monkeypatch):
    env_name = "IIKO_DEMO_TERMINAL_NAME"
    monkeypatch.setenv(env_name, "inherited-test-name")
    seen = []

    def collect(command, *, env, **kwargs):
        seen.append((env.get(env_name), command))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(checks.subprocess, "run", collect)
    assert (
        checks.main(["--suite", "terminals", "--terminal-name", "  Unit Alias  ", "--plan"]) == 0
    )
    assert checks.main(["--suite", "terminals", "--plan"]) == 0
    assert checks.main(["--suite", "applications", "--plan"]) == 0
    assert [name for name, _ in seen] == ["Unit Alias", None, None]
    assert all("Unit Alias" not in command for _, command in seen)


@pytest.mark.parametrize(
    "args",
    [
        ["--terminal-name", "Unit Alias"],
        ["--suite", "terminal-access", "--terminal-name", "Unit Alias"],
        ["--suite", "terminals", "--terminal-name", "  "],
        ["--suite", "terminals", "--terminal-name", "first", "--terminal-name", "second"],
    ],
)
def test_invalid_terminal_name_options_stop_before_pytest(monkeypatch, args):
    monkeypatch.setattr(checks.subprocess, "run", lambda *a, **kw: pytest.fail("Unexpected call"))
    with pytest.raises(SystemExit) as error:
        checks.main(args)
    assert error.value.code == 2


@pytest.mark.parametrize(
    "suite, profile",
    [
        ("orders", "write-server"),
        ("terminals", "write-server"),
        ("terminal-access", "write-server"),
        ("deliveries", "write-server"),
        ("catalogs", "amato"),
        ("applications", "amato"),
        ("documents", "amato"),
    ],
)
def test_each_explicit_suite_uses_its_own_read_only_profile(monkeypatch, suite, profile):
    seen = []

    def collect(command, **kwargs):
        seen.append(command)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(checks.subprocess, "run", collect)
    assert checks.main(["--suite", suite, "--plan"]) == 0
    (command,) = seen
    assert command[command.index("--live-profile") + 1] == profile
    assert "--allow-live-write" not in command


def test_only_an_explicit_catalog_operation_reaches_the_child(tmp_path, monkeypatch):
    target = "list_employee_schedule_types"
    calls = []
    monkeypatch.setattr(checks, "ROOT", tmp_path / "sdk")
    plugin = tmp_path / "Iikocloud-manager/tools/iikocloud_manager_read_replay.py"
    plugin.parent.mkdir(parents=True)
    plugin.touch()
    monkeypatch.setenv("IIKO_CATALOG_OPERATION", "get_organizations")
    monkeypatch.setenv("IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT", "unexpected")
    monkeypatch.setenv("PYTEST_PLUGINS", "unexpected")
    monkeypatch.setenv("PYTEST_ADDOPTS", "--capture-http")
    monkeypatch.setattr(checks.sys, "version_info", (3, 12, 0))

    def collect(command, *, cwd, env, check):
        calls.append((command, env))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(checks.subprocess, "run", collect)
    assert checks.main(["--suite", "catalogs", "--plan"]) == 0
    assert checks.main(["--suite", "documents", "--plan"]) == 0
    for _, env in calls:
        assert env.get("IIKO_CATALOG_OPERATION") is None
    assert (
        checks.main(["--suite", "catalogs", "--catalog-operation", target, "--with-manager"]) == 0
    )
    command, env = calls[-1]
    assert command[-1] == checks.CHECKS["catalogs"]
    assert command[command.index("--live-profile") + 1] == "amato"
    assert command[command.index("-p") + 1] == "iikocloud_manager_read_replay"
    assert env["IIKO_CATALOG_OPERATION"] == target
    assert (
        not {"PYTEST_ADDOPTS", "PYTEST_PLUGINS", "IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT"}
        & env.keys()
    )
    assert "--capture-http" not in command and "--allow-live-write" not in command


@pytest.mark.parametrize(
    "arguments",
    [
        ["--catalog-operation", "list_employee_schedule_types"],
        ["--suite", "documents", "--catalog-operation", "list_employee_schedule_types"],
        ["--suite", "catalogs", "--catalog-operation", "get_organizations"],
        ["--suite", "catalogs", "--catalog-operation", ""],
        ["--suite", "catalogs", "--catalog-operation", "create_delivery_order"],
        [
            "--suite",
            "catalogs",
            "--catalog-operation",
            "list_employee_schedule_types",
            "--catalog-operation",
            "list_inventory_storages_v2",
        ],
    ],
)
def test_invalid_catalog_operation_is_rejected_before_starting_pytest(monkeypatch, arguments):
    monkeypatch.setattr(checks.subprocess, "run", lambda *a, **kw: pytest.fail("Unexpected call"))
    with pytest.raises(SystemExit) as stopped:
        checks.main(arguments)
    assert stopped.value.code == 2


def test_direct_launcher_uses_its_checkout_for_catalog_validation(tmp_path):
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    run = subprocess.run(
        [
            sys.executable,
            "-B",
            str(checks.ROOT / "tools/check_production_reads.py"),
            "--suite",
            "catalogs",
            "--catalog-operation",
            "get_organizations",
            "--plan",
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert run.returncode == 2 and "утверждённый метод каталогов" in run.stderr


@pytest.mark.asyncio
async def test_selected_catalog_checks_budgets_and_reports_only_its_own_exchange(
    tmp_path, monkeypatch
):
    from iikocloud_client import GetOrganizationsResponse, models
    from tests.integration.read import test_production_catalog_reads as catalog
    from tests.live_support.test_production_catalog_reads import ORG, payload
    from tools.openapi_pipeline.live.generated import GeneratedCallResult
    from tools.openapi_pipeline.paths import RepoPaths

    target = "list_employee_schedule_types"
    calls = []
    reviewed = []
    monkeypatch.setenv("IIKO_CATALOG_OPERATION", target)

    def budget(operation):
        reviewed.append(operation)
        return SimpleNamespace(max_calls_per_run=1, safe_interval_seconds=30)

    preflight = SimpleNamespace(
        catalog=SimpleNamespace(operation_budget=budget),
        operation_contract=dict.fromkeys(
            catalog.ProductionCatalogs.steps, SimpleNamespace(kind="read")
        ),
    )
    batch = catalog.catalog_read_plan.__wrapped__(None, SimpleNamespace(preflight=preflight))
    assert reviewed == ["get_organizations", target]

    class SDK:
        profile = SimpleNamespace(
            name="amato", organization_id=str(ORG), terminal_group_id=None, external_menu_id=None
        )

        async def call_bound_read(self, name, binding, request):
            calls.append(name)
            if name == "get_organizations":
                data = GetOrganizationsResponse.model_construct(
                    organizations=[SimpleNamespace(id=ORG)]
                )
            else:
                assert name == target
                data = models.EmployeeScheduleTypeListResponse.from_dict(payload(target)[0])
            return GeneratedCallResult(data, 200, 4)

    monkeypatch.setattr(RepoPaths, "discover", lambda: SimpleNamespace(root=tmp_path))
    sdk = SDK()
    await catalog.test_production_catalog_reads(sdk, sdk.profile, SimpleNamespace(), batch)
    (output,) = tmp_path.glob("build/method-verification/production-read/catalogs-*/summary.json")
    result = json.loads(output.read_text())
    assert calls == reviewed
    assert result["outcome"] == "completed" and result["targets"] == [target]
    assert result["target"] == "catalogs" and result["page_limit"] == 1
    assert result["results"][-1] == dict(
        operation_id=target, status="confirmed", reason="validated_first_row", http_status=200
    )
    assert "Private fixture" not in output.read_text() and str(ORG) not in output.read_text()


def test_catalog_fixture_refuses_unregistered_environment_selector(monkeypatch):
    from tests.integration.read import test_production_catalog_reads as catalog

    monkeypatch.setenv("IIKO_CATALOG_OPERATION", "get_terminal_groups")
    with pytest.raises(pytest.fail.Exception):
        catalog.catalog_read_plan.__wrapped__(None, SimpleNamespace(preflight=None))
