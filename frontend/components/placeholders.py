import streamlit as st


def render_placeholder(text, height=200):
    st.html(f"""
        <div class="placeholder" style="height: {height}px;">
            <span>{text}</span>
        </div>
    """)