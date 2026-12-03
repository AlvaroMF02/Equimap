import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

# Rutas del proyecto
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CATALOG = ROOT / "data" / "catalog.json"
SOURCES = ROOT / "data" / "sources.json"


def load_json(path):
    """Carga un archivo JSON."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def calculate_sha256(path):
    """Calcula el hash SHA-256 sin cargar todo el CSV en memoria."""
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def is_valid(path, entry):
    """Comprueba el tamaño y el hash de un archivo."""
    return (
        path.is_file()
        and path.stat().st_size == entry["size_bytes"]
        and calculate_sha256(path) == entry["sha256"]
    )


def build_url(entry, sources):
    """Construye la URL a partir del catálogo de datos."""
    path = Path(entry["file"])
    folder = path.parent.name.lower()

    # Identificar el nivel territorial
    level = (
        "comunidades"
        if "comunidades" in folder
        else "provincia"
    )

    # Identificar el periodo histórico
    if "2014" in folder:
        period = "2014-2020"
    elif "2021" in folder:
        period = "2021-2024"
    elif "2025" in folder:
        period = "2025"
    else:
        raise ValueError(f"Periodo desconocido: {folder}")

    indicator = path.stem.lower()

    code = sources["indicators"][indicator][level]
    config = sources["periods"][period]

    directory = config["directory"]
    suffix = config["suffix"]
    base_url = sources["base_url"]

    return (
        f"{base_url}/{directory}/l0/"
        f"{code}{suffix}.csv_bdsc?nocab=1"
    )


def download_file(url, destination, entry):
    """Descarga y verifica un CSV antes de guardarlo."""

    destination.parent.mkdir(parents=True, exist_ok=True)

    # Archivo temporal para evitar guardar descargas incompletas
    temporary = destination.with_suffix(".csv.part")

    request = Request(
        url,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    try:
        downloaded = 0

        with urlopen(request, timeout=120) as response:
            with temporary.open("wb") as file:

                while chunk := response.read(1024 * 1024):
                    file.write(chunk)
                    downloaded += len(chunk)

                    print(
                        f"\rDescargados: "
                        f"{downloaded / 1024**2:.2f} MB",
                        end="",
                        flush=True
                    )

        print()

        # Verificar antes de sustituir el archivo original
        if not is_valid(temporary, entry):
            raise ValueError(
                "El archivo descargado no coincide "
                "con el catálogo original."
            )

        temporary.replace(destination)

        print("OK: Archivo descargado y verificado.")

    finally:
        temporary.unlink(missing_ok=True)


def main():
    """Recupera los datos originales de EquiMap."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra las URLs sin descargar archivos."
    )

    parser.add_argument(
        "--only",
        type=str,
        help="Filtra los archivos por nombre o ruta."
    )

    args = parser.parse_args()

    catalog = load_json(CATALOG)
    sources = load_json(SOURCES)

    print("\n=== EQUIMAP DATA DOWNLOAD ===\n")

    failures = []

    for entry in catalog:

        if args.only:
            if args.only.lower() not in entry["file"].lower():
                continue

        destination = RAW / entry["file"]
        url = build_url(entry, sources)

        print(f"\nArchivo: {entry['file']}")
        print(f"URL: {url}")

        if args.dry_run:
            continue

        # No descargar datos que ya están disponibles
        if is_valid(destination, entry):
            print("OK: Archivo existente y verificado.")
            continue

        try:
            download_file(url, destination, entry)

        except Exception as error:
            print(f"ERROR: {error}")
            failures.append(entry["file"])

    if failures:
        print("\nArchivos que no pudieron recuperarse:")

        for file in failures:
            print(f" - {file}")

        raise SystemExit(1)

    print("\nProceso completado.")


if __name__ == "__main__":
    main()