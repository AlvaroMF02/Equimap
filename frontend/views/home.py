import streamlit as st

from frontend.components.header import render_header
from frontend.components.placeholders import render_placeholder
from frontend.components.maps import render_map
from frontend.services.data_loader import load_communities


def render_home():

    render_header(
        title="Hechos de odio registrados en España",
        subtitle=(
            "Explora la evolución, distribución territorial "
            "y contexto de los hechos de odio por orientación "
            "sexual e identidad de género."
        ),
    )

    map_col, analysis_col, filters_col = st.columns(
        [4.5, 4, 2.1],
        gap="medium",
    )

    # COLUMNA IZQUIERDA
    with map_col:

        with st.container(border=True, key="map_panel"):
            st.subheader("Distribución territorial")

            st.caption(
                "Explora los hechos registrados por territorio."
            )

            st.segmented_control(
                "Visualización del mapa",
                options=["Hechos registrados", "Tasa poblacional"],
                default="Hechos registrados",
                label_visibility="collapsed",
            )

            show_labels = st.toggle(
                "Mostrar etiquetas",
                value=True,
            )

            communities = load_communities()

            map_data = communities[
                communities["year"] == 2025
            ].copy()

            render_map(
                df=map_data,
                level="comunidades",
                indicator="known_facts",
                show_labels=show_labels,
            )

        with st.container(border=True, key="ranking_panel"):
            st.subheader("Ranking territorial")

            render_placeholder("Top 5 territorios", 180)

    # COLUMNA CENTRAL
    with analysis_col:

        metric_1, metric_2, metric_3 = st.columns(3)

        with metric_1:
            with st.container(border=True):
                st.metric("Hechos conocidos", "—")

        with metric_2:
            with st.container(border=True):
                st.metric("Variación anual", "—")

        with metric_3:
            with st.container(border=True):
                st.metric("Esclarecimiento", "—")

        with st.container(border=True, key="timeline_panel"):
            st.subheader("Cronología y contexto")

            st.caption(
                "Acontecimientos, legislación y contexto social."
            )

            st.select_slider(
                "Año de contexto",
                options=list(range(2014, 2026)),
                value=2025,
                label_visibility="collapsed",
            )

            render_placeholder("Acontecimientos destacados", 150)

            st.page_link(
                "frontend/views/resources.py",
                label="Ver línea de tiempo completa",
            ) if False else st.caption(
                "Ver línea de tiempo completa →"
            )

        with st.container(border=True, key="evolution_panel"):
            st.subheader("Evolución histórica")

            st.pills(
                "Series",
                options=[
                    "Conocidos",
                    "Esclarecidos",
                    "Victimizaciones",
                ],
                selection_mode="multi",
                default=["Conocidos"],
                label_visibility="collapsed",
            )

            render_placeholder("Gráfico de evolución temporal", 235)

        with st.container(border=True, key="political_preview"):
            st.subheader("Contexto político")

            st.caption(
                "Explora los periodos de gobierno y la evolución "
                "de los hechos registrados."
            )

            st.caption(
                "La coincidencia temporal no implica causalidad."
            )

            st.caption("Explorar contexto político →")

    # COLUMNA DERECHA
    with filters_col:

        with st.container(border=True, key="filters_panel"):
            st.subheader("Filtros")

            st.markdown("**Periodo de consulta**")

            start_col, end_col = st.columns(2)

            with start_col:
                start_year = st.selectbox(
                    "Desde",
                    list(range(2014, 2026)),
                    index=11,
                )

            with end_col:
                end_year = st.selectbox(
                    "Hasta",
                    list(range(start_year, 2026)),
                    index=2025 - start_year,
                )

            with st.expander("Personalizar años"):
                st.multiselect(
                    "Años incluidos",
                    options=list(range(start_year, end_year + 1)),
                    default=list(range(start_year, end_year + 1)),
                )

            st.divider()

            st.selectbox(
                "Ámbito territorial",
                [
                    "España (total)",
                    "Andalucía",
                    "Aragón",
                    "Asturias",
                    "Cantabria",
                    "Castilla-La Mancha",
                    "Castilla y León",
                    "Cataluña",
                    "Ceuta",
                    "Comunidad de Madrid",
                    "Comunidad Valenciana",
                    "Extremadura",
                    "Galicia",
                    "Islas Baleares",
                    "Islas Canarias",
                    "La Rioja",
                    "Melilla",
                    "Murcia",
                    "Navarra",
                    "País Vasco",
                ],
            )

            st.selectbox(
                "Indicador estadístico",
                [
                    "Hechos conocidos",
                    "Hechos esclarecidos",
                    "Victimizaciones",
                    "Cociente de esclarecimiento",
                ],
            )

            st.divider()

            st.toggle(
                "Predicción 2026",
                help=(
                    "Estimación experimental mediante Random Forest. "
                    "MAE de evaluación en 2025: 5,74 hechos "
                    "por comunidad autónoma."
                ),
            )

        with st.container(border=True, key="notice_panel"):
            st.markdown("**Aviso metodológico**")

            st.caption(
                "Los hechos registrados no representan toda "
                "la discriminación existente."
            )

            st.caption(
                "Un mayor número de registros no implica "
                "necesariamente un mayor riesgo individual."
            )