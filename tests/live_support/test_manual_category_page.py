import json
from dataclasses import replace
from datetime import datetime, timezone
from uuid import UUID

import httpx
import pytest

from iikocloud_client import ApiClient, Configuration
from tests.live_support.test_generated_adapter import StubGuard, StubState, _profile
from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedLiveSdk
from tools.openapi_pipeline.live.lock import LiveProcessLock
from tools.openapi_pipeline.live.receipt import LiveReceipt
from tools.openapi_pipeline.live.session import LiveOperation

OP = "list_nomenclature_product_categories"
PATH = "/api/nomenclature/v1/category/list"
NOW = int(datetime(2026, 11, 26, 22, 15, tzinfo=timezone.utc).timestamp())
RUN = "20261126T221500Z-aabbccdd"


def setup_grant(tmp_path, monkeypatch):
    from tools.openapi_pipeline.live import category_approval as gate

    root = tmp_path / "Iikocloud-py-sdk"
    state_dir = root / ".state"
    state_dir.mkdir(mode=0o700, parents=True)
    org = str(UUID(int=31))
    profile = replace(
        _profile(),
        name="write-server",
        base_url="https://api-ru.iiko.services",
        organization_id=org,
        allowed_organization_ids=(org,),
        auth_version="v2",
    )
    canonical = {
        "api_key": profile.api_login,
        "organization_id": org,
        "app_id": None,
        "client_secret": None,
    }
    opts = {"window": gate.CategoryPageWindow("20261127", NOW + 1500), "canonical_demo": canonical}
    approval = dict(
        profile="write-server",
        operation=OP,
        method="POST",
        path=PATH,
        body={"limit": 1, "offset": 0, "includeDeleted": False},
        max_requests=1,
        confirmed_at=NOW - 30,
        expires_at=NOW + 60,
    )
    grant_file = state_dir / "category-page-20261127.approved.json"
    grant_file.write_text(json.dumps(approval))
    grant_file.chmod(0o600)
    monkeypatch.setattr(gate, "time", lambda: NOW)
    return gate, profile, LiveProcessLock(state_dir / "live.lock"), grant_file, approval, opts


@pytest.mark.parametrize(
    "kind",
    [
        "valid",
        "expired",
        "too_long",
        "future",
        "wrong_body",
        "wrong_method",
        "wrong_count",
        "wrong_login",
        "open_permissions",
    ],
)
def test_grant_is_one_time_profile_bound_and_bounded(tmp_path, monkeypatch, kind):
    gate, profile, lock, source, value, opts = setup_grant(tmp_path, monkeypatch)
    if kind == "expired":
        value["expires_at"] = NOW
    if kind == "too_long":
        value["confirmed_at"] = NOW - 1800
    if kind == "future":
        value["confirmed_at"] = NOW + 1
    if kind == "wrong_body":
        value["body"]["offset"] = False
    if kind == "wrong_method":
        value["method"] = "GET"
    if kind == "wrong_count":
        value["max_requests"] = True
    if kind == "wrong_login":
        profile = replace(profile, api_login="other-fixture")
    if kind == "open_permissions":
        source.chmod(0o644)
    source.write_text(json.dumps(value))
    with lock:
        if kind != "valid":
            with pytest.raises(SafetyError):
                gate.CategoryPageApproval.consume(lock, profile, RUN, **opts)
            assert not (source.parent / "category-page-20261127.spent").exists()
            return
        grant = gate.CategoryPageApproval.consume(lock, profile, RUN, **opts)
        assert (source.parent / "category-page-20261127.spent").is_file()
        with pytest.raises(SafetyError):
            gate.CategoryPageApproval.consume(lock, profile, RUN, **opts)
        grant.check(profile, lock, RUN)
    with lock, pytest.raises(SafetyError):
        grant.check(profile, lock, RUN)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "kind",
    [
        "one",
        "empty",
        "429",
        "403",
        "stale_wait",
        "bad_id",
        "extra_item",
        "wrong_kind",
        "wrong_auth_history",
        "missing_canary",
    ],
)
async def test_category_uses_guard_and_fixed_body(tmp_path, monkeypatch, kind):
    gate, profile, lock, _, _, opts = setup_grant(tmp_path, monkeypatch)
    events = []

    def receive(request):
        assert request.method == "POST" and request.url.path == PATH
        assert json.loads(request.content) == {"includeDeleted": False, "limit": 1, "offset": 0}
        assert request.extensions["timeout"]["read"] == 30.0
        events.append("sent")
        if kind in {"429", "403"}:
            return httpx.Response(int(kind), json={})
        item = {"id": str(UUID(int=1)), "name": "synthetic only"}
        items = [] if kind == "empty" else [item]
        if kind == "bad_id":
            item["id"] = str(UUID(int=0))
        if kind == "extra_item":
            items.append(item)
        return httpx.Response(
            200, json={"items": items, "totalCount": len(items), "limit": 1, "offset": 0}
        )

    state = StubState()

    class Guard(StubGuard):
        async def acquire(self, operation_id):
            await super().acquire(operation_id)
            if kind == "stale_wait":
                monkeypatch.setattr(gate, "time", lambda: NOW + 61)

    guard = Guard(state)
    guard.process_lock = lock
    receipt = LiveReceipt(
        run_id=RUN,
        profile_fingerprint=profile.fingerprint,
        effective_schema_sha256="a" * 64,
        generated_tree_sha256="b" * 64,
        operations=(
            ("authenticate_v2",)
            if kind == "missing_canary"
            else (
                "authenticate" if kind == "wrong_auth_history" else "authenticate_v2",
                "get_organizations",
            )
        ),
        had_429=False,
        completed=False,
    )
    with lock:
        permit = gate.CategoryPageApproval.consume(lock, profile, RUN, **opts)
        async with ApiClient(Configuration(host="https://example.invalid")) as client:
            client.rest_client.pool_manager = httpx.AsyncClient(
                transport=httpx.MockTransport(receive)
            )
            sdk = GeneratedLiveSdk(
                client,
                profile,
                guard,
                state,
                {
                    OP: LiveOperation(
                        "read" if kind == "wrong_kind" else "manual_read", None, "POST", PATH
                    )
                },
                receipt=receipt,
                receipt_path=tmp_path / "receipt.json",
            )
            if kind in {"one", "empty"}:
                result = await sdk.read_manual_category_page(permit)
                assert (result.status_code, result.data) == (
                    200,
                    (len(events) if kind == "one" else 0, int(kind == "one")),
                )
                with pytest.raises(SafetyError):
                    await sdk.read_manual_category_page(permit)
            else:
                with pytest.raises((SafetyError, GeneratedCallFailure)) as error:
                    await sdk.read_manual_category_page(permit)
                if kind in {"429", "403"}:
                    assert error.value.status_code == int(kind)
            assert len(events) == int(
                kind not in {"stale_wait", "wrong_kind", "wrong_auth_history", "missing_canary"}
            )
            assert guard.acquired == (
                [] if kind in {"wrong_kind", "wrong_auth_history", "missing_canary"} else [OP]
            )
            if kind == "429":
                assert state.circuit_open and state.statuses[-1][2] == 429
            if kind == "stale_wait":
                assert isinstance(error.value, gate.CategoryPageDenied)
            if kind in {"bad_id", "extra_item"}:
                with pytest.raises(SafetyError, match="unusable"):
                    await sdk.read_manual_category_page(permit)
