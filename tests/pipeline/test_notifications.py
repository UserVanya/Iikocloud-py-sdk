from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from tools.openapi_pipeline import cli
from tools.openapi_pipeline.errors import PipelineError
from tools.openapi_pipeline.io import sha256_bytes


@pytest.fixture(autouse=True)
def isolated_state(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "user-state"))


def schema(route: str) -> bytes:
    document = {
        "openapi": "3.0.1",
        "info": {"title": "Demo", "version": "1"},
        "paths": {route: {"post": {"responses": {"200": {"description": "OK"}}}}},
    }
    return json.dumps(document).encode()


def test_notification_cli_requires_explicit_issue_writes() -> None:
    parser = cli.build_parser()
    parsed = parser.parse_args(["notify-upstream"])
    assert parsed.write_issues is False
    assert parser.parse_args(["notify-upstream", "--write-issues"]).write_issues is True


def test_one_issue_follows_new_snapshots_and_closes_after_acceptance(tmp_path: Path) -> None:
    from tools.openapi_pipeline.notifications import check_upstream

    api_base = schema("/old")
    date_checked = date(2026, 11, 26)
    documents = [api_base, schema("/first")]
    writes: list[tuple[str, int]] = []
    existing: list[dict[str, Any]] = []

    def download(_url: str, destination: Path) -> None:
        destination.write_bytes(documents.pop(0))

    class Issues:
        def list_open(self) -> list[dict[str, Any]]:
            return [issue.copy() for issue in existing]

        def create(self, title: str, body: str) -> None:
            existing.append({"number": 7, "title": title, "body": body})
            writes.append(("create", 7))

        def edit(self, number: int, *, body: str | None = None, close: bool = False) -> None:
            assert number == 7
            if close:
                existing.clear()
            elif body is not None:
                existing[0]["body"] = body
            writes.append(("close" if close else "edit", number))

    tracker = Issues()

    def run(today: date = date_checked) -> str:
        return check_upstream(tmp_path, tracker=tracker, download=download, today=today)

    run()
    assert writes == [("create", 7)]
    first_body = existing[0]["body"]
    assert "/first" in first_body and "/old" in first_body
    assert "--expected-sha256 " + sha256_bytes(schema("/first")) in first_body
    documents.extend([api_base, schema("/first")])
    run(date(2026, 11, 27))
    assert writes == [("create", 7)]
    documents.extend([api_base, schema("/second")])
    run()
    assert writes[-1] == ("edit", 7)
    assert "/second" in existing[0]["body"]
    documents.extend([schema("/second"), schema("/second")])
    run()
    assert writes == [("create", 7), ("edit", 7), ("close", 7)]


def test_notification_source_failure_precedes_issue_changes(tmp_path: Path) -> None:
    from tools.openapi_pipeline.notifications import check_upstream

    class NoRequests:
        def list_open(self) -> list[dict[str, Any]]:
            pytest.fail("GitHub must be untouched when the schema download fails")

    def unavailable(_url: str, _destination: Path) -> None:
        raise OSError("offline")

    with pytest.raises(PipelineError):
        check_upstream(tmp_path, tracker=NoRequests(), download=unavailable)


