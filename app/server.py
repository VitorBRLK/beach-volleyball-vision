"""Início e encerramento do servidor quando a interface roda como ``st.App``."""

from __future__ import annotations

import asyncio
import logging
import signal
import webbrowser
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import streamlit as st
import uvicorn

LOGGER = logging.getLogger(__name__)
SHUTDOWN_TIMEOUT_SECONDS = 3


@asynccontextmanager
async def lifespan(_app: st.App) -> AsyncIterator[None]:
    """Limita a espera do encerramento e abre o navegador quando possível."""

    server = _running_server()
    browser_task: asyncio.Task[None] | None = None
    if server is None:
        LOGGER.warning("Servidor não identificado; o navegador não será aberto.")
    else:
        # Sem prazo, um player que parou de ler impediria o encerramento.
        server.config.timeout_graceful_shutdown = SHUTDOWN_TIMEOUT_SECONDS
        if not st.get_option("server.headless"):
            browser_task = asyncio.create_task(_open_browser(server))
    try:
        yield
    finally:
        if browser_task is not None:
            browser_task.cancel()


def _running_server() -> uvicorn.Server | None:
    """Encontra o uvicorn iniciado pelo Streamlit, que não o expõe.

    O uvicorn registra ``Server.handle_exit`` como tratador de SIGINT antes de
    executar o ``lifespan``.
    """

    server = getattr(signal.getsignal(signal.SIGINT), "__self__", None)
    return server if isinstance(server, uvicorn.Server) else None


async def _open_browser(server: uvicorn.Server) -> None:
    """Abre a interface, o que ``streamlit run`` não faz com ``st.App``."""

    while not server.started:
        await asyncio.sleep(0.05)
    url = f"http://127.0.0.1:{st.get_option('server.port')}"
    if not await asyncio.to_thread(webbrowser.open, url):
        LOGGER.warning("Não foi possível abrir o navegador. Acesse %s", url)
