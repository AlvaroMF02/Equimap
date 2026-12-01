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