"""Read delivery, draft, table-order and reservation data on the configured demo."""

import pytest

from tests.integration.read.production_applications import DemoOrders
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_production_application_reads import (
    require_reviewed_batch,
    run_reviewed_batch,
)


@pytest.fixture(scope="session", autouse=True)
def demo_order_plan(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, DemoOrders)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_demo_order_reads(live_sdk, demo_read_scope, pytestconfig):
    await run_reviewed_batch(DemoOrders, live_sdk, demo_read_scope, pytestconfig)
