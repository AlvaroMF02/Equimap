import streamlit as st

from frontend.components.header import render_header
from frontend.components.placeholders import render_placeholder


def render_resources():

    render_header(
        title="Contexto y recursos",
        subtitle=(
            "Consulta los acontecimientos históricos, las fuentes "
            "y la metodología del observatorio."
        ),
    )

    timeline_col, resources_col = st.columns(
        [2, 1],
        gap="medium",
    )

    with timeline_col:

        with st.container(border=True):
            st.subheader("Cronología completa")

            st.caption(
                "Acontecimientos relevantes entre 2014 y 2026."
            )

            render_placeholder("Línea temporal de acontecimientos", 500)

    with resources_col:

        with st.container(border=True):
            st.subheader("Fuentes principales")

            st.markdown(
                "[Ministerio del Interior]"
                "(https://estadisticasdecriminalidad.ses.mir.es/)"
            )

            st.caption(
                "Fuente principal de los datos estadísticos."
            )

        with st.container(border=True):
            st.subheader("Cómo interpretar los datos")

            st.markdown("""
- Los registros no representan toda la discriminación.
- Existe infradenuncia.
- Las comparaciones territoriales requieren cautela.
- Las predicciones no son datos oficiales.
            """)

        with st.container(border=True):
            st.subheader("Glosario")

            with st.expander("Hechos conocidos"):
                st.write(
                    "Hechos registrados por las autoridades."
                )

            with st.expander("Victimizaciones"):
                st.write(
                    "Registros de victimización. Una misma persona "
                    "puede aparecer en más de una victimización."
                )

            with st.expander("Cociente de esclarecimiento"):
                st.write(
                    "Cociente entre hechos esclarecidos y conocidos, "
                    "multiplicado por 100. Puede superar el 100 %."
                )

    with st.container(border=True):
        st.subheader("Metodología del observatorio")

        render_placeholder(
            "Metodología, limitaciones y documentación",
            120,
        )