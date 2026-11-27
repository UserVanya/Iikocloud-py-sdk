"""Offline regression coverage for read-only operation of the production checks."""

from datetime import date
from types import SimpleNamespace
from uuid import UUID

import pytest

from tools.openapi_pipeline.errors import SafetyError


def test_previous_window_selects_only_empty_lists_from_a_completed_run():
    from tests.integration.read.test_production_document_reads import previous_empty_window

    empty_list = "list_inventory_disassemble_documents"
    empty_card = "get_inventory_disassemble_document"
    nonempty_list = "list_inventory_incoming_invoices"
    nonempty_card = "get_inventory_incoming_invoice"
    report = {
        "profile": "read",
        "outcome": "completed",
        "from_inclusive": "2026-10-29",
        "to_exclusive": "2026-11-28",
        "operations": [
            {
                "operation_id": empty_list,
                "status": "confirmed",
                "http_status": 200,
                "returned": 0,
                "eligible": 0,
            },
            {"operation_id": empty_card, "status": "skipped_no_document"},
            {
                "operation_id": nonempty_list,
                "status": "confirmed",
                "http_status": 200,
                "returned": 3,
                "eligible": 0,
            },
            {"operation_id": nonempty_card, "status": "skipped_no_document"},
        ],
    }
    assert previous_empty_window(report) == (date(2026, 10, 28), (empty_card,))
    for invalid in (
        {**report, "profile": "write"},
        {**report, "outcome": "running"},
        {**report, "from_inclusive": "2026-09-29"},
        {**report, "operations": [*report["operations"], report["operations"][0]]},
    ):
        with pytest.raises(ValueError):
            previous_empty_window(invalid)


def make_profile(**changes):
    organization = str(UUID(int=1))
    fields = {
        "name": "amato",
        "base_url": "https://api-ru.iiko.services",
        "organization_id": organization,
        "allowed_organization_ids": (organization,),
        "auth_version": "v2",
        "allow_write": False,
        "disabled_read_capabilities": frozenset(),
        "api_login": "unit-read-key",
        "app_id": "unit-app",
        "client_secret": "unit-app-secret",  # pragma: allowlist secret
    }
    return SimpleNamespace(**{**fields, **changes})


def test_scope_accepts_only_the_read_identity_and_one_organization():
    from tests.integration.read.production_profile import require_production_read_profile

    config = {
        "read": {
            "api_key": "unit-read-key",  # pragma: allowlist secret
            "app_id": "unit-app",
            "client_secret": "unit-app-secret",  # pragma: allowlist secret
        },
        "write": {"api_key": "unit-demo-key"},  # pragma: allowlist secret
    }
    require_production_read_profile(make_profile(), config)
    for changes in [
        {"name": "write-server"},
        {"base_url": "https://invalid.example"},
        {"auth_version": "v1"},
        {"api_login": "unit-demo-key"},
        {"app_id": "different"},
        {"client_secret": "different"},  # pragma: allowlist secret
        {"allow_write": True},
        {"allow_write": 0},
        {"allowed_organization_ids": (str(UUID(int=2)),)},
        {"organization_id": "invalid"},
    ]:
        with pytest.raises(SafetyError):
            require_production_read_profile(make_profile(**changes), config)
    for bad in [
        {**config, "read": {"api_key": "unit-read-key"}},  # pragma: allowlist secret
        {**config, "write": {"api_key": "unit-read-key"}},  # pragma: allowlist secret
        {**config, "read": {**config["read"], "organization_id": str(UUID(int=2))}},
    ]:
        with pytest.raises(SafetyError):
            require_production_read_profile(make_profile(), bad)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "variant",
    [
        "found",
        "no_target",
        "duplicate",
        "foreign_list",
        "foreign_detail",
        "wrong_id",
        "wrong_organizations",
        "http_429",
    ],
)
async def test_lists_and_details_keep_a_single_organisation_and_window(variant):
    import json

    from iikocloud_client import (
        DisassembleDocumentGetResponse,
        DisassembleDocumentListItem,
        GetOrganizationsResponse,
    )
    from tests.integration.read.test_production_document_reads import read_documents
    from tools.openapi_pipeline.live.generated import GeneratedCallFailure, GeneratedCallResult
    from tools.openapi_pipeline.live.read_case import ReadFailureCode

    org, doc = str(UUID(int=1)), str(UUID(int=12))
    listing = "list_inventory_disassemble_documents"
    detail = "get_inventory_disassemble_document"
    items = [
        DisassembleDocumentListItem.from_dict(
            {
                "documentId": doc,
                "date": "2026-10-29",
                "deleted": False,
                "comment": "unit private note",
                "sum": 12345,
            }
        )
    ]
    response = DisassembleDocumentGetResponse.from_dict({"documentId": doc, "status": "PROCESSED"})
    if variant == "no_target":
        items[0].var_date = "2026-10-28"
    elif variant == "duplicate":
        items.append(items[0].model_copy())
    elif variant == "foreign_list":
        items[0].additional_properties["organizationId"] = str(UUID(int=2))
    elif variant == "wrong_id":
        response.document_id = str(UUID(int=15))
    elif variant == "foreign_detail":
        response.additional_properties["organizationId"] = str(UUID(int=2))

    calls = {}

    class MockSdk:
        async def call_bound_read(self, name, binding, payload):
            assert name not in calls
            calls[name] = payload.to_dict()
            if name == "get_organizations":
                target = str(UUID(int=2)) if variant == "wrong_organizations" else org
                data = GetOrganizationsResponse.from_dict(
                    {
                        "correlationId": str(UUID(int=7)),
                        "organizations": [
                            {"id": target, "responseType": "Simple", "name": "unit private shop"}
                        ],
                    }
                )
            elif name == listing:
                if variant == "http_429":
                    raise GeneratedCallFailure(ReadFailureCode.HTTP_ERROR, 429)
                data = items
            elif name == detail:
                data = response
            else:
                assert name.startswith("list_")
                data = []
            return GeneratedCallResult(status_code=200, data=data, duration_ms=1)

    result = await read_documents(MockSdk(), make_profile(), date(2026, 11, 27))
    rows = {row["operation_id"]: row for row in result["operations"]}
    assert result["profile"] == "read"
    assert result["from_inclusive"] == "2026-10-29" and result["to_exclusive"] == "2026-11-28"
    assert calls["get_organizations"]["organizationIds"] == [UUID(org)]
    encoded = json.dumps(result)
    for private_value in (org, doc, "unit private", "12345"):
        assert private_value not in encoded
    if variant == "wrong_organizations":
        assert list(calls) == ["get_organizations"] and result["outcome"] == "stopped"
        return
    assert calls[listing] == {"organizationId": org, "from": "2026-10-29", "to": "2026-11-28"}
    if variant == "http_429":
        assert list(calls) == ["get_organizations", listing]
        assert rows[listing]["http_status"] == 429 and result["outcome"] == "stopped"
        return
    if variant in {"foreign_list", "no_target", "duplicate"}:
        assert detail not in calls and rows[detail]["status"] in {"skipped_no_document", "not_run"}
        if variant == "foreign_list":
            assert result["outcome"] == "stopped"
        return
    assert calls[detail] == {"documentId": doc, "organizationId": org}
    if variant == "found":
        assert result["outcome"] == "completed" and rows[detail]["status"] == "confirmed"
        assert len(calls) == 14 and rows[listing]["eligible"] == 1
    else:
        assert result["outcome"] == "stopped" and rows[detail]["status"] == "unconfirmed"


