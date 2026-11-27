"""One-row reads of iiko directories, employee schedules and inventory reports."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone
from math import isfinite
from uuid import UUID

from iikocloud_client import api, models
from tools.openapi_pipeline.live.read_case import (
    ContextView,
    GeneratedReadBinding,
    ReadAssertionFailure,
    ReadCase,
)


def _organization(view: ContextView) -> UUID:
    # This value is supplied by the preceding validated get_organizations read.
    org = view["organization_id"]
    if type(org) is not UUID or not org.int:
        raise ValueError("Missing validated organization")
    return org


def _day(view: ContextView) -> date:
    raw = view["date_yyyy_mm_dd"]
    if type(raw) is not str:
        raise ValueError("Missing calendar date")
    return date.fromisoformat(raw)


def _stock_window(view: ContextView) -> tuple[datetime, datetime]:
    start = datetime.combine(_day(view), time(9), timezone.utc)
    return start, start + timedelta(minutes=5)


def _stock_day(view: ContextView) -> tuple[datetime, datetime]:
    day = _day(view)
    # Both request bounds are inclusive RFC 3339 timestamps.
    return datetime.combine(day, time.min, timezone.utc), datetime.combine(
        day, time.max, timezone.utc
    )


def _page(view):
    _organization(view)
    return {"limit": 1, "offset": 0}


def _prices(view):
    return {**_page(view), "organization_id": _organization(view), "var_date": _day(view)}


def _organization_page(view):
    return {**_page(view), "organization_ids": [_organization(view)]}


def _schedule(view):
    day = _day(view)
    return {
        **_organization_page(view),
        "date_from": day,
        "date_to": day,
        "with_payment_details": False,
    }


def _require(condition):
    if not condition:
        raise ReadAssertionFailure()


def _id(value):
    return type(value) is UUID and value.int != 0


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _validate_directory(row, _view):
    _require(_id(row.id) and _text(row.name))


def _validate_storage(row, _view):
    # Storage.id is an opaque string. organizationId refers to the parent in
    # iiko's NPE hierarchy and does not identify an API-key organization.
    _require(_text(row.id) and _text(row.name))


def _validate_workflow(row, _view):
    _require(type(row.id) is int and row.id > 0 and _text(row.name))


def _validate_schedule_type(row, view):
    _validate_directory(row, view)
    # RMS omits the organization on schedule types, including for a single-organization request.
    _require(row.organization_id is None or row.organization_id == _organization(view))


def _validate_schedule(row, view):
    _require(row.organization_id == _organization(view) and _id(row.id) and _id(row.employee_id))
    start, end = row.date_from, row.date_to
    _require(isinstance(start, datetime) and isinstance(end, datetime))
    _require((start.tzinfo is None) == (end.tzinfo is None))
    _require(start <= end and start.date() <= _day(view) <= end.date())
    _require(row.payment_details is None)


def _validate_price(row, _view):
    _require(_id(row.product_id) and type(row.price) in (int, float) and isfinite(row.price))


def _validate_price_date(data, view):
    day = _day(view)
    _require(data.var_date == day)
    if data.items:
        _require(_id(data.price_list_id))
        _require(data.date_from is None or data.date_from <= day)
        _require(data.date_to is None or day <= data.date_to)


def _utc(value):
    _require(isinstance(value, datetime))
    # The stock journal specifies UTC for timestamps without an offset.
    return (
        value.replace(tzinfo=timezone.utc)
        if value.tzinfo is None
        else value.astimezone(timezone.utc)
    )


def _no_outputs(_response, _view):
    return {}


def _case(
    operation,
    api_type,
    request_type,
    response_type,
    *,
    revision=1,
    build=_page,
    row_check=_validate_directory,
    field="items",
    dated=False,
    response_check=None,
):
    def validate(data, view):
        _require(type(data) is response_type)
        rows = getattr(data, field)
        _require(isinstance(rows, list) and len(rows) <= 1)
        if field == "items":
            count = data.total_count
            _require(type(count) is int and count >= len(rows))
            # On the first page with one requested item, total > 0 implies one row.
            _require(bool(rows) == bool(count))
            _require(data.limit in (None, 1) and data.offset in (None, 0))
        if response_check:
            response_check(data, view)
        if rows:
            row_check(rows[0], view)

    return ReadCase(
        operation_id=operation,
        revision=revision,
        depends_on=("get_organizations",),
        requires=("organization_id", "date_yyyy_mm_dd") if dated else ("organization_id",),
        provides=(),
        allowed_no_target_codes=frozenset(),
        binding=GeneratedReadBinding(
            api_module=api_type.__module__,
            api_class=api_type.__name__,
            method_name=f"{operation}_with_http_info",
            request_module=request_type.__module__,
            request_class=request_type.__name__,
            request_keyword=request_type.__module__.rsplit(".", 1)[-1],
        ),
        build_values=build,
        validate_response=validate,
        extract=_no_outputs,
    )


def _stock_case(window, *, revision, response_check=None):
    def build(view):
        start, end = window(view)
        return {
            **_organization_page(view),
            "date_from": start,
            "date_to": end,
            "return_full_details": False,
        }

    def validate_dates(data, view):
        _require((_utc(data.date_from), _utc(data.date_to)) == window(view))

    def validate_row(row, view):
        start, end = window(view)
        _require(row.organization_id == _organization(view) and _id(row.document_id))
        _require(_text(row.operation_type) and start <= _utc(row.var_date) <= end)

    return _case(
        "calculate_inventory_stock_operations",
        api.InventoryStockOperationsApi,
        models.StockOperationsCalculateRequest,
        models.StockOperationsCalculateResponse,
        revision=revision,
        build=build,
        row_check=validate_row,
        response_check=response_check or validate_dates,
        dated=True,
    )


def _validate_stock_day_dates(data, view):
    start, end = _stock_day(view)
    _require(_utc(data.date_from) == start)
    echoed_end = _utc(data.date_to)
    if echoed_end == end:
        return
    # The daily journal can echo its inclusive end to whole seconds. A row
    # inside both intervals is evidence, while the unreported fraction could
    # still contain movements for an otherwise empty page.
    _require(echoed_end == end.replace(microsecond=0) and bool(data.items))
    _require(start <= _utc(data.items[0].var_date) <= echoed_end)


PREVIOUS_DAY_STOCK_CASE = _stock_case(
    _stock_day, revision=3, response_check=_validate_stock_day_dates
)

CATALOG_CASES = (
    _case(
        "list_nomenclature_alcohol_classes",
        api.NomenclatureDirectoriesApi,
        models.AlcoholClassListRequest,
        models.AlcoholClassListResponse,
    ),
    _case(
        "list_nomenclature_nutrition_components",
        api.NomenclatureDirectoriesApi,
        models.NutritionComponentListRequest,
        models.NutritionComponentListResponse,
    ),
    _case(
        "list_nomenclature_pay_in_out_types",
        api.NomenclatureDirectoriesApi,
        models.PayInOutTypeListRequest,
        models.PayInOutTypeListResponse,
    ),
    _case(
        "list_nomenclature_schedule_types",
        api.NomenclatureDirectoriesApi,
        models.ScheduleTypeListRequest,
        models.ScheduleTypeListResponse,
    ),
    _case(
        "list_inventory_storages_v2",
        api.InventoryStoragesApi,
        models.StoragesListRequest,
        models.StorageListResponse,
        field="stores",
        row_check=_validate_storage,
    ),
    _case(
        "list_employee_schedule_types",
        api.EmployeesScheduleApi,
        models.EmployeeScheduleTypeListRequest,
        models.EmployeeScheduleTypeListResponse,
        revision=2,
        build=_organization_page,
        row_check=_validate_schedule_type,
    ),
    _case(
        "list_employee_schedules",
        api.EmployeesScheduleApi,
        models.ScheduleListRequest,
        models.ScheduleListResponse,
        build=_schedule,
        row_check=_validate_schedule,
        dated=True,
    ),
    _case(
        "list_inventory_independent_price_lists",
        api.InventoryIndependentPriceListApi,
        models.IndependentPriceListListRequest,
        models.IndependentPriceListListResponse,
        build=_prices,
        row_check=_validate_price,
        response_check=_validate_price_date,
        dated=True,
    ),
    _stock_case(_stock_window, revision=1),
    _case(
        "list_purchasing_workflows",
        api.PublicApiPurchasingWorkflowApi,
        models.WorkflowListRequest,
        models.WorkflowListResponse,
        field="workflows",
        row_check=_validate_workflow,
    ),
)
