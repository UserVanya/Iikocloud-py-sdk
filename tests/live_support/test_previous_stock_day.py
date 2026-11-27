"""Check the opt-in UTC stock day through the guarded catalog runner without a network."""

import json
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID

import httpx
import pytest

from iikocloud_client import ApiClient, Configuration, GetOrganizationsResponse, api, models
from tests.integration.read import production_applications as batches
from tests.integration.read import test_production_catalog_reads as catalogs
from tests.integration.read.cases import FULL_READ_PLAN
from tools import check_production_reads as launcher
from tools.openapi_pipeline.live.generated import GeneratedCallResult
from tools.openapi_pipeline.live.read_case import ContextView, ReadAssertionFailure

STOCK = "calculate_inventory_stock_operations"
ORG = UUID(int=1)
START = "2024-02-29T00:00:00+00:00"
END = "2024-02-29T23:59:59.999999+00:00"


def test_stock_day_enters_only_explicit_single_method_launches(monkeypatch):
    seen = []
    monkeypatch.setenv("IIKO_STOCK_PREVIOUS_DAY", "1")

    def run(command, *, cwd, env, check):
        seen.append(env.get("IIKO_STOCK_PREVIOUS_DAY"))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(launcher.subprocess, "run", run)
    flags = ["--suite", "catalogs"]
    assert launcher.main(flags) == 0
    flags += ["--catalog-operation", STOCK]
    assert launcher.main(flags) == 0
    assert launcher.main([*flags, "--stock-previous-day"]) == 0
    assert seen == [None, None, "1"]


@pytest.mark.parametrize(
    "flags",
    [
        [],
        ["--suite", "catalogs"],
        ["--suite", "catalogs", "--catalog-operation", "list_employee_schedule_types"],
        ["--suite", "documents", "--catalog-operation", STOCK],
    ],
)
def test_stock_day_cli_rejects_other_plans_before_launch(monkeypatch, flags):
    monkeypatch.setattr(
        launcher.subprocess, "run", lambda *a, **kw: pytest.fail("Unexpected call")
    )
    with pytest.raises(SystemExit) as stopped:
        launcher.main([*flags, "--stock-previous-day"])
    assert stopped.value.code == 2


