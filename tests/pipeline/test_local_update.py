import pytest

from tools.openapi_pipeline import local_update as local
from tools.openapi_pipeline.errors import PipelineError
from tools.openapi_pipeline.io import sha256_bytes


@pytest.mark.parametrize("case", ["mismatch", "build error", "repeat"])
def test_pair_build_failure_and_repeat(tmp_path, monkeypatch, case):
    roots = tmp_path / "sdk", tmp_path / "manager"
    body = b'{"openapi":"3.0.0","info":{},"paths":{}}'
    for root in roots:
        root.mkdir()
        (root / "out").write_bytes(b"old")
    monkeypatch.setattr(local, "_validate_roots", lambda roots: None)
    monkeypatch.setattr(local, "_candidate", lambda path: body)
    monkeypatch.setattr(local, "_report", lambda *args: None)
    calls = []

    def build(roots, directory, body):
        calls.append(body)
        if case == "build error":
            raise PipelineError("manager build failed")
        return (
            [
                local.Change(i, "out", b"old", b"new")
                for i in range(2)
                if (roots[i] / "out").read_bytes() == b"old"
            ],
            "report",
            lambda: None,
        )

    monkeypatch.setattr(local, "_prepare", build)
    digest = sha256_bytes(body)
    if case == "repeat":
        for _ in range(2):
            local.update_local(*roots, digest)
        assert [(r / "out").read_bytes() for r in roots] == [b"new"] * 2
    else:
        with pytest.raises(PipelineError):
            local.update_local(*roots, "0" * 64 if case == "mismatch" else digest)
        assert [(r / "out").read_bytes() for r in roots] == [b"old"] * 2
        assert len(calls) == int(case == "build error")


def test_interrupted_pair_is_restored_before_public_fetch_failure(tmp_path, monkeypatch):
    import multiprocessing
    import os

    from tools.openapi_pipeline import local_transaction as tx

    roots = tmp_path / "sdk", tmp_path / "manager"
    for root in roots:
        root.mkdir()
        (root / "out").write_bytes(b"old")
    monkeypatch.setattr(local, "_validate_roots", lambda roots: None)
    real = tx.replace

    def interrupt(path, *args):
        real(path, *args)
        os._exit(19)

    def start():
        with tx.lock_roots(roots):
            (roots[1] / "build/local-update/pending-sdk").write_bytes(os.fsencode(roots[0]))
            tx.replace = interrupt
            tx.apply(
                roots,
                roots[0] / "build/local-update/pending.json",
                [tx.Change(i, "out", b"old", b"new") for i in range(2)],
            )

    child = multiprocessing.get_context("fork").Process(target=start)
    child.start()
    child.join(10)
    assert child.exitcode == 19

    def offline(_path):
        assert [(root / "out").read_bytes() for root in roots] == [b"old", b"old"]
        raise OSError("public service unavailable")

    monkeypatch.setattr(local, "_candidate", offline)
    with pytest.raises(OSError, match="public service unavailable"):
        local.update_local(*roots, "1" * 64)
    assert not (roots[1] / "build/local-update/pending-sdk").exists()


def test_stage_only_tracked_and_explicitly_reviewed_inputs(tmp_path):
    import subprocess
    from pathlib import Path

    root = tmp_path / "manager"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for name in [
        "iikocloud/tracked.py",
        "iikocloud/private.py",
        "tests/scratch.py",
        "tools/reviewed.py",
    ]:
        path = root / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"opaque")
    subprocess.run(["git", "-C", str(root), "add", "iikocloud/tracked.py"], check=True)
    approval = root / "build/local-update/reviewed-inputs.txt"
    approval.parent.mkdir(parents=True)
    approval.write_text("tools/reviewed.py\n")
    stage = tmp_path / "stage"
    local._stage(root, stage, local.MANAGER_INPUTS)
    assert {file.relative_to(stage) for file in stage.rglob("*") if file.is_file()} == {
        Path("iikocloud/tracked.py"),
        Path("tools/reviewed.py"),
    }


