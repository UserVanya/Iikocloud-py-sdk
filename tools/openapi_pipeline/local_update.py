"""Prepare and verify one public SDK/manager pair before touching managed outputs."""

from __future__ import annotations

import ast
import http.client
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from contextlib import ExitStack
from pathlib import Path

from . import pipeline, secrets
from .checksum_audit import generated_checksum_baseline
from .errors import PipelineError
from .fetch import FetchResult, fetch_candidate
from .io import canonical_json_bytes, load_json, sha256_bytes, write_bytes_atomic
from .local_transaction import Change, Roots, apply, digest, lock_roots, read, recover, target
from .package_checks import _sanitized_environment, build_project_wheel
from .paths import RepoPaths
from .promotion import load_generated_manifest
from .reports import write_upstream_reports

MANAGER_OUTPUTS = ("iikocloud/mixins/_generated.py", "iikocloud/mixins/_generated_limits.py")
MANIFEST = "generator/generated-manifest.json"
STATE = "build/local-update/accepted.json"
REGISTRIES = {
    "openapi/operation-ids.yaml",
    "openapi/model-name-overrides.yaml",
    "openapi/overlays/types.overlay.yaml",
    "contracts/operation-safety.yaml",
}
SDK_INPUTS = (
    "openapi",
    "generator",
    "contracts",
    "tests",
    "tools",
    "src",
    ".github",
    "docs",
    "config/live-profile.example.toml",
    "AGENTS.md",
    "README.md",
    "pyproject.toml",
    "uv.lock",
    ".env.example",
    ".gitignore",
    ".secrets.baseline",
)
MANAGER_INPUTS = (
    "iikocloud",
    "tools",
    "tests",
    "pyproject.toml",
    "uv.lock",
    "README.md",
    "main.py",
    "config.example.yml",
    "config.test.example.yml",
)


def _git(root: Path, *args: str) -> bytes:
    try:
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as error:
        raise PipelineError(f"Cannot inspect repository at {root}") from error


def _validate_roots(roots: Roots) -> None:
    if roots[0].is_relative_to(roots[1]) or roots[1].is_relative_to(roots[0]):
        raise PipelineError("Expected two separate SDK and manager repository roots")
    for root, marker in zip(
        roots, ("generator/toolchain.lock", "iikocloud/__init__.py"), strict=True
    ):
        if (
            not (root / marker).is_file()
            or Path(os.fsdecode(_git(root, "rev-parse", "--show-toplevel")).strip()) != root
        ):
            raise PipelineError(f"Expected active repository root: {root}")


def _candidate(path: Path) -> bytes:
    try:
        result = fetch_candidate(pipeline.UPSTREAM_SCHEMA_URL, path)
    except (OSError, http.client.HTTPException) as error:
        raise PipelineError("Public iiko schema could not be downloaded") from error
    return result.path.read_bytes()


def _report(roots: Roots, directory: Path, body: bytes) -> None:
    write_upstream_reports(load_json(RepoPaths(roots[0]).upstream), json.loads(body), directory)


def _generator_diagnostic(schema: Path, stderr: str) -> str:
    reasons = (
        "Invalid or ambiguous operationId",
        "Existing manager method names",
        "SDK route mismatch",
        "Review unsupported SDK signature",
        "Review request model or duplicate SDK",
        "Missing SDK operations",
        "Unsupported SDK model annotation",
    )
    message = next(
        (line for line in reversed(stderr.splitlines()) if line.startswith("ValueError: ")), ""
    )
    reason = next((value for value in reasons if value in message), "")
    if not reason:
        return "manager generator"
    identifiers = set(re.findall(r"[A-Za-z_][A-Za-z_0-9]*", message))
    operations = []
    for path, methods in load_json(schema)["paths"].items():
        if not re.fullmatch(r"/[A-Za-z0-9_/{}.-]+", path):
            continue
        for verb, operation in methods.items():
            if verb not in {"get", "post", "patch", "put", "delete", "head", "options", "trace"}:
                continue
            name = operation.get("operationId")
            if isinstance(name, str) and name in identifiers:
                operations.append(f"{name} ({verb.upper()} {path})")
    return ": ".join(filter(None, (reason, ", ".join(sorted(operations)))))


