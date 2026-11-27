"""Find one recent demo order and use only identities proved by that order."""

from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from uuid import UUID

import pytest

from tests.integration.read.cases.deliveries import _regular_customer_id, _target_orders
from tests.integration.read.production_applications import (
    ApplicationBatch,
    _terminal_time,
    uuid,
)
from tests.integration.read.production_profile import (
    demo_read_scope as demo_read_scope,
)
from tests.integration.read.test_production_application_reads import (
    require_reviewed_batch,
    run_reviewed_batch,
)

ORDER_CARD = "get_deliveries_by_id"
PHONE_READS = (
    "get_deliveries_by_delivery_date_and_phone",
    "get_delivery_history_by_delivery_date_and_phone",
)
GUEST_CARD = "get_customer_info"
GUEST_HISTORY = ("get_customer_transactions_by_date", "get_customer_transactions_by_revision")
DELIVERY_TARGETS = (ORDER_CARD, *PHONE_READS, GUEST_CARD, *GUEST_HISTORY)


@dataclass(frozen=True)
class SourceOrder:
    order_id: UUID
    fulfillment_day: date
    phone: str | None
    guest: UUID | None


class WeeklyDeliveries(ApplicationBatch):
    profile_name = "write-server"
    suite_name = "deliveries"
    targets = DELIVERY_TARGETS
    steps = ("get_organizations", "search_deliveries", *targets)
    report_limits = {"search_days": 7, "page_size": 5, "phone_window_days": 1}

    def __init__(self, sdk, output, *, observer=None):
        super().__init__(sdk, output, observer=observer)
        # Use seven completed calendar days as interpreted by the terminal, ending
        # at the same date boundary as the standard one-day production read.
        self.end = datetime.fromisoformat(self.values["window_to_local"])
        self.start = self.end - timedelta(days=self.report_limits["search_days"])
        self.values["window_from_local"] = self.start.isoformat(sep=" ", timespec="milliseconds")
        self.selected: SourceOrder | None = None

    def inputs(self, name, case, view):
        if name in self.targets and self.selected is None:
            reason = (
                "source_response_unconfirmed"
                if self.status.get("search_deliveries") == "received"
                else "dated_order_unavailable"
            )
            return None, reason
        if (
            name in (*PHONE_READS, GUEST_CARD, *GUEST_HISTORY)
            and self.status.get(ORDER_CARD) != "confirmed"
        ):
            return None, "source_response_unconfirmed"
        if name in PHONE_READS and not self.values.get("search_delivery_phone"):
            return None, "selected_delivery_phone_or_day_unavailable"
        if name in (GUEST_CARD, *GUEST_HISTORY) and not self.values.get(
            "search_delivery_customer_id"
        ):
            return None, "confirmed_guest_from_order_unavailable"
        if name in GUEST_HISTORY and self.status.get("get_customer_info") != "confirmed":
            return None, "source_response_unconfirmed"
        if name == "get_customer_transactions_by_revision":
            revision = self.values.get("customer_transaction_revision")
            if (
                self.status.get("get_customer_transactions_by_date") != "confirmed"
                or type(revision) is not int
                or revision < 0
            ):
                return None, "observed_transaction_revision_unavailable"
        return super().inputs(name, case, view)

    def store(self, name, data, case, view):
        if name == "search_deliveries":
            # Keep ID, phone, guest and fulfillment day on the same scoped row.
            org = self.values["organization_id"]
            orders = _target_orders(data, org)
            counts = Counter(row.id for row in orders)
            eligible = []
            for row in orders:
                if (
                    row.organization_id != org
                    or not uuid(row.id)
                    or counts[row.id] != 1
                    or row.creation_status != "Success"
                    or row.error_info
                    or row.order is None
                    or row.order.is_deleted is True
                ):
                    continue
                due = _terminal_time(row.order.complete_before)
                if due is None or not self.start <= due < self.end:
                    continue
                phone = row.order.phone
                if (
                    type(phone) is not str
                    or not phone.startswith("+")
                    or not 8 <= len(phone) <= 40
                ):
                    phone = None
                guest = uuid(_regular_customer_id(row.order.customer))
                eligible.append(SourceOrder(row.id, due.date(), phone, guest))
            if eligible:
                self.selected = max(
                    eligible, key=lambda item: (item.phone is not None, item.guest is not None)
                )
                self.values["search_delivery_id"] = self.selected.order_id
            return
        if name == "get_deliveries_by_id":
            selected = self.selected
            if selected is None:
                return
            day = selected.fulfillment_day
            (row,) = data.orders
            due = _terminal_time(row.order.complete_before)
            if (
                row.id != selected.order_id
                or due is None
                or due.date() != day
                or row.order.is_deleted is True
            ):
                return
            midnight = datetime.combine(day, time())
            self.values.update(
                window_from_local=midnight.isoformat(sep=" ", timespec="milliseconds"),
                window_to_local=(midnight + timedelta(days=1)).isoformat(
                    sep=" ", timespec="milliseconds"
                ),
                # These date-only UTC bounds are inclusive for the loyalty history.
                # The calendar date does not tie a guest transaction to this specific order.
                period_from_yyyy_mm_dd=day.isoformat(),
                period_to_yyyy_mm_dd=day.isoformat(),
            )
            if selected.phone is not None and row.order.phone == selected.phone:
                self.values["search_delivery_phone"] = selected.phone
            if (
                selected.guest is not None
                and _regular_customer_id(row.order.customer) == selected.guest
            ):
                self.values["search_delivery_customer_id"] = selected.guest
            return
        super().store(name, data, case, view)


@pytest.fixture(scope="session", autouse=True)
def production_delivery_plan(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, WeeklyDeliveries)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
# Preserve the original pytest node ID for callers with saved commands.
async def test_read_production_deliveries(live_sdk, demo_read_scope, pytestconfig):
    await run_reviewed_batch(WeeklyDeliveries, live_sdk, demo_read_scope, pytestconfig)
