from pathlib import Path

import pandas as pd
import streamlit as st
import json


BASE_DIR = Path(__file__).resolve().parents[2]

GOLD_DIR = BASE_DIR / "data" / "gold"
ML_DIR = BASE_DIR / "reports" / "machine_learning"


@st.cache_data
def load_national():
    return pd.read_csv(
        GOLD_DIR / "indicadores_nacionales.csv"
    )


@st.cache_data
def load_communities():
    return pd.read_csv(
        GOLD_DIR / "indicadores_comunidades.csv"
    )


@st.cache_data
def load_provinces():
    return pd.read_csv(
        GOLD_DIR / "indicadores_provincias.csv"
    )


@st.cache_data
def load_forecast():
    return pd.read_csv(
        ML_DIR / "forecast_2026.csv"
    )

@st.cache_data
def load_geojson(level="comunidades"):

    path = (
        BASE_DIR
        / "frontend"
        / "assets"
        / "geojson"
        / f"{level}.geojson"
    )

    with path.open(encoding="utf-8") as file:
        return json.load(file)