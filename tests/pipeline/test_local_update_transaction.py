import pytest

from tools.openapi_pipeline import local_transaction as tx
from tools.openapi_pipeline.errors import PipelineError


def pair(tmp_path):
    roots = (tmp_path / "sdk", tmp_path / "manager")
    for root in roots:
        root.mkdir()
        (root / "out").write_bytes(b"old")
    return roots


def test_interrupted_pair_preserves_later_edit(tmp_path, monkeypatch):
    roots = pair(tmp_path)
    pending = tmp_path / "pending.json"
    changes = [tx.Change(i, "out", b"old", b"new") for i in range(2)]
    real = tx.replace

    def fail(path, *args):
        if path == roots[1] / "out":
            raise KeyboardInterrupt
        real(path, *args)

    monkeypatch.setattr(tx, "replace", fail)
    with pytest.raises(KeyboardInterrupt):
        tx.apply(roots, pending, changes)
    (roots[1] / "out").write_bytes(b"user")
    tx.recover(roots, pending)
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"user"]


def test_conflict_before_apply_and_concurrent_lock(tmp_path):
    roots = pair(tmp_path)
    with tx.lock_roots(roots), pytest.raises(PipelineError), tx.lock_roots(roots):
        pytest.fail("locked twice")
    (roots[1] / "out").write_bytes(b"user")
    with pytest.raises(PipelineError):
        tx.apply(
            roots, tmp_path / "pending", [tx.Change(i, "out", b"old", b"new") for i in range(2)]
        )
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"user"]


def test_failure_in_second_repository_rolls_back_immediately(tmp_path, monkeypatch):
    roots = pair(tmp_path)
    pending = tmp_path / "pending.json"
    real = tx.replace

    def fail(path, *args):
        if path == roots[1] / "out":
            raise OSError("disk full")
        real(path, *args)

    monkeypatch.setattr(tx, "replace", fail)
    with pytest.raises(OSError, match="disk full"):
        tx.apply(roots, pending, [tx.Change(i, "out", b"old", b"new") for i in range(2)])
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"old"]
    assert not pending.exists()


def test_new_and_removed_files_recover_after_process_exit(tmp_path):
    import multiprocessing
    import os

    roots = pair(tmp_path)
    pending = tmp_path / "pending.json"
    real = tx.replace

    def interrupt(path, *args):
        real(path, *args)
        if path == roots[1] / "nested/new":
            os._exit(8)

    def run():
        tx.replace = interrupt
        with tx.lock_roots(roots):
            tx.apply(
                roots,
                pending,
                [tx.Change(0, "out", b"old", None), tx.Change(1, "nested/new", None, b"new")],
            )

    (roots[0] / "out").chmod(0o750)
    child = multiprocessing.get_context("fork").Process(target=run)
    child.start()
    child.join(10)
    assert child.exitcode == 8
    with tx.lock_roots(roots):
        tx.recover(roots, pending)
    assert (roots[0] / "out").read_bytes() == b"old"
    assert (roots[0] / "out").stat().st_mode & 0o777 == 0o750
    assert not (roots[1] / "nested").exists()


def test_editor_save_while_writing_cursor_is_never_lost(tmp_path, monkeypatch):
    roots = pair(tmp_path)
    pending = tmp_path / "pending.json"
    real = tx.write_bytes_atomic

    def save(path, data, mode=0o644):
        real(path, data, mode)
        if path == pending.with_suffix(".cursor") and data == b"2":
            (roots[1] / "out").write_bytes(b"user")

    monkeypatch.setattr(tx, "write_bytes_atomic", save)
    with pytest.raises(PipelineError, match="changed"):
        tx.apply(roots, pending, [tx.Change(i, "out", b"old", b"new") for i in range(2)])
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"user"]


def test_commit_rechecks_inputs_and_restores_pair(tmp_path):
    roots = pair(tmp_path)
    source = roots[0] / "generator.py"
    source.write_bytes(b"reviewed")
    changes = [tx.Change(i, "out", b"old", b"new") for i in range(2)]

    def verify():
        source.write_bytes(b"independent edit")
        raise PipelineError("Inputs changed during application")

    with pytest.raises(PipelineError, match="Inputs changed"):
        tx.apply(roots, tmp_path / "pending.json", changes, verify)
    assert source.read_bytes() == b"independent edit"
    assert [(root / "out").read_bytes() for root in roots] == [b"old", b"old"]


@pytest.mark.parametrize("rollback", [False, True])
def test_original_descriptor_remains_named_after_completion(tmp_path, rollback):
    roots = pair(tmp_path)
    name = "out"
    path = roots[0] / name
    workspace = "build/local-update/backups/regression"
    pending = tmp_path / "pending.json"

    def check():
        if rollback:
            raise PipelineError("conflict")

    with path.open("r+b") as editor:
        changes = [tx.Change(0, name, b"old", b"new")]
        if rollback:
            with pytest.raises(PipelineError, match="conflict"):
                tx.apply(roots, pending, changes, check, workspace=workspace)
        else:
            tx.apply(roots, pending, changes, check, workspace=workspace)
        editor.write(b"late save")
        editor.flush()
        backup = roots[0] / workspace / "originals" / name
        assert backup.read_bytes() == b"late save"
        assert path.read_bytes() == (b"old" if rollback else b"new")
        assert path.stat().st_nlink == 1

    tx.apply(roots, pending, [], workspace="build/local-update/backups/no-change")
    assert not (roots[0] / "build/local-update/backups/no-change").exists()
