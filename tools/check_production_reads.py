"""Run reviewed production reads and route order reads to the demo."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = {
    "documents": "tests/integration/read/test_production_document_reads.py",
    "applications": "tests/integration/read/test_production_application_reads.py",
    "deliveries": "tests/integration/read/test_production_delivery_reads.py",
    "orders": "tests/integration/read/test_demo_order_reads.py",
    "pending-pickup": "tests/integration/read/test_pending_pickup.py",
    "terminals": "tests/integration/read/test_demo_terminal_readiness.py",
    "terminal-access": "tests/integration/read/test_demo_terminal_access.py",
    "catalogs": "tests/integration/read/test_production_catalog_reads.py",
}
TITLES = {
    "documents": "Складские и финансовые документы",
    "applications": "Кассы, меню и лояльность",
    "orders": "Заказы, черновики, столы и брони на демостенде",
    "terminals": "Две кассы и остаток выделенного товара на демостенде",
    "pending-pickup": "Состояние одного зарегистрированного заказа и прежней отмены",
    "terminal-access": "Видимость кассовых групп демостенда перед созданием заказа",
    "catalogs": "Справочники, графики и складские данные (по одной строке)",
    "deliveries": "Поиск доставки за семь дней и проверка найденного заказа",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Проверки боевого профиля чтения iiko")
    parser.add_argument("--suite", choices=tuple(CHECKS), help="Выполнить одну часть проверки")
    parser.add_argument("--plan", action="store_true", help="Показать план pytest без запросов")
    parser.add_argument(
        "--terminal-name",
        action="append",
        metavar="NAME",
        help="Сопоставить имя с организацией и кассами в проверке --suite terminals",
    )
    parser.add_argument(
        "--catalog-operation",
        action="append",
        metavar="ID",
        help="Проверить один метод из утверждённого набора --suite catalogs",
    )
    parser.add_argument(
        "--stock-previous-day",
        action="store_true",
        help="Прочитать одну строку складского журнала за предыдущие календарные сутки по UTC",
    )
    parser.add_argument(
        "--previous-empty",
        type=Path,
        metavar="SUMMARY",
        help="Проверить только пустые списки документов из отчёта за предыдущие 30 дней",
    )
    parser.add_argument(
        "--with-manager",
        action="store_true",
        help="Сверить методы соседнего менеджера на тех же ответах iiko в памяти",
    )
    parser.add_argument(
        "--run-id",
        action="append",
        metavar="RUN",
        help="Выбрать существующий журнал запуска для --suite pending-pickup",
    )
    args = parser.parse_args(argv)
    pending_run = None
    if args.run_id:
        if (
            args.suite != "pending-pickup"
            or len(args.run_id) != 1
            or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}", args.run_id[0]) is None
        ):
            parser.error("--run-id требует --suite pending-pickup и одно безопасное имя журнала")
        pending_run = args.run_id[0]
    terminal_name = None
    if args.terminal_name is not None:
        if (
            args.suite != "terminals"
            or len(args.terminal_name) != 1
            or not args.terminal_name[0].strip()
        ):
            parser.error("--terminal-name требует --suite terminals и ровно одно непустое имя")
        terminal_name = args.terminal_name[0].strip()
    if args.previous_empty and args.suite not in (None, "documents"):
        parser.error("--previous-empty применяется к складским и финансовым документам")
    catalog_operation = None
    if args.catalog_operation:
        if args.suite != "catalogs" or len(args.catalog_operation) != 1:
            parser.error("--catalog-operation требует --suite catalogs и ровно один метод")
        from tests.integration.read.cases.catalogs import CATALOG_CASES

        catalog_operation = args.catalog_operation[0]
        if catalog_operation not in {case.operation_id for case in CATALOG_CASES}:
            parser.error("Для --catalog-operation требуется утверждённый метод каталогов")
    if args.stock_previous_day and catalog_operation != "calculate_inventory_stock_operations":
        parser.error(
            "--stock-previous-day требует выбора метода calculate_inventory_stock_operations"
        )

    env = os.environ.copy()
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_PLUGINS", None)
    env.pop("IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT", None)
    env.pop("IIKO_CATALOG_OPERATION", None)
    env.pop("IIKO_STOCK_PREVIOUS_DAY", None)
    env.pop("IIKO_DEMO_TERMINAL_NAME", None)
    env.pop("IIKO_PENDING_PICKUP_RUN_ID", None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    sources = [str(ROOT / "src"), *filter(None, env.get("PYTHONPATH", "").split(os.pathsep))]
    env["PYTHONPATH"] = os.pathsep.join(sources)
    output_dir = ROOT / "build/method-verification"
    selected_suite = "documents" if args.previous_empty else args.suite
    suites = [selected_suite] if selected_suite else ["documents", "applications", "orders"]
    plugin = ROOT.parent / "Iikocloud-manager" / "tools" / "iikocloud_manager_read_replay.py"
    check_helpers = args.with_manager and any(
        suite in {"applications", "orders", "deliveries", "catalogs"} for suite in suites
    )
    if check_helpers and sys.version_info < (3, 12):
        parser.error("Для запуска с менеджером требуется Python 3.12 или новее")
    if check_helpers and not plugin.is_file():
        parser.error(f"Не найден модуль проверки менеджера {plugin}")
    for suite in suites:
        profile = (
            "write-server"
            if suite in {"orders", "deliveries", "terminals", "terminal-access", "pending-pickup"}
            else "amato"
        )
        print(f"{TITLES[suite]} ({profile})", flush=True)
        command = [sys.executable, "-B", "-m", "pytest", "-q", "--tb=no", "--show-capture=no"]
        suite_env = env.copy()
        if pending_run is not None:
            suite_env["IIKO_PENDING_PICKUP_RUN_ID"] = pending_run
        if terminal_name is not None:
            suite_env["IIKO_DEMO_TERMINAL_NAME"] = terminal_name
        if catalog_operation is not None:
            suite_env["IIKO_CATALOG_OPERATION"] = catalog_operation
        if args.stock_previous_day:
            suite_env["IIKO_STOCK_PREVIOUS_DAY"] = "1"
        if suite == "documents" and args.previous_empty:
            suite_env["IIKO_PREVIOUS_EMPTY_DOCUMENT_REPORT"] = str(args.previous_empty.resolve())
        if suite in {"applications", "orders", "deliveries", "catalogs"} and args.with_manager:
            paths = [
                str(plugin.parent),
                *filter(None, env.get("PYTHONPATH", "").split(os.pathsep)),
            ]
            suite_env["PYTHONPATH"] = os.pathsep.join(paths)
            command.extend(["-p", plugin.stem])
        if args.plan:
            command.append("--setup-plan")
        command.extend(
            [
                "-m",
                "live_read_smoke",
                "-n0",
                "--live-profile",
                profile,
                "--env-file",
                ".env",
                CHECKS[suite],
            ]
        )
        result = subprocess.run(command, cwd=ROOT, env=suite_env, check=False)
        if result.returncode:
            if suite == "pending-pickup" and not args.plan:
                print(
                    "При ожидающем журнале общая квитанция остаётся открытой. "
                    f"Результат чтений в {output_dir}/demo-read/pending-pickup-*/summary.json",
                    flush=True,
                )
            elif not args.plan:
                print(f"Проверка остановилась. Отчёты начатых проверок в {output_dir}", flush=True)
            return result.returncode
    if not args.plan:
        print(f"Обезличенные результаты в {output_dir}", flush=True)
    return 0


if __name__ == "__main__":
    # Direct script and module invocation both validate against the checkout's registry.
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ROOT), str(ROOT / "src")]
    raise SystemExit(main())
