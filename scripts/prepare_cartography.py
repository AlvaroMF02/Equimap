from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import geopandas as gpd
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]

ZIP_PATH = BASE_DIR / "data/raw/cartography/lineas_limite.zip"
OUTPUT_DIR = BASE_DIR / "frontend/assets/geojson"

SIMPLIFICATION = 0.005


def prepare_geometry(source_dir, level, output_name, expected_count):

    # Localizar los shapefiles de Península, Baleares y Canarias
    files = sorted(
        source_dir.rglob(f"recintos_{level}*.shp")
    )

    if len(files) != 2:
        raise ValueError(f"Se esperaban dos shapefiles: {level}")

    # Leer y unificar sistemas de coordenadas
    frames = [
        gpd.read_file(file).to_crs(epsg=4326)
        for file in files
    ]

    gdf = gpd.GeoDataFrame(
        pd.concat(frames, ignore_index=True),
        crs="EPSG:4326",
    )

    # Excluir territorios sin unidad administrativa asociada
    gdf = gdf[
        ~gdf["NAMEUNIT"].str.startswith(
            "Territorios no asociados"
        )
    ].copy()

    # Conservar únicamente las columnas necesarias
    gdf = gdf[["NATCODE", "NAMEUNIT", "geometry"]]

    gdf = gdf.rename(
        columns={
            "NATCODE": "territory_code",
            "NAMEUNIT": "territory_name",
        }
    )

    # Simplificar geometrías para mejorar el rendimiento
    gdf["geometry"] = gdf.geometry.simplify(
        tolerance=SIMPLIFICATION,
        preserve_topology=True,
    )

    # Controles de calidad
    assert len(gdf) == expected_count
    assert gdf["territory_code"].is_unique
    assert gdf.geometry.is_valid.all()
    assert not gdf.geometry.is_empty.any()
    assert gdf.geom_type.isin(
        ["Polygon", "MultiPolygon"]
    ).all()

    # Exportar GeoJSON
    output_path = OUTPUT_DIR / output_name

    gdf.to_file(
        output_path,
        driver="GeoJSON",
    )

    size = output_path.stat().st_size / 1024**2

    print(f"\n{output_name}")
    print(f"Territorios: {len(gdf)}")
    print(f"Tamaño: {size:.2f} MB")
    print("Geometrías válidas: OK")


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory() as temp_dir:

        source_dir = Path(temp_dir)

        with ZipFile(ZIP_PATH) as zip_file:
            zip_file.extractall(source_dir)

        prepare_geometry(
            source_dir,
            level="autonomicas",
            output_name="comunidades.geojson",
            expected_count=19,
        )

        prepare_geometry(
            source_dir,
            level="provinciales",
            output_name="provincias.geojson",
            expected_count=52,
        )

    print("\nCartografía preparada correctamente.")


if __name__ == "__main__":
    main()