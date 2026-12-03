# EquiMap

Observatorio de los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género. Proyecto final del máster de Data Science e IA de Evolve, desarrollado por Álvaro Martínez Flores.

## Objetivo

Facilitar la consulta de estadísticas históricas, su evolución temporal y su distribución territorial. Está dirigido principalmente a asociaciones LGBT, y también puede resultar útil para investigadores, periodistas y administraciones. Incluye un modelo experimental que estima el número de hechos conocidos del siguiente año por comunidad o ciudad autónoma.

Los registros oficiales no representan toda la discriminación existente ni permiten estimar el riesgo individual. La categoría de origen agrupa orientación sexual e identidad de género.

## Estado del proyecto

- Descarga automática y verificación SHA-256 de los 26 CSV originales.
- Pipeline Raw → Silver → Gold y controles de calidad.
- EDA nacional, autonómico y provincial para 2014–2025.
- Comparación, optimización y evaluación temporal de modelos de regresión.
- Estimaciones experimentales de 2026 y exportación de modelos y resultados.
- Reproducción del pipeline y las notebooks en dos ordenadores Windows.
- Pendientes: frontal Streamlit, tests automatizados y CI/CD, integración final y defensa.

## Fuente de datos

[Portal Estadístico de Criminalidad — Ministerio del Interior](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html). Datos anuales de 2014–2020, 2021–2024 y 2025, a nivel autonómico y provincial. Los enlaces se configuran en `data/sources.json` y los tamaños y hashes de los originales en `data/catalog.json`.

Se recuperan 26 CSV; el pipeline procesa 18, correspondientes a hechos conocidos, esclarecidos y victimizaciones. Los ocho archivos de detenciones e investigados quedan fuera de la versión actual. Las condiciones específicas de reutilización y comparabilidad metodológica siguen pendientes de revisión. No se incluyen datos personales individuales en el análisis.

## Instalación y ejecución local

Requisitos: Python 3.12 (entorno comprobado: 3.12.10), Git, conexión a internet y espacio libre para los CSV originales (más de 2 GB), las descargas temporales y los resultados. Los comandos siguientes corresponden a Windows con Git Bash, desde la raíz del repositorio ya clonado.

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pip install -e .
```

### 1. Recuperar los datos

```bash
python scripts/download_data.py --dry-run
python scripts/download_data.py
```

El primer comando muestra las URLs sin descargar. El segundo recupera los CSV que faltan, verifica tamaño y SHA-256 y evita descargar de nuevo los archivos válidos. Si la fuente modifica un archivo, la comprobación puede fallar: no se deben cambiar los hashes del catálogo para ocultar el problema.

### 2. Preparar los datos

```bash
python -m equimap.pipeline
```

El pipeline valida los originales, genera seis CSV Silver (1.463.341 filas en total) y tres Gold (12 nacionales, 228 autonómicas y 624 provinciales). No se deben sumar los distintos niveles territoriales entre sí.

### 3. Ejecutar el EDA y entrenar el modelo

Abrir el proyecto en VS Code o Jupyter, seleccionar el kernel del `.venv` y ejecutar todas las celdas, en orden, de:

1. `notebooks/04_eda.ipynb`
2. `notebooks/05_machine_learning.ipynb`

La segunda notebook realiza el entrenamiento, validación, evaluación final y generación de estimaciones para 2026. Exporta los pipelines entrenados, métricas y metadatos. Actualmente no hay un comando independiente de entrenamiento o inferencia; ambos se ejecutan desde la notebook.

### 4. Consultar las predicciones

La inferencia es **batch**: `reports/machine_learning/forecast_2026.csv` contiene las 19 estimaciones territoriales. No requiere una API ni reentrenar al consultar los resultados. El frontal local previsto consumirá este CSV y los Gold; todavía no está implementado.

## Resultados del modelo

Random Forest optimizado, con evaluación de 2025 reservada después de seleccionar la configuración mediante validación cronológica 2021–2024.

| Modelo | MAE 2025 | RMSE 2025 |
|---|---:|---:|
| Persistencia (baseline) | 6,368 | 8,495 |
| Random Forest optimizado | 5,737 | 7,825 |

Mejora del 9,91 % en MAE y del 7,89 % en RMSE en ese año, aunque solo mejora en 9 de 19 territorios. Las estimaciones de 2026 suman 637,27 hechos frente a 591 registrados en 2025. No son datos oficiales ni una predicción nacional independiente. La capacidad de anticipar tendencias no está demostrada de forma robusta.

## Organización

```text
EquiMap/
├── data/
│   ├── catalog.json
│   ├── sources.json
│   ├── raw/                     # Generado por descarga
│   ├── silver/                  # Generado por pipeline
│   └── gold/                    # Generado por pipeline
├── docs/
│   ├── entregas/
│   ├── model_card.md
│   └── reproducibility.md
├── notebooks/
│   ├── 04_eda.ipynb
│   └── 05_machine_learning.ipynb
├── scripts/download_data.py
├── src/equimap/
├── models/                      # Artefactos de ML
├── reports/machine_learning/    # Resultados de ML
├── pyproject.toml
├── requirements.txt
└── README.md
```

Se muestran las rutas principales, no un inventario exhaustivo. La arquitectura actual es local: descarga HTTP → validación de originales → transformación con pandas → análisis y entrenamiento con scikit-learn → resultados batch. No hay despliegue Docker, Kubernetes ni API de inferencia en esta versión.

## Documentación

- [Entrega 1 — Ideas de producto](docs/entregas/01_ideas_producto.md)
- [Entrega 2 — Datos y preparación](docs/entregas/02_datos_y_preparacion.md)
- [Entrega 3 — Machine Learning](docs/entregas/03_machine_learning.md)
- [Model card](docs/model_card.md)
- [Prueba de reproducibilidad](docs/reproducibility.md)

## Limitaciones

Histórico corto, ruptura de comparabilidad entre 2014 y 2015, infradenuncia, diferencias territoriales y ausencia de normalización por población. Las victimizaciones presentan discrepancias y no se usan en el modelo inicial. Los recuentos absolutos no deben interpretarse como rankings de riesgo ni relaciones causales.
