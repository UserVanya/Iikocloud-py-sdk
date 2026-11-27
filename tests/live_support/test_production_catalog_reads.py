"""Prove the bounded catalog requests, business checks and redacted outcomes offline."""

from datetime import date
from types import SimpleNamespace
from uuid import UUID

import pytest

from iikocloud_client import GetOrganizationsResponse, models
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.test_production_catalog_reads import ProductionCatalogs
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
from tools.openapi_pipeline.live.read_case import (
    ContextView,
    ReadAssertionFailure,
    ReadFailureCode,
    build_generated_request,
)

ORG, ROW = UUID(int=1), UUID(int=2)
DAY = date(2026, 11, 25)
STOCK = "calculate_inventory_stock_operations"
PRICES = "list_inventory_independent_price_lists"
STORES = "list_inventory_storages_v2"
SHIFTS = "list_employee_schedules"
SHIFT_TYPES = "list_employee_schedule_types"
WORKFLOWS = "list_purchasing_workflows"
DIRECTORIES = {
    "list_nomenclature_alcohol_classes": models.AlcoholClassListResponse,
    "list_nomenclature_nutrition_components": models.NutritionComponentListResponse,
    "list_nomenclature_pay_in_out_types": models.PayInOutTypeListResponse,
    "list_nomenclature_schedule_types": models.ScheduleTypeListResponse,
}
PAGES = {
    STOCK: models.StockOperationsCalculateResponse,
    PRICES: models.IndependentPriceListListResponse,
    STORES: models.StorageListResponse,
    SHIFTS: models.ScheduleListResponse,
    SHIFT_TYPES: models.EmployeeScheduleTypeListResponse,
    WORKFLOWS: models.WorkflowListResponse,
    **DIRECTORIES,
}
VIEW = ContextView({"organization_id": ORG, "date_yyyy_mm_dd": DAY.isoformat()})


def payload(name, *, empty=False):
    field = {STORES: "stores", WORKFLOWS: "workflows"}.get(name, "items")
    body = {"offset": 0, "limit": 1, "totalCount": int(not empty)} if field == "items" else {}
    row = {"id": str(ROW), "name": "Private fixture"}
    if name == PRICES:
        body.update(date=DAY.isoformat(), priceListId=str(ROW), dateFrom=DAY.isoformat())
        row = {"productId": str(ROW), "price": 0}
    if name == STOCK:
        body.update(dateFrom="2026-11-25T09:00:00Z", dateTo="2026-11-25T09:05:00Z")
        row = dict(
            documentId=str(ROW),
            organizationId=str(ORG),
            operationType="SALES_DOCUMENT",
            date="2026-11-25T09:02:00Z",
        )
    if name in (SHIFTS, SHIFT_TYPES):
        row["organizationId"] = str(ORG)
        if name == SHIFTS:
            row.update(
                employeeId=str(ROW), dateFrom="2026-11-24T22:00:00", dateTo="2026-11-25T06:00:00"
            )
    if name == WORKFLOWS:
        row["id"] = 15
    body[field] = [] if empty else [row]
    return body, field


@pytest.mark.parametrize("name", PAGES)
def test_page_accepts_real_shape_and_distinguishes_empty_from_missing(name):
    assert set(ProductionCatalogs.targets) == set(PAGES)
    case = FULL_READ_PLAN.case_for(name)
    assert case.depends_on == ("get_organizations",)
    args = case.build_values(VIEW)
    request = build_generated_request(case.binding, args)
    wire = request.model_dump(mode="json", by_alias=True, exclude_none=True, exclude_unset=True)
    fields = {"limit", "offset"}
    fields.update(
        {
            PRICES: {"date", "organizationId"},
            STOCK: {"dateFrom", "dateTo", "returnFullDetails", "organizationIds"},
            SHIFTS: {"dateFrom", "dateTo", "organizationIds", "withPaymentDetails"},
            SHIFT_TYPES: {"organizationIds"},
        }.get(name, set())
    )
    assert set(wire) == fields
    assert wire["limit"] == 1 and wire["offset"] == 0
    assert wire.get("organizationIds", [str(ORG)]) == [str(ORG)]
    assert wire.get("organizationId", str(ORG)) == str(ORG)
    if name == SHIFTS:
        assert wire["withPaymentDetails"] is False and wire["dateFrom"] == wire["dateTo"]
    if name == STOCK:
        assert wire["returnFullDetails"] is False
        assert (request.date_to - request.date_from).total_seconds() == 300
    for empty in (False, True):
        body, field = payload(name, empty=empty)
        data = PAGES[name].from_dict(body)
        case.validate_response(data, VIEW)
        assert bool(ProductionCatalogs.prove(name, data, args, {})) is (not empty)
        del body[field]
        with pytest.raises(ReadAssertionFailure):
            case.validate_response(PAGES[name].from_dict(body), VIEW)
    body, field = payload(name)
    body[field] *= 2
    with pytest.raises(ReadAssertionFailure):
        case.validate_response(PAGES[name].from_dict(body), VIEW)


