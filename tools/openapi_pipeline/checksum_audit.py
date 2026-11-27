"""Refresh detector findings only for independently reproducible public checksums."""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from dataclasses import asdict
from pathlib import Path

import yaml

from . import pipeline, secrets
from .compatibility import apply_compatibility
from .errors import SafetyError
from .generator import Toolchain
from .io import canonical_json_bytes, load_json, sha256_bytes
from .normalization import build_types_overlay
from .paths import RepoPaths
from .promotion import load_generated_manifest

MANIFEST = "generator/generated-manifest.json"
TYPES = "openapi/overlays/types.overlay.yaml"


def manifest_hashes(root: Path, effective_digest: str) -> set[str]:
    root = root.resolve(strict=True)
    manifest = load_generated_manifest(root / MANIFEST)
    locked = Toolchain.load(root / "generator/toolchain.lock")
    if manifest["generator"] != asdict(locked):
        raise SafetyError("Generated manifest does not match the generator lock")
    if manifest["effective_schema_sha256"] != effective_digest:
        raise SafetyError("Generated manifest does not match the effective schema checksum")
    # Verify the actual offline Docker image referenced by the generator.
    try:
        inspected = subprocess.run(
            [
                "docker",
                "image",
                "inspect",
                "--format",
                "{{json .RepoDigests}}",
                locked.pinned_image,
            ],
            capture_output=True,
            check=True,
            timeout=30,
        )
        digests = json.loads(inspected.stdout)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise SafetyError("Cannot verify the pinned local generator image") from error
    if not isinstance(digests, list) or locked.pinned_image not in digests:
        raise SafetyError("Checksum does not match the installed local generator image")
    verified = {effective_digest, locked.digest.removeprefix("sha256:")}
    for relative, value in manifest["files"].items():
        source = root / "src" / relative
        if source.resolve() != source or not source.is_file():
            raise SafetyError(f"Unsafe generated file in checksum audit: {relative}")
        if sha256_bytes(source.read_bytes()) != value:
            raise SafetyError(f"Generated file checksum mismatch: {relative}")
        verified.add(value)
    return verified


def audited_checksum_baseline(root: Path, verified: dict[str, set[str]]) -> bytes:
    """Retain all other reviewed findings and rescan each generated document in full."""
    original = secrets._load_baseline(root)
    reviewed = json.loads(original)
    for name in verified:
        previous = reviewed["results"].pop(name, [])
        if any(item.get("is_secret") is not False for item in previous):
            raise SafetyError(f"Existing finding requires review in {name}")

    with tempfile.TemporaryDirectory(prefix="iikocloud-checksum-audit-") as directory:
        temporary = Path(directory) / ".secrets.baseline"
        temporary.write_text(json.dumps(reviewed))
        try:
            completed = subprocess.run(
                [
                    "detect-secrets-hook",
                    "--json",
                    "--no-verify",
                    "--baseline",
                    str(temporary),
                    "--",
                    *verified,
                ],
                cwd=root,
                capture_output=True,
                check=False,
            )
        except OSError as error:
            raise SafetyError("Cannot execute checksum audit detector") from error
    if completed.returncode == 1:
        output = secrets._strict_json(completed.stdout, label="Checksum audit detector output")
        results = secrets._validate_baseline_document(output)["results"]
        if not results or not set(results) <= verified.keys():
            raise SafetyError("Unexpected checksum audit detector result")
        for name, findings in results.items():
            approved = {
                hashlib.sha1(value.encode("ascii"), usedforsecurity=False).hexdigest()
                for value in verified[name]
            }
            for index, item in enumerate(findings):
                if not (
                    item.get("type") == "Hex High Entropy String"
                    and item.get("filename") == name
                    and item.get("hashed_secret") in approved
                    and item.get("is_verified") is False
                ):
                    raise SafetyError(f"Unverified detector finding in {name}")
                ordered = dict(sorted(item.items()))
                ordered["is_secret"] = False
                findings[index] = ordered
            reviewed["results"][name] = findings
    elif completed.returncode != 0:
        raise SafetyError("Checksum audit detector failed")
    reviewed["results"] = dict(sorted(reviewed["results"].items()))
    if reviewed == json.loads(original):
        return original
    return (json.dumps(reviewed, indent=2, ensure_ascii=False) + "\n").encode()


def generated_checksum_baseline(paths: RepoPaths) -> bytes:
    """Audit only the manifest and the normalization guards of the finalized fresh pair."""
    raw = load_json(paths.upstream)
    compatible = apply_compatibility(raw, pipeline._compatibility_policy(paths))
    expected = build_types_overlay(compatible)
    if yaml.safe_load((paths.root / TYPES).read_bytes()) != expected:
        raise SafetyError(
            "Mechanical overlay differs from checksums derived from the public schema"
        )
    effective = pipeline.compose_committed_effective_schema(paths)
    hashes = manifest_hashes(paths.root, sha256_bytes(canonical_json_bytes(effective)))
    guards = {action["x-iiko-sdk-guard"]["expected-sha256"] for action in expected["actions"]}
    return audited_checksum_baseline(paths.root, {MANIFEST: hashes, TYPES: guards})
