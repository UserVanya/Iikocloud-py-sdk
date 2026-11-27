from __future__ import annotations

import fcntl
import json
import os
import subprocess
from collections.abc import Callable
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Protocol

from .errors import PipelineError
from .fetch import DEFAULT_MAX_RESPONSE_BYTES, fetch_candidate
from .io import sha256_bytes
from .pipeline import UPSTREAM_SCHEMA_URL
from .reports import build_upstream_report, render_upstream_markdown

REPOSITORY = "UserVanya/Iikocloud-py-sdk"
BASE_URL = (
    f"https://raw.githubusercontent.com/{REPOSITORY}/main/openapi/upstream/iikocloud.openapi.json"
)
MARKER = "<!-- iikocloud-sdk:upstream-drift -->"
TITLE = "Изменилось публичное описание API iikoCloud"
ISSUES_API = f"repos/{REPOSITORY}/issues"


class IssueTracker(Protocol):
    def list_open(self) -> list[dict[str, Any]]: ...
    def create(self, title: str, body: str) -> None: ...
    def edit(self, number: int, *, body: str | None = None, close: bool = False) -> None: ...


def _github(
    endpoint: str,
    *,
    method: str = "GET",
    payload: dict[str, str] | None = None,
    paginate: bool = False,
) -> Any:
    command = ["gh", "api", "--hostname", "github.com", "--method", method, endpoint]
    if paginate:
        command.extend(["--paginate", "--jq", "@json"])
    if payload is not None:
        command.extend(["--input", "-"])
    try:
        completed = subprocess.run(
            command,
            input=json.dumps(payload) if payload is not None else None,
            text=True,
            capture_output=True,
            timeout=120,
            check=True,
        )
        if paginate:
            return [json.loads(page) for page in completed.stdout.splitlines() if page.strip()]
        return json.loads(completed.stdout)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise PipelineError(
            "GitHub не подтвердил запрос. Проверьте сеть и доступ gh к задачам SDK."
        ) from error


class GitHubIssues:
    def list_open(self) -> list[dict[str, Any]]:
        pages = _github(f"{ISSUES_API}?state=open&per_page=100", paginate=True)
        if not isinstance(pages, list) or not pages:
            raise PipelineError("GitHub вернул неполный список страниц задач")
        issues: list[dict[str, Any]] = []
        for page in pages:
            if not isinstance(page, list):
                raise PipelineError("GitHub вернул неполную страницу задач")
            for issue in page:
                if not isinstance(issue, dict) or not isinstance(issue.get("number"), int):
                    raise PipelineError("GitHub вернул задачу без номера")
                if "pull_request" in issue:
                    continue
                if "body" not in issue or not isinstance(issue.get("title"), str):
                    raise PipelineError("GitHub вернул задачу без описания или заголовка")
                if issue["body"] is not None and not isinstance(issue["body"], str):
                    raise PipelineError("GitHub вернул нечитаемое описание задачи")
                # Only repository maintainers can own the notification thread.
                if not isinstance(issue.get("author_association"), str):
                    raise PipelineError("GitHub вернул задачу без сведений об авторе")
                if issue["author_association"] in {"OWNER", "MEMBER", "COLLABORATOR"}:
                    issues.append(issue)
        return issues

    def create(self, title: str, body: str) -> None:
        saved = _github(ISSUES_API, method="POST", payload={"title": title, "body": body})
        if not (
            isinstance(saved, dict)
            and type(saved.get("number")) is int
            and saved["number"] > 0
            and saved.get("title") == title
            and saved.get("body") == body
            and saved.get("state") == "open"
        ):
            raise PipelineError("GitHub вернул неполное подтверждение создания задачи")

    def edit(self, number: int, *, body: str | None = None, close: bool = False) -> None:
        payload = {"state": "closed"} if close else {}
        if body is not None:
            payload["body"] = body
        saved = _github(f"{ISSUES_API}/{number}", method="PATCH", payload=payload)
        if not (
            isinstance(saved, dict)
            and saved.get("number") == number
            and all(saved.get(key) == value for key, value in payload.items())
        ):
            raise PipelineError("GitHub вернул неполное подтверждение изменения задачи")