@pytest.mark.parametrize("omitted", [False, True])
def test_rms_schedule_type_is_valid_without_an_organization_in_the_row(omitted):
    case = FULL_READ_PLAN.case_for(SHIFT_TYPES)
    request = build_generated_request(case.binding, case.build_values(VIEW))
    assert request.organization_ids == [ORG]
    body, field = payload(SHIFT_TYPES)
    row = body[field][0]
    if omitted:
        del row["organizationId"]
    else:
        row["organizationId"] = None
    case.validate_response(PAGES[SHIFT_TYPES].from_dict(body), VIEW)


@pytest.mark.parametrize(
    ("name", "location", "key", "value"),
    [
        (SHIFTS, "row", "organizationId", str(ROW)),
        (SHIFTS, "row", "dateFrom", "2026-11-26T05:00:00"),
        (STOCK, "row", "date", "2026-11-25T10:00:00Z"),
        (STOCK, "root", "dateFrom", "2026-11-25T08:00:00Z"),
        (SHIFT_TYPES, "row", "organizationId", str(ROW)),
        (PRICES, "root", "date", "2026-11-22"),
        (PRICES, "row", "productId", str(UUID(int=0))),
        (STORES, "row", "id", "  "),
        (WORKFLOWS, "row", "name", "  "),
        ("list_nomenclature_alcohol_classes", "root", "totalCount", 0),
        ("list_nomenclature_alcohol_classes", "row", "name", None),
    ],
)
def test_page_refuses_missing_business_data_or_filter_mismatch(name, location, key, value):
    body, field = payload(name)
    target = body if location == "root" else body[field][0]
    target[key] = value
    with pytest.raises(ReadAssertionFailure):
        FULL_READ_PLAN.case_for(name).validate_response(PAGES[name].from_dict(body), VIEW)


@pytest.mark.asyncio
@pytest.mark.parametrize("status", [200, 403, 429])
async def test_catalog_batch_classifies_replies_and_stops_on_errors(tmp_path, status):
    calls = []

    class SDK:
        profile = SimpleNamespace(
            organization_id=str(ORG), terminal_group_id=None, external_menu_id=None
        )

        async def call_bound_read(self, name, binding, request):
            calls.append(name)
            if name == "get_organizations":
                response = GetOrganizationsResponse.model_construct(
                    organizations=[SimpleNamespace(id=ORG)]
                )
            elif status != 200:
                raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, status, {"message": "RAW"})
            else:
                body, _ = payload(name, empty=name == STORES)
                response = PAGES[name].from_dict(body)
            return GeneratedCallResult(response, 200, 4)

    output = tmp_path / "summary.json"
    batch = ProductionCatalogs(SDK(), output)
    batch.values["date_yyyy_mm_dd"] = DAY.isoformat()
    report = await batch.run()
    assert len(set(calls)) == len(calls)
    assert str(ORG) not in output.read_text() and "Private fixture" not in output.read_text()
    rows = {row["operation_id"]: row for row in report["results"]}
    if status == 200:
        assert report["outcome"] == "completed" and len(calls) == 11
        assert rows[STORES]["reason"] == "empty_first_page"
        assert rows[STORES]["status"] == "received"
        assert all(rows[key]["status"] == "confirmed" for key in set(PAGES) - {STORES})
    else:
        assert len(calls) == 2 and report["outcome"] == "stopped"
        assert rows[calls[-1]]["http_status"] == status
        assert all(rows[key]["status"] == "blocked" for key in set(PAGES) - set(calls))
        assert "RAW" not in output.read_text()