def _test_diagnostic(root: Path, output: str) -> str:
    public = set()
    for match in re.finditer(
        r"^(?:FAILED|ERROR) (tests/(?:[a-zA-Z_0-9]+/)*test_[a-zA-Z_0-9]+\.py)"
        r"((?:::[a-zA-Z_][a-zA-Z_0-9]*){0,2})(?=\[|\s|$)",
        output,
        re.MULTILINE,
    ):
        file, nodes = match.groups()
        source = root / file
        if not source.is_file():
            continue
        # Only report names present in the public staged test source.
        names = set(re.findall(r"(?:def|class) ([A-Za-z_][A-Za-z_0-9]*)", source.read_text()))
        if all(node in names for node in nodes.split("::") if node):
            public.add(file + nodes)
    return "pytest" + (": " + ", ".join(sorted(public)) if public else "")


def _command(root: Path, *args: str | Path, pythonpath: str | None = None) -> str:
    env = {
        key: value
        for key, value in _sanitized_environment().items()
        if not key.startswith(("IIKO_", "IIKOCLOUD_", "PYTEST_"))
    }
    env.update(PYTHONDONTWRITEBYTECODE="1", UV_OFFLINE="1")
    env["PATH"] = os.pathsep.join((str(Path(sys.executable).parent), env.get("PATH", "")))
    if pythonpath:
        env["PYTHONPATH"] = pythonpath
    # A failed test can echo inputs. Only surface the command and exit status.
    proc = subprocess.run(
        list(map(str, args)), cwd=root, env=env, check=False, capture_output=True, text=True
    )
    if proc.returncode:
        argv = list(map(str, args))
        if "tools/generate_sdk_methods.py" in argv and "--effective" in argv:
            detail = _generator_diagnostic(Path(argv[argv.index("--effective") + 1]), proc.stderr)
        elif any("pytest.main(" in arg or arg == "pytest" for arg in argv):
            detail = _test_diagnostic(root, proc.stdout + "\n" + proc.stderr)
        elif "-c" in argv:
            detail = "Python package verification"
        else:
            detail = shlex.join(argv)
        raise PipelineError(f"Offline check exited {proc.returncode} in {root}: {detail}")
    return proc.stdout.strip()


def _names(data: bytes) -> set[str]:
    return {os.fsdecode(name) for name in data.split(b"\0") if name}


def _stage(root: Path, stage: Path | None, inputs: tuple[str, ...]) -> dict[str, str]:
    files = _names(_git(root, "ls-files", "-z", "--cached", "--", *inputs))
    if inputs == SDK_INPUTS:
        files.update(_managed(root))
    else:
        files.update(MANAGER_OUTPUTS)
    approval = target(root, "build/local-update/reviewed-inputs.txt")
    for entry in (read(approval) or b"").decode().splitlines():
        name = entry.strip()
        if not name or name.startswith("#"):
            continue
        relative = Path(name)
        permitted = (
            relative.parts
            and relative.parts[0] in inputs
            and relative.suffix
            in {
                ".py",
                ".json",
                ".yaml",
                ".yml",
                ".md",
                ".service",
                ".timer",
                ".toml",
                ".mustache",
                ".txt",
            }
        )
        if not permitted or not target(root, name).is_file():
            raise PipelineError(f"Invalid reviewed input in {approval}: {name}")
        files.add(name)
    snapshot = {}
    for name in sorted(files):
        path = target(root, name)
        content = read(path)
        if content is not None:
            if stage is not None:
                destination = target(stage, name)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(content)
                destination.chmod(path.stat().st_mode & 0o777)
            snapshot[name] = sha256_bytes(content)
    return snapshot


def _wheel(root: Path) -> Path:
    return build_project_wheel(root, root / "build/pair-wheel")