def _body(
    base: dict[str, Any],
    upstream: dict[str, Any],
    base_hash: str,
    upstream_hash: str,
    today: date,
) -> str:
    report = build_upstream_report(base, upstream)
    difference = report["diff"]
    lines = [
        MARKER,
        f"<!-- pair {base_hash} {upstream_hash} -->",
        "",
        f"Проверка {today.isoformat()}. Принятый снимок основной ветки и схема iiko различаются.",
        "",
        f"- В основной ветке SDK `{base_hash}`",
        f"- Опубликовано iiko `{upstream_hash}`",
        "",
        "Обновление из корня SDK после просмотра изменений",
        "",
        "```bash",
        "uv run --frozen python -m tools.openapi_pipeline update-local "
        f"--manager ../Iikocloud-manager --expected-sha256 {upstream_hash}",
        "```",
        "",
        "| Изменения | Добавлено | Снято | Изменено |",
        "|---|---:|---:|---:|",
    ]
    for name, label in (("operations", "Операции"), ("schemas", "Модели")):
        counts = [len(difference[f"{key}_{name}"]) for key in ("added", "removed", "changed")]
        lines.append(f"| {label} | {counts[0]} | {counts[1]} | {counts[2]} |")
    lines.extend(["", render_upstream_markdown(report)])
    return "\n".join(lines)


def _issue_body(body: str) -> str:
    if len(body.encode()) > 60_000:
        body = body.encode()[:59_000].decode(errors="ignore").rsplit("\n", 1)[0]
        body += (
            "\n\nПолный отчёт доступен из каталога SDK через "
            "`uv run --frozen python -m tools.openapi_pipeline notify-upstream`."
        )
    return body


def check_upstream(
    root: Path,
    *,
    base_file: Path | None = None,
    upstream_file: Path | None = None,
    tracker: IssueTracker | None = None,
    download: Callable[[str, Path], object] = fetch_candidate,
    today: date | None = None,
) -> str:
    if (base_file is None) != (upstream_file is None):
        raise PipelineError("Для автономной проверки укажите --base-file и --upstream-file")
    if base_file is not None and tracker is not None:
        raise PipelineError("Запись задач допускается только по публичным сетевым источникам")
    directory = root / "build/notifications"
    directory.mkdir(parents=True, exist_ok=True)
    lock_dir = directory
    if tracker is not None:
        state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
        lock_dir = state / "iikocloud-sdk"
        lock_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (lock_dir / "check.lock").open("a") as lock, TemporaryDirectory(dir=directory) as temp:
        fcntl.flock(lock, fcntl.LOCK_EX)
        documents = [Path(temp) / name for name in ("base.json", "upstream.json")]
        try:
            for url, destination, source in zip(
                (BASE_URL, UPSTREAM_SCHEMA_URL), documents, (base_file, upstream_file), strict=True
            ):
                if source is None:
                    download(url, destination)
                else:
                    with source.open("rb") as stream:
                        body_bytes = stream.read(DEFAULT_MAX_RESPONSE_BYTES + 1)

                    def saved_body(_url: str, _timeout: float, data: bytes = body_bytes) -> bytes:
                        return data

                    fetch_candidate(url, destination, opener=saved_body)

            base, upstream = [path.read_bytes() for path in documents]
            base_hash, upstream_hash = sha256_bytes(base), sha256_bytes(upstream)
            body = ""
            if base_hash != upstream_hash:
                body = _body(
                    json.loads(base),
                    json.loads(upstream),
                    base_hash,
                    upstream_hash,
                    today or date.today(),
                )
        except (OSError, ValueError) as error:
            raise PipelineError("Не удалось получить или прочитать обе публичные схемы") from error
        if tracker is not None:
            _reconcile(tracker, _issue_body(body))
        return body or "Принятый снимок основной ветки SDK совпадает с публичной схемой iiko."


def _reconcile(tracker: IssueTracker, body: str) -> None:
    matching = sorted(
        (
            issue
            for issue in tracker.list_open()
            if (issue.get("body") or "").startswith(MARKER + "\n")
        ),
        key=lambda issue: issue["number"],
    )
    if body and not matching:
        tracker.create(TITLE, body)
        return
    if body:
        main = matching.pop(0)
        if main["body"].splitlines()[:2] != body.splitlines()[:2]:
            tracker.edit(main["number"], body=body)
    for issue in matching:
        tracker.edit(issue["number"], close=True)
