from __future__ import annotations

import copy
from pathlib import Path

import pytest

from tools.openapi_pipeline import pipeline
from tools.openapi_pipeline.contracts import build_contracts_overlay
from tools.openapi_pipeline.errors import PipelineError
from tools.openapi_pipeline.overlay import apply_overlay


def test_authentication_overlay_accepts_added_operations_but_detects_auth_changes() -> None:
    from tests.pipeline.test_contracts import raw_contract_fixture

    original = raw_contract_fixture()
    overlay = build_contracts_overlay(original)
    updated = copy.deepcopy(original)
    updated["info"]["version"] = "2"
    updated["paths"]["/new"] = copy.deepcopy(original["paths"]["/api/1/ping"])
    effective = apply_overlay(updated, overlay)
    assert effective["paths"]["/new"]["post"]["security"] == [{"BearerAuth": []}]
    updated["paths"]["/new"]["post"]["security"] = []
    with pytest.raises(PipelineError, match="security|bearer"):
        apply_overlay(updated, overlay)


def test_effective_retains_missing_operation_and_transitive_models() -> None:
    from tools.openapi_pipeline.compatibility import apply_compatibility

    new = {"paths": {}, "components": {"schemas": {"Inner": {"type": "string"}}}}
    retained = {
        "operations": {
            "POST /legacy": {
                "responses": {"200": {"schema": {"$ref": "#/components/schemas/Outer"}}}
            }
        },
        "schemas": {
            "Outer": {
                "type": "object",
                "properties": {"item": {"$ref": "#/components/schemas/Inner"}},
            },
            "Inner": {"type": "string"},
        },
    }
    result = apply_compatibility(new, retained)
    assert "/legacy" not in new["paths"]
    assert result["paths"]["/legacy"]["post"]["deprecated"]
    assert result["components"]["schemas"]["Outer"]["properties"]["item"]["$ref"].endswith(
        "/Inner"
    )


def test_changing_public_fields_requires_review_but_new_optional_fields_work() -> None:
    from tools.openapi_pipeline.compatibility import check_previous_contracts

    original = {
        "paths": {},
        "components": {
            "schemas": {"Item": {"type": "object", "properties": {"id": {"type": "string"}}}}
        },
    }
    candidate = copy.deepcopy(original)
    candidate["components"]["schemas"]["Item"]["properties"]["new"] = {"type": "integer"}
    check_previous_contracts(original, candidate)
    del candidate["components"]["schemas"]["Item"]["properties"]["id"]
    with pytest.raises(PipelineError, match="Item.*id"):
        check_previous_contracts(original, candidate)


def test_current_snapshot_covers_all_raw_paths_and_retains_route_changes() -> None:
    from tools.openapi_pipeline.io import load_json
    from tools.openapi_pipeline.paths import RepoPaths

    paths = RepoPaths(Path(__file__).resolve().parents[2])
    effective = pipeline.compose_committed_effective_schema(paths)
    upstream = load_json(paths.upstream)
    assert upstream["paths"].keys() <= effective["paths"].keys()
    for action in ("create", "delete", "list", "restore", "update"):
        path = f"/api/nomenclature/v1/category/{action}"
        assert effective["paths"][path]["post"]["operationId"] in {
            f"{action}_nomenclature_product_category",
            "list_nomenclature_product_categories",
            "get_nomenclature_categories",
        }
    assert {"/api/1/nomenclature", "/api/1/access_token"} <= (
        effective["paths"].keys() - upstream["paths"].keys()
    )


def test_property_named_description_keeps_its_wire_identity() -> None:
    from tools.openapi_pipeline.compatibility import check_previous_contracts

    original = {
        "components": {"schemas": {"Item": {"properties": {"description": {"type": "integer"}}}}}
    }
    changed = {"components": {"schemas": {"Item": {"properties": {}}}}}
    with pytest.raises(PipelineError, match="Item.description"):
        check_previous_contracts(original, changed)


def test_safe_addition_gets_a_stable_name_and_stays_blocked_by_default(tmp_path: Path) -> None:
    import yaml

    from tools.openapi_pipeline.io import write_json_atomic
    from tools.openapi_pipeline.paths import RepoPaths

    paths = RepoPaths(tmp_path)
    original = {
        "openapi": "3.0.1",
        "info": {"title": "Example", "version": "1"},
        "paths": {"/api/1/items": {"post": {"responses": {"200": {"description": "ok"}}}}},
        "components": {"schemas": {}},
    }
    write_json_atomic(paths.upstream, original)
    inputs = {
        "openapi/operation-ids.yaml": {"operations": {"POST /api/1/items": "items"}},
        "openapi/model-name-overrides.yaml": {"models": {}},
        "openapi/overlays/types.overlay.yaml": pipeline.build_types_overlay(original),
        "contracts/operation-safety.yaml": {
            "operations": {
                "items": {"effect": "read", "live_policy": "blocked", "reason": "Reviewed read"}
            },
            # A valid YAML catalog may put the version after the operations mapping.
            "version": 1,
        },
    }
    for file, data in inputs.items():
        path = tmp_path / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(data))

    candidate = copy.deepcopy(original)
    candidate["paths"]["/api/1/locations"] = copy.deepcopy(original["paths"]["/api/1/items"])
    changes = pipeline.prepare_update_inputs(paths, candidate)
    assert yaml.safe_load(changes[Path("openapi/operation-ids.yaml")])["operations"] == {
        "POST /api/1/items": "items",
        "POST /api/1/locations": "locations",
    }
    safety = yaml.safe_load(changes[Path("contracts/operation-safety.yaml")])
    assert safety["version"] == 1
    assert safety["operations"]["locations"]["live_policy"] == "blocked"
    for path, body in changes.items():
        (tmp_path / path).write_bytes(body)
    assert pipeline.prepare_update_inputs(paths, candidate) == {}


def test_reviewed_schema_and_operation_collisions_keep_their_locations() -> None:
    from tools.openapi_pipeline.compatibility import apply_compatibility

    rule = {"moves": [{"from": "POST /one", "to": "POST /two", "contract": {"responses": {}}}]}
    document = {"paths": {"/one": {"post": {"responses": {}}}, "/two": {"post": {}}}}
    with pytest.raises(PipelineError, match="/one.* /two"):
        apply_compatibility(document, rule)