def _verify_pair(sdk: Path, manager: Path, run: Path) -> str:
    environment = run / "venv"
    python = environment / "bin/python"
    sdk_wheel, manager_wheel = _wheel(sdk), _wheel(manager)
    _command(run, "uv", "venv", "--offline", "--python", sys.executable, environment)
    reqs = run / "manager-requirements.txt"
    _command(
        manager,
        "uv",
        "export",
        "--frozen",
        "--offline",
        "--no-emit-project",
        "--no-emit-package",
        "iikocloud-client",
        "--output-file",
        reqs,
    )
    _command(run, "uv", "pip", "install", "--offline", "--no-deps", "--python", python, "-r", reqs)
    _command(
        run,
        "uv",
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--python",
        python,
        sdk_wheel,
        manager_wheel,
    )
    origins = _command(
        run,
        python,
        "-I",
        "-c",
        """
import importlib.metadata as md
import json
from pathlib import Path
import sys
import sysconfig
from zipfile import ZipFile
import iikocloud
import iikocloud_client
for package, distribution, wheel in zip((iikocloud_client, iikocloud),
        ('iikocloud-client', 'iikocloud-manager'), sys.argv[1:]):
    location = Path(package.__file__).resolve()
    assert location.is_relative_to(Path(sysconfig.get_path('purelib')).resolve()), location
    direct = json.loads(md.distribution(distribution).read_text('direct_url.json'))
    artifact = Path(wheel).resolve()
    assert direct['url'] == artifact.as_uri(), direct['url']
    with ZipFile(artifact) as archive:
        for member in archive.namelist():
            if member.startswith(package.__name__ + '/') and not member.endswith('/'):
                installed = (location.parent.parent / member).read_bytes()
                assert installed == archive.read(member), member
    print(location)
""",
        sdk_wheel,
        manager_wheel,
    )
    # pytest adds the staged manager checkout to sys.path for its test helpers.
    # Import both installed packages first so every test exercises the wheels.
    _command(
        manager,
        python,
        "-I",
        "-c",
        """
from pathlib import Path
import sysconfig
import iikocloud
import iikocloud_client
import pytest
installed = Path(sysconfig.get_path("purelib")).resolve()
assert all(Path(module.__file__).resolve().is_relative_to(installed)
           for module in (iikocloud, iikocloud_client))
raise SystemExit(pytest.main(["-q", "tests/unit"]))
""",
    )

    _command(manager, environment / "bin/ruff", "check", ".")
    _command(manager, python, "-m", "mypy", "iikocloud", "tests")
    return f"Проверенные пакеты:\n{origins}\nPython: {shlex.quote(str(python))}"


def _verify_sdk(sdk: Path) -> None:
    env_path = os.pathsep.join((str(sdk / "src"), str(sdk)))
    _command(sdk, sys.executable, "-m", "ruff", "check", "--no-cache", "tools", "tests")
    _command(sdk, sys.executable, "-m", "mypy", "tools/openapi_pipeline", pythonpath=env_path)
    group = [
        "tests/pipeline/test_evidence_candidate_writer.py",
        "tests/pipeline/test_evidence_candidate_contract.py",
        "tests/pipeline/test_evidence_candidate_store.py",
        "tests/pipeline/test_evidence_candidates.py",
        "tests/pipeline/test_evidence_analysis.py",
        "tests/pipeline/test_evidence_promotion_reader.py",
        "tests/capture",
        "tests/live_support",
    ]
    for path in group:
        args = (
            ["-k", "not locally_composed"]
            if path.endswith(("test_evidence_candidates.py", "test_evidence_analysis.py"))
            else []
        )
        _command(sdk, sys.executable, "-m", "pytest", "-q", path, *args, pythonpath=env_path)
    for test in (
        "test_evidence_candidates.py::test_builder_smoke_uses_public_locally_composed_candidate_without_fetch",
        "test_evidence_analysis.py::test_analyzer_smoke_uses_the_locally_composed_reviewed_schema_without_fetch",
    ):
        _command(
            sdk,
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "tests/pipeline/" + test,
            pythonpath=env_path,
        )
    _command(
        sdk,
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "tests",
        *("--ignore=" + name for name in group),
        pythonpath=env_path,
    )


def _managed(root: Path) -> set[str]:
    return {"src/" + name for name in load_generated_manifest(root / MANIFEST)["files"]}


