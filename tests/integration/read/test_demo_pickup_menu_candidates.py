"""Compare the demo organization's current catalog prices with its published menu."""

from collections import defaultdict
from functools import partial

import pytest

from iikocloud_client import (
    ExternalMenuResponse,
    GetOrganizationsRequest,
    GetOrganizationsResponse,
    MenuRequest,
    NomenclatureRequest,
    NomenclatureResponse,
    OrderItemType,
)
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.production_applications import prices_for_organization, uuid
from tests.integration.read.production_profile import demo_read_scope as demo_read_scope
from tests.integration.read.test_production_application_reads import require_reviewed_batch
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.io import write_json_atomic
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.lock import ensure_private_directory
from tools.openapi_pipeline.live.read_case import ReadFailureCode
from tools.openapi_pipeline.paths import RepoPaths


class DemoPickupMenuPlan:
    targets = ("get_nomenclature", "get_external_menu_by_id")
    steps = ("get_organizations", *targets)


@pytest.fixture(scope="session", autouse=True)
def demo_pickup_menu_budget(demo_read_scope, _live_environment):
    require_reviewed_batch(_live_environment.preflight, DemoPickupMenuPlan)


def _external_sizes(menu, configured):
    """Keep visible size descriptors, including duplicates that cannot name a unique choice."""
    sizes = defaultdict(list)
    configured_present = False
    groups = getattr(menu, "item_groups", None)
    if groups is None:
        groups = menu.item_categories
    for group in groups:
        for wrapper in group.items:
            item = getattr(wrapper, "actual_instance", wrapper)
            if getattr(item, "item_sizes", None) is None:
                continue
            key = uuid(getattr(item, "item_id", getattr(item, "id", None)))
            configured_present |= key == configured
            if not key or group.is_hidden is not False or item.is_hidden is not False:
                continue
            for size in item.item_sizes:
                raw = getattr(size, "size_id", getattr(size, "id", None))
                size_id = uuid(raw)
                if size.is_hidden is False and (raw is None or size_id is not None):
                    sizes[key, size_id].append((item, size))
    return configured_present, sizes


def _simple_catalog_dish(product):
    return (
        (product.type or "").casefold() == "dish"
        and product.order_item_type is OrderItemType.PRODUCT
        and product.is_deleted is False
        and product.can_set_open_price is False
        and product.use_balance_for_sell is False
        and not product.modifiers
        and not product.group_modifiers
    )


def _published_name(matches):
    if len(matches) != 1:
        return None
    item, size = matches[0]
    if (
        item.type == "DISH"
        and item.order_item_type == "Product"
        and item.can_set_open_price is False
        and item.use_balance_for_sell is False
        and size.item_modifier_groups == []
        and isinstance(item.name, str)
    ):
        return item.name.strip() or None
    return None


def _compare(catalog, menu, menu_id, org, configured):
    scoped = {
        (key, size): price
        for key, size, price in prices_for_organization(menu, menu_id, org)
        if price > 0
    }
    present, descriptors = _external_sizes(menu, configured)
    products = defaultdict(list)
    for row in catalog.products:
        products[row.id].append(row)
    previous = products.get(configured, [])
    pinned = {
        "nomenclature_rows": len(previous),
        "is_deleted": previous[0].is_deleted if len(previous) == 1 else None,
        "simple_catalog_dish": _simple_catalog_dish(previous[0]) if len(previous) == 1 else None,
        "external_item_present": present,
        "positive_scoped_external_sizes": sum(key == configured for key, _ in scoped),
        "included_catalog_sizes": 0,
        "matching_current_price_sizes": 0,
        "qualifying_sizes": 0,
    }
    alternatives = set()
    alternative_sizes = 0
    example = None
    for key, rows in products.items():
        if len(rows) != 1:
            continue
        product = rows[0]
        by_size = defaultdict(list)
        for row in product.size_prices or ():
            by_size[row.size_id].append(row.price)
        for size_id, prices in by_size.items():
            if len(prices) != 1 or prices[0].is_included_in_menu is not True:
                continue
            if key == configured:
                pinned["included_catalog_sizes"] += 1
            price = scoped.get((key, size_id))
            if price is None or price != prices[0].current_price:
                continue
            if key == configured:
                pinned["matching_current_price_sizes"] += 1
            if not _simple_catalog_dish(product):
                continue
            name = _published_name(descriptors[key, size_id])
            if not name:
                continue
            if key == configured:
                pinned["qualifying_sizes"] += 1
                continue
            alternatives.add(key)
            alternative_sizes += 1
            if example is None:
                example = {
                    "product_id": str(key),
                    "size_id": str(size_id) if size_id else None,
                    "published_name": name,
                    "price": price,
                }
    return {
        "configured_product": pinned,
        "alternative_products": len(alternatives),
        "alternative_sizes": alternative_sizes,
    }, example


