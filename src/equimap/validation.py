import hashlib
import json
from pathlib import Path

import pandas as pd


def quality_report(df: pd.DataFrame) -> dict:
    """Genera un informe básico de calidad del dataset."""

    # Todas las dimensiones forman la clave del registro
    key_columns = [
        col for col in df.columns
        if col != "count"
    ]

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "null_values": int(df.isna().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
        "duplicate_keys": int(
            df.duplicated(subset=key_columns).sum()
        ),
        "negative_values": int((df["count"] < 0).sum()),
        "decimal_values": int((df["count"] % 1 != 0).sum()),
        "zero_values": int((df["count"] == 0).sum()),
        "territories": df["territory"].nunique(),
        "years": sorted(df["year"].unique().tolist())
    }


def validate_dataset(df: pd.DataFrame) -> None:
    """Detiene el procesamiento si detecta errores de calidad."""

    report = quality_report(df)

    checks = [
        "null_values",
        "duplicates",
        "duplicate_keys",
        "negative_values",
        "decimal_values"
    ]

    if df.empty:
        raise ValueError("El dataset está vacío")

    for check in checks:
        if report[check] > 0:
            raise ValueError(
                f"Error de calidad: {check} = {report[check]}"
            )

def validate_territorial_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Compara la suma territorial con el total nacional por año.

    Selecciona las categorías agregadas de cada dimensión
    para evitar contabilizar varias veces los registros.
    """

    totals = df[df["crime_type"] == "TOTAL"].copy()

    # Seleccionar el total de calificaciones si existe
    if "classification" in totals.columns:
        totals = totals[
            totals["classification"] == "TOTAL CALIFICACIÓN"
        ]

    # Seleccionar el total de sexos si existe
    if "sex" in totals.columns:
        totals = totals[
            totals["sex"] == "TOTAL SEXO"
        ]

    if totals.empty:
        raise ValueError("No se encontraron categorías de total")

    # Obtener los totales nacionales publicados
    national = (
        totals[totals["territory"] == "TOTAL NACIONAL"]
        .set_index("year")["count"]
        .rename("national_total")
    )

    # Sumar los territorios, excluyendo el total nacional
    territorial_sum = (
        totals[totals["territory"] != "TOTAL NACIONAL"]
        .groupby("year")["count"]
        .sum()
        .rename("territorial_sum")
    )

    # Comparar ambos resultados
    validation = pd.concat(
        [national, territorial_sum],
        axis=1
    )

    validation["difference"] = (
        validation["national_total"] -
        validation["territorial_sum"]
    )

    return validation.sort_index()

def validate_gold(df: pd.DataFrame, expected_territories: int) -> None:
    """Valida la estructura y calidad de un dataset Gold."""

    # Comprobar las columnas obligatorias
    required_columns = [
        "territory", "year", "known_facts",
        "cleared_facts", "clearance_rate"
    ]

    assert set(required_columns).issubset(df.columns)

    # Comprobar la granularidad
    assert not df.duplicated(["territory", "year"]).any()

    # Comprobar la cobertura territorial y temporal
    assert df["territory"].nunique() == expected_territories
    expected_years = set(range(2014, 2026))
    assert set(df["year"]) == expected_years
    assert len(df) == expected_territories * len(expected_years)

    # Validar los indicadores originales
    count_columns = ["known_facts", "cleared_facts"]

    if "victimizations" in df.columns:
        count_columns.append("victimizations")

    for col in count_columns:
        assert df[col].notna().all()
        assert (df[col] >= 0).all()
        assert (df[col] % 1 == 0).all()

    # Validar las claves
    assert df[["territory", "year"]].notna().all().all()

    # Los porcentajes solo pueden ser nulos cuando
    # no existen hechos conocidos.
    assert (
        df["clearance_rate"].isna() ==
        df["known_facts"].eq(0)
    ).all()

    assert (df["clearance_rate"].dropna() >= 0).all()


def validate_raw_integrity(
    raw_path: Path,
    catalog_path: Path
) -> None:
    """Comprueba la integridad de los archivos originales.

    Compara el hash SHA-256 actual de cada archivo con
    el registrado en el catálogo de datos.
    """

    with catalog_path.open("r", encoding="utf-8") as f:
        catalog = json.load(f)

    if not catalog:
        raise ValueError("El catálogo de datos está vacío")

    for entry in catalog:

        file = raw_path / entry["file"]

        # Comprobar que el archivo existe
        if not file.is_file():
            raise FileNotFoundError(f"Archivo no encontrado: {file}")

        # Calcular el hash actual del archivo
        sha256 = hashlib.sha256()

        with file.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha256.update(chunk)

        # Comparar con el hash registrado
        if sha256.hexdigest() != entry["sha256"]:
            raise ValueError(f"Archivo modificado: {file}")

        print(f"OK SHA-256 | {entry['file']}")

    print(f"Integridad verificada: {len(catalog)} archivos")