def _prepare(roots: Roots, run: Path, body: bytes) -> tuple[list[Change], str, Callable[[], None]]:
    stages = run / "sdk", run / "manager"
    sdk, manager = stages
    snapshots = [
        _stage(root, stage, inputs)
        for root, stage, inputs in zip(roots, stages, (SDK_INPUTS, MANAGER_INPUTS), strict=True)
    ]
    paths = RepoPaths(sdk)
    old_files = _managed(sdk)
    candidate = json.loads(body)
    paths.candidate.parent.mkdir(parents=True, exist_ok=True)
    paths.candidate.write_bytes(body)
    inputs = pipeline.prepare_update_inputs(paths, candidate)
    if any(str(relative) not in REGISTRIES for relative in inputs):
        raise PipelineError("Generation proposed an unknown update destination")
    for relative, content in inputs.items():
        write_bytes_atomic(target(sdk, str(relative)), content)
    deps = pipeline.default_dependencies(offline=True, paths=paths)
    deps.fetch = lambda: FetchResult(sha256_bytes(body), paths.candidate, True)
    pipeline.sync(deps)
    _command(
        manager,
        sys.executable,
        "tools/generate_sdk_methods.py",
        "--effective",
        paths.effective,
        "--sdk-src",
        sdk / "src",
        "--output-dir",
        manager,
        pythonpath=str(sdk / "src"),
    )
    preview = paths.build / "bootstrap"
    for name, source in (
        ("types.overlay.yaml", "openapi/overlays/types.overlay.yaml"),
        ("operation-ids.yaml", "openapi/operation-ids.yaml"),
    ):
        write_bytes_atomic(preview / name, (sdk / source).read_bytes())
    write_bytes_atomic(
        preview / "model-collisions.yaml",
        pipeline._yaml_bytes({"collisions": pipeline._model_collisions(candidate)}),
    )
    write_bytes_atomic(sdk / ".secrets.baseline", generated_checksum_baseline(paths))
    secrets.verify_public_files(
        sdk, snapshots[0].keys() | _managed(sdk), secrets.load_known_secrets(roots[0])
    )
    _verify_sdk(sdk)
    verified = _verify_pair(sdk, manager, run)
    outputs = (
        old_files
        | _managed(sdk)
        | {MANIFEST, ".secrets.baseline", str(paths.upstream.relative_to(sdk))}
        | REGISTRIES,
        set(MANAGER_OUTPUTS),
    )
    changes = []
    for repo, (root, stage, names) in enumerate(zip(roots, stages, outputs, strict=True)):
        checked_inputs = (SDK_INPUTS, MANAGER_INPUTS)[repo]
        if _stage(root, None, checked_inputs) != snapshots[repo]:
            raise PipelineError(f"Inputs changed during preparation: {root}")
        baseline_file = target(root, STATE)
        previous = load_json(baseline_file) if baseline_file.exists() else {}
        dirty = _names(_git(root, "diff", "--name-only", "-z", "HEAD", "--"))
        untracked = _names(_git(root, "ls-files", "--others", "--exclude-standard", "-z"))
        accepted = {}
        for name in sorted(names):
            before = read(target(root, name))
            after = read(target(stage, name))
            if digest(before) != snapshots[repo].get(name):
                raise PipelineError(f"File changed during preparation: {root / name}")
            accepted[name] = digest(after)
            if before == after:
                continue
            if (name in dirty or name in untracked) and (
                name not in previous or previous[name] != digest(before)
            ):
                raise PipelineError(f"Preserve local edit before updating: {root / name}")
            changes.append(Change(repo, name, before, after))
        old_state = read(baseline_file)
        new_state = canonical_json_bytes(accepted)
        if old_state != new_state:
            changes.append(Change(repo, STATE, old_state, new_state))
    generated = MANAGER_OUTPUTS[0]
    new_methods = _method_names(manager / generated) - _method_names(roots[1] / generated)
    added = ", ".join(sorted(new_methods)) or "нет"
    removed = load_json(run / "upstream-diff.json")["diff"]["removed_operations"]
    warning = (
        "Отсутствуют в опубликованном описании iiko: " + ", ".join(removed) if removed else "нет"
    )
    final_inputs = [dict(snapshot) for snapshot in snapshots]
    for change in changes:
        if change.name == STATE:
            continue
        if change.after is None:
            final_inputs[change.repo].pop(change.name, None)
        else:
            final_inputs[change.repo][change.name] = sha256_bytes(change.after)

    def verify_inputs() -> None:
        for repo, inputs_for_repo in enumerate((SDK_INPUTS, MANAGER_INPUTS)):
            if _stage(roots[repo], None, inputs_for_repo) != final_inputs[repo]:
                raise PipelineError(f"Inputs changed during application: {roots[repo]}")

    return (
        changes,
        f"{verified}\nНовые методы менеджера: {added}\nПредупреждения: {warning}",
        verify_inputs,
    )


