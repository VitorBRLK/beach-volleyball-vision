"""Encerramento do filho com o processo pai, com processos reais e sem inferência."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import pytest

from app.process_guard import run_guarded
from app.runner import ConcurrentExecutionError, ExecutionLock

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]

# Imita run.py: abre o parcial e dá sinais de vida por tempo limitado.
FAKE_CLI = """
import sys
import time
from pathlib import Path

out = Path(sys.argv[sys.argv.index("--out") + 1])
root = Path(__file__).parent
with out.with_name(f".{out.stem}.abc.partial.mp4").open("wb") as partial:
    partial.write(b"parcial")
    partial.flush()
    for beat in range(120):
        (root / "sinal.txt").write_text(str(beat), encoding="utf-8")
        time.sleep(0.1)
"""

# Imita o Streamlit: executa o runner de verdade; só a validação é simulada.
PARENT_CODE = """
import os
import sys
from pathlib import Path
from unittest.mock import patch

from app.runner import PipelineRequest, PipelineRunner

root = Path(sys.argv[1])
(root / "pai.txt").write_text(str(os.getpid()), encoding="utf-8")
work = root / "data" / "work" / "session"
request = PipelineRequest(
    work / "entrada.mp4", root / "data" / "outputs" / "resultado.mp4", work / "modelo.pt"
)
with patch("app.runner.probe_video"), patch("app.runner.validate_model"):
    PipelineRunner(root).execute(request)
"""


def _wait_until(condition: Callable[[], bool], timeout: float) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.1)
    return False


def _try_acquire(lock_path: Path) -> bool:
    try:
        with ExecutionLock(lock_path):
            return True
    except ConcurrentExecutionError:
        return False


@pytest.mark.skipif(os.name != "nt", reason="Job Object existe somente no Windows")
def test_child_dies_when_parent_is_killed(tmp_path: Path) -> None:
    work = tmp_path / "data" / "work" / "session"
    work.mkdir(parents=True)
    (work / "entrada.mp4").write_bytes(b"video")
    (work / "modelo.pt").write_bytes(b"modelo")
    (tmp_path / "run.py").write_text(FAKE_CLI, encoding="utf-8")
    heartbeat = tmp_path / "sinal.txt"
    lock_path = tmp_path / "data" / ".processing.lock"

    parent = subprocess.Popen(
        [sys.executable, "-c", PARENT_CODE, str(tmp_path)], cwd=REPOSITORY_ROOT
    )
    try:
        assert _wait_until(heartbeat.exists, timeout=20), "O filho não iniciou."
        assert _try_acquire(lock_path) is False
    finally:
        # Na .venv do Windows, parent.pid é o iniciador; o detentor é outro PID.
        os.kill(int((tmp_path / "pai.txt").read_text(encoding="utf-8")), signal.SIGTERM)
        parent.wait(timeout=10)

    assert _wait_until(lambda: _try_acquire(lock_path), timeout=5)
    time.sleep(0.5)
    last_beat = heartbeat.read_text(encoding="utf-8")
    time.sleep(1)
    assert heartbeat.read_text(encoding="utf-8") == last_beat, "O filho ficou órfão."


def test_run_guarded_returns_exit_code_and_output(tmp_path: Path) -> None:
    with (tmp_path / "log.txt").open("w+b") as log:
        code = run_guarded(
            [sys.executable, "-c", "print('saida'); raise SystemExit(7)"], tmp_path, log
        )
        log.seek(0)
        assert log.read().strip() == b"saida"
    assert code == 7


@pytest.mark.skipif(os.name != "nt", reason="Job Object existe somente no Windows")
def test_child_is_stopped_when_it_cannot_be_guarded(tmp_path: Path) -> None:
    started: list[subprocess.Popen[bytes]] = []
    real_popen = subprocess.Popen

    def spy(*args: object, **kwargs: object) -> subprocess.Popen[bytes]:
        assert kwargs["shell"] is False
        process = real_popen(*args, **kwargs)  # type: ignore[call-overload]
        started.append(process)
        return process

    with (
        (tmp_path / "log.txt").open("w+b") as log,
        patch("app.process_guard.subprocess.Popen", side_effect=spy),
        patch("app.process_guard._assign_to_job", side_effect=OSError("negado")),
        pytest.raises(OSError, match="negado"),
    ):
        run_guarded(
            [sys.executable, "-c", "import time; time.sleep(10)"], tmp_path, log
        )

    assert len(started) == 1
    assert started[0].poll() is not None
