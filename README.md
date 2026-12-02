# EquiMap

EquiMap es un proyecto de análisis de los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género.

Su objetivo es facilitar la comprensión de su evolución temporal y distribución geográfica mediante el análisis de datos, visualizaciones interactivas y técnicas de Machine Learning.

## Objetivos

- Analizar la evolución de los hechos registrados.
- Identificar diferencias entre comunidades autónomas y provincias.
- Evaluar la viabilidad de un modelo predictivo.
- Desarrollar una aplicación interactiva para consultar los resultados.
- Aplicar buenas prácticas de MLOps y reproducibilidad.

## Tecnologías previstas

- Python 3.12
- Pandas y NumPy
- Jupyter Notebook
- Scikit-learn
- Streamlit
- Pytest y Ruff
- Git y GitHub Actions

## Instalación

Crear y activar el entorno virtual desde Git Bash:

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install pandas numpy
pip install -e .
```

La configuración de dependencias está pendiente de completarse.

## Estado del proyecto

Preparación de datos completada y actualizada hasta 2025. EDA, Machine Learning y aplicación pendientes.

Proyecto final del Máster en Data Science e IA de Evolve (2026).

## Fuentes de datos

Los datos utilizados en EquiMap proceden del Portal Estadístico de Criminalidad del Ministerio del Interior del Gobierno de España.

- [Portal Estadístico de Criminalidad - Delitos de odio](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html)
- [Histórico de delitos de odio (2014-2020)](https://estadisticasdecriminalidad.ses.mir.es/sec/dynPx/inebase/index.htm?file=pcaxis&path=%2FDatos6historico%2F&type=pcaxis)
- [Delitos de odio - Acceso a series anuales (consultar también el bloque 2025-actualidad)](https://estadisticasdecriminalidad.ses.mir.es/sec/dynPx/inebase/index.htm?file=pcaxis&path=%2FDatos6%2F&type=pcaxis)

### Cobertura de los datos

- Periodo de estudio: 2014-2025.
- Ámbito geográfico: España, comunidades autónomas y provincias.
- Periodicidad: anual.
- Formato de adquisición: CSV.
- Organismo responsable: Ministerio del Interior.

Los datos originales se conservarán sin modificaciones en `data/raw/` para garantizar su trazabilidad y reproducibilidad.

El análisis se centrará en los hechos registrados relacionados con la orientación sexual y la identidad de género.


## Pipeline de datos

Con los CSV originales organizados según la [entrega 2](docs/entregas/02_datos_y_preparacion.md) y el entorno virtual activado:

```bash
python -m equimap.pipeline
```

El pipeline verifica los hashes SHA-256 de los 26 archivos registrados, procesa 18 y genera seis CSV Silver (1.463.341 filas) y tres CSV Gold (864 filas). Los ocho archivos de detenciones e investigados quedan fuera del alcance inicial.

El 2 de diciembre de 2026 se incorporaron seis CSV de 2025 desde el bloque «DELITOS DE ODIO 2.025 - ACTUALIDAD» del portal. Se comprobó que los nueve CSV de salida eran idénticos entre dos ejecuciones consecutivas con el mismo entorno.

Las victimizaciones provinciales se conservan en Silver, pero se excluyen de Gold por discrepancias históricas. El detalle de las limitaciones y la adquisición de datos se encuentra en la entrega 2.

## Autor

Álvaro Martínez Flores