def test_incomplete_github_response_does_not_prepare_duplicate_issue(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tools.openapi_pipeline import notifications

    incomplete = [
        [{"number": 8, "title": "missing author metadata", "body": notifications.MARKER}]
    ]
    monkeypatch.setattr(notifications, "_github", lambda *args, **kwargs: incomplete)
    with pytest.raises(PipelineError):
        notifications.GitHubIssues().list_open()


def test_duplicate_marked_issues_converge_and_user_issue_stays_open(tmp_path: Path) -> None:
    from tools.openapi_pipeline.notifications import MARKER, check_upstream

    closed: list[int] = []
    edited: list[int] = []

    class Tracker:
        def list_open(self) -> list[dict[str, Any]]:
            return [
                {"number": 8, "body": MARKER + "\nold"},
                {"number": 1, "body": "regular user issue"},
                {"number": 5, "body": MARKER + "\nother"},
            ]

        def create(self, title: str, body: str) -> None:
            pytest.fail("must reuse existing issue")

        def edit(self, number: int, *, body: str | None = None, close: bool = False) -> None:
            (closed if close else edited).append(number)

    documents = iter([schema("/base"), schema("/update")])
    check_upstream(
        tmp_path, tracker=Tracker(), download=lambda _, p: p.write_bytes(next(documents))
    )
    assert edited == [5]
    assert closed == [8]


def test_overlapping_timer_and_manual_check_create_one_issue(tmp_path: Path) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from tools.openapi_pipeline.notifications import BASE_URL, check_upstream

    existing: list[dict[str, Any]] = []
    entered = Event()
    release = Event()

    class Tracker:
        def list_open(self) -> list[dict[str, Any]]:
            return existing.copy()

        def create(self, title: str, body: str) -> None:
            entered.set()
            assert release.wait(timeout=5)
            existing.append({"number": 1, "title": title, "body": body})

        def edit(self, number: int, *, body: str | None = None, close: bool = False) -> None:
            pytest.fail("second check should find the managed issue")

    def run() -> str:
        return check_upstream(
            tmp_path,
            tracker=Tracker(),
            download=lambda url, path: path.write_bytes(schema("/a" if url == BASE_URL else "/b")),
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(run)
        assert entered.wait(timeout=5)
        second = executor.submit(run)
        release.set()
        assert first.result(timeout=5) == second.result(timeout=5)
    assert len(existing) == 1


def test_read_all_pages_with_installed_gh_syntax(monkeypatch: pytest.MonkeyPatch) -> None:
    import subprocess

    from tools.openapi_pipeline import notifications

    def run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        assert "--paginate" in command
        assert "--slurp" not in command
        return subprocess.CompletedProcess(command, 0, '[{"number":1}]\n[{"number":2}]\n')

    monkeypatch.setattr(subprocess, "run", run)
    assert notifications._github("repos/test/test/issues", paginate=True) == [
        [{"number": 1}],
        [{"number": 2}],
    ]


@pytest.mark.parametrize("result", [{}, None, {"number": 99, "body": "other", "state": "closed"}])
def test_github_requires_a_matching_mutation_receipt(
    result: object,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tools.openapi_pipeline import notifications

    monkeypatch.setattr(notifications, "_github", lambda *args, **kwargs: result)
    github = notifications.GitHubIssues()
    with pytest.raises(PipelineError):
        github.create("title", "body")
    with pytest.raises(PipelineError):
        github.edit(3, body="body")
    with pytest.raises(PipelineError):
        github.edit(3, close=True)


def test_offline_preview_reads_only_the_two_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from tools.openapi_pipeline import notifications
    from tools.openapi_pipeline.paths import RepoPaths

    monkeypatch.setattr(cli.RepoPaths, "discover", lambda: RepoPaths(tmp_path))
    monkeypatch.setattr(notifications, "_github", lambda *a, **kw: pytest.fail("online GitHub"))
    import urllib.request

    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **kw: pytest.fail("online HTTP"))
    base, upstream = tmp_path / "old.json", tmp_path / "new.json"
    base.write_bytes(schema("/accepted"))
    upstream.write_bytes(schema("/candidate"))
    args = ["notify-upstream", "--base-file", str(base), "--upstream-file", str(upstream)]
    assert cli.main(args) == 0
    body = capsys.readouterr().out
    assert "/accepted" in body and sha256_bytes(upstream.read_bytes()) in body
    assert cli.main([*args, "--write-issues"]) == 2
    assert cli.main(["notify-upstream", "--base-file", str(base)]) == 2


def test_checkouts_share_one_user_lock(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from tools.openapi_pipeline import notifications

    class Empty:
        def list_open(self) -> list[dict[str, Any]]:
            return []

    inodes = []
    real_lock = notifications.fcntl.flock

    def record_lock(file, flags):
        if flags == notifications.fcntl.LOCK_EX:
            import os

            inodes.append(os.fstat(file.fileno()).st_ino)
        real_lock(file, flags)

    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "user-state"))
    monkeypatch.setattr(notifications.fcntl, "flock", record_lock)
    for name in ("checkout-one", "checkout-two"):
        notifications.check_upstream(
            tmp_path / name,
            tracker=Empty(),
            download=lambda _, p: p.write_bytes(schema("/same")),
        )
    assert len(inodes) == 2 and inodes[0] == inodes[1]
