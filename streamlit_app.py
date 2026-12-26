"""Ponto de entrada da interface: ``streamlit run streamlit_app.py``."""

import streamlit as st

from app.media import create_results_route
from app.server import lifespan
from app.web import OUTPUT_ROOT

app = st.App(
    "streamlit_page.py",
    routes=[create_results_route(OUTPUT_ROOT)],
    lifespan=lifespan,
)
