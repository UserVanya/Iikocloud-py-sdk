"""Offline checks for a catalog match before another demo pickup."""

import json
from stat import S_IMODE
from types import SimpleNamespace
from uuid import UUID

import pytest

from iikocloud_client import (
    ExternalMenuComboItem,
    ExternalMenuResponse,
    GetOrganizationsResponse,
    NomenclatureResponse,
    OrderItemType,
)
from tests.integration.read.cases import FULL_READ_PLAN
from tests.integration.read.test_demo_pickup_menu_candidates import (
    test_demo_pickup_menu_candidates as run_check,
)
from tools.openapi_pipeline.live.generated import GeneratedCallFailure
from tools.openapi_pipeline.live.read_case import ReadFailureCode

ORG, OTHER, PREVIOUS, GOOD, SIZE, WRONG = (UUID(int=i) for i in range(1, 7))
MENU = "17"
OPERATIONS = ("get_organizations", "get_nomenclature", "get_external_menu_by_id")


def product(key, *, size=SIZE, included=True, price=90, **changes):
    attrs = dict(
        id=key,
        type="Dish",
        order_item_type=OrderItemType.PRODUCT,
        is_deleted=False,
        can_set_open_price=False,
        use_balance_for_sell=False,
        modifiers=[],
        group_modifiers=[],
        size_prices=[
            SimpleNamespace(
                size_id=size,
                price=SimpleNamespace(current_price=price, is_included_in_menu=included),
            )
        ],
    )
    return SimpleNamespace(**(attrs | changes))


def item(key, *, size=SIZE, price=90, org=ORG, modifiers=(), **changes):
    price_row = SimpleNamespace(organization_id=None, organizations=[str(org)], price=price)
    size_row = SimpleNamespace(
        id=str(size) if size else None,
        is_hidden=False,
        item_modifier_groups=list(modifiers),
        prices=[price_row],
    )
    attrs = dict(
        id=str(key),
        type="DISH",
        order_item_type="Product",
        name="Published example",
        is_hidden=False,
        use_balance_for_sell=False,
        can_set_open_price=False,
        item_sizes=[size_row],
    )
    return SimpleNamespace(actual_instance=SimpleNamespace(**(attrs | changes)))


class FakeSdk:
    def __init__(
        self,
        products=(),
        items=(),
        *,
        failure=None,
        failure_operation="get_nomenclature",
        org=ORG,
        menu_id=MENU,
    ):
        self.profile = SimpleNamespace(
            name="write-server",
            organization_id=str(ORG),
            write_product_id=str(PREVIOUS),
            external_menu_id=MENU,
        )
        self.receipt = SimpleNamespace(run_id="synthetic")
        self.org = org
        self.products = products
        group = SimpleNamespace(is_hidden=False, items=items)
        self.menu = SimpleNamespace(id=int(menu_id), item_groups=[group])
        self.failure = failure
        self.failure_operation = failure_operation
        self.calls = []

    async def call_bound_read(self, name, binding, request):
        assert name == OPERATIONS[len(self.calls)]
        self.calls.append(name)
        assert binding is FULL_READ_PLAN.case_for(name).binding
        wire = json.loads(request.to_json())
        if name == "get_organizations":
            assert wire == dict(
                organizationIds=[str(ORG)], includeDisabled=False, returnAdditionalInfo=False
            )
            data = GetOrganizationsResponse.model_construct(
                organizations=[SimpleNamespace(id=self.org)]
            )
        elif name == "get_nomenclature":
            assert wire == dict(organizationId=str(ORG), startRevision=0)
            data = NomenclatureResponse.model_construct(products=list(self.products))
        else:
            assert wire == dict(organizationIds=[str(ORG)], externalMenuId=MENU, asyncMode=False)
            data = ExternalMenuResponse.model_construct(actual_instance=self.menu)
        if self.failure and name == self.failure_operation:
            raise self.failure
        return SimpleNamespace(data=data, status_code=200)


@pytest.fixture
def paths(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "pyproject.toml").touch()
    report = tmp_path / "build/method-verification/demo-read/pickup-menu-synthetic/summary.json"
    return report, tmp_path / ".state/pickup-menu-choices/synthetic.json"


