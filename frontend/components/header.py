import streamlit as st


def render_header(title, subtitle):
    st.html("""
        <div class="brand">
            <div class="brand-logo">
                <svg viewBox="0 0 64 40" width="48" height="36">
                    <path d="M5 35 A27 27 0 0 1 59 35"
                        fill="none" stroke="#550000" stroke-width="5"/>
                    <path d="M13 35 A19 19 0 0 1 51 35"
                        fill="none" stroke="#D58D82" stroke-width="5"/>
                    <path d="M21 35 A11 11 0 0 1 43 35"
                        fill="none" stroke="#A67C7C" stroke-width="5"/>
                </svg>
            </div>
            <div class="brand-name">EquiMap</div>
            <div class="brand-description">
                Observatorio de hechos de odio LGBT
            </div>
        </div>
    """)

    st.html(f"""
        <div class="page-heading">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
    """)