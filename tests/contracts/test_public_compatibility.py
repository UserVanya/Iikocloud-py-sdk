"""Public calls through the generated serializer, HTTP transport and response models."""

from __future__ import annotations

import json
from uuid import UUID

import httpx
import pytest

import iikocloud_client as sdk
from iikocloud_client.api.authorization_api import AuthorizationApi
from iikocloud_client.api.menu_api import MenuApi
from iikocloud_client.api.nomenclature_nomenclature_category_api import (
    NomenclatureNomenclatureCategoryApi,
)
from iikocloud_client.exceptions import ApiException
from iikocloud_client.models.nomenclature_response import NomenclatureResponse
from iikocloud_client.models.size import Size

TEST_ID = UUID(int=1)


@pytest.mark.asyncio
@pytest.mark.parametrize("suffix", ["", "_with_http_info", "_without_preload_content"])
@pytest.mark.parametrize("legacy", ["authenticate", "get_nomenclature"])
async def test_removed_operations_warn_and_forward_the_original_http_result(
    legacy: str, suffix: str
) -> None:
    def gone(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        if legacy == "authenticate":
            assert request.url.path == "/api/1/access_token"
            assert body == {"apiLogin": "offline-fixture"}
        else:
            assert request.url.path == "/api/1/nomenclature"
            assert body == {"organizationId": str(TEST_ID), "startRevision": 19}
        return httpx.Response(410, headers={"x-case": "gone"}, text="Retired")

    async with sdk.ApiClient(sdk.Configuration(host="https://fixture.invalid")) as client:
        client.rest_client.pool_manager = httpx.AsyncClient(transport=httpx.MockTransport(gone))
        if legacy == "authenticate":
            call = getattr(AuthorizationApi(client), legacy + suffix)
            args = {
                "get_access_token_request": sdk.GetAccessTokenRequest(api_login="offline-fixture")
            }
        else:
            call = getattr(MenuApi(client), legacy + suffix)
            args = {
                "nomenclature_request": sdk.NomenclatureRequest(
                    organization_id=TEST_ID, start_revision=19
                )
            }
        with pytest.warns(DeprecationWarning, match="deprecated") as emitted:
            if suffix == "_without_preload_content":
                raw = await call(**args)
                assert raw.status_code == 410 and await raw.aread() == b"Retired"
            else:
                with pytest.raises(ApiException) as failure:
                    await call(**args)
                assert failure.value.status == 410
                assert failure.value.headers["x-case"] == "gone"
        assert len(emitted) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("verb", ["create", "delete", "list", "restore", "update"])
async def test_category_call_keeps_its_operation_and_uses_the_new_address(verb: str) -> None:
    requests = {
        "create": {"name": "Fixture"},
        "delete": {"id": str(TEST_ID)},
        "list": {"includeDeleted": True},
        "restore": {"id": str(TEST_ID)},
        "update": {"id": str(TEST_ID), "name": "Fixture"},
    }
    response = {"items": [], "totalCount": 0} if verb == "list" else {"id": str(TEST_ID)}

    def category(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == f"/api/nomenclature/v1/category/{verb}"
        assert json.loads(request.content) == requests[verb]
        return httpx.Response(201 if verb == "create" else 200, json=response)

    async with sdk.ApiClient(sdk.Configuration(host="https://fixture.invalid")) as client:
        client.rest_client.pool_manager = httpx.AsyncClient(
            transport=httpx.MockTransport(category)
        )
        method = (
            "list_nomenclature_product_categories"
            if verb == "list"
            else (f"{verb}_nomenclature_product_category")
        )
        call = getattr(NomenclatureNomenclatureCategoryApi(client), method)
        model = getattr(sdk, f"NomenclatureCategory{verb.title()}Request")
        result = await call(**{f"nomenclature_category_{verb}_request": model(**requests[verb])})
        assert json.loads(result.to_json()) == response


def test_legacy_menu_imports_nested_models_and_serializes_its_real_revision() -> None:
    payload = {
        "correlationId": str(TEST_ID),
        "groups": [],
        "productCategories": [],
        "products": [],
        "revision": 17,
        "sizes": [{"id": str(TEST_ID), "name": "Regular"}],
    }
    menu = NomenclatureResponse.model_validate(payload)
    assert menu.revision == 17
    assert isinstance(menu.sizes[0], Size)
    assert sdk.Size is Size and sdk.NomenclatureResponse is NomenclatureResponse
    assert json.loads(menu.to_json()) == payload