def test_full_report_failure_precedes_promotion(tmp_path, monkeypatch):
    roots = tmp_path / "sdk", tmp_path / "manager"
    body = b"{}"
    for root in roots:
        root.mkdir()
        (root / "out").write_bytes(b"old")
    monkeypatch.setattr(local, "_validate_roots", lambda roots: None)
    monkeypatch.setattr(local, "_candidate", lambda path: body)
    monkeypatch.setattr(local, "_report", lambda *args: None)
    changes = [local.Change(i, "out", b"old", b"new") for i in range(2)]
    monkeypatch.setattr(local, "_prepare", lambda *args: (changes, "done", lambda: None))
    real = local.write_bytes_atomic

    def no_space(path, data, mode=0o644):
        if path.name == "pair-report.txt":
            raise OSError("disk full")
        real(path, data, mode)

    monkeypatch.setattr(local, "write_bytes_atomic", no_space)
    with pytest.raises(OSError, match="disk full"):
        local.update_local(*roots, sha256_bytes(body))
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"old"]


def test_public_fetch_outage_is_concise(tmp_path, monkeypatch):
    from urllib.error import URLError

    def offline(*args):
        raise URLError("untrusted external diagnostic")

    monkeypatch.setattr(local, "fetch_candidate", offline)
    with pytest.raises(PipelineError, match="Public iiko schema could not be downloaded") as exc:
        local._candidate(tmp_path / "public.json")
    assert "untrusted" not in str(exc.value)


def test_implicit_parent_dotenv_is_disabled_but_explicit_fixture_works(tmp_path):
    import sys

    (tmp_path / ".env").write_text("LOCAL_UPDATE_TEST_MARKER=parent\n")
    stage = tmp_path / "stage"
    stage.mkdir()
    (stage / "fixture.env").write_text("LOCAL_UPDATE_EXPLICIT=explicit\n")
    script = stage / "check.py"
    script.write_text(
        "import os\nfrom dotenv import load_dotenv, dotenv_values\n"
        "load_dotenv()\nassert 'LOCAL_UPDATE_TEST_MARKER' not in os.environ\n"
        "assert dotenv_values('fixture.env')['LOCAL_UPDATE_EXPLICIT'] == 'explicit'\n"
    )
    local._command(stage, sys.executable, script)


def test_failing_test_diagnostic_only_contains_public_node_name(tmp_path, monkeypatch):
    import subprocess

    source = tmp_path / "tests/unit/test_example.py"
    source.parent.mkdir(parents=True)
    source.write_text("def test_value(): pass\n")

    def fail(*args, **kwargs):
        return subprocess.CompletedProcess(
            [],
            1,
            stdout=(
                "FAILED tests/unit/test_example.py::test_value[opaque-param] - opaque-private"
            ),
            stderr="opaque-stderr",
        )

    monkeypatch.setattr(local.subprocess, "run", fail)
    with pytest.raises(PipelineError) as exc:
        local._command(tmp_path, "python", "-I", "-c", "import pytest; pytest.main()")
    assert "tests/unit/test_example.py::test_value" in str(exc.value)
    assert "opaque" not in str(exc.value)
    assert "pytest.main" not in str(exc.value)


def test_generator_diagnostic_selects_only_reviewed_public_operation(tmp_path, monkeypatch):
    import json
    import subprocess

    effective = tmp_path / "effective.json"
    effective.write_text(
        json.dumps({"paths": {"/api/1/public": {"post": {"operationId": "fetch_public"}}}})
    )

    def fail(*args, **kwargs):
        return subprocess.CompletedProcess(
            [],
            1,
            stdout="",
            stderr=(
                "ValueError: PublicApi.fetch_public (POST /api/1/public, opaque-path:12): "
                "Unsupported SDK model annotation: opaque-private\n"
            ),
        )

    monkeypatch.setattr(local.subprocess, "run", fail)
    with pytest.raises(PipelineError) as exc:
        local._command(
            tmp_path, "python", "tools/generate_sdk_methods.py", "--effective", effective
        )
    assert "POST /api/1/public" in str(exc.value)
    assert "fetch_public" in str(exc.value)
    assert "Unsupported SDK model annotation" in str(exc.value)
    assert "opaque" not in str(exc.value)
