"""Exercise the additional weekly query entirely in memory."""

import json
from datetime import datetime, timedelta
from types import SimpleNamespace
from uuid import UUID

import pytest

import iikocloud_client as models
from tests.integration.read.test_production_delivery_reads import (
    DELIVERY_TARGETS,
    WeeklyDeliveries,
)
from tests.live_support.read_cases.test_deliveries import _empty_orders_response, _orders_response
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
from tools.openapi_pipeline.live.read_case import ReadFailureCode


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "mode", ["full", "empty", "foreign", "changed_phone_guest", "no_revision", "limited"]
)
async def test_search_then_day_of_same_order_only(tmp_path, mode):
    org, order, guest, other = (UUID(int=n) for n in range(1, 5))
    phone = "+71111111111"
    calls = {}

    class SDK:
        profile = SimpleNamespace(
            organization_id=str(org), terminal_group_id=None, external_menu_id=None
        )
        receipt = SimpleNamespace(operations=("authenticate_v2",))

        async def call_bound_read(self, method, binding, req):
            assert method not in calls
            calls[method] = req
            if method == "get_organizations":
                data = models.GetOrganizationsResponse.model_construct(
                    organizations=[SimpleNamespace(id=org)]
                )
            elif method == "search_deliveries":
                assert req.organization_ids == [org] and req.rows_count == 5
                begin = datetime.fromisoformat(req.delivery_date_from)
                end = datetime.fromisoformat(req.delivery_date_to)
                assert end - begin == timedelta(days=7)
                self.day = (begin + timedelta(days=2, hours=4)).date()
                self.orders = _orders_response(
                    organization_id=(other if mode == "foreign" else org),
                    order_id=order,
                    phone=phone,
                    customer_id=guest,
                )
                self.row = self.orders.orders_by_organizations[0].orders[0]
                self.row.creation_status = "Success"
                self.row.order.complete_before = self.day.isoformat() + " 14:30:00.000"
                self.row.order.when_created = (
                    self.day - timedelta(days=1)
                ).isoformat() + " 18:30:00.000"
                if mode == "limited":
                    raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429)
                data = _empty_orders_response() if mode == "empty" else self.orders
            elif method == "get_deliveries_by_id":
                assert req.order_ids == [order] and req.organization_id == org
                row = self.row.model_copy(deep=True)
                if mode == "changed_phone_guest":
                    row.order.phone = "+72222222222"
                    row.order.customer.id = other
                data = models.OrdersResponse.model_construct(orders=[row])
            elif method in (
                "get_deliveries_by_delivery_date_and_phone",
                "get_delivery_history_by_delivery_date_and_phone",
            ):
                assert req.phone == phone and req.organization_ids == [org] and req.rows_count == 1
                assert req.delivery_date_from == self.day.isoformat() + " 00:00:00.000"
                assert (
                    req.delivery_date_to
                    == (self.day + timedelta(days=1)).isoformat() + " 00:00:00.000"
                )
                data = self.orders
            elif method == "get_customer_info":
                assert req.id == str(guest) and req.organization_id == org
                data = models.GetCustomerInfoResponse.model_construct(id=guest)
            elif method == "get_customer_transactions_by_date":
                assert (
                    req.customer_id == guest and req.organization_id == org and req.page_size == 1
                )
                assert req.date_from == req.date_to == self.day.isoformat()
                rows = (
                    []
                    if mode == "no_revision"
                    else [
                        SimpleNamespace(
                            id=other,
                            organization_id=org,
                            revision=15,
                            when_created=self.day.isoformat() + "T11:05:00Z",
                        )
                    ]
                )
                data = models.GetTransactionsReportByPeriodResponse.model_construct(
                    transactions=rows
                )
            else:
                assert method == "get_customer_transactions_by_revision"
                assert (
                    req.revision == 15
                    and req.page_size == 1
                    and req.organization_id == org
                    and req.customer_id == guest
                )
                data = models.GetTransactionsReportByRevisionResponse.model_construct(
                    transactions=[]
                )
            return GeneratedCallResult(data, 200, 10)

    output = tmp_path / "summary.json"
    seen = []

    async def observer(method, request, response):
        seen.append(method)

    report = await WeeklyDeliveries(SDK(), output, observer=observer).run()
    rows = {r["operation_id"]: r for r in report["results"]}
    assert set(report["targets"]) == set(DELIVERY_TARGETS)
    assert len(DELIVERY_TARGETS) == len(set(DELIVERY_TARGETS)) == 6
    assert report["target"] == "deliveries"
    assert (report["search_days"], report["page_size"], report["phone_window_days"]) == (7, 5, 1)
    assert json.loads(output.read_bytes()) == report
    assert not any(
        secret in output.read_text() for secret in (str(org), str(order), str(guest), phone)
    )
    assert report["outcome"] == ("stopped" if mode == "limited" else "completed")
    if mode in ("empty", "foreign", "limited"):
        assert list(calls) == ["get_organizations", "search_deliveries"]
        assert all(rows[n]["http_status"] is None for n in DELIVERY_TARGETS)
    elif mode == "changed_phone_guest":
        assert list(calls) == ["get_organizations", "search_deliveries", "get_deliveries_by_id"]
    else:
        assert all(
            n in calls for n in DELIVERY_TARGETS if n != "get_customer_transactions_by_revision"
        )
        assert ("get_customer_transactions_by_revision" in calls) == (mode != "no_revision")
        assert all(rows[n]["status"] == "confirmed" for n in calls)
    assert seen == [n for n in calls if not (mode == "limited" and n == "search_deliveries")]
