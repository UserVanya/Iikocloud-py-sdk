"""Test the server timeout at the boundary between the public SDK and HTTPX."""

from uuid import UUID

import httpx
import pytest
from pydantic import ValidationError

from iikocloud_client import ApiClient, Configuration, OrganizationsApi


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("arguments", "expected_header"),
    [({"timeout": 7}, "7"), ({"timeout": 0}, "0"), ({}, None), ({"timeout": None}, None)],
)
async def test_server_timeout_header_is_independent_of_httpx_timeout(
    arguments: dict[str, int | None], expected_header: str | None
) -> None:
    def organizations(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("Timeout") == expected_header
        assert request.headers["X-Text"] == "007"
        assert request.headers["X-Bytes"] == "009"
        assert request.extensions["timeout"]["connect"] == 1.25
        assert request.extensions["timeout"]["read"] == 3.5
        return httpx.Response(200, json={"correlationId": str(UUID(int=1)), "organizations": []})

    async with ApiClient(Configuration(host="https://fixture.invalid")) as client:
        client.rest_client.pool_manager = httpx.AsyncClient(
            transport=httpx.MockTransport(organizations)
        )
        result = await OrganizationsApi(client).get_organizations(
            **arguments,
            _headers={"X-Text": "007", "X-Bytes": b"009"},
            _request_timeout=(1.25, 3.5),
        )
        assert result.organizations == []


@pytest.mark.asyncio
@pytest.mark.parametrize("invalid_timeout", ["7", 7.5, True])
async def test_server_timeout_requires_an_integer(invalid_timeout: object) -> None:
    def unexpected_request(request: httpx.Request) -> httpx.Response:
        pytest.fail("An invalid timeout reached the transport")

    async with ApiClient(Configuration(host="https://fixture.invalid")) as client:
        client.rest_client.pool_manager = httpx.AsyncClient(
            transport=httpx.MockTransport(unexpected_request)
        )
        with pytest.raises(ValidationError) as error:
            await OrganizationsApi(client).get_organizations(timeout=invalid_timeout)
        assert error.value.errors()[0]["loc"] == ("timeout",)
