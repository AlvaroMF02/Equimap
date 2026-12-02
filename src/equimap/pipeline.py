from pathlib import Path

import numpy as np
import pandas as pd

from equimap.cleaning import clean_dataset, remove_duplicates
from equimap.validation import (
    validate_dataset,
    validate_territorial_totals,
    validate_gold,
    validate_raw_integrity,
)


# Directorio raíz del proyecto
ROOT = Path(__file__).resolve().parents[2]

# Rutas de las capas de datos
RAW = ROOT / "data" / "raw"
SILVER = ROOT / "data" / "silver"
GOLD = ROOT / "data" / "gold"


# Indicadores incluidos actualmente en EquiMap
INDICATORS = {
    "hechos conocidos": "hechos_conocidos",
    "hechos esclarecidos": "hechos_esclarecidos",
    "hechos aclarecidos": "hechos_esclarecidos",
    "victimizaciones": "victimizaciones",
}

EXCLUDED_TERRITORIES = [
    "TOTAL NACIONAL",
    "EN EL EXTRANJERO",
    "DESCONOCIDO",
]


def build_silver() -> dict[str, pd.DataFrame]:
    """Construye la capa Silver a partir de los CSV originales."""

    groups = {}

    # Localizar y procesar las fuentes seleccionadas
    for file in sorted(RAW.rglob("*.csv")):

        indicator = INDICATORS.get(file.stem.lower())

        # Ignorar los indicadores fuera del alcance actual
        if indicator is None:
            continue

        level = (
            "comunidades"
            if "comunidades" in file.parent.name.lower()
            else "provincias"
        )

        print(f"Procesando: {file.relative_to(RAW)}")

        df = clean_dataset(file)

        # Eliminar los duplicados exactos de victimizaciones
        # identificados durante la exploración.
        if indicator == "victimizaciones":
            df = remove_duplicates(df)

        validate_dataset(df)

        # Agrupar los archivos según indicador y territorio
        key = f"{indicator}_{level}"
        groups.setdefault(key, []).append(df)

    if len(groups) != 6:
        raise ValueError("No se encontraron los seis grupos Silver")

    silver_datasets = {}

    # Unificar los periodos históricos y actuales
    for name, datasets in groups.items():

        if len(datasets) != 2:
            raise ValueError(f"Periodos incorrectos: {name}")

        df = pd.concat(datasets, ignore_index=True)

        validate_dataset(df)

        # Comprobar la coherencia de las sumas territoriales
        validation = validate_territorial_totals(df)

        if not validation["difference"].eq(0).all():
            raise ValueError(
                f"Discrepancias territoriales en {name}"
            )

        silver_datasets[name] = df

        print(f"OK Silver | {name} | {len(df):,} filas")

    return silver_datasets


def aggregate_indicator(
    df: pd.DataFrame,
    indicator_name: str,
) -> pd.DataFrame:
    """Obtiene el indicador total por territorio y año."""

    df = df.copy()

    # Seleccionar los totales oficiales de cada dimensión
    filters = {
        "crime_type": "TOTAL",
        "classification": "TOTAL CALIFICACIÓN",
        "sex": "TOTAL SEXO",
    }

    for column, value in filters.items():
        if column in df.columns:
            df = df[df[column] == value]

    result = df[["territory", "year", "count"]].copy()

    result = result.rename(
        columns={"count": indicator_name}
    )

    if result.empty:
        raise ValueError(f"Indicador vacío: {indicator_name}")

    if result.duplicated(["territory", "year"]).any():
        raise ValueError(f"Claves duplicadas: {indicator_name}")

    return result.sort_values(
        ["territory", "year"]
    ).reset_index(drop=True)


def build_gold(
    silver: dict[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:
    """Construye los indicadores finales de Gold."""

    aggregated = {}

    mapping = {
        "hechos_conocidos": "known_facts",
        "hechos_esclarecidos": "cleared_facts",
        "victimizaciones": "victimizations",
    }

    # Agregar cada indicador de Silver
    for name, df in silver.items():
        for prefix, indicator in mapping.items():
            if name.startswith(prefix):
                aggregated[name] = aggregate_indicator(
                    df, indicator
                )
                break

    # Integrar los indicadores autonómicos
    communities = (
        aggregated["hechos_conocidos_comunidades"]
        .merge(
            aggregated["hechos_esclarecidos_comunidades"],
            on=["territory", "year"],
            how="left",
            validate="one_to_one",
        )
        .merge(
            aggregated["victimizaciones_comunidades"],
            on=["territory", "year"],
            how="left",
            validate="one_to_one",
        )
    )

    # Integrar los indicadores provinciales.
    # Se excluyen provisionalmente las victimizaciones
    # debido a las discrepancias detectadas en Raw.
    provinces = (
        aggregated["hechos_conocidos_provincias"]
        .merge(
            aggregated["hechos_esclarecidos_provincias"],
            on=["territory", "year"],
            how="left",
            validate="one_to_one",
        )
    )

    # Extraer los indicadores nacionales
    national = communities[
        communities["territory"] == "TOTAL NACIONAL"
    ].copy()

    # Eliminar las categorías territoriales no geográficas
    communities = communities[
        ~communities["territory"].isin(EXCLUDED_TERRITORIES)
    ].copy()

    provinces = provinces[
        ~provinces["territory"].isin(EXCLUDED_TERRITORIES)
    ].copy()

    gold_datasets = {
        "indicadores_nacionales": national,
        "indicadores_comunidades": communities,
        "indicadores_provincias": provinces,
    }

    expected_territories = {
        "indicadores_nacionales": 1,
        "indicadores_comunidades": 19,
        "indicadores_provincias": 52,
    }

    for name, df in gold_datasets.items():

        # Calcular el cociente de esclarecimiento.
        # Los denominadores iguales a cero producen nulos.
        df["clearance_rate"] = (
            df["cleared_facts"]
            .div(df["known_facts"].replace(0, np.nan))
            .mul(100)
            .round(2)
        )

        # Validar la calidad de los datasets finales
        validate_gold(df, expected_territories[name])

        gold_datasets[name] = df.sort_values(
            ["territory", "year"]
        ).reset_index(drop=True)

        print(f"OK Gold | {name} | {len(df):,} filas")

    return gold_datasets


def export_datasets(
    datasets: dict[str, pd.DataFrame],
    destination: Path,
) -> None:
    """Exporta los datasets procesados a formato CSV."""

    destination.mkdir(parents=True, exist_ok=True)

    for name, df in datasets.items():

        path = destination / f"{name}.csv"

        df.to_csv(path, index=False, encoding="utf-8")

        print(f"Exportado: {path.relative_to(ROOT)}")


def main() -> None:
    """Ejecuta el pipeline completo Raw -> Silver -> Gold."""

    print("\n=== EQUIMAP DATA PIPELINE ===")

    print("\n--- Verificación de integridad Raw ---")
    validate_raw_integrity(
        RAW,
        ROOT / "data" / "catalog.json"
    )

    print("\n--- Construcción de Silver ---")
    silver = build_silver()

    print("\n--- Construcción de Gold ---")
    gold = build_gold(silver)

    print("\n--- Exportación de datasets ---")
    export_datasets(silver, SILVER)
    export_datasets(gold, GOLD)

    print("\nPipeline completado correctamente.")


if __name__ == "__main__":
    main()