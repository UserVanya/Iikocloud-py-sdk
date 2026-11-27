"""Narrow production reads using one permitted organization and the reviewed SDK cases."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from uuid import UUID

from iikocloud_client.models.reserve_status import ReserveStatus
from tests.conftest import _seed_live_read_context
from tests.integration.read.cases import FULL_READ_PLAN
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
from tools.openapi_pipeline.live.read_case import (
    READ_SEED_KEYS,
    ContextView,
    NoLiveTarget,
    ReadAssertionFailure,
    ReadExtractorFailure,
    build_generated_request,
)

APPLICATION_TARGETS = (
    "check_terminal_groups_availability",
    "get_personal_session_info",
    "get_non_activated_coupons_by_series",
    "get_coupon_info",
    "get_deliveries_by_id",
    "get_deliveries_by_delivery_date_and_phone",
    "get_delivery_history_by_delivery_date_and_phone",
    "get_reserve_statuses_by_id",
    "get_table_orders_by_id",
    "get_customer_info",
    "get_customer_transactions_by_date",
    "get_customer_transactions_by_revision",
    "get_loyalty_counters",
    "get_delivery_drafts_by_filter",
    "get_delivery_draft_by_id",
    "calculate_combo_price",
    "calculate_loyalty_checkin",
    "check_sms_status",
    "get_command_status",
)
STEPS = (
    "get_organizations",
    "get_terminal_groups",
    "check_terminal_groups_availability",
    "get_couriers",
    "get_personal_session_info",
    "get_coupon_series",
    "get_non_activated_coupons_by_series",
    "get_coupon_info",
    "search_deliveries",
    "get_deliveries_by_id",
    "get_deliveries_by_delivery_date_and_phone",
    "get_delivery_history_by_delivery_date_and_phone",
    "get_reserve_available_organizations",
    "get_reserve_terminal_groups",
    "get_reserve_restaurant_sections",
    "get_restaurant_sections_workload",
    "get_reserve_statuses_by_id",
    "get_table_orders_by_table",
    "get_table_orders_by_id",
    "get_customer_info",
    "get_customer_transactions_by_date",
    "get_customer_transactions_by_revision",
    "get_loyalty_counters",
    "get_external_menus",
    "get_external_menu_by_id",
    "get_combos_info",
    "calculate_combo_price",
    "calculate_loyalty_checkin",
    "check_sms_status",
    "get_command_status",
    "get_delivery_drafts_by_filter",
    "get_delivery_draft_by_id",
)


UNCONFIRMED = {
    "get_deliveries_by_id": "order_data_missing_or_mismatched",
    "get_delivery_draft_by_id": "draft_data_missing_or_mismatched",
    "get_deliveries_by_delivery_date_and_phone": "known_order_missing_for_phone",
    "get_delivery_history_by_delivery_date_and_phone": "known_order_missing_for_phone",
    "calculate_loyalty_checkin": "no_confirmed_calculation_result",
}


def uuid(value):
    if isinstance(value, UUID):
        return value if value.int else None
    if type(value) is str:
        try:
            result = UUID(value)
        except ValueError:
            return None
        return result if result.int else None
    return None


def prices_for_organization(menu, menu_id, org):
    if str(menu.id) != menu_id:
        return ()
    groups = getattr(menu, "item_groups", None)
    if groups is None:
        groups = getattr(menu, "item_categories", ())
    candidates = []
    for group in groups or ():
        if group.is_hidden is not False:
            continue
        for wrapper in group.items or ():
            item = getattr(wrapper, "actual_instance", wrapper)
            if (
                getattr(item, "type", None) not in {"DISH", "GOODS", "PREPARED"}
                or item.is_hidden is not False
                or item.order_item_type != "Product"
                or item.can_set_open_price is True
            ):
                continue
            product_id = uuid(getattr(item, "item_id", getattr(item, "id", None)))
            for size in item.item_sizes or ():
                raw_size_id = getattr(size, "size_id", getattr(size, "id", None))
                size_id = uuid(raw_size_id)
                if (
                    not product_id
                    or size.is_hidden is not False
                    or (raw_size_id is not None and size_id is None)
                ):
                    continue
                for row in size.prices or ():
                    single = uuid(row.organization_id)
                    multiple = tuple(uuid(member) for member in row.organizations or ())
                    if row.organization_id is not None and single != org:
                        continue
                    if multiple and (None in multiple or org not in multiple):
                        continue
                    if single == org or org in multiple:
                        candidates.append((product_id, size_id, row.price))
    counts = Counter((product, size) for product, size, _ in candidates)
    return tuple(
        (product, size, price)
        for product, size, price in candidates
        if counts[product, size] == 1
        and type(price) in (float, int)
        and math.isfinite(price)
        and price >= 0
    )


_DELIVERY_FILTERS = {
    "search_deliveries",
    "get_deliveries_by_delivery_date_and_phone",
    "get_delivery_history_by_delivery_date_and_phone",
}
_TERMINAL_DATETIME = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
)


def _terminal_time(value):
    # This API uses local terminal time. Offsets and missing time-of-day cannot
    # be converted to the requested wall-clock interval without a terminal zone.
    if type(value) is not str or _TERMINAL_DATETIME.fullmatch(value) is None:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _delivery_window_problem(data, request):
    start = _terminal_time(request.get("delivery_date_from"))
    end = _terminal_time(request.get("delivery_date_to"))
    if start is None or end is None or end <= start:
        return "invalid_requested_delivery_window"
    for group in data.orders_by_organizations or ():
        for order in group.orders:
            # completeBefore is fulfillment time, in the local time used in the
            # date filters. Creation and actual delivery are different events.
            due = _terminal_time(getattr(order.order, "complete_before", None))
            if due is None:
                return "missing_or_ambiguous_fulfillment_time"
            if not start <= due < end:
                return "fulfillment_outside_requested_window"
    return None


def _utc_day(value):
    if type(value) is not str:
        return None
    try:
        instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if instant.tzinfo is not None:
            instant = instant.astimezone(timezone.utc)
        # iiko expresses a timestamp without an explicit offset in this field in UTC.
        return instant.date()
    except (ValueError, OverflowError):
        return None


def _confirm_transactions(name, data, request):
    rows = data.transactions
    if not isinstance(rows, list) or len(rows) > request["page_size"]:
        return None
    if not rows:
        return "scoped_empty_list"
    if any(row.organization_id != request["organization_id"] for row in rows):
        return None
    if name == "get_customer_transactions_by_date":
        start = date.fromisoformat(request["date_from"])
        end = date.fromisoformat(request["date_to"])
        days = (_utc_day(row.when_created) for row in rows)
        if all(day is not None and start <= day <= end for day in days):
            return "transaction_dates_match"
        return None

    start_revision = request["revision"]
    last_id = request.get("last_transaction_id")
    for row in rows:
        if type(row.revision) is not int or row.revision < start_revision:
            return None
        # Without a transaction cursor the starting revision is excluded. With a
        # cursor, more transactions at its revision may follow, excluding itself.
        if row.revision == start_revision and last_id is None:
            return None
        if last_id is not None and row.id == last_id:
            return None
    return "transaction_revisions_match"


def confirmation(name, data, request, context):
    """Return only public proof codes. A response type alone does not confirm a target."""
    if name == "get_organizations":
        rows = data.organizations
        target = uuid(context["profile_organization_id"])
        return "exact_organization" if len(rows) == 1 and rows[0].id == target else None
    if name == "check_terminal_groups_availability":
        rows = data.is_alive_status
        if (
            len(rows) == 1
            and rows[0].organization_id in request["organization_ids"]
            and rows[0].terminal_group_id in request["terminal_group_ids"]
            and type(rows[0].is_alive) is bool
        ):
            return "terminal_status_present"
        return None
    if name == "get_personal_session_info":
        return (
            "session_status_present"
            if data.error in (None, "", "NO_ERROR") and type(data.is_session_opened) is bool
            else None
        )
    if name == "get_non_activated_coupons_by_series":
        rows = data.not_activated_coupon
        if (
            isinstance(rows, list)
            and len(rows) <= request["page_size"]
            and all(row.number and row.series_name in (None, request["series"]) for row in rows)
        ):
            return "scoped_coupon_list" if rows else "scoped_empty_list"
        return None
    if name == "get_coupon_info":
        return (
            "coupon_number_matches"
            if data.coupon_info and all(c.number == request["number"] for c in data.coupon_info)
            else None
        )
    if name in _DELIVERY_FILTERS:
        groups = data.orders_by_organizations
        if not isinstance(groups, list) or any(
            group.organization_id not in request["organization_ids"] for group in groups
        ):
            return None
        orders = [order for group in groups for order in group.orders]
        if len(orders) > request["rows_count"] or any(
            order.organization_id not in request["organization_ids"] for order in orders
        ):
            return None
        if _delivery_window_problem(data, request):
            return None
        if "phone" in request:
            if not any(row.id == context.get("search_delivery_id") for row in orders):
                return None
            if any(row.order is None or row.order.phone != request["phone"] for row in orders):
                return None
            return "delivery_phone_and_fulfillment_match"
        return "delivery_fulfillment_in_window" if orders else "scoped_empty_list"
    if name == "get_deliveries_by_id":
        rows = data.orders
        return (
            "order_identity_matches"
            if len(rows) == 1
            and rows[0].id in request["order_ids"]
            and rows[0].organization_id == request["organization_id"]
            and rows[0].creation_status == "Success"
            and rows[0].error_info is None
            and rows[0].order is not None
            else None
        )
    if name == "get_reserve_statuses_by_id":
        rows = data.reserves
        if len(rows) != 1:
            return None
        row = rows[0]
        if (
            row.id in request["reserve_ids"]
            and row.organization_id == request["organization_id"]
            and row.creation_status == "Success"
            and row.error_info is None
            and row.reserve is not None
            and isinstance(row.reserve.status, ReserveStatus)
            and row.reserve.table_ids
            and set(row.reserve.table_ids) <= set(context.get("source_section_tables", ()))
        ):
            return "reserve_status_and_tables_match"
        return None
    if name == "get_table_orders_by_id":
        rows = data.orders
        if (
            len(rows) == 1
            and rows[0].id in request["order_ids"]
            and rows[0].organization_id in request["organization_ids"]
            and rows[0].order is not None
            and context.get("table_id") in rows[0].order.table_ids
            and rows[0].order.terminal_group_id == context.get("reserve_terminal_group_id")
        ):
            return "table_order_identity_matches"
        return None
    if name == "get_customer_info":
        return "guest_identity_matches" if data.id == uuid(request["id"]) else None
    if name in {"get_customer_transactions_by_date", "get_customer_transactions_by_revision"}:
        return _confirm_transactions(name, data, request)
    if name == "get_loyalty_counters":
        rows = data.counters
        if isinstance(rows, list) and all(
            row.guest_id in request["guest_ids"] and row.value is not None for row in rows
        ):
            return "guest_counters_match" if rows else "scoped_empty_list"
        return None
    if name == "get_delivery_drafts_by_filter":
        rows = data.drafts
        if len(rows) <= request["limit"] and all(
            row.organization_id in request["organization_ids"] and uuid(row.id) for row in rows
        ):
            return "scoped_draft_list" if rows else "scoped_empty_list"
        return None
    if name == "get_delivery_draft_by_id":
        if data.organization_id != request["organization_id"]:
            return None
        if data.order.id is not None:
            return "draft_identity_matches" if data.order.id == request["order_id"] else None
        if (data.created_at or data.terminal_group_id is not None) and (
            data.created_at,
            data.terminal_group_id,
            data.order,
        ) == context.get("source_draft_metadata"):
            return "draft_content_matches"
        return None
    if name == "calculate_combo_price":
        return (
            "calculated_combo_price"
            if not data.incorrectly_filled_groups
            and type(data.price) in (int, float)
            and math.isfinite(data.price)
            and data.price >= 0
            else None
        )
    if name == "calculate_loyalty_checkin":
        if not data.validation_warnings and (
            data.loyalty_program_results or data.available_payments
        ):
            return "calculation_result_returned"
        return None
    if name == "get_reserve_terminal_groups":
        preferred = context.get("terminal_group_id")
        matches = [
            row
            for group in [*data.terminal_groups, *data.terminal_groups_in_sleep]
            if group.organization_id == context["organization_id"]
            for row in group.items
            if row.id == preferred and row.organization_id == context["organization_id"]
        ]
        return "selected_reserve_terminal" if len(matches) == 1 else None
    if name == "get_restaurant_sections_workload":
        rows = data.reserves
        scoped = context.get("source_section_tables", ())
        if all(row.table_ids and set(row.table_ids) <= set(scoped) for row in rows):
            return "scoped_reserve_list" if rows else "scoped_empty_list"
        return None
    if name == "get_table_orders_by_table":
        rows = data.orders
        if all(
            row.organization_id in request["organization_ids"]
            and row.order is not None
            and row.order.terminal_group_id == context.get("reserve_terminal_group_id")
            and set(row.order.table_ids).intersection(request["table_ids"])
            for row in rows
        ):
            return "scoped_table_orders" if rows else "scoped_empty_list"
        return None
    if name == "get_external_menu_by_id":
        return (
            "selected_menu_returned"
            if str(data.actual_instance.id) == context.get("external_menu_id")
            else None
        )
    if name in APPLICATION_TARGETS:
        raise SafetyError("Unclassified business proof")
    return "registered_provider_check"


class ApplicationBatch:
    profile_name = "amato"
    read_plan = FULL_READ_PLAN
    prove = staticmethod(confirmation)
    missing_reasons = UNCONFIRMED
    suite_name = "applications"
    targets = APPLICATION_TARGETS
    steps = STEPS
    report_limits = {}

    def __init__(self, sdk, output: Path, *, observer=None):
        self.observer = observer
        self.sdk = sdk
        self.output = output
        profile = sdk.profile
        yesterday = datetime.now(timezone.utc) - timedelta(days=1)
        self.values = dict(
            _seed_live_read_context(profile, now=yesterday).view(tuple(READ_SEED_KEYS))
        )
        self.status = {}
        self.rows = []
        self.done = set()
        self.seen = set()

    def save(self, outcome):
        result = {
            "profile": self.profile_name,
            "target": self.suite_name,
            "outcome": outcome,
            "targets": list(self.targets),
            **self.report_limits,
            "results": self.rows,
        }
        tmp = self.output.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.output)
        return result

    def record(self, name, status, reason, http_status=None):
        if name in self.done:
            raise SafetyError("Repeated result")
        self.done.add(name)
        self.status[name] = status
        self.rows.append(
            dict(operation_id=name, status=status, reason=reason, http_status=http_status)
        )
        self.save("running")

    def inputs(self, name, case, view):
        # Dependencies shared by more than one source use the first observed order or guest.
        # The two calculations receive their current price from the scoped external menu.
        dependencies = {
            "get_deliveries_by_id": ("search_deliveries",),
            "get_deliveries_by_delivery_date_and_phone": ("search_deliveries",),
            "get_delivery_history_by_delivery_date_and_phone": ("search_deliveries",),
            "get_customer_info": ("get_organizations",),
            "get_combos_info": ("get_external_menu_by_id",),
            "calculate_combo_price": ("get_combos_info", "get_external_menu_by_id"),
            "calculate_loyalty_checkin": ("search_deliveries", "get_external_menu_by_id"),
            "check_sms_status": ("get_organizations",),
        }.get(name, case.depends_on)
        if any(self.status.get(source) == "received" for source in dependencies):
            return None, "source_response_unconfirmed"
        if name == "get_external_menus" and not self.values.get("profile_external_menu_id"):
            return None, "profile_menu_missing"
        if name == "get_external_menu_by_id" and not self.values.get("external_menu_id"):
            return None, "profile_menu_missing"
        if name == "get_combos_info" and not self.values.get("nomenclature_prices"):
            return None, "no_scoped_product_price"
        if name == "get_reserve_terminal_groups" and not self.values.get("terminal_group_id"):
            return None, "selected_terminal_missing"
        if (
            self.profile_name == "amato"
            and name in _ORDER_GUEST_READS
            and not any(
                self.values.get(key) for key in ("search_delivery_customer_id", "customer_id")
            )
        ):
            return None, "no_verified_guest_on_production"
        # No SMS or write command is created to seed a status request.
        try:
            args = case.build_values(view)
        except NoLiveTarget as missing:
            return None, missing.code.value
        if name == "search_deliveries":
            args = {**args, "rows_count": 5, "sort_direction": "Descending"}
        if name == "get_delivery_drafts_by_filter":
            # A single draft is enough and can predate the last delivery day.
            args = {k: v for k, v in args.items() if k not in {"date_from", "date_to"}}
        if isinstance(args, dict):
            org = uuid(self.values["profile_organization_id"])
            if "organization_id" in args and uuid(args["organization_id"]) != org:
                raise SafetyError("Invalid organization")
            if "organization_ids" in args and [uuid(o) for o in args["organization_ids"]] != [org]:
                raise SafetyError("Invalid organization set")
        return args, None

    def store(self, name, data, case, view):
        values = dict(case.extract(data, view))
        if not set(values) <= set(case.provides):
            raise SafetyError("Undeclared read context")
        if name == "get_reserve_terminal_groups" and values.get(
            "reserve_terminal_group_id"
        ) != self.values.get("terminal_group_id"):
            values = {}
        if name == "get_reserve_restaurant_sections" and values.get("restaurant_section_id"):
            sections = [
                s
                for s in data.restaurant_sections
                if s.id == values["restaurant_section_id"]
                and s.terminal_group_id == self.values.get("reserve_terminal_group_id")
            ]
            if len(sections) != 1:
                values = {}
            else:
                values["source_section_tables"] = tuple(t.id for t in sections[0].tables or [])
        if name == "get_delivery_drafts_by_filter" and values.get("draft_id"):
            selected = next(row for row in data.drafts if row.id == values["draft_id"])
            values["source_draft_metadata"] = (
                selected.created_at,
                selected.terminal_group_id,
                selected.order,
            )
        if name == "get_external_menu_by_id":
            prices = prices_for_organization(
                data.actual_instance,
                self.values["external_menu_id"],
                self.values["organization_id"],
            )
            values["nomenclature_prices"] = prices
            if prices:
                values["product_id"], _, values["product_price"] = prices[0]
        self.values.update(values)

    async def run(self):
        if self.output.exists():
            raise SafetyError("Use a fresh sanitized result path")
        # SafeLiveSession records the operation, requires status 200 and validates
        # the token before the SDK fixture can reach this method.
        if getattr(getattr(self.sdk, "receipt", None), "operations", ()) == ("authenticate_v2",):
            self.record("authenticate_v2", "confirmed", "token_validated_by_session", 200)
        stopped = False
        for name in self.steps:
            if stopped:
                self.record(name, "blocked", "previous_failure")
                continue
            if name in self.seen:
                raise SafetyError("Repeated operation")
            case = self.read_plan.case_for(name)
            view = ContextView({k: self.values[k] for k in case.requires if k in self.values})
            code = None
            try:
                args, missing = self.inputs(name, case, view)
                if missing:
                    self.record(name, "no_target", missing)
                    continue
                request = build_generated_request(case.binding, args)
                self.seen.add(name)
                reply = await self.sdk.call_bound_read(name, case.binding, request)
                if (
                    type(reply) is not GeneratedCallResult
                    or type(reply.status_code) is not int
                    or not 200 <= reply.status_code < 300
                ):
                    raise SafetyError("Unexpected response")
                code = reply.status_code
                if self.observer is not None:
                    await self.observer(name, request, reply.data)
                case.validate_response(reply.data, view)
                reason = self.prove(name, reply.data, args, self.values)
                if reason is None:
                    reason = (
                        _delivery_window_problem(reply.data, args)
                        if name in _DELIVERY_FILTERS
                        else None
                    ) or self.missing_reasons.get(name, "response_does_not_confirm_target")
                    self.record(name, "received", reason, code)
                    if name == "get_organizations":
                        stopped = True
                    continue
                self.store(name, reply.data, case, view)
                self.record(name, "confirmed", reason, code)
            except (ReadAssertionFailure, ReadExtractorFailure):
                self.record(
                    name,
                    "received" if code else "failed",
                    "registered_response_validation_failed",
                    code,
                )
                if name == "get_organizations" or code is None:
                    stopped = True
            except GeneratedCallFailure as error:
                code = (
                    error.status_code
                    if type(error.status_code) is int and 100 <= error.status_code <= 599
                    else None
                )
                self.record(name, "failed", error.code.value, code)
                stopped = True
            except Exception:
                self.record(name, "failed", "guard_or_unexpected_failure", code)
                stopped = True
        return self.save("stopped" if stopped else "completed")


# Searches that supply an order, its guest, drafts, tables and reservations all use the demo.
_ORDER_STEPS = {
    "search_deliveries",
    "get_deliveries_by_id",
    "get_deliveries_by_delivery_date_and_phone",
    "get_delivery_history_by_delivery_date_and_phone",
    "get_reserve_available_organizations",
    "get_reserve_terminal_groups",
    "get_reserve_restaurant_sections",
    "get_restaurant_sections_workload",
    "get_reserve_statuses_by_id",
    "get_table_orders_by_table",
    "get_table_orders_by_id",
    "get_delivery_drafts_by_filter",
    "get_delivery_draft_by_id",
}


_ORDER_GUEST_READS = {
    "get_customer_info",
    "get_customer_transactions_by_date",
    "get_customer_transactions_by_revision",
    "get_loyalty_counters",
    "calculate_loyalty_checkin",
}


class ProductionApplications(ApplicationBatch):
    targets = tuple(name for name in APPLICATION_TARGETS if name not in _ORDER_STEPS)
    steps = tuple(name for name in STEPS if name not in _ORDER_STEPS)


class DemoOrders(ApplicationBatch):
    suite_name = "orders"
    profile_name = "write-server"
    targets = tuple(
        name for name in APPLICATION_TARGETS if name in _ORDER_STEPS | _ORDER_GUEST_READS
    )
    steps = tuple(
        name
        for name in STEPS
        if name
        in _ORDER_STEPS
        | _ORDER_GUEST_READS
        | {
            "get_organizations",
            "get_terminal_groups",
            "get_external_menus",
            "get_external_menu_by_id",
        }
    )
