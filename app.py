from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="EquiMap",
    page_icon="🌈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from frontend.views.home import render_home
from frontend.views.political_context import render_political_context
from frontend.views.resources import render_resources

BASE_DIR = Path(__file__).resolve().parent

# Cargar estilos
css_path = BASE_DIR / "frontend" / "assets" / "styles.css"
st.html(css_path)

# Navegación principal
pages = [
    st.Page(
        render_home,
        title="Inicio",
        default=True,
    ),
    st.Page(
        render_political_context,
        title="Contexto político",
        url_path="contexto-politico",
    ),
    st.Page(
        render_resources,
        title="Contexto y recursos",
        url_path="recursos",
    ),
]

navigation = st.navigation(pages, position="top")

navigation.run()
