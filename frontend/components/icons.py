from pathlib import Path
from html import escape
from base64 import b64encode

import streamlit as st

ICONS_DIR = Path(__file__).resolve().parents[1] / "assets" / "icons"


def get_icon(name):
    svg = (ICONS_DIR / f"{name}.svg").read_text(encoding="utf-8")
    svg = svg.replace("currentColor", "#550000")

    encoded = b64encode(svg.encode("utf-8")).decode("ascii")

    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="">'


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