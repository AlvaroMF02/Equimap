from html import escape

import streamlit as st


def render_navigation(pages, active_page):
    with st.container(key="equimap_header"):
        brand, nav1, nav2, nav3, nav4, info = st.columns(
            #[5, 1, 1.8, 2, 0.6],
            [4, 0.8, 1, 1.15, 1.3, 0.25],
            gap="small",
            vertical_alignment="center",
        )

        with brand:
            st.html("""
                <div class="eq-brand">
                    <div class="eq-logo">
                        <span></span>
                        <span></span>
                        <span></span>
                    </div>
                    <div class="eq-brand-name">EquiMap</div>
                    <div class="eq-brand-description">
                        Observatorio de hechos de odio<br>
                        anti-LGBT en España
                    </div>
                </div>
            """)

        for column, page in zip(
            [nav1, nav2, nav3, nav4], pages
        ):
            with column:
                key = (
                    "eq_nav_active"
                    if page.title == active_page
                    else f"eq_nav_{page.url_path or 'home'}"
                )

                with st.container(key=key):
                    st.page_link(
                        page,
                        label=page.title,
                        use_container_width=True,
                    )

        with info, st.popover("ⓘ"):
            st.markdown("**Acerca de EquiMap**")
            st.write(
                "Observatorio de hechos de odio registrados "
                "por orientación sexual e identidad de género "
                "en España."
            )
            st.caption(
                "Datos históricos: 2014–2025. "
                "Estimación experimental: 2026."
            )
            st.write(
                "Los registros oficiales no representan "
                "todos los hechos de odio existentes."
            )
            st.page_link(
                next(page for page in pages if page.url_path == "recursos"),
                label="Fuentes y metodología",
            )


def render_header(title, subtitle):
    st.html(f"""
        <div class="page-heading">
            <h1>{escape(title)}</h1>
            <p>{escape(subtitle)}</p>
        </div>
    """)