@pytest.mark.asyncio
@pytest.mark.parametrize("provide_rows", [True, False])
async def test_twelve_document_families_use_their_own_registered_models(provide_rows):
    import iikocloud_client as models
    from tests.integration.read.cases.inventory import _DOCUMENT_FAMILIES
    from tests.integration.read.test_production_document_reads import read_documents
    from tools.openapi_pipeline.live.generated import GeneratedCallResult

    org = str(UUID(int=1))
    family_models = [
        (f.list_operation_id, f.get_operation_id, f.item_class, f.get_response_class)
        for f in _DOCUMENT_FAMILIES
    ] + [
        (
            "list_finance_incoming_services",
            "get_finance_incoming_service",
            "IncomingServiceListItem",
            "IncomingServiceGetResponse",
        ),
        (
            "list_finance_outgoing_services",
            "get_finance_outgoing_service",
            "OutgoingServiceListItem",
            "OutgoingServiceGetResponse",
        ),
    ]
    fixture_org = models.GetOrganizationsResponse.from_dict(
        {
            "correlationId": str(UUID(int=2)),
            "organizations": [{"id": org, "name": "unit private shop", "responseType": "Simple"}],
        }
    )
    results = {"get_organizations": fixture_org}
    expected = {}
    for index, (listing, detail, item_type, detail_type) in enumerate(family_models):
        document_id = str(UUID(int=20 + index))
        item = getattr(models, item_type).from_dict(
            {"documentId": document_id, "date": "2026-11-27", "deleted": False}
        )
        results[listing] = [item] if provide_rows else []
        results[detail] = getattr(models, detail_type).from_dict(
            {"documentId": document_id, "status": "PROCESSED"}
        )
        expected[detail] = {"documentId": document_id, "organizationId": org}

    calls = {}

    class MemorySdk:
        async def call_bound_read(self, name, binding, payload):
            assert name not in calls
            calls[name] = payload.to_dict()
            return GeneratedCallResult(data=results[name], status_code=200, duration_ms=3)

    result = await read_documents(MemorySdk(), make_profile(), date(2026, 11, 27))
    rows = {row["operation_id"]: row for row in result["operations"]}
    assert result["outcome"] == "completed" and len(rows) == 25
    for listing, detail, *_ in family_models:
        assert rows[listing]["returned"] == rows[listing]["eligible"] == int(provide_rows)
        if provide_rows:
            assert rows[detail]["status"] == "confirmed" and calls[detail] == expected[detail]
        else:
            assert rows[detail]["status"] == "skipped_no_document" and detail not in calls


def test_request_profile_is_checked_before_authentication():
    import re
    import subprocess
    import sys

    process = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "pytest",
            "-q",
            "--setup-plan",
            "-m",
            "live_read_smoke",
            "-n0",
            "--live-profile",
            "amato",
            "--env-file",
            ".env",
            "tests/integration/read/test_production_document_reads.py",
        ],
        capture_output=True,
        text=True,
    )
    assert process.returncode == 0
    fixtures = re.findall(r"^SETUP\s+S (\w+)", process.stdout, re.MULTILINE)
    assert (
        fixtures.index("_live_environment")
        < fixtures.index("production_read_scope")
        < fixtures.index("live_session")
    )
