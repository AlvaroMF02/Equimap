import geopandas as gpd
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


def render_map(
    df,
    level="comunidades",
    indicator="known_facts",
    show_labels=True,
    indicator_label="Hechos conocidos",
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

    fig = go.Figure()

    fig.add_trace(
        go.Choropleth(
            geojson=geojson,
            locations=data["territory_code"],
            featureidkey="properties.territory_code",
            z=data[indicator],
            text=data["territory_name"],
            colorscale=COLOR_SCALE,
            zmin=0,
            marker_line_color="#FFFFFF",
            marker_line_width=0.8,
            hovertemplate=(
                "<b>%{text}</b><br>"
                + indicator_label
                + ": %{z:,.2f}"
                + "<extra></extra>"
            ),
            colorbar=dict(
                orientation="h",
                title=dict(
                    text=indicator_label,
                    side="top",
                ),
                thickness=12,
                len=0.85,
                x=0.5,
                xanchor="center",
                y=-0.08,
                tickfont=dict(size=10),
                outlinewidth=0,
            ),
        )
    )

    if show_labels:

        short_names = {
            "Principado de Asturias": "Asturias",
            "Comunidad de Madrid": "Madrid",
            "Comunidad Foral de Navarra": "Navarra",
            "Región de Murcia": "Murcia",
            "Ciudad Autónoma de Ceuta": "Ceuta",
            "Ciudad Autónoma de Melilla": "Melilla",
            "Cataluña/Catalunya": "Cataluña",
            "País Vasco/Euskadi": "País Vasco",
        }

        data["label"] = data["territory_name"].replace(
            short_names
        )

        labels = [
            f"{name}<br>{value:,.0f}"
            if value == value else f"{name}<br>Sin datos"
            for name, value in zip(
                data["label"],
                data[indicator],
            )
        ]

        fig.add_trace(
            go.Scattergeo(
                lon=data["longitude"],
                lat=data["latitude"],
                text=labels,
                mode="text",
                textfont=dict(
                    size=11,
                    color=[
                        "#FFFFFF"
                        if value >= data[indicator].max() * 0.65
                        else "#302323"
                        for value in data[indicator]
                    ],
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    fig.update_geos(
        projection_type="mercator",
        projection_scale=1,
        fitbounds=False,
        lataxis_range=[35, 44.5],
        lonaxis_range=[-10, 5],
        showland=True,
        landcolor="#E9E1D6",
        showcountries=False,
        countrycolor="#FFFFFF",
        showocean=True,
        oceancolor="#FAF5EE",
        showcoastlines=False,
        coastlinecolor="#D8CCC2",
        showframe=False,
        bgcolor="#FAF5EE",
        resolution=50,
    )

    fig.update_layout(
        height=470,
        margin=dict(l=0, r=0, t=10, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#302323",
        ),
        dragmode="pan",
    )

    st.plotly_chart(
    fig,
    width="stretch",
    config={
        "displaylogo": False,
        "displayModeBar": False,
        "scrollZoom": True,
    },
)