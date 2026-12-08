from pathlib import Path
from html import escape

import streamlit as st

ICONS_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


def get_icon(name):
    return (ICONS_DIR / f"{name}.svg").read_text(encoding="utf-8")


def icon_heading(name, title):
    st.html(f"""
        <h3 class="eq-icon-heading">
            {get_icon(name)}
            <span>{escape(title)}</span>
        </h3>
    """)


def icon_label(name, title):
    st.html(f"""
        <div class="eq-icon-label">
            {get_icon(name)}
            <span>{escape(title)}</span>
        </div>
    """)
