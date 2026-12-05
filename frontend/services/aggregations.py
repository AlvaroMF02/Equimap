
import pandas as pd


def filter_years(df, years):
    """Filtra los datos por los años seleccionados."""

    if not years:
        raise ValueError("Debe seleccionarse al menos un año.")

    return df[df["year"].isin(years)].copy()


def filter_territory(df, territory):
    """Filtra los datos por territorio."""

    return df[df["territory"] == territory].copy()


def aggregate_by_territory(df):
    """Agrupa los indicadores por territorio."""

    columns = [
        "known_facts",
        "cleared_facts",
    ]

    if "victimizations" in df.columns:
        columns.append("victimizations")

    result = (
        df.groupby("territory", as_index=False)[columns]
        .sum(min_count=1)
    )

    # Recalcular el cociente de esclarecimiento
    denominator = result["known_facts"].replace(0, float("nan"))

    result["clearance_rate"] = (
        result["cleared_facts"] / denominator * 100
    )

    return result


def calculate_variation(current, previous):
    """Calcula la variación porcentual entre dos valores."""

    if pd.isna(current) or pd.isna(previous) or previous == 0:
        return None

    return (current - previous) / previous * 100


def get_ranking(df, indicator="known_facts", top_n=5):
    """Devuelve los territorios con mayor valor del indicador."""

    return (
        df.dropna(subset=[indicator])
        .sort_values(indicator, ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
