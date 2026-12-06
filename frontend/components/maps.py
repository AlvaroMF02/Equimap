
import geopandas as gpd
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.services.data_loader import load_geojson
from frontend.services.territories import add_territory_codes


COLOR_SCALE = [
    [0.00, "#F3DED4"],
    [0.25, "#EAB9AA"],
    [0.50, "#D58D82"],
    [0.75, "#A65C59"],
    [1.00, "#550000"],
]

CANARY_CODE = "34050000000"

SHORT_NAMES = {
    "Principado de Asturias": "Asturias",
    "Comunidad de Madrid": "Madrid",
    "Comunidad Foral de Navarra": "Navarra",
    "Región de Murcia": "Murcia",
    "Ciudad Autónoma de Ceuta": "Ceuta",
    "Ciudad Autónoma de Melilla": "Melilla",
    "Cataluña/Catalunya": "Cataluña",
    "País Vasco/Euskadi": "País Vasco",
}


@st.cache_data
def get_label_positions(level):

    geojson = load_geojson(level)

    gdf = gpd.GeoDataFrame.from_features(
        geojson["features"],
        crs="EPSG:4326",
    )

    points = gdf.geometry.representative_point()

    gdf["longitude"] = points.x
    gdf["latitude"] = points.y

    return gdf[
        [
            "territory_code",
            "territory_name",
            "longitude",
            "latitude",
        ]
    ]


def add_map_traces(
    fig,
    data,
    geojson,
    indicator,
    indicator_label,
    show_labels,
    max_value,
    geo="geo",
):

    if data.empty:
        return

    # Formato según el indicador seleccionado
    value_format = (
        ",.2f"
        if indicator in {"clearance_rate", "population_rate"}
        else ",.0f"
    )

    suffix = "%" if indicator == "clearance_rate" else ""

    fig.add_trace(
        go.Choropleth(
            geo=geo,
            geojson=geojson,
            locations=data["territory_code"],
            featureidkey="properties.territory_code",
            z=data[indicator],
            text=data["territory_name"],
            coloraxis="coloraxis",
            marker_line_color="#FFFFFF",
            marker_line_width=0.8,
            hovertemplate=(
                "<b>%{text}</b><br>"
                + indicator_label
                + ": %{z:" + value_format + "}" + suffix
                + "<extra></extra>"
            ),
        )
    )

    # Etiquetas territoriales
    if show_labels:

        names = data["territory_name"].replace(
            SHORT_NAMES
        )

        labels = [
            f"{name}<br>{value:{value_format}}{suffix}"
            if pd.notna(value)
            else f"{name}<br>Sin datos"
            for name, value in zip(
                names,
                data[indicator],
            )
        ]

        fig.add_trace(
            go.Scattergeo(
                geo=geo,
                lon=data["longitude"],
                lat=data["latitude"],
                text=labels,
                mode="text",
                textfont=dict(
                    size=10 if geo == "geo2" else 11,
                    color=[
                        "#FFFFFF"
                        if pd.notna(value)
                        and value >= max_value * 0.65
                        else "#302323"
                        for value in data[indicator]
                    ],
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )


def render_map(
    df,
    level="comunidades",
    indicator="known_facts",
    show_labels=True,
    indicator_label="Hechos conocidos",
    period_label="",
):

    geojson = load_geojson(level)

    data = add_territory_codes(df, level)

    positions = get_label_positions(level)

    data = data.merge(
        positions,
        on="territory_code",
        how="left",
        validate="one_to_one",
    )

    if data["territory_name"].isna().any():
        raise ValueError(
            "Existen territorios sin geometría asociada."
        )

    if data.empty:
        st.info("No hay datos disponibles para el mapa.")
        return

    max_value = data[indicator].max()

    if pd.isna(max_value) or max_value <= 0:
        max_value = 1

    # Determinar si estamos visualizando toda España
    is_full_spain = (
        level == "comunidades"
        and len(data) == 19
    )

    # Separar Canarias únicamente en la vista nacional
    if is_full_spain:

        canary_data = data[
            data["territory_code"] == CANARY_CODE
        ].copy()

        mainland_data = data[
            data["territory_code"] != CANARY_CODE
        ].copy()

    else:

        mainland_data = data.copy()
        canary_data = data.iloc[0:0].copy()

    fig = go.Figure()

    # Mapa principal
    add_map_traces(
        fig=fig,
        data=mainland_data,
        geojson=geojson,
        indicator=indicator,
        indicator_label=indicator_label,
        show_labels=show_labels,
        max_value=max_value,
        geo="geo",
    )

    # Recuadro de Canarias
    if not canary_data.empty:

        add_map_traces(
            fig=fig,
            data=canary_data,
            geojson=geojson,
            indicator=indicator,
            indicator_label=indicator_label,
            show_labels=show_labels,
            max_value=max_value,
            geo="geo2",
        )

    # Estilo geográfico compartido
    geo_style = dict(
        projection_type="mercator",
        showland=True,
        landcolor="#E9E1D6",
        showcountries=False,
        showocean=True,
        oceancolor="#FAF5EE",
        showcoastlines=False,
        showframe=False,
        bgcolor="#FAF5EE",
        resolution=50,
    )

    # Vista nacional: conservar encuadre fijo
    if is_full_spain:

        fig.update_layout(
            geo=dict(
                **geo_style,
                projection_scale=1,
                fitbounds=False,
                lataxis_range=[35, 44.5],
                lonaxis_range=[-10, 5],
                domain=dict(
                    x=[0, 1],
                    y=[0.13, 1],
                ),
            )
        )

    # Vista territorial: zoom automático
    else:

        fig.update_layout(
            geo=dict(
                **geo_style,
                fitbounds="locations",
                domain=dict(
                    x=[0, 1],
                    y=[0.13, 1],
                ),
            )
        )

    # Posición y encuadre de Canarias
    if not canary_data.empty:

        fig.update_layout(
            geo2=dict(
                **{
                    **geo_style,
                    "showframe": True,
                },
                projection_scale=1,
                fitbounds=False,
                framecolor="#D8CCC2",
                framewidth=1,
                lataxis_range=[27.4, 29.6],
                lonaxis_range=[-18.5, -13.1],
                domain=dict(
                    x=[0.00, 0.30],
                    y=[0.10, 0.28],
                ),
            )
        )

    # Escala de colores común
    fig.update_layout(
        coloraxis=dict(
            colorscale=COLOR_SCALE,
            cmin=0,
            cmax=max_value,
            colorbar=dict(
                orientation="h",
                thickness=16,
                len=0.48,
                x=0.98,
                xanchor="right",
                y=0.02,
                yanchor="top",
                tickfont=dict(
                    size=12,
                    color="#302323",
                ),
                nticks=5,
                ticksuffix=(
                    "%" if indicator == "clearance_rate"
                    else ""
                ),
                outlinewidth=0,
            ),
        ),
        height=550,
        margin=dict(l=0, r=0, t=0, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#302323",
        ),
        dragmode=False,
    )
    
    fig.add_annotation(
        text=f"<b>{indicator_label} ({period_label})</b>",
        x=0.02,
        y=0.01,
        xref="paper",
        yref="paper",
        xanchor="left",
        yanchor="top",
        showarrow=False,
        align="left",
        font=dict(
            size=13,
            color="#302323"
        ),
    )

    # Desactivar desplazamiento y zoom manual
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displaylogo": False,
            "displayModeBar": False,
            "scrollZoom": False,
            "doubleClick": False,
        },
    )