def _method_names(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    return {
        node.name
        for cls in ast.parse(path.read_bytes()).body
        if isinstance(cls, ast.ClassDef)
        for node in cls.body
        if isinstance(node, ast.AsyncFunctionDef) and not node.name.startswith("_")
    }


def _discard_failed_environment(environment: Path) -> None:
    if environment.is_dir() and not environment.is_symlink():
        shutil.rmtree(environment)


def update_local(sdk_root: Path, manager_root: Path, expected_sha256: str) -> str:
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
        raise PipelineError("Expected a 64-digit SHA-256")
    try:
        roots = sdk_root.resolve(strict=True), manager_root.resolve(strict=True)
    except OSError as error:
        raise PipelineError("Both repository paths must exist") from error
    _validate_roots(roots)
    with lock_roots(roots), ExitStack() as cleanup:
        directory = target(roots[0], "build/local-update")
        pending = directory / "pending.json"
        partner = target(roots[1], "build/local-update/pending-sdk")
        if partner.exists() and partner.read_bytes() != os.fsencode(roots[0]):
            raise PipelineError("Resume interrupted manager update with its original SDK")
        recover(roots, pending)
        partner.unlink(missing_ok=True)
        run = Path(tempfile.mkdtemp(prefix="pair-", dir=directory))
        cleanup.callback(_discard_failed_environment, run / "venv")
        body = _candidate(run / "public.json")
        actual = sha256_bytes(body)
        _report(roots, run, body)
        command = shlex.join(
            [
                "uv",
                "run",
                "--frozen",
                "python",
                "-m",
                "tools.openapi_pipeline",
                "update-local",
                "--manager",
                str(roots[1]),
                "--expected-sha256",
                actual,
            ]
        )
        if actual != expected_sha256.lower():
            raise PipelineError(
                f"SHA-256 mismatch: {actual}\n{run / 'upstream-diff.md'}\n{command}"
            )
        changes, verified, verify_inputs = _prepare(roots, run, body)
        files = "\n".join(str(roots[c.repo] / c.name) for c in changes if c.name != STATE)
        workspace = f"build/local-update/backups/{run.name}"
        backups = (
            "\n".join(
                f"{roots[c.repo] / c.name} → {roots[c.repo] / workspace / 'originals' / c.name}"
                for c in changes
                if c.before is not None
            )
            or "нет"
        )
        interpreter = shlex.quote(str(run / "venv/bin/python"))
        launch = f"cd {shlex.quote(str(roots[1]))} && {interpreter} -I main.py"
        result = (
            f"SHA-256: {actual}\n{verified}\nИзменённые файлы:\n{files}\n"
            f"Исходные файлы и резервные копии:\n{backups}\n"
            f"Изменения API: {run / 'upstream-diff.md'}\nЗапуск: {launch}\nПовтор: {command}"
        )
        report = run / "pair-report.txt"
        cleanup.callback(report.unlink, missing_ok=True)
        write_bytes_atomic(report, (result + "\n").encode())
        backup_report = run / "backup-paths.txt"
        if backups != "нет":
            write_bytes_atomic(backup_report, (backups + "\n").encode(), mode=0o600)
        write_bytes_atomic(partner, os.fsencode(roots[0]), mode=0o600)
        try:
            apply(roots, pending, changes, verify_inputs, workspace=workspace)
        except (OSError, PipelineError) as error:
            if backup_report.exists():
                raise PipelineError(f"{error}\nПути резервных копий: {backup_report}") from error
            raise
        finally:
            if not pending.exists():
                partner.unlink(missing_ok=True)
        cleanup.pop_all()
        return f"{result}\nПолный отчёт: {report}"
