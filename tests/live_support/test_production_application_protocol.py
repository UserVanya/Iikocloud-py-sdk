from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from uuid import UUID

import pytest

from tests.integration.read.production_applications import (
    DemoOrders,
    ProductionApplications,
    confirmation,
    prices_for_organization,
)
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
from tools.openapi_pipeline.live.read_case import ReadFailureCode

ORG, OTHER, TERM, TARGET = (UUID(int=i) for i in range(1, 5))


def test_results_require_the_business_identity():
    request = {"order_ids": [TARGET], "organization_id": ORG}
    assert confirmation("get_deliveries_by_id", NS(orders=[]), request, {}) is None
    wrong = NS(id=TARGET, organization_id=OTHER)
    assert confirmation("get_deliveries_by_id", NS(orders=[wrong]), request, {}) is None
    exact = NS(
        id=TARGET,
        organization_id=ORG,
        error_info=None,
        creation_status="Success",
        order=NS(number=12),
    )
    bad = NS(
        id=TARGET,
        organization_id=ORG,
        error_info=NS(message="error"),
        creation_status="Error",
        order=None,
    )
    assert confirmation("get_deliveries_by_id", NS(orders=[bad]), request, {}) is None
    assert (
        confirmation("get_deliveries_by_id", NS(orders=[exact]), request, {})
        == "order_identity_matches"
    )
    args = {"organization_ids": [ORG], "terminal_group_ids": [TERM]}

    def rows(value):
        return NS(
            is_alive_status=[NS(organization_id=ORG, terminal_group_id=TERM, is_alive=value)]
        )

    assert (
        confirmation("check_terminal_groups_availability", rows(False), args, {})
        == "terminal_status_present"
    )
    assert confirmation("check_terminal_groups_availability", rows(None), args, {}) is None
    assert (
        confirmation(
            "get_personal_session_info", NS(error="internal", is_session_opened=False), {}, {}
        )
        is None
    )
    assert (
        confirmation("get_personal_session_info", NS(error=None, is_session_opened=False), {}, {})
        == "session_status_present"
    )


def test_sale_prices_require_visible_items_and_the_same_organization():
    def size(price_org):
        return NS(
            id=None,
            is_hidden=False,
            prices=[NS(organization_id=price_org, organizations=None, price=100)],
        )

    item = NS(
        id=TARGET,
        type="DISH",
        order_item_type="Product",
        is_hidden=False,
        can_set_open_price=False,
        item_sizes=[size(ORG)],
    )
    group = NS(is_hidden=False, items=[NS(actual_instance=item)])
    menu = NS(id="123", item_groups=[group])
    assert prices_for_organization(menu, "123", ORG) == ((TARGET, None, 100),)
    item.item_sizes = [size(OTHER)]
    assert prices_for_organization(menu, "123", ORG) == ()
    item.item_sizes = [size(ORG), size(ORG)]
    assert prices_for_organization(menu, "123", ORG) == ()


@pytest.mark.asyncio
@pytest.mark.parametrize("code", [401, 403, 429])
async def test_denied_read_stops_every_operation_without_exposing_server_message(tmp_path, code):
    from iikocloud_client import GetOrganizationsResponse

    calls = []

    class SDK:
        profile = NS(
            organization_id=str(ORG),
            terminal_group_id=str(TERM),
            external_menu_id=None,
            disabled_read_capabilities=frozenset(),
        )

        async def call_bound_read(self, name, binding, request):
            calls.append(name)
            if name == "get_organizations":
                return GeneratedCallResult(
                    GetOrganizationsResponse.model_construct(organizations=[NS(id=ORG)]), 200, 0
                )
            raise GeneratedCallFailure(
                ReadFailureCode.HTTP_ERROR, code, {"message": "private-raw-body"}
            )

    output = tmp_path / "results.json"
    run = ProductionApplications(SDK(), output)
    report = await run.run()
    from json import loads

    assert loads(output.read_text()) == report
    assert len(set(ProductionApplications.targets) | set(DemoOrders.targets)) == 19
    assert len(calls) == 2 and len(set(calls)) == len(calls)
    assert report["outcome"] == "stopped"
    assert all(
        value not in output.read_text() for value in (str(ORG), str(TERM), "private-raw-body")
    )
    row = next(row for row in report["results"] if row["operation_id"] == calls[-1])
    assert row["status"] == "failed" and row["http_status"] == code
    assert {row["operation_id"] for row in report["results"]} >= set(
        ProductionApplications.targets
    )