@pytest.mark.parametrize(
    "operation, value",
    [
        (None, "1"),
        ("list_employee_schedule_types", "1"),
        (STOCK, "arbitrary"),
        (STOCK, ""),
    ],
)
def test_stock_day_preflight_rejects_other_targets_and_invalid_window_values(
    monkeypatch, operation, value
):
    monkeypatch.delenv("IIKO_CATALOG_OPERATION", raising=False)
    if operation:
        monkeypatch.setenv("IIKO_CATALOG_OPERATION", operation)
    monkeypatch.setenv("IIKO_STOCK_PREVIOUS_DAY", value)
    with pytest.raises(pytest.fail.Exception):
        catalogs.catalog_read_plan.__wrapped__(None, SimpleNamespace(preflight=None))


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "kind, expected",
    [
        ("first", "validated_first_row"),
        ("last", "validated_first_row"),
        ("empty", "empty_first_page"),
        ("next_day", "registered_response_validation_failed"),
        ("before", "registered_response_validation_failed"),
        ("wrong_org", "registered_response_validation_failed"),
        ("truncated_echo", "registered_response_validation_failed"),
        ("seconds_echo", "validated_first_row"),
    ],
)
async def test_previous_utc_day_on_the_wire_and_in_the_sanitized_result(
    tmp_path, monkeypatch, kind, expected
):
    class Clock(datetime):
        @classmethod
        def now(cls, tz):
            assert tz is timezone.utc
            return cls(2024, 3, 1, 0, 1, tzinfo=tz)

    monkeypatch.setattr(batches, "datetime", Clock)
    monkeypatch.setenv("IIKO_CATALOG_OPERATION", STOCK)
    monkeypatch.setenv("IIKO_STOCK_PREVIOUS_DAY", "1")
    reviewed = []
    calls = []
    wire = []
    observed = []

    def budget(name):
        reviewed.append(name)
        return SimpleNamespace(max_calls_per_run=1, safe_interval_seconds=30)

    preflight = SimpleNamespace(
        catalog=SimpleNamespace(operation_budget=budget),
        operation_contract=dict.fromkeys(
            ["get_organizations", STOCK], SimpleNamespace(kind="read")
        ),
    )
    batch = catalogs.catalog_read_plan.__wrapped__(None, SimpleNamespace(preflight=preflight))

    def provide(request):
        wire.append(json.loads(request.content))
        dates = {
            "first": "2024-02-29T03:00:00+03:00",
            "last": "2024-03-01T02:59:59.999999+03:00",
            "next_day": "2024-03-01T00:00:00Z",
            "before": "2024-02-28T23:59:59.999999Z",
            "seconds_echo": "2024-02-29T12:34:56Z",
        }
        row = dict(
            organizationId=str(UUID(int=3) if kind == "wrong_org" else ORG),
            documentId=str(UUID(int=2)),
            operationType="SALES_DOCUMENT",
            date=dates.get(kind, START),
        )
        rows = [] if kind == "empty" else [row]
        return httpx.Response(
            200,
            json=dict(
                dateFrom=START,
                dateTo={
                    "truncated_echo": "2024-02-29T23:59:59.999Z",
                    "seconds_echo": "2024-02-29T23:59:59Z",
                }.get(kind, END),
                limit=1,
                offset=0,
                totalCount=len(rows),
                items=rows,
            ),
        )

    async with ApiClient(Configuration(host="https://stock.invalid")) as client:
        client.rest_client.pool_manager = httpx.AsyncClient(transport=httpx.MockTransport(provide))

        class SDK:
            profile = SimpleNamespace(
                organization_id=str(ORG), terminal_group_id=None, external_menu_id=None
            )

            async def call_bound_read(self, name, binding, request):
                calls.append(name)
                assert binding == FULL_READ_PLAN.case_for(name).binding
                if name == "get_organizations":
                    data = GetOrganizationsResponse.model_construct(
                        organizations=[SimpleNamespace(id=ORG)]
                    )
                    return GeneratedCallResult(data, 200, 4)
                reply = await api.InventoryStockOperationsApi(
                    client
                ).calculate_inventory_stock_operations_with_http_info(request)
                return GeneratedCallResult(reply.data, reply.status_code, 4)

        output = tmp_path / "summary.json"

        async def observer(name, request, data):
            observed.append(name)

        with_observer = kind in {"first", "truncated_echo", "seconds_echo"}
        result = await batch(SDK(), output, observer=observer if with_observer else None).run()

    assert reviewed == calls == ["get_organizations", STOCK]
    assert observed == (calls if with_observer else [])
    assert wire == [
        dict(
            dateFrom=START,
            dateTo=END,
            organizationIds=[str(ORG)],
            returnFullDetails=False,
            offset=0,
            limit=1,
        )
    ]
    assert result["outcome"] == "completed" and result["targets"] == [STOCK]
    assert result.get("stock_window_days") == 1 and "stock_window_minutes" not in result
    assert (result["stock_from_inclusive_utc"], result["stock_to_inclusive_utc"]) == (START, END)
    assert result["results"][-1] == dict(
        operation_id=STOCK,
        reason=expected,
        http_status=200,
        status="confirmed" if expected == "validated_first_row" else "received",
    )
    checks = result["stock_checks"]
    assert checks["response_type_matches"] is True
    assert checks["page_size"] == ("empty" if kind == "empty" else "one")
    assert checks["total_count"] == "consistent"
    assert checks["limit"] == checks["offset"] == "matches"
    assert checks["start_echo"] == "exact"
    assert checks["end_echo"] == {
        "truncated_echo": "truncated_to_milliseconds",
        "seconds_echo": "truncated_to_seconds",
    }.get(kind, "exact")
    if kind == "empty":
        assert checks["first_row"] is None
    else:
        assert checks["first_row"] == {
            "type_matches": True,
            "organization_matches": kind != "wrong_org",
            "organization_id_nonzero": True,
            "document_id_nonzero": True,
            "operation_type_nonempty": True,
            "missing_fields": [],
            "date": {
                "last": "at_end",
                "next_day": "after_end",
                "before": "before_start",
                "seconds_echo": "inside",
            }.get(kind, "at_start"),
        }
    assert str(ORG) not in output.read_text() and "SALES_DOCUMENT" not in output.read_text()


def diagnostic_request():
    return models.StockOperationsCalculateRequest(
        dateFrom=START,
        dateTo=END,
        organizationIds=[ORG],
        limit=1,
        offset=0,
        returnFullDetails=False,
    )


