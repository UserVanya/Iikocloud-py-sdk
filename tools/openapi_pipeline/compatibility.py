"""Reviewed exceptions and regressions for the published Python SDK contract."""

from __future__ import annotations

import copy
import re
from collections.abc import Iterator
from typing import Any

from .errors import PipelineError
from .inventory import HTTP_METHODS
from .overlay import structural_value

_VERSION = re.compile(r"(?<=, Version=)\d+(?:\.\d+){3}(?=, Culture=)")
_MISSING = object()


def assembly_identity(name: str) -> str:
    """The assembly version in a .NET generic key is not part of its Python name."""
    return _VERSION.sub("*", name)


def operations(document: dict[str, Any]) -> Iterator[tuple[str, dict[str, Any]]]:
    for path, item in document.get("paths", {}).items():
        for method, operation in item.items():
            if method.lower() in HTTP_METHODS:
                yield f"{method.upper()} {path}", operation


def _reference_shapes(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            key: assembly_identity(item) if key == "$ref" else _reference_shapes(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_reference_shapes(item) for item in value]
    return value


def operation_contract(operation: dict[str, Any]) -> dict[str, Any]:
    """Wire inputs and outputs, excluding a description-only or ordering change."""
    result = {
        k: operation[k] for k in ("parameters", "requestBody", "responses") if k in operation
    }
    return _reference_shapes(structural_value(result))


def _retained_properties(result: dict[str, Any], policy: dict[str, Any]) -> None:
    schemas = result["components"]["schemas"]
    for rule in policy.get("schema_adjustments", []):
        model = rule["schema"]
        current = schemas.get(model)
        if current is None:
            raise PipelineError(f"Missing public model {model}")
        for key in rule["path"][:-1]:
            current = current.get(key)
            if not isinstance(current, dict):
                raise PipelineError(f"Missing {model} {rule['path']}")
        key = rule["path"][-1]
        source = current.get(key, _MISSING)
        reviewed = rule.get("upstream", _MISSING)
        compatible = rule.get("sdk", _MISSING)
        if source == compatible:
            continue
        if structural_value(source) != structural_value(reviewed):
            raise PipelineError(f"Changed reviewed compatibility field {model} {rule['path']}")
        if compatible is _MISSING:
            current.pop(key, None)
        else:
            current[key] = copy.deepcopy(compatible)


def apply_compatibility(document: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(document)
    if not policy:
        return result
    current = dict(operations(result))
    for key, operation in policy.get("operations", {}).items():
        method, path = key.split(" ", 1)
        if key in current and operation_contract(current[key]) != operation_contract(operation):
            raise PipelineError(f"Reintroduced legacy operation has a different contract: {key}")
        target = (
            result["paths"]
            .setdefault(path, {})
            .setdefault(method.lower(), copy.deepcopy(operation))
        )
        target["deprecated"] = True
    for move in policy.get("moves", []):
        old, new = move["from"], move["to"]
        if old in current and new in current:
            raise PipelineError(f"Ambiguous operation move: both {old} and {new} exist")
        target = current.get(new, current.get(old))
        if target is None or operation_contract(target) != move["contract"]:
            raise PipelineError(f"Changed request or response for moved operation {old} -> {new}")
    for key, tags in policy.get("previous_tags", {}).items():
        if key not in current:
            raise PipelineError(f"Missing operation with published API class: {key}")
        target_tags = current[key].setdefault("tags", [])
        for tag in tags:
            if tag not in target_tags:
                target_tags.append(tag)
    schemas = result.setdefault("components", {}).setdefault("schemas", {})
    for name, schema in policy.get("schemas", {}).items():
        schemas.setdefault(name, copy.deepcopy(schema))
    _retained_properties(result, policy)
    for alias, base in policy.get("equivalent_models", {}).items():
        if alias not in schemas:
            continue
        if base not in schemas or structural_value(schemas[base]) != structural_value(
            schemas[alias]
        ):
            raise PipelineError(f"Reviewed equivalent models now differ: {base} and {alias}")
        schemas[alias]["x-iiko-sdk-equivalent-model"] = base
    return result


def _check_schema(old: dict[str, Any], new: dict[str, Any], label: str) -> None:
    for name, old_field in old.get("properties", {}).items():
        field = new.get("properties", {}).get(name)
        if field is None:
            raise PipelineError(f"Missing public model field {label}.{name}")
        _check_schema(old_field, field, f"{label}.{name}")
    if required := set(new.get("required", [])) - set(old.get("required", [])):
        raise PipelineError(f"New required fields for {label}: {sorted(required)}")
    if old.get("nullable") and not new.get("nullable"):
        raise PipelineError(f"Null values are no longer accepted at {label}")
    if "enum" in new and ("enum" not in old or any(x not in new["enum"] for x in old["enum"])):
        raise PipelineError(f"Narrower enum at {label}")
    for key in (
        "type",
        "format",
        "$ref",
        "oneOf",
        "anyOf",
        "allOf",
        "additionalProperties",
        "minimum",
        "maximum",
        "minLength",
        "maxLength",
        "pattern",
    ):
        if old.get(key) != new.get(key):
            raise PipelineError(f"Changed public model contract at {label}.{key}")
    if "items" in old or "items" in new:
        _check_schema(old.get("items", {}), new.get("items", {}), label + "[]")


def check_previous_contracts(
    previous: dict[str, Any],
    candidate: dict[str, Any],
    moves: dict[str, str] | None = None,
) -> None:
    current = dict(operations(candidate))
    for location, previous_op in operations(previous):
        target = (moves or {}).get(location, location)
        if target not in current:
            raise PipelineError(f"Missing public operation {location}")
        old_op = operation_contract(previous_op)
        new_op = operation_contract(current[target])
        for part in ("requestBody", "responses"):
            if part == "responses":
                old_responses = old_op.get(part, {})
                new_responses = new_op.get(part, {})
                if all(new_responses.get(k) == v for k, v in old_responses.items()):
                    continue
            if old_op.get(part) != new_op.get(part):
                raise PipelineError(f"Changed {part} contract for {location}")
        parameters = {(p.get("in"), p.get("name")): p for p in new_op.get("parameters", [])}
        for p in old_op.get("parameters", []):
            key = p.get("in"), p.get("name")
            if parameters.pop(key, None) != p:
                raise PipelineError(f"Changed parameter {key} for {location}")
        if any(p.get("required") for p in parameters.values()):
            raise PipelineError(f"New required parameter for {location}")
        if not set(previous_op.get("tags", [])) <= set(current[target].get("tags", [])):
            raise PipelineError(f"Missing public API class for {location}")
    old_schemas = previous.get("components", {}).get("schemas", {})
    schemas = {
        assembly_identity(k): v
        for k, v in candidate.get("components", {}).get("schemas", {}).items()
    }
    for name, old in old_schemas.items():
        new = schemas.get(assembly_identity(name))
        if new is None:
            raise PipelineError(f"Missing public model {name}")
        _check_schema(
            _reference_shapes(structural_value(old)),
            _reference_shapes(structural_value(new)),
            name,
        )
