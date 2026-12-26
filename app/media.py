"""Entrega dos resultados ao navegador direto do disco.

``st.video`` e ``st.download_button`` guardam o arquivo inteiro na memória do
Streamlit. A rota deste módulo envia o mesmo arquivo em blocos.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

from starlette.requests import Request
from starlette.responses import FileResponse, Response
from starlette.routing import Route

RESULTS_PATH = "/resultados"
# Nome gerado por app/web.py: prefixo fixo e uuid4 em hexadecimal.
_RESULT_NAME = re.compile(r"resultado_[0-9a-f]{32}\.mp4")


def create_results_route(output_root: Path) -> Route:
    """Cria a rota que serve somente resultados concluídos de ``output_root``."""

    def serve_result(request: Request) -> Response:
        name = request.path_params["name"]
        if not _RESULT_NAME.fullmatch(name):
            return Response(status_code=404)
        path = output_root / name
        if not path.is_file():
            return Response(status_code=404)
        download_name = name if "download" in request.query_params else None
        return FileResponse(path, media_type="video/mp4", filename=download_name)

    return Route(f"{RESULTS_PATH}/{{name}}", serve_result, methods=["GET"])


def result_url(name: str, page_url: str | None, port: int) -> str:
    """Monta a URL do resultado na mesma origem da página aberta."""

    origin = f"http://127.0.0.1:{port}"
    if page_url:
        page = urlsplit(page_url)
        origin = f"{page.scheme}://{page.netloc}"
    return f"{origin}{RESULTS_PATH}/{name}"
