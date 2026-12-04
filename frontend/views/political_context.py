import streamlit as st

from frontend.components.header import render_header
from frontend.components.placeholders import render_placeholder


def render_political_context():

    render_header(
        title="Contexto político y periodos de gobierno",
        subtitle=(
            "Consulta la evolución de los hechos registrados "
            "junto con los periodos de gobierno."
        ),
    )

    map_col, analysis_col = st.columns([1, 2], gap="medium")

    with map_col:

        with st.container(border=True):
            st.subheader("Gobiernos autonómicos")
            render_placeholder("Mapa político de España", 450)

        with st.container(border=True):
            st.subheader("Distribución territorial")
            render_placeholder("Composición de gobiernos", 150)

    with analysis_col:

        with st.container(border=True):

            period_col, territory_col = st.columns(2)

            with period_col:
                st.slider(
                    "Periodo de consulta",
                    min_value=2014,
                    max_value=2025,
                    value=(2014, 2025),
                )

            with territory_col:
                st.selectbox(
                    "Ámbito territorial",
                    ["España (total)"],
                )

        with st.container(border=True):
            st.subheader("Evolución por periodos de gobierno")

            render_placeholder(
                "Gráfico histórico con periodos políticos",
                350,
            )

        with st.container(border=True):
            st.subheader("Cambios de gobierno")
            render_placeholder("Cronología institucional", 120)

        st.info(
            "La coincidencia temporal no implica causalidad. "
            "Los datos políticos se muestran exclusivamente "
            "como contexto y no forman parte del modelo predictivo."
        )