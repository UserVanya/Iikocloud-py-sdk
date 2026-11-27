"""Recoverable, per-file promotion across two local working directories."""

from __future__ import annotations

import errno
import fcntl
import os
import shutil
import uuid
from collections.abc import Callable, Iterator
from contextlib import ExitStack, contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import PipelineError
from .io import load_json, sha256_bytes, write_bytes_atomic, write_json_atomic

Roots = tuple[Path, Path]


def target(root: Path, name: str) -> Path:
    relative = Path(name)
    path = root / relative
    if (
        not relative.parts
        or relative.is_absolute()
        or ".." in relative.parts
        or path.resolve(strict=False) != path
        or path.is_symlink()
    ):
        raise PipelineError(f"Unsafe local update path: {path}")
    return path


def read(path: Path) -> bytes | None:
    if path.is_symlink():
        raise PipelineError(f"Unexpected symbolic link: {path}")
    return path.read_bytes() if path.exists() else None


def replace(path: Path, change: Change, slot: Path) -> None:
    # The rename captures the file at the instant of displacement, including an
    # editor save after the last preflight. Publishing by link never overwrites
    # another save in the resulting gap.
    if change.before is not None:
        original = slot.parent / "originals" / change.name
        original.parent.mkdir(parents=True, exist_ok=True)
        path.rename(original)
        if read(original) != change.before:
            raise PipelineError(f"File changed during application: {path}")
    if change.after is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(slot / "next", path)
        except FileExistsError as error:
            raise PipelineError(f"File changed during application: {path}") from error
        (slot / "installed").touch()


@contextmanager
def lock_roots(roots: Roots) -> Iterator[None]:
    with ExitStack() as stack:
        for root in sorted(roots):
            directory = target(root, "build/local-update")
            directory.mkdir(parents=True, exist_ok=True)
            lock = stack.enter_context(target(root, "build/local-update/lock").open("a+b"))
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise PipelineError(f"Local update already running in {root}") from error
        yield


@dataclass(frozen=True)
class Change:
    repo: int
    name: str
    before: bytes | None
    after: bytes | None


def digest(body: bytes | None) -> str | None:
    return sha256_bytes(body) if body is not None else None


def _restore(source: Path, path: Path) -> bool:
    """Install a preserved inode only if the working path is still vacant."""
    try:
        os.link(source, path, follow_symlinks=False)
    except FileExistsError:
        return path.samefile(source)
    return True


def _undo(path: Path, slot: Path, item: dict[str, Any]) -> list[str]:
    new = slot / "next"
    old = slot.parent / "originals" / item["name"]
    undo = slot.parent / "rolled-back" / item["name"]
    conflicts: list[str] = []
    if (slot / "installed").exists() and not path.exists() and not undo.exists():
        # The newly published file was subsequently deleted by the editor.
        return conflicts
    # Rename keeps an editor save that races even this recovery check.
    if (
        not undo.exists()
        and new.exists()
        and path.exists()
        and path.samefile(new)
        and digest(read(path)) == item["after"]
    ):
        undo.parent.mkdir(parents=True, exist_ok=True)
        with suppress(FileNotFoundError):
            path.rename(undo)
    if (
        undo.exists()
        and (not undo.samefile(new) or digest(read(undo)) != item["after"])
        and not _restore(undo, path)
    ):
        conflicts.append(str(undo))
    if old.exists():
        if not path.exists():
            # The working copy must be independent: future writes on a displaced
            # open descriptor belong to the named backup even after rollback.
            restored = slot / "restored"
            shutil.copy2(old, restored)
            _restore(restored, path)
        if digest(read(path)) != digest(read(old)) and digest(read(old)) != item["before"]:
            conflicts.append(str(old))
    return conflicts


def _discard_slots(roots: Roots, workspace: str, records: list[dict[str, Any]]) -> None:
    # Only remove update-owned scratch. "originals" and "rolled-back" preserve
    # the actual displaced inodes and retain writes by pre-existing descriptors.
    for index, record in enumerate(records):
        shutil.rmtree(target(roots[record["repo"]], f"{workspace}/{index}"), ignore_errors=True)
    for root in roots:
        with suppress(FileNotFoundError, OSError):
            target(root, workspace).rmdir()


def recover(roots: Roots, pending: Path) -> None:
    if not pending.exists():
        return
    journal = load_json(pending)
    if journal["roots"] != [str(root) for root in roots]:
        raise PipelineError("Resume interrupted update with its original repository pair")
    cursor = pending.with_suffix(".cursor")
    count = int(cursor.read_text()) if cursor.exists() else 0
    conflicts: list[str] = []
    for index in reversed(range(count)):
        item = journal["changes"][index]
        root = roots[item["repo"]]
        path = target(root, item["name"])
        slot = target(root, f"{journal['workspace']}/{index}")
        conflicts.extend(_undo(path, slot, item))
        for directory in item["parents"]:
            try:
                target(root, directory).rmdir()
            except OSError as error:
                if error.errno not in (errno.ENOENT, errno.ENOTEMPTY):
                    raise
    pending.unlink()
    cursor.unlink(missing_ok=True)
    _discard_slots(roots, journal["workspace"], journal["changes"])
    if conflicts:
        raise PipelineError("Conflicting editor versions preserved at: " + ", ".join(conflicts))


def apply(
    roots: Roots,
    pending: Path,
    changes: list[Change],
    validate: Callable[[], None] | None = None,
    *,
    workspace: str | None = None,
) -> None:
    if pending.exists():
        raise PipelineError("Local update requires recovery")
    if not changes:
        if validate is not None:
            validate()
        return
    workspace = workspace or ("build/local-update/backups/" + uuid.uuid4().hex)
    for repo in {change.repo for change in changes}:
        target(roots[repo], workspace).mkdir(mode=0o700, parents=True)

    records = []
    for index, change in enumerate(changes):
        root = roots[change.repo]
        path = target(root, change.name)
        if read(path) != change.before:
            raise PipelineError(f"File changed during preparation: {path}")
        slot = target(root, f"{workspace}/{index}")
        slot.mkdir(parents=True, mode=0o700)
        if change.after is not None:
            mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
            write_bytes_atomic(slot / "next", change.after, mode)
        records.append(
            {
                "repo": change.repo,
                "name": change.name,
                "after": digest(change.after),
                "before": digest(change.before),
                "parents": [
                    parent.relative_to(root).as_posix()
                    for parent in path.parents
                    if not parent.exists()
                ],
            }
        )
    cursor = pending.with_suffix(".cursor")
    cursor.unlink(missing_ok=True)
    write_json_atomic(
        pending,
        {"roots": list(map(str, roots)), "workspace": workspace, "changes": records},
        mode=0o600,
    )
    try:
        for index, change in enumerate(changes):
            root = roots[change.repo]
            path = target(root, change.name)
            write_bytes_atomic(cursor, str(index + 1).encode(), mode=0o600)
            replace(path, change, target(root, f"{workspace}/{index}"))
        if validate is not None:
            validate()
    except Exception:
        recover(roots, pending)
        raise
    pending.unlink()
    cursor.unlink(missing_ok=True)
    _discard_slots(roots, workspace, records)
