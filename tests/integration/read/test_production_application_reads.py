"""Exercise application reads that lacked matching data on the write demo."""

from pathlib import Path
from tempfile import mkdtemp

import pytest

from tests.integration.read.production_applications import (
    ProductionApplications,
)
from tests.integration.read.production_profile import (
    production_read_scope as production_read_scope,
)
from tools.openapi_pipeline.paths import RepoPaths


def require_reviewed_batch(preflight, batch):
    """Check each single-call budget under the existing profile lock before authentication."""
    if len(set(batch.steps)) != len(batch.steps) or not set(batch.targets) <= set(batch.steps):
        pytest.fail("Invalid production application read plan", pytrace=False)
    for operation in batch.steps:
        budget = preflight.catalog.operation_budget(operation)
        if (
            preflight.operation_contract[operation].kind != "read"
            or budget.max_calls_per_run != 1
            or budget.safe_interval_seconds < 30
        ):
            pytest.fail("Unverified production application read", pytrace=False)


async def run_reviewed_batch(batch, live_sdk, production_read_scope, pytestconfig):
    if (
        live_sdk.profile is not production_read_scope
        or live_sdk.profile.name != batch.profile_name
    ):
        pytest.fail("Production read profile mismatch", pytrace=False)
    output_group = "demo-read" if batch.profile_name == "write-server" else "production-read"
    base = RepoPaths.discover().root / "build/method-verification" / output_group
    base.mkdir(exist_ok=True, parents=True)
    output = Path(mkdtemp(prefix=f"{batch.suite_name}-", dir=base)) / "summary.json"
    factory = getattr(pytestconfig, "_iiko_production_read_observer", None)
    replay_methods = factory is not None and getattr(batch, "replay_public_methods", False)
    if replay_methods:
        # Use the guarded SDK route as the independent wire expectation.
        routes = {
            name: (
                live_sdk.operation_contract[name].method,
                live_sdk.operation_contract[name].path,
            )
            for name in batch.targets
        }
        observer = factory(output.parent, routes=routes)
    else:
        observer = factory(output.parent) if factory is not None else None
    report = await batch(live_sdk, output, observer=observer).run()
    if report["outcome"] != "completed":
        pytest.fail(
            "Production application read stopped. See the sanitized results.", pytrace=False
        )

    if replay_methods and any(observer.results.get(name) != "matched" for name in batch.targets):
        pytest.fail(
            "Manager methods differ from the SDK exchange. See manager-methods.json.",
            pytrace=False,
        )


@pytest.fixture(scope="session", autouse=True)
def application_read_plan(production_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, ProductionApplications)


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_production_application_reads(live_sdk, production_read_scope, pytestconfig):
    await run_reviewed_batch(ProductionApplications, live_sdk, production_read_scope, pytestconfig)
