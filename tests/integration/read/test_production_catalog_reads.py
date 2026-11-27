"""Read one page per reviewed catalog endpoint using the production read identity."""

import os
from datetime import datetime, timedelta

import pytest

from iikocloud_client import models
from tests.integration.read.cases.catalogs import (
    CATALOG_CASES,
    PREVIOUS_DAY_STOCK_CASE,
    _id,
    _text,
    _utc,
)
from tests.integration.read.production_applications import ApplicationBatch, confirmation
from tests.integration.read.production_profile import (
    production_read_scope as production_read_scope,
)
from tests.integration.read.test_production_application_reads import (
    require_reviewed_batch,
    run_reviewed_batch,
)
from tools.openapi_pipeline.live.read_planner import ReadPlan


class ProductionCatalogs(ApplicationBatch):
    suite_name = "catalogs"
    replay_public_methods = True
    targets = tuple(case.operation_id for case in CATALOG_CASES)
    steps = ("get_organizations", *targets)
    missing_reasons = dict.fromkeys(targets, "empty_first_page")
    report_limits = {"page_limit": 1, "stock_window_minutes": 5, "schedule_days": 1}

    @staticmethod
    def prove(name, data, request, context):
        if name == "get_organizations":
            return confirmation(name, data, request, context)
        # The registered case validated the exact response type, page, row
        # and applicable organization and date filters before this point.
        field = {"list_inventory_storages_v2": "stores", "list_purchasing_workflows": "workflows"}
        return "validated_first_row" if getattr(data, field.get(name, "items")) else None


def _stock_date(value, request, *, echo=None):
    if value is None:
        return "missing"
    if not isinstance(value, datetime):
        return "invalid"
    try:
        value = _utc(value)
    except (ValueError, TypeError, OverflowError):
        return "invalid"
    start, end = request.date_from, request.date_to
    if (echo == "start" and value == start) or (echo == "end" and value == end):
        return "exact"
    if echo == "end":
        if value == end.replace(microsecond=end.microsecond // 1000 * 1000):
            return "truncated_to_milliseconds"
        if value == end.replace(microsecond=0):
            return "truncated_to_seconds"
        if value == end + timedelta(microseconds=1):
            return "next_midnight"
    if value < start:
        return "before_start"
    if value > end:
        return "after_end"
    if value == start:
        return "at_start"
    if value == end:
        return "at_end"
    return "inside"


def _stock_total(total, rows):
    if total is None:
        return "missing"
    if type(total) is not int:
        return "invalid_type"
    if total < 0:
        return "negative"
    if not isinstance(rows, list):
        return "page_unavailable"
    if total < len(rows):
        return "below_page_size"
    if total and not rows:
        return "nonzero_for_empty_page"
    return "consistent"


def _stock_paging_value(value, expected):
    if value is None:
        return "omitted"
    if type(value) is not int:
        return "invalid_type"
    return "matches" if value == expected else "mismatch"


def stock_response_checks(request, data):
    """Classify each check on the typed response without retaining any response values."""
    if type(data) is not models.StockOperationsCalculateResponse:
        return {"response_type_matches": False}
    rows = data.items
    first_row = None
    if not isinstance(rows, list):
        page_size = "missing" if rows is None else "invalid_type"
    elif not rows:
        page_size = "empty"
    else:
        page_size = "one" if len(rows) == 1 else "over_limit"
        row = rows[0]
        first_row = {"type_matches": type(row) is models.StockOperationItem}
        if first_row["type_matches"]:
            first_row.update(
                organization_matches=request.organization_ids == [row.organization_id],
                organization_id_nonzero=_id(row.organization_id),
                document_id_nonzero=_id(row.document_id),
                operation_type_nonempty=_text(row.operation_type),
                date=_stock_date(row.var_date, request),
                missing_fields=[
                    field
                    for field, value in (
                        ("organization_id", row.organization_id),
                        ("document_id", row.document_id),
                        ("operation_type", row.operation_type),
                        ("date", row.var_date),
                    )
                    if value is None
                ],
            )
    return {
        "response_type_matches": True,
        "page_size": page_size,
        "total_count": _stock_total(data.total_count, rows),
        "limit": _stock_paging_value(data.limit, request.limit),
        "offset": _stock_paging_value(data.offset, request.offset),
        "start_echo": _stock_date(data.date_from, request, echo="start"),
        "end_echo": _stock_date(data.date_to, request, echo="end"),
        "first_row": first_row,
    }


class PreviousStockDay(ProductionCatalogs):
    targets = (PREVIOUS_DAY_STOCK_CASE.operation_id,)
    read_plan = ReadPlan.build(
        (
            ProductionCatalogs.read_plan.case_for("get_organizations"),
            PREVIOUS_DAY_STOCK_CASE,
        )
    )
    steps = read_plan.ordered_operation_ids
    report_limits = {"page_limit": 1, "stock_window_days": 1}

    def __init__(self, sdk, output, *, observer=None):
        async def observe(name, request, data):
            if name == PREVIOUS_DAY_STOCK_CASE.operation_id:
                self.report_limits = {
                    **self.report_limits,
                    "stock_checks": stock_response_checks(request, data),
                }
            if observer is not None:
                await observer(name, request, data)

        super().__init__(sdk, output, observer=observe)

    def inputs(self, name, case, view):
        values, missing = super().inputs(name, case, view)
        if name == PREVIOUS_DAY_STOCK_CASE.operation_id and missing is None:
            self.report_limits = {
                **self.report_limits,
                "stock_from_inclusive_utc": values["date_from"].isoformat(),
                "stock_to_inclusive_utc": values["date_to"].isoformat(),
            }
        return values, missing


@pytest.fixture(scope="session", autouse=True)
def catalog_read_plan(production_read_scope, _live_environment):
    operation = os.environ.get("IIKO_CATALOG_OPERATION")
    stock_day = os.environ.get("IIKO_STOCK_PREVIOUS_DAY")
    batch = ProductionCatalogs
    if operation is not None and operation not in ProductionCatalogs.targets:
        pytest.fail("Expected one reviewed catalog operation", pytrace=False)
    if stock_day is not None:
        if stock_day != "1" or operation != PREVIOUS_DAY_STOCK_CASE.operation_id:
            pytest.fail("The previous UTC day requires the selected stock read", pytrace=False)
        batch = PreviousStockDay
    elif operation is not None:

        class SelectedCatalog(ProductionCatalogs):
            targets = (operation,)
            steps = ("get_organizations", *targets)

        batch = SelectedCatalog
    require_reviewed_batch(_live_environment.preflight, batch)
    return batch


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_production_catalog_reads(
    live_sdk, production_read_scope, pytestconfig, catalog_read_plan
):
    await run_reviewed_batch(catalog_read_plan, live_sdk, production_read_scope, pytestconfig)
