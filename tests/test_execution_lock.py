"""Trava de execução verificada com processos reais, sem inferência."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import pytest

from app.runner import (
    ConcurrentExecutionError,
    ExecutionLock,
    ExecutionStatus,
    PipelineRequest,
    PipelineRunner,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
BLOCKED_EXIT_CODE = 3

HOLDER_CODE = """
import sys
import time
from pathlib import Path

from app.runner import ExecutionLock

with ExecutionLock(Path(sys.argv[1])):
    Path(sys.argv[2]).write_text("pronto", encoding="utf-8")
    time.sleep(60)
"""

ATTEMPT_CODE = f"""
import sys
from pathlib import Path

from app.runner import ConcurrentExecutionError, ExecutionLock

try:
    with ExecutionLock(Path(sys.argv[1])):
        pass
except ConcurrentExecutionError:
    sys.exit({BLOCKED_EXIT_CODE})
"""


def _python(code: str, *args: Path) -> list[str]:
    return [sys.executable, "-c", code, *(str(arg) for arg in args)]


def _wait_until(condition: object, timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():  # type: ignore[operator]
            return True
        time.sleep(0.1)
    return False


@contextmanager
def _lock_holder(lock_path: Path, tmp_path: Path) -> Iterator[subprocess.Popen[bytes]]:
    ready = tmp_path / "pronto.txt"
    holder = subprocess.Popen(
        _python(HOLDER_CODE, lock_path, ready),
        cwd=REPOSITORY_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        if not _wait_until(ready.exists, timeout=10):
            holder.kill()
            _out, err = holder.communicate(timeout=10)
            pytest.fail(f"Processo detentor não adquiriu a trava: {err.decode()}")
        yield holder
    finally:
        if holder.poll() is None:
            holder.kill()
        holder.wait(timeout=10)
        if holder.stderr is not None:
            holder.stderr.close()


def _try_acquire(lock_path: Path) -> bool:
    try:
        with ExecutionLock(lock_path):
            return True
    except ConcurrentExecutionError:
        return False


def test_second_process_is_blocked_while_first_holds_lock(tmp_path: Path) -> None:
    lock_path = tmp_path / "data" / ".processing.lock"

    with _lock_holder(lock_path, tmp_path):
        attempt = subprocess.run(
            _python(ATTEMPT_CODE, lock_path),
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            timeout=30,
            check=False,
        )

    assert attempt.returncode == BLOCKED_EXIT_CODE, attempt.stderr.decode()


@pytest.mark.skipif(os.name != "nt", reason="msvcrt trava também entre handles")
def test_lock_is_held_against_this_process_on_windows(tmp_path: Path) -> None:
    lock_path = tmp_path / "data" / ".processing.lock"

    with _lock_holder(lock_path, tmp_path):
        assert _try_acquire(lock_path) is False


def test_lock_is_released_after_holder_is_killed(tmp_path: Path) -> None:
    lock_path = tmp_path / "data" / ".processing.lock"

    with _lock_holder(lock_path, tmp_path) as holder:
        holder.kill()
        holder.wait(timeout=10)

        assert _wait_until(lambda: _try_acquire(lock_path), timeout=5)
    assert lock_path.is_file()


def test_runner_rejects_execution_while_other_process_holds_lock(
    tmp_path: Path,
) -> None:
    work = tmp_path / "data" / "work" / "session"
    work.mkdir(parents=True)
    (tmp_path / "run.py").write_text("# CLI simulada", encoding="utf-8")
    input_path = work / "entrada.mp4"
    model_path = work / "modelo.pt"
    input_path.write_bytes(b"video")
    model_path.write_bytes(b"modelo")
    request = PipelineRequest(
        input_path, tmp_path / "data" / "outputs" / "resultado.mp4", model_path
    )
    runner = PipelineRunner(tmp_path)

    with (
        _lock_holder(runner.lock_path, tmp_path),
        patch("app.runner.probe_video"),
        patch("app.runner.validate_model"),
        patch("app.runner.subprocess.run") as run_mock,
    ):
        result = runner.execute(request)

    assert result.status == ExecutionStatus.FAILED
    assert "andamento" in (result.message or "")
    run_mock.assert_not_called()