def test_phone_filter_requires_the_order_that_provided_the_number():
    request = dict(
        phone="+70000000000",
        rows_count=1,
        organization_ids=[ORG],
        delivery_date_from="2026-11-26 00:00:00.000",
        delivery_date_to="2026-11-27 00:00:00.000",
    )
    context = dict(search_delivery_id=TARGET)
    method = "get_delivery_history_by_delivery_date_and_phone"

    def grouped(rows):
        return NS(orders_by_organizations=[NS(organization_id=ORG, orders=rows)])

    assert confirmation(method, grouped([]), request, context) is None
    order = NS(
        organization_id=ORG,
        id=OTHER,
        order=NS(phone=request["phone"], complete_before="2026-11-26 14:15:00.000"),
    )
    assert confirmation(method, grouped([order]), request, context) is None
    order.id = TARGET
    assert (
        confirmation(method, grouped([order]), request, context)
        == "delivery_phone_and_fulfillment_match"
    )


def test_draft_without_nested_id_requires_nonempty_source_metadata_and_payload():
    data = NS(organization_id=ORG, created_at=None, terminal_group_id=None, order=NS(id=None))
    req = {"order_id": TARGET, "organization_id": ORG}
    ctx = {"source_draft_metadata": (None, None, data.order)}
    assert confirmation("get_delivery_draft_by_id", data, req, ctx) is None
    data.created_at = "2026-06-05 12:00:00.000"
    ctx = {"source_draft_metadata": (data.created_at, None, data.order)}
    assert confirmation("get_delivery_draft_by_id", data, req, ctx) == "draft_content_matches"
    ctx["source_draft_metadata"] = (data.created_at, None, NS(id=None, phone="other"))
    assert confirmation("get_delivery_draft_by_id", data, req, ctx) is None


def test_calculation_with_warnings_only_lacks_a_business_result():
    data = NS(
        loyalty_program_results=[],
        available_payments=[],
        validation_warnings=["sample"],
        warnings=[],
    )
    assert confirmation("calculate_loyalty_checkin", data, {}, {}) is None
    data.validation_warnings = []
    assert confirmation("calculate_loyalty_checkin", data, {}, {}) is None
    data.loyalty_program_results = [NS(id=TARGET)]
    assert confirmation("calculate_loyalty_checkin", data, {}, {}) == "calculation_result_returned"