@pytest.mark.live_read_smoke
@pytest.mark.asyncio(loop_scope="session")
async def test_demo_pickup_menu_candidates(live_sdk, demo_read_scope):
    if live_sdk.profile is not demo_read_scope or demo_read_scope.name != "write-server":
        raise SafetyError("The pickup catalog check requires the configured demo profile")
    org = uuid(demo_read_scope.organization_id)
    configured = uuid(demo_read_scope.write_product_id)
    menu_id = demo_read_scope.external_menu_id
    if not (org and configured and menu_id):
        raise SafetyError("Incomplete demo pickup catalog scope")
    root = RepoPaths.discover().root
    run_id = live_sdk.receipt.run_id
    destination = root / "build/method-verification/demo-read" / f"pickup-menu-{run_id}"
    destination.mkdir(parents=True, exist_ok=False)
    save = partial(write_json_atomic, destination / "summary.json")
    report = {
        "outcome": "running",
        "organization_confirmed": False,
        "nomenclature_confirmed": False,
        "external_menu_confirmed": False,
        "order_table_checked": False,
    }
    save(report)

    async def read(operation, request, expected):
        try:
            reply = await live_sdk.call_bound_read(
                operation, FULL_READ_PLAN.case_for(operation).binding, request
            )
        except SafetyError as error:
            status = getattr(error, "status_code", None)
            legacy_gone = (
                operation == "get_nomenclature"
                and isinstance(error, GeneratedCallFailure)
                and error.code is ReadFailureCode.HTTP_ERROR
                and status == 410
            )
            report.update(
                outcome="legacy_catalog_gone" if legacy_gone else "failed",
                failed_operation=operation,
                http_status=status if type(status) is int and 100 <= status <= 599 else None,
            )
            save(report)
            if legacy_gone:
                pytest.skip("legacy_catalog_gone")
            raise
        if reply.status_code != 200 or type(reply.data) is not expected:
            report.update(
                outcome="unexpected_response",
                failed_operation=operation,
                http_status=reply.status_code,
            )
            save(report)
            pytest.fail("Unexpected pickup catalog response", pytrace=False)
        return reply.data

    organizations = await read(
        "get_organizations",
        GetOrganizationsRequest(
            organizationIds=[org], includeDisabled=False, returnAdditionalInfo=False
        ),
        GetOrganizationsResponse,
    )
    if [row.id for row in organizations.organizations] != [org]:
        save({**report, "outcome": "organization_mismatch"})
        pytest.fail("The organization check did not match the demo profile", pytrace=False)
    report["organization_confirmed"] = True
    catalog = await read(
        "get_nomenclature",
        NomenclatureRequest(organizationId=org, startRevision=0),
        NomenclatureResponse,
    )
    report["nomenclature_confirmed"] = True
    envelope = await read(
        "get_external_menu_by_id",
        MenuRequest(asyncMode=False, externalMenuId=menu_id, organizationIds=[org]),
        ExternalMenuResponse,
    )
    menu = envelope.actual_instance
    if menu is None or str(menu.id) != menu_id:
        save({**report, "outcome": "menu_mismatch"})
        pytest.fail("The external menu did not match the demo profile", pytrace=False)
    report["external_menu_confirmed"] = True
    counts, example = _compare(catalog, menu, menu_id, org, configured)
    if example:
        path = root / ".state/pickup-menu-choices" / f"{run_id}.json"
        ensure_private_directory(path.parent)
        if path.exists():
            raise SafetyError("A fresh private pickup menu choice path is required")
        write_json_atomic(path, example, mode=0o600)
    save({**report, **counts, "outcome": "completed", "example_saved": example is not None})
