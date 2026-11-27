"""Run a single reviewed write workflow on the pinned demo, using the SDK's live guards."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from tempfile import mkdtemp

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {
    "pickup": (
        "tests/integration/write/test_delivery_order.py::test_delivery_order_create_and_cancel",
    ),
    "stop-list": (
        "tests/integration/write/test_stop_list.py::test_stop_list_add_is_accepted_and_removed",
        "tests/integration/write/test_stop_list.py::test_stop_list_restored",
    ),
}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Проверить один сценарий записи на демостенде iiko"
    )
    parser.add_argument("--workflow", required=True, choices=tuple(WORKFLOWS))
    parser.add_argument("--allow-live-write", action="store_true")
    parser.add_argument("--allow-audit-residue", action="store_true")
    parser.add_argument(
        "--plan", action="store_true", help="Перечислить проверки без обращения к iiko"
    )
    parser.add_argument(
        "--with-manager", action="store_true", help="Проверить те же ответы методами менеджера"
    )
    args = parser.parse_args(argv)
    steps = WORKFLOWS[args.workflow]
    if args.plan:
        print("Демонстрационный профиль write-server")
        for step in steps:
            print(step)
        return 0
    if not args.allow_live_write or not args.allow_audit_residue:
        parser.error("Для запуска нужны --allow-live-write и --allow-audit-residue")
    manager = ROOT.parent / "Iikocloud-manager"
    plugin = manager / "tools/iikocloud_manager_demo_replay.py"
    if args.with_manager and (sys.version_info < (3, 12) or not plugin.is_file()):
        parser.error("Для сверки с менеджером требуется его соседняя рабочая копия и Python 3.12")
    try:
        config = yaml.safe_load((manager / "config.test.yml").read_bytes())
        target = config["write"]["organization_id"]
        if not isinstance(target, str) or not target:
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError):
        parser.error("В config.test.yml отсутствует организация демостенда")
    parent = ROOT / "build/method-verification/demo-write"
    parent.mkdir(parents=True, exist_ok=True)
    directory = Path(mkdtemp(prefix=f"{args.workflow}-", dir=parent))
    print(f"Демостенд write-server. Результаты в {directory}", flush=True)
    env = {k: v for k, v in os.environ.items() if k not in {"PYTEST_ADDOPTS", "PYTEST_PLUGINS"}}
    env["IIKO_DEMO_WORKFLOW_DIR"] = str(directory)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    paths = [
        str(ROOT / "src"),
        str(ROOT),
        *filter(None, env.get("PYTHONPATH", "").split(os.pathsep)),
    ]
    env["PYTHONPATH"] = os.pathsep.join(paths)
    common = [sys.executable, "-B", "-m", "pytest", "-q", "--tb=no", "--show-capture=no", "-n0"]
    if args.with_manager:
        env["PYTHONPATH"] = os.pathsep.join(
            [str(plugin.parent), *filter(None, env.get("PYTHONPATH", "").split(os.pathsep))]
        )
        common.extend(["-p", plugin.stem])
    for step in steps:
        command = [
            *common,
            "-m",
            "live_write",
            "--live-profile",
            "write-server",
            "--env-file",
            ".env",
            "--allow-live-write",
            "--allow-audit-residue",
            "--target-organization",
            target,
            step,
        ]
        result = subprocess.run(command, cwd=ROOT, env=env, check=False)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
