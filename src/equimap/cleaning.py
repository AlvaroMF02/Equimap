from pathlib import Path

import pandas as pd


# Ámbito de estudio de EquiMap
TARGET_SCOPE = "ORIENTACIÓN SEXUAL E IDENTIDAD DE GÉNERO"

# Equivalencias entre los nombres originales y los normalizados
COLUMN_MAPPING = {
    "Comunidades autónomas": "territory",
    "Provincias": "territory",
    "Tipología penal": "crime_type",
    "Ámbito": "scope",
    "Calificación": "classification",
    "periodo": "year",
    "Período": "year",
    "Periodos:": "year",
    "Sexo": "sex",
    "Nacionalidad": "nationality",
    "Total": "count",
}


def load_csv(path: Path) -> pd.DataFrame:
    """Carga un CSV original del Ministerio del Interior."""

    return pd.read_csv(
        path,
        sep=";",
        encoding="utf-8-sig",
        dtype={"Total": "string"}
    )


def filter_scope(df: pd.DataFrame) -> pd.DataFrame:
    """Selecciona los registros del ámbito de estudio."""

    scope = df["Ámbito"].str.strip().str.upper()

    return df.loc[scope == TARGET_SCOPE].copy()


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Unifica los nombres de las columnas."""

    return df.rename(columns=COLUMN_MAPPING).copy()


def normalize_values(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza categorías y valida los valores numéricos."""

    df = df.copy()

    # Normalizar las columnas de texto que estén disponibles
    text_columns = [
        "territory", "crime_type", "scope",
        "classification", "sex", "nationality"
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].str.strip().str.upper()

    # Unificar las distintas denominaciones de totales
    if "crime_type" in df.columns:
        df["crime_type"] = df["crime_type"].replace({
            "TOTAL GENERAL": "TOTAL",
            "TOTAL TIPO": "TOTAL",
            "TOTAL TIPOLOGÍA DELICTIVA": "TOTAL",
            "TOTAL TIPO DE HECHO": "TOTAL",
            "TOTAL TIPO HECHO": "TOTAL"
        })

    # Validar las columnas numéricas antes de convertirlas
    for col in ["year", "count"]:
        values = pd.to_numeric(df[col], errors="raise")

        if values.isna().any():
            raise ValueError(f"Valores nulos en {col}")

        if (values < 0).any() or (values % 1 != 0).any():
            raise ValueError(f"Valores inválidos en {col}")

        df[col] = values.astype("int64")

    return df

def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Elimina registros completamente idénticos.

    Conserva la primera aparición de cada registro.
    No elimina registros con la misma clave y
    diferentes cantidades.
    """

    return df.drop_duplicates().reset_index(drop=True)


def clean_dataset(path: Path) -> pd.DataFrame:
    """Ejecuta el proceso completo de limpieza de un CSV."""

    df = load_csv(path)
    df = filter_scope(df)
    df = normalize_columns(df)
    df = normalize_values(df)

    return df