@pytest.mark.parametrize(
    "overrides, accepted",
    [
        ({"row_date": "2024-03-01T02:59:59+03:00"}, True),
        ({"row_date": "2024-02-29T23:59:59.000001Z"}, False),
        ({"empty": True}, False),
        ({"organization": str(UUID(int=7))}, False),
        ({"document": str(UUID(int=0))}, False),
        ({"start": "2024-02-29T00:00:01Z"}, False),
        ({"end": "2024-02-29T23:59:59.999Z"}, False),
        ({"end": "2024-03-01T00:00:00Z"}, False),
        ({"end": "2024-02-28T23:59:59Z"}, False),
    ],
)
def test_narrowed_stock_day_requires_a_valid_movement_in_both_intervals(overrides, accepted):
    row = {
        "organizationId": overrides.get("organization", str(ORG)),
        "documentId": overrides.get("document", str(UUID(int=2))),
        "operationType": "SALES_DOCUMENT",
        "date": overrides.get("row_date", "2024-02-29T12:34:56Z"),
    }
    rows = [] if overrides.get("empty") else [row]
    data = models.StockOperationsCalculateResponse.model_validate(
        dict(
            dateFrom=overrides.get("start", START),
            dateTo=overrides.get("end", "2024-02-29T23:59:59Z"),
            items=rows,
            limit=1,
            offset=0,
            totalCount=len(rows),
        )
    )
    view = ContextView({"organization_id": ORG, "date_yyyy_mm_dd": "2024-02-29"})
    case = catalogs.PreviousStockDay.read_plan.case_for(STOCK)
    if accepted:
        case.validate_response(data, view)
    else:
        with pytest.raises(ReadAssertionFailure):
            case.validate_response(data, view)


def test_shortened_end_remains_invalid_for_the_five_minute_stock_case():
    data = models.StockOperationsCalculateResponse.model_validate(
        dict(
            dateFrom="2024-02-29T09:00:00Z",
            dateTo="2024-02-29T09:04:59Z",
            limit=1,
            offset=0,
            totalCount=1,
            items=[
                dict(
                    organizationId=str(ORG),
                    documentId=str(UUID(int=2)),
                    operationType="SALES_DOCUMENT",
                    date="2024-02-29T09:02:00Z",
                )
            ],
        )
    )
    view = ContextView({"organization_id": ORG, "date_yyyy_mm_dd": "2024-02-29"})
    with pytest.raises(ReadAssertionFailure):
        FULL_READ_PLAN.case_for(STOCK).validate_response(data, view)


@pytest.mark.parametrize(
    "end,expected",
    [
        (None, "missing"),
        ("unparsed-private-value", "invalid"),
        (datetime.fromisoformat("2024-02-29T23:59:59"), "truncated_to_seconds"),
        (datetime.fromisoformat("2024-03-01T00:00:00"), "next_midnight"),
        (datetime.fromisoformat("2024-02-29T00:00:00"), "at_start"),
        (datetime.fromisoformat("2024-02-29T15:01:19.987654"), "inside"),
    ],
)
def test_stock_diagnostics_classify_missing_values_and_echo_precision(end, expected):
    data = models.StockOperationsCalculateResponse.model_construct(date_to=end)
    checks = catalogs.stock_response_checks(diagnostic_request(), data)
    assert checks == dict(
        response_type_matches=True,
        page_size="missing",
        total_count="missing",
        limit="omitted",
        offset="omitted",
        start_echo="missing",
        end_echo=expected,
        first_row=None,
    )
    encoded = json.dumps(checks)
    assert "unparsed-private-value" not in encoded
    if isinstance(end, datetime):
        assert end.isoformat() not in encoded


@pytest.mark.parametrize(
    "items,total,size,quality",
    [
        (None, 0, "missing", "page_unavailable"),
        ("sensitive", 0, "invalid_type", "page_unavailable"),
        ([], 2, "empty", "nonzero_for_empty_page"),
        ([], -1, "empty", "negative"),
        ([], True, "empty", "invalid_type"),
        ([object(), object()], 1, "over_limit", "below_page_size"),
    ],
)
def test_stock_diagnostics_distinguish_pagination_failures(items, total, size, quality):
    data = models.StockOperationsCalculateResponse.model_construct(
        items=items,
        total_count=total,
        limit=4,
        offset=9,
    )
    checks = catalogs.stock_response_checks(diagnostic_request(), data)
    assert (checks["page_size"], checks["total_count"]) == (size, quality)
    assert checks["limit"] == checks["offset"] == "mismatch"
    assert checks["first_row"] == ({"type_matches": False} if size == "over_limit" else None)


def test_stock_diagnostics_classify_bad_row_without_disclosing_fields():
    row = models.StockOperationItem.model_construct(
        document_id=UUID(int=0),
        operation_type="  ",
        document_number="private-number",
        store_name="private-store",
        cost_sum=1234567,
    )
    data = models.StockOperationsCalculateResponse.model_construct(items=[row], total_count=1)
    checks = catalogs.stock_response_checks(diagnostic_request(), data)
    assert checks["first_row"] == dict(
        type_matches=True,
        organization_matches=False,
        organization_id_nonzero=False,
        document_id_nonzero=False,
        operation_type_nonempty=False,
        date="missing",
        missing_fields=["organization_id", "date"],
    )
    encoded = json.dumps(checks)
    assert all(value not in encoded for value in ("private", "1234567", str(ORG)))
    assert catalogs.stock_response_checks(diagnostic_request(), object()) == {
        "response_type_matches": False
    }