@pytest.mark.asyncio
async def test_complete_batch_uses_one_call_and_matching_business_data(tmp_path):
    import iikocloud_client as models
    from tests.live_support.read_cases.test_deliveries import PHONE, _orders_response
    from tests.live_support.read_cases.test_foundation import _terminal_response

    def uid(n):
        return UUID(int=n)

    order, guest, employee, table, reserve, product = (uid(n) for n in range(10, 16))
    available = models.GetOrganizationsResponse.model_construct(organizations=[NS(id=ORG)])
    terminals = _terminal_response(ORG, TERM)
    history = _orders_response(organization_id=ORG, order_id=order, phone=PHONE, customer_id=guest)
    history.orders_by_organizations[0].orders[0].creation_status = "Success"
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).date()
    history.orders_by_organizations[0].orders[
        0
    ].order.complete_before = f"{yesterday} 12:00:00.000"
    table_row = NS(
        organization_id=ORG,
        id=TARGET,
        order=NS(terminal_group_id=TERM, table_ids=[table], customer=None),
    )
    coupon = NS(number="synthetic-test-coupon", series_name="synthetic-series")
    draft = NS(
        id=uid(20),
        organization_id=ORG,
        created_at="2026-07-02 11:35:00.000",
        terminal_group_id=TERM,
        order=NS(id=uid(20)),
    )
    active_product = NS(
        id=product,
        type="DISH",
        order_item_type="Product",
        is_hidden=False,
        can_set_open_price=False,
        item_sizes=[
            NS(
                is_hidden=False,
                id=None,
                prices=[NS(organization_id=ORG, organizations=[], price=10)],
            )
        ],
    )
    menu = NS(
        id="1", item_groups=[NS(is_hidden=False, items=[NS(actual_instance=active_product)])]
    )
    group = NS(id=uid(30), name="group", products=[NS(product_id=product, size_id=None)])
    workload = models.GetRestaurantSectionsWorkloadResponse.model_construct
    transactions_by_date = models.GetTransactionsReportByPeriodResponse.model_construct
    transactions_by_revision = models.GetTransactionsReportByRevisionResponse.model_construct
    responses = {
        "get_organizations": available,
        "get_reserve_available_organizations": available,
        "get_terminal_groups": terminals,
        "get_reserve_terminal_groups": terminals,
        "check_terminal_groups_availability": models.TerminalGroupsIsAliveResponse.model_construct(
            is_alive_status=[NS(organization_id=ORG, terminal_group_id=TERM, is_alive=True)]
        ),
        "get_couriers": models.EmployeesResponse.model_construct(
            employees=[NS(organization_id=ORG, items=[NS(id=employee, is_deleted=False)])]
        ),
        "get_personal_session_info": models.GetPersonalSessionInfoResponse.model_construct(
            error=None, is_session_opened=False
        ),
        "get_coupon_series": models.SeriesWithNotActivatedCouponsResponse.model_construct(
            series_with_not_activated_coupons=[NS(number=coupon.series_name)]
        ),
        "get_non_activated_coupons_by_series": models.NotActivatedCouponResponse.model_construct(
            not_activated_coupon=[coupon]
        ),
        "get_coupon_info": models.CouponInfoResponse.model_construct(coupon_info=[coupon]),
        "search_deliveries": history,
        "get_deliveries_by_id": models.OrdersResponse.model_construct(
            orders=history.orders_by_organizations[0].orders
        ),
        "get_deliveries_by_delivery_date_and_phone": history,
        "get_delivery_history_by_delivery_date_and_phone": history,
        "get_reserve_restaurant_sections": models.GetRestaurantSectionsResponse.model_construct(
            restaurant_sections=[NS(id=uid(19), terminal_group_id=TERM, tables=[NS(id=table)])]
        ),
        "get_restaurant_sections_workload": workload(reserves=[NS(id=reserve, table_ids=[table])]),
        "get_reserve_statuses_by_id": models.ReservesResponse.model_construct(
            reserves=[
                NS(
                    id=reserve,
                    organization_id=ORG,
                    creation_status="Success",
                    error_info=None,
                    reserve=models.Reserve.model_construct(
                        status=models.ReserveStatus.NEW, table_ids=[table]
                    ),
                )
            ]
        ),
        "get_table_orders_by_table": models.TableOrdersResponse.model_construct(
            orders=[table_row]
        ),
        "get_table_orders_by_id": models.TableOrdersResponse.model_construct(orders=[table_row]),
        "get_customer_info": models.GetCustomerInfoResponse.model_construct(id=guest),
        "get_customer_transactions_by_date": transactions_by_date(
            transactions=[
                NS(
                    revision=10,
                    organization_id=ORG,
                    when_created=(datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
                )
            ]
        ),
        "get_customer_transactions_by_revision": transactions_by_revision(transactions=[]),
        "get_loyalty_counters": models.GetCountersResponse.model_construct(
            counters=[NS(guest_id=guest, value=1)]
        ),
        "get_delivery_drafts_by_filter": models.FilterDraftsResponse.model_construct(
            drafts=[draft]
        ),
        "get_delivery_draft_by_id": models.GetDraftResponse.model_construct(
            organization_id=ORG, order=draft.order
        ),
        "get_external_menus": models.MenusDataResponse.model_construct(
            external_menus=[NS(id="1")]
        ),
        "get_external_menu_by_id": models.ExternalMenuResponse.model_construct(
            actual_instance=menu
        ),
        "get_combos_info": models.GetCombosInfoResponse.model_construct(
            combo_specifications=[NS(is_active=True, source_action_id=uid(32), groups=[group])]
        ),
        "calculate_combo_price": models.CalculateComboPriceResponse.model_construct(price=10),
        "calculate_loyalty_checkin": models.CalculateCheckinResponse.model_construct(
            available_payments=[NS(id=uid(33))]
        ),
    }

    class SDK:
        profile = NS(
            organization_id=str(ORG),
            terminal_group_id=str(TERM),
            external_menu_id="1",
            disabled_read_capabilities=frozenset(),
        )
        calls = {}

        async def call_bound_read(self, name, binding, request):
            assert name in responses and name not in self.calls
            self.calls[name] = request
            return GeneratedCallResult(responses[name], 200, 0)

    sdk = SDK()
    sdk.calls = {}
    output = tmp_path / "production.json"
    result = await ProductionApplications(sdk, output).run()
    rows = {r["operation_id"]: r for r in result["results"]}
    issues = {n: r["reason"] for n, r in rows.items() if r["status"] != "confirmed"}
    no_guest = {
        "get_customer_info",
        "get_customer_transactions_by_date",
        "get_customer_transactions_by_revision",
        "get_loyalty_counters",
        "calculate_loyalty_checkin",
    }
    assert result["outcome"] == "completed"
    assert set(issues) == {"check_sms_status", "get_command_status"} | no_guest
    assert all(issues[name] == "no_verified_guest_on_production" for name in no_guest)
    assert set(sdk.calls) == set(ProductionApplications.steps) - set(issues)
    demo = SDK()
    demo.calls = {}
    demo_output = tmp_path / "demo.json"
    demo_result = await DemoOrders(demo, demo_output).run()
    assert demo_result["profile"] == "write-server" and demo_result["outcome"] == "completed"
    assert all(row["status"] == "confirmed" for row in demo_result["results"])
    assert set(demo.calls) == set(DemoOrders.steps)
    assert set(sdk.calls) | set(demo.calls) == set(responses)
    assert demo.calls["search_deliveries"].rows_count == 5
    assert demo.calls["get_delivery_drafts_by_filter"].limit == 1
    assert demo.calls["get_customer_transactions_by_revision"].revision == 10
    for private in (
        str(order),
        str(guest),
        str(employee),
        str(product),
        str(ORG),
        PHONE,
        coupon.number,
    ):
        assert private not in output.read_text() + demo_output.read_text()


@pytest.mark.parametrize(
    ("marker", "opened", "confirmed"),
    [
        ("NO_ERROR", True, True),
        ("NO_ERROR", False, True),
        ("", False, True),
        (None, True, True),
        ("NO_ERROR", None, False),
        (None, None, False),
        ("OTHER", None, False),
        ("OTHER", False, False),
    ],
)
def test_shift_requires_explicit_state_and_the_known_success_marker(marker, opened, confirmed):
    response = NS(error=marker, is_session_opened=opened)
    reason = confirmation("get_personal_session_info", response, {}, {})
    assert (reason == "session_status_present") is confirmed


@pytest.mark.parametrize(
    ("when", "organization", "expected"),
    [
        ("2026-11-26 00:00:00.000", ORG, True),
        ("2026-11-27T23:59:59Z", ORG, True),
        ("2026-11-28T01:00:00+03:00", ORG, True),
        ("2026-11-25T23:59:59Z", ORG, False),
        ("2026-11-28T00:00:00Z", ORG, False),
        ("2026-11-26T01:00:00+03:00", ORG, False),
        (None, ORG, False),
        ("unknown", ORG, False),
        ("2026-11-26T12:00:00Z", None, False),
        ("2026-11-26T12:00:00Z", OTHER, False),
    ],
)
def test_transactions_must_be_in_the_requested_utc_days(when, organization, expected):
    from iikocloud_client import GetTransactionsReportByPeriodResponse

    row = {
        "id": str(TARGET),
        "organizationId": None if organization is None else str(organization),
        "revision": 7,
        "whenCreated": when,
    }
    data = GetTransactionsReportByPeriodResponse.from_dict({"transactions": [row]})
    params = {
        "organization_id": ORG,
        "date_from": "2026-11-26",
        "date_to": "2026-11-27",
        "page_size": 1,
    }
    proof = confirmation("get_customer_transactions_by_date", data, params, {})
    assert (proof is not None) is expected
    assert (
        confirmation(
            "get_customer_transactions_by_date",
            GetTransactionsReportByPeriodResponse.from_dict({"transactions": []}),
            params,
            {},
        )
        == "scoped_empty_list"
    )


@pytest.mark.parametrize(
    ("revision", "last_id", "expected"),
    [
        (199, None, False),
        (200, None, False),
        (201, None, True),
        (199, OTHER, False),
        (200, OTHER, True),
        (200, TARGET, False),
    ],
)
def test_transaction_revision_respects_cursor_semantics(revision, last_id, expected):
    from iikocloud_client import GetTransactionsReportByRevisionResponse

    data = GetTransactionsReportByRevisionResponse.from_dict(
        {"transactions": [{"id": str(TARGET), "organizationId": str(ORG), "revision": revision}]}
    )
    params = {"organization_id": ORG, "revision": 200, "page_size": 1}
    if last_id:
        params["last_transaction_id"] = last_id
    proof = confirmation("get_customer_transactions_by_revision", data, params, {})
    assert (proof is not None) is expected
    assert (
        confirmation(
            "get_customer_transactions_by_revision",
            GetTransactionsReportByRevisionResponse.from_dict({"transactions": []}),
            params,
            {},
        )
        == "scoped_empty_list"
    )


@pytest.mark.parametrize("mode", ["error", "pending", "missing", "wrong_table", "new", "closed"])
def test_reserve_requires_a_business_state_at_the_verified_table(mode):
    from iikocloud_client import Reserve, ReserveInfo, ReservesResponse, ReserveStatus

    if mode == "error":
        data = ReservesResponse.from_dict(
            {
                "correlationId": str(TERM),
                "reserves": [
                    {
                        "id": str(TARGET),
                        "organizationId": str(ORG),
                        "isDeleted": False,
                        "timestamp": 10,
                        "creationStatus": "Error",
                        "errorInfo": {"code": "Common"},
                        "reserve": None,
                    }
                ],
            }
        )
    else:
        state = ReserveStatus.CLOSED if mode == "closed" else ReserveStatus.NEW
        payload = Reserve.model_construct(
            status=state, table_ids=[OTHER if mode == "wrong_table" else TERM]
        )
        row = ReserveInfo.model_construct(
            id=TARGET,
            organization_id=ORG,
            creation_status="InProgress" if mode == "pending" else "Success",
            is_deleted=False,
            error_info=None,
            reserve=None if mode == "missing" else payload,
        )
        data = ReservesResponse.model_construct(reserves=[row])
    proof = confirmation(
        "get_reserve_statuses_by_id",
        data,
        {"organization_id": ORG, "reserve_ids": [TARGET]},
        {"source_section_tables": (TERM,)},
    )
    assert (proof is not None) is (mode in {"new", "closed"})


@pytest.mark.parametrize(
    ("fulfilled", "expected"),
    [
        ("2026-11-26 00:00:00.000", True),
        ("2026-11-26T23:59:59.999", True),
        ("2026-11-25 23:59:59.999", False),
        ("2026-11-27 00:00:00.000", False),
        ("2026-11-26T12:00:00+03:00", False),
        ("2026-11-26T12:00:00Z", False),
        ("2026-11-26", False),
        ("2026-11-26X12:00:00", False),
        (None, False),
    ],
)
def test_delivery_reads_require_fulfilment_in_the_requested_terminal_time_window(
    fulfilled, expected
):
    from tests.live_support.read_cases.test_deliveries import PHONE, _orders_response

    response = _orders_response(organization_id=ORG, order_id=TARGET, phone=PHONE)
    payload = response.orders_by_organizations[0].orders[0].order
    payload.complete_before = fulfilled if fulfilled is not None else "temporary"
    if fulfilled is None:
        response.orders_by_organizations[0].orders[0].order = None
    # An in-range creation date cannot substitute for fulfillment time.
    payload.when_created = "2026-11-26 12:00:00.000"
    payload.when_delivered = "2026-11-26 12:00:00.000"
    for name in (
        "search_deliveries",
        "get_deliveries_by_delivery_date_and_phone",
        "get_delivery_history_by_delivery_date_and_phone",
    ):
        args = {
            "delivery_date_from": "2026-11-26 00:00:00.000",
            "delivery_date_to": "2026-11-27 00:00:00.000",
            "organization_ids": [ORG],
            "rows_count": 1,
        }
        if name != "search_deliveries":
            args["phone"] = PHONE
        proof = confirmation(name, response, args, {"search_delivery_id": TARGET})
        assert (proof is not None) is expected
