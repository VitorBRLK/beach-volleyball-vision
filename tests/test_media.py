from __future__ import annotations

import hashlib
import http.client
import os
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
import uvicorn
from starlette.applications import Starlette
from streamlit.web.server.app_discovery import discover_asgi_app

from app.media import create_results_route, result_url

NAME = f"resultado_{'a1' * 16}.mp4"
CONTENT = os.urandom(300_000)


@pytest.fixture
def server(tmp_path: Path) -> Iterator[tuple[int, Path]]:
    output_root = tmp_path / "outputs"
    output_root.mkdir()
    (output_root / NAME).write_bytes(CONTENT)
    config = uvicorn.Config(
        Starlette(routes=[create_results_route(output_root)]),
        host="127.0.0.1",
        port=0,
        log_level="error",
    )
    instance = uvicorn.Server(config)
    thread = threading.Thread(target=instance.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not instance.started:
        assert time.monotonic() < deadline, "servidor de teste não iniciou"
        time.sleep(0.01)
    yield instance.servers[0].sockets[0].getsockname()[1], output_root
    instance.should_exit = True
    thread.join(timeout=10)


def _get(
    port: int, path: str, headers: dict[str, str] | None = None
) -> tuple[int, dict[str, str], bytes]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        names = {key.lower(): value for key, value in response.getheaders()}
        return response.status, names, response.read()
    finally:
        connection.close()


def test_player_receives_requested_range(server: tuple[int, Path]) -> None:
    status, headers, body = _get(
        server[0], f"/resultados/{NAME}", {"Range": "bytes=100-199"}
    )

    assert status == 206
    assert body == CONTENT[100:200]
    assert headers["content-type"] == "video/mp4"
    assert "content-disposition" not in headers


def test_download_delivers_exact_bytes_as_attachment(
    server: tuple[int, Path],
) -> None:
    status, headers, body = _get(server[0], f"/resultados/{NAME}?download=1")

    assert status == 200
    assert hashlib.sha256(body).digest() == hashlib.sha256(CONTENT).digest()
    assert headers["content-disposition"] == f'attachment; filename="{NAME}"'


def test_missing_result_returns_404(server: tuple[int, Path]) -> None:
    assert _get(server[0], f"/resultados/resultado_{'0' * 32}.mp4")[0] == 404


@pytest.mark.parametrize(
    "path",
    [
        "outro.mp4",
        f".{NAME.removesuffix('.mp4')}.partial.mp4",
        f"..%2F{NAME}",
        f"..%5C{NAME}",
        f"%2e%2e/{NAME}",
        f"{NAME}%0A",
    ],
)
def test_only_generated_result_names_are_served(
    server: tuple[int, Path], path: str
) -> None:
    port, output_root = server
    (output_root / "outro.mp4").write_bytes(b"segredo")
    (output_root / f".{NAME.removesuffix('.mp4')}.partial.mp4").write_bytes(b"segredo")
    (output_root.parent / NAME).write_bytes(b"segredo")

    status, _, body = _get(port, f"/resultados/{path}")

    assert status == 404
    assert b"segredo" not in body


def test_result_url_uses_the_origin_of_the_open_page() -> None:
    assert (
        result_url(NAME, "http://localhost:8502/?x=1", 8501)
        == f"http://localhost:8502/resultados/{NAME}"
    )


def test_result_url_falls_back_to_local_address() -> None:
    assert (
        result_url(NAME, None, 8501) == f"http://127.0.0.1:8501/resultados/{NAME}"
    )


def test_entrypoint_is_detected_as_app_with_custom_routes() -> None:
    entrypoint = Path(__file__).resolve().parents[1] / "streamlit_app.py"

    assert discover_asgi_app(entrypoint).is_asgi_app
