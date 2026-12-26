"""Testes com o processo real do Streamlit, sem inferência."""

from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
RESULT_NAME = f"resultado_{'a1' * 16}.mp4"

BROWSER_SCRIPT = """
import sys, urllib.request
from pathlib import Path
status = urllib.request.urlopen(sys.argv[2], timeout=5).status
Path(sys.argv[1]).write_text(f"{status} {sys.argv[2]}", encoding="utf-8")
"""

ENTRYPOINT = """
from pathlib import Path
import streamlit as st
from app.media import create_results_route
from app.server import lifespan
app = st.App(
    "page.py",
    routes=[create_results_route(Path(__file__).parent)],
    lifespan=lifespan,
)
"""


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@contextmanager
def _streamlit(
    entrypoint: Path, port: int, headless: bool, extra_env: dict[str, str]
) -> Iterator[subprocess.Popen[bytes]]:
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(entrypoint),
            f"--server.headless={str(headless).lower()}",
            "--server.address=127.0.0.1",
            f"--server.port={port}",
            "--server.showEmailPrompt=false",
        ],
        cwd=entrypoint.parent,
        env={**os.environ, "PYTHONPATH": str(REPOSITORY_ROOT), **extra_env},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
    try:
        _wait_until_healthy(port)
        yield process
    finally:
        process.kill()
        process.wait(timeout=10)


def _wait_until_healthy(port: int) -> None:
    deadline = time.monotonic() + 40
    while True:
        try:
            urllib.request.urlopen(
                f"http://127.0.0.1:{port}/_stcore/health", timeout=2
            ).close()
            return
        except (urllib.error.URLError, OSError):
            assert time.monotonic() < deadline, "o Streamlit não iniciou"
            time.sleep(0.1)


def _fake_browser_env(tmp_path: Path) -> tuple[dict[str, str], Path]:
    script = tmp_path / "navegador.py"
    script.write_text(BROWSER_SCRIPT, encoding="utf-8")
    record = tmp_path / "aberto.txt"
    parts = [Path(sys.executable).as_posix(), script.as_posix(), record.as_posix()]
    command = " ".join(f'"{part}"' for part in parts)
    return {"BROWSER": f"{command} %s"}, record


def test_browser_opens_when_the_server_is_ready(tmp_path: Path) -> None:
    env, record = _fake_browser_env(tmp_path)
    port = _free_port()

    with _streamlit(REPOSITORY_ROOT / "streamlit_app.py", port, False, env):
        deadline = time.monotonic() + 10
        while not (record.is_file() and record.read_text(encoding="utf-8")):
            assert time.monotonic() < deadline, "o navegador não foi aberto"
            time.sleep(0.1)

    assert record.read_text(encoding="utf-8") == f"200 http://127.0.0.1:{port}"


def test_browser_stays_closed_in_headless_mode(tmp_path: Path) -> None:
    env, record = _fake_browser_env(tmp_path)

    with _streamlit(REPOSITORY_ROOT / "streamlit_app.py", _free_port(), True, env):
        time.sleep(2)

    assert not record.exists()


def test_server_stops_while_a_client_stalls_during_transfer(tmp_path: Path) -> None:
    entrypoint = tmp_path / "entrada.py"
    entrypoint.write_text(ENTRYPOINT, encoding="utf-8")
    (tmp_path / "page.py").write_text("", encoding="utf-8")
    with (tmp_path / RESULT_NAME).open("wb") as output:
        output.truncate(50 * 1024 * 1024)
    port = _free_port()

    with (
        _streamlit(entrypoint, port, True, {}) as process,
        socket.create_connection(("127.0.0.1", port), timeout=10) as client,
    ):
        client.sendall(
            f"GET /resultados/{RESULT_NAME} HTTP/1.1\r\n"
            "Host: 127.0.0.1\r\nRange: bytes=0-\r\n\r\n".encode()
        )
        assert client.recv(64).startswith(b"HTTP/1.1 206")
        time.sleep(0.5)  # o envio para quando os buffers enchem

        process.send_signal(getattr(signal, "CTRL_BREAK_EVENT", signal.SIGTERM))

        process.wait(timeout=10)
