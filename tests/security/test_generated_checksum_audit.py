"""Only checksum values reproducible from public SDK inputs may be auto-audited."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from tools.openapi_pipeline.errors import SafetyError
from tools.openapi_pipeline.io import canonical_json_bytes


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_tampering_prevents_manifest_audit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from tools.openapi_pipeline.checksum_audit import manifest_hashes

    generated = tmp_path / "src/iikocloud_client/item.py"
    generated.parent.mkdir(parents=True)
    generated.write_bytes(b"public generated file")
    locked = {
        "image": "openapitools/openapi-generator-cli",
        "version": "v7.22.0",
        "digest": "sha256:" + "a" * 64,
    }
    directory = tmp_path / "generator"
    directory.mkdir()
    (directory / "toolchain.lock").write_bytes(canonical_json_bytes(locked))
    effective = _digest(b"public schema")
    manifest = {
        "files": {"iikocloud_client/item.py": _digest(generated.read_bytes())},
        "effective_schema_sha256": effective,
        "generator": locked,
    }
    (directory / "generated-manifest.json").write_bytes(canonical_json_bytes(manifest))
    known_image = locked["image"] + "@" + locked["digest"]

    def inspect_image(cmd, **kwargs):
        assert cmd[:3] == ["docker", "image", "inspect"]
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps([known_image]).encode())

    monkeypatch.setattr(subprocess, "run", inspect_image)
    verified = manifest_hashes(tmp_path, effective)
    assert _digest(generated.read_bytes()) in verified and effective in verified
    # Both editable JSON files can agree on an unverified value.
    locked["digest"] = "sha256:" + "b" * 64
    (directory / "toolchain.lock").write_bytes(canonical_json_bytes(locked))
    (directory / "generated-manifest.json").write_bytes(canonical_json_bytes(manifest))
    with pytest.raises(SafetyError, match="local generator image"):
        manifest_hashes(tmp_path, effective)
    locked["digest"] = known_image.split("@", 1)[1]
    (directory / "toolchain.lock").write_bytes(canonical_json_bytes(locked))
    (directory / "generated-manifest.json").write_bytes(canonical_json_bytes(manifest))
    generated.write_bytes(b"different public file")
    with pytest.raises(SafetyError, match="checksum"):
        manifest_hashes(tmp_path, effective)


def test_unrelated_detector_finding_still_blocks_refresh(tmp_path: Path) -> None:
    from tools.openapi_pipeline.checksum_audit import audited_checksum_baseline

    # Reuse the pinned plugins and filters but begin without any reviewed findings.
    root = Path(__file__).resolve().parents[2]
    original = json.loads((root / ".secrets.baseline").read_bytes())
    original["results"] = {}
    baseline = tmp_path / ".secrets.baseline"
    baseline.write_text(json.dumps(original))
    sample = tmp_path / "public.json"
    digest = _digest(b"ordinary file")
    sample.write_text(json.dumps({"checksum": digest}))
    approved = {sample.name: {digest}}
    reviewed = json.loads(audited_checksum_baseline(tmp_path, approved))
    assert reviewed["results"][sample.name][0]["is_secret"] is False
    assert not json.loads(baseline.read_bytes())["results"]
    other = _digest(b"unverified candidate")
    sample.write_text(json.dumps({"checksum": digest, "unexpected": other}))
    with pytest.raises(SafetyError, match="Unverified") as failure:
        audited_checksum_baseline(tmp_path, approved)
    assert other not in str(failure.value)