@pytest.mark.asyncio
async def test_join_keeps_only_an_unambiguous_current_price_and_private_example(paths):
    pinned = product(PREVIOUS, included=False)
    products = [pinned, product(GOOD)]
    items = [item(PREVIOUS), item(GOOD)]
    cases = [
        ({}, {"org": OTHER}),
        ({}, {"size": WRONG}),
        ({}, {"size": None}),
        ({"size": None}, {}),
        ({"price": 80}, {}),
        ({"price": 0}, {"price": 0}),
        ({"is_deleted": True}, {}),
        ({"type": "Modifier"}, {}),
        ({"order_item_type": OrderItemType.COMPOUND}, {}),
        ({"use_balance_for_sell": True}, {}),
        ({"modifiers": [object()]}, {}),
        ({"group_modifiers": [object()]}, {}),
        ({}, {"modifiers": [object()]}),
        ({}, {"use_balance_for_sell": True}),
        ({}, {"is_hidden": True}),
        ({}, {"type": "GOODS"}),
    ]
    for index, (catalog, external) in enumerate(cases, start=20):
        key = UUID(int=index)
        products.append(product(key, **catalog))
        items.append(item(key, **external))
    duplicate = UUID(int=100)
    conflict = product(duplicate)
    conflict.size_prices += product(duplicate, included=False).size_prices
    products.append(conflict)
    items.append(item(duplicate))
    sdk = FakeSdk(products, items)
    await run_check(sdk, sdk.profile)
    summary, example = paths
    text = summary.read_text()
    report = json.loads(text)
    assert len(sdk.calls) == 3 and report["order_table_checked"] is False
    assert report["alternative_products"] == report["alternative_sizes"] == 1
    assert report["configured_product"]["nomenclature_rows"] == 1
    assert report["configured_product"]["external_item_present"] is True
    assert report["configured_product"]["positive_scoped_external_sizes"] == 1
    assert report["configured_product"]["included_catalog_sizes"] == 0
    assert report["configured_product"]["matching_current_price_sizes"] == 0
    assert report["example_saved"] is True
    assert all(
        str(value) not in text for value in (ORG, PREVIOUS, GOOD, SIZE, "Published example")
    )
    assert S_IMODE(example.stat().st_mode) == 0o600
    assert json.loads(example.read_text()) == {
        "product_id": str(GOOD),
        "size_id": str(SIZE),
        "published_name": "Published example",
        "price": 90,
    }


@pytest.mark.asyncio
async def test_v4_combo_with_a_product_id_cannot_name_or_hide_a_candidate(paths):
    combo = ExternalMenuComboItem.model_construct(id=str(PREVIOUS), type="COMBO", sizes=[])
    sdk = FakeSdk([product(GOOD)], [SimpleNamespace(actual_instance=combo), item(GOOD)])
    await run_check(sdk, sdk.profile)
    summary, _ = paths
    report = json.loads(summary.read_text())
    assert not report["configured_product"]["external_item_present"]
    assert report["alternative_products"] == 1


@pytest.mark.asyncio
async def test_configured_product_is_never_an_alternative_and_null_size_matches_only_itself(paths):
    sdk = FakeSdk([product(PREVIOUS, size=None)], [item(PREVIOUS, size=None)])
    await run_check(sdk, sdk.profile)
    summary, example = paths
    report = json.loads(summary.read_text())
    assert report["configured_product"]["qualifying_sizes"] == 1
    assert report["alternative_products"] == 0 and not example.exists()


@pytest.mark.asyncio
async def test_documented_legacy_catalog_gone_is_skipped_after_recording_http_410(paths):
    failure = GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 410, {"message": "private-error"})
    sdk = FakeSdk(failure=failure)
    with pytest.raises(pytest.skip.Exception, match="legacy_catalog_gone"):
        await run_check(sdk, sdk.profile)
    summary, example = paths
    text = summary.read_text()
    report = json.loads(text)
    assert sdk.calls == list(OPERATIONS[:2]) and not example.exists()
    assert report["outcome"] == "legacy_catalog_gone" and report["http_status"] == 410
    assert report["failed_operation"] == "get_nomenclature" and report["organization_confirmed"]
    assert not report["nomenclature_confirmed"] and not report["external_menu_confirmed"]
    assert "alternative_products" not in report and "private-error" not in text


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,operation",
    [(404, "get_nomenclature"), (429, "get_nomenclature"), (410, "get_external_menu_by_id")],
)
async def test_other_http_failures_stop_at_the_failed_operation_without_counts_or_body(
    paths, status, operation
):
    failure = GeneratedCallFailure(
        ReadFailureCode.HTTP_ERROR, status, {"message": "private-error"}
    )
    sdk = FakeSdk(failure=failure, failure_operation=operation)
    with pytest.raises(GeneratedCallFailure) as raised:
        await run_check(sdk, sdk.profile)
    assert raised.value is failure and sdk.calls == list(
        OPERATIONS[: OPERATIONS.index(operation) + 1]
    )
    summary, example = paths
    text = summary.read_text()
    report = json.loads(text)
    assert report["outcome"] == "failed" and report["organization_confirmed"]
    assert report["failed_operation"] == operation
    assert report["http_status"] == status and "alternative_products" not in report
    assert "private-error" not in text and not example.exists()
