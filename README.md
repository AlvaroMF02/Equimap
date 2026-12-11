# EquiMap

Observatorio interactivo de los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género.

Proyecto final del máster de Data Science e Inteligencia Artificial de Evolve, desarrollado por Álvaro Martínez Flores.

![EquiMap](docs/screenshots/inicio.png)

## Objetivo

EquiMap nace con el objetivo de facilitar el acceso, la consulta y la interpretación de las estadísticas oficiales sobre hechos de odio en España.

Está dirigido principalmente a asociaciones LGBT, aunque también puede resultar útil para investigadores, periodistas, administraciones públicas y personas interesadas en conocer la evolución de estos registros.

## Funcionalidades

### Inicio

- Análisis histórico entre 2014 y 2025.
- Mapas interactivos de comunidades autónomas y provincias.
- Filtros temporales, territoriales y estadísticos.
- Indicadores, rankings y gráficos de evolución.
- Tasas por cada 100.000 habitantes, cuando existe información poblacional disponible.
- Estimaciones experimentales para 2026 mediante Machine Learning.
- Bloque independiente de estimación para 2026, con métricas de evaluación de 2025 y errores individuales por territorio.

### Comparador territorial

Comparación directa de dos comunidades o ciudades autónomas dentro de un mismo periodo.

- Selección de dos territorios diferentes.
- Consulta simultánea de hechos registrados y tasas por cada 100.000 habitantes.
- Gráficos de líneas para analizar la evolución temporal.
- Gráficos de barras para comparar un único año.
- Avisos sobre las limitaciones de comparabilidad histórica.

![Comparador territorial](docs/screenshots/comparador.png)

### Contexto político

Consulta de los periodos de presidencia nacionales y autonómicos junto con la evolución histórica de los hechos registrados.

![Contexto político](docs/screenshots/contexto_politico.png)

La coincidencia temporal entre cambios políticos y variaciones estadísticas no implica causalidad. Las variables políticas no forman parte del modelo predictivo.

### Contexto y recursos

Cronología de acontecimientos históricos, sociales, legislativos e institucionales, acompañada de sus fuentes originales y un glosario de conceptos estadísticos.

![Contexto y recursos](docs/screenshots/contexto_recursos.png)

## Tecnologías

| Área | Herramientas |
|---|---|
| Lenguaje | Python 3.12 |
| Procesamiento de datos | Pandas, NumPy |
| Machine Learning | Scikit-learn, Joblib, SciPy |
| Análisis exploratorio | Jupyter, Matplotlib, Seaborn |
| Frontend | Streamlit, HTML, CSS |
| Visualización interactiva | Plotly |
| Cartografía | GeoPandas, GeoJSON |
| Control de versiones | Git, GitHub |
| Calidad y reproducibilidad | SHA-256, validaciones de datos |

## Fuentes de datos

- [Ministerio del Interior — Portal Estadístico de Criminalidad](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html): estadísticas de hechos conocidos, esclarecidos y victimizaciones.
- [Instituto Nacional de Estadística](https://www.ine.es/): población residente.
- [IGN / CNIG](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos): cartografía de límites administrativos.
- [Boletín Oficial del Estado](https://www.boe.es/): información legislativa e institucional.
- [Senado](https://www.senado.es/) y [La Moncloa](https://www.lamoncloa.gob.es/): documentación institucional.
- Otras fuentes documentales identificadas individualmente en los datasets de contexto.

El sistema recupera 26 archivos CSV originales, de los cuales 18 se utilizan en el pipeline actual. Los ocho archivos correspondientes a detenciones e investigados quedan fuera del alcance del MVP.

Las fuentes de descarga y sus hashes se encuentran registrados en `data/sources.json` y `data/catalog.json`.

## Instalación y ejecución local

### 1. Clonar el repositorio

```bash
git clone https://github.com/AlvaroMF02/Equimap.git
cd Equimap
```

### 2. Crear el entorno virtual

Requisitos previos:

- Python 3.12. Entorno original: Python 3.12.10.
- Git.
- Conexión a Internet.
- Espacio suficiente para los datos originales, que superan los 2 GB, y los archivos generados.

Los siguientes comandos corresponden a Windows utilizando Git Bash:

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
```

En Linux o macOS, con Python 3.12 instalado:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
python -m pip install -r requirements.txt
python -m pip install -e .
python -m pip check
```

El archivo `requirements.txt` contiene las dependencias principales con versiones fijadas.

### 4. Descargar los datos

Consultar previamente las fuentes de descarga:

```bash
python scripts/download_data.py --dry-run
```

Descargar los archivos originales:

```bash
python scripts/download_data.py
```

El script verifica los tamaños y hashes SHA-256 de los archivos y evita descargar nuevamente aquellos que ya existen y son válidos.

Si los archivos publicados por la fuente cambian, la verificación puede fallar. En ese caso debe revisarse la nueva versión de los datos antes de actualizar el catálogo.

### 5. Ejecutar el pipeline

```bash
python -m equimap.pipeline
```

El pipeline sigue una arquitectura Raw → Silver → Gold:

| Capa | Descripción |
|---|---|
| Raw | Archivos originales sin modificar |
| Silver | Datos limpios, normalizados y validados |
| Gold | Datos agregados y preparados para análisis y Machine Learning |

Como resultado, se generan los siguientes datasets:

```text
data/gold/
├── indicadores_nacionales.csv
├── indicadores_comunidades.csv
└── indicadores_provincias.csv
```

### 6. Ejecutar EquiMap

```bash
python -m streamlit run app.py
```

La aplicación se abrirá en el navegador, normalmente en:

http://localhost:8501

Los datos auxiliares de población, contexto político, acontecimientos históricos y cartografía están incluidos en el repositorio.

No es necesario entrenar nuevamente el modelo para utilizar la aplicación, ya que las estimaciones de 2026 están disponibles en `reports/machine_learning/forecast_2026.csv`.

## Análisis exploratorio y Machine Learning

Para reproducir el análisis exploratorio y el entrenamiento del modelo, abrir las siguientes notebooks utilizando el entorno virtual creado anteriormente:

1. `notebooks/04_eda.ipynb`
2. `notebooks/05_machine_learning.ipynb`

Las tres primeras notebooks documentan el desarrollo de las etapas de preparación de datos. El pipeline modular permite ejecutar estas transformaciones sin necesidad de recorrer manualmente las notebooks.

### Modelo predictivo

El objetivo es estimar el número de hechos conocidos del siguiente año para cada comunidad o ciudad autónoma.

Se ha seleccionado un modelo Random Forest Regressor mediante validación cronológica, utilizando información histórica y variables derivadas de los registros de años anteriores.

### Resultados

Evaluación sobre los datos reservados de 2025:

| Modelo | MAE | RMSE |
|---|---:|---:|
| Persistencia (baseline) | 6,368 | 8,495 |
| Random Forest optimizado | 5,737 | 7,825 |

El modelo evaluado obtiene una reducción del MAE del 9,91 % y del RMSE del 7,89 % respecto al baseline.

Sin embargo, solo mejora el error individual en 9 de los 19 territorios durante el año evaluado.

Se distinguen dos versiones:

- **v1:** modelo utilizado para la evaluación sobre 2025.
- **v2:** modelo final entrenado incorporando 2025 para generar las estimaciones de 2026. Todavía no dispone de evaluación sobre dicho año.

Las estimaciones autonómicas de 2026 suman aproximadamente 637 hechos, frente a los 591 registrados en 2025.

Este resultado es experimental. No constituye una estadística oficial ni una predicción nacional independiente.

La aplicación presenta las estimaciones de 2026 en un bloque independiente, acompañado de las métricas de evaluación de 2025, una explicación de los resultados y una tabla con los valores registrados, estimados y errores absolutos por territorio.

Los errores observados en 2025 permiten contextualizar la calidad del modelo, pero no constituyen intervalos de predicción ni garantizan su precisión futura.

![Estimación experimental de 2026](docs/screenshots/prediccion_2026.png)

La inferencia se realiza por lotes (batch), evitando entrenar o ejecutar el modelo cada vez que se consulta la aplicación.

## Arquitectura

```mermaid
flowchart TD
    A[Ministerio del Interior] --> B[Raw]
    B --> C[Silver]
    C --> D[Gold]
    D --> E[EDA]
    D --> F[Machine Learning]
    F --> G[Predicciones 2026]
    D --> H[EquiMap - Streamlit]
    G --> H
    I[Población - INE] --> H
    J[Contexto histórico y político] --> H
    K[Cartografía - IGN] --> H
```

## Estructura del repositorio

```text
EquiMap/
├── data/
│   ├── catalog.json
│   ├── sources.json
│   ├── context/
│   ├── raw/                     # Generado por descarga
│   ├── silver/                  # Generado por pipeline
│   └── gold/                    # Generado por pipeline
├── docs/
│   ├── entregas/
│   ├── mockups/
│   ├── screenshots/
│   ├── model_card.md
│   └── reproducibility.md
├── frontend/
│   ├── assets/
│   ├── components/
│   ├── services/
│   └── views/
├── models/
├── notebooks/
├── reports/
│   └── machine_learning/
├── scripts/
│   ├── download_data.py
│   └── prepare_cartography.py
├── src/
│   └── equimap/
├── app.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Reproducibilidad y MLOps

El proyecto incorpora las siguientes prácticas:

- Estructura modular del código.
- Separación de datos originales, intermedios y finales.
- Catálogo de fuentes y verificación de integridad mediante SHA-256.
- Controles de calidad durante la preparación de datos.
- Dependencias principales versionadas.
- Validación temporal de los modelos.
- Registro de métricas, hiperparámetros y resultados.
- Metadatos y versionado del modelo.
- Inferencia batch.
- Documentación de las pruebas de reproducibilidad.

El pipeline y las notebooks se han reproducido en dos ordenadores Windows. El frontal y las dependencias actualizadas se han comprobado en el entorno local de desarrollo.

La instalación completa desde un entorno limpio con las dependencias actualizadas y la incorporación de tests automatizados, Ruff y GitHub Actions quedan pendientes de la revisión técnica final.

## Documentación

- [Entrega 1 — Propuesta inicial de ideas de producto](docs/entregas/01_ideas_producto.md)
- [Entrega 2 — Datos y preparación](docs/entregas/02_datos_y_preparacion.md)
- [Entrega 3 — Machine Learning](docs/entregas/03_machine_learning.md)
- [Entrega 4 — Diseño del frontal y experiencia de usuario](docs/entregas/04_diseno_frontal_ux.md)
- [Model Card](docs/model_card.md)
- [Pruebas de reproducibilidad](docs/reproducibility.md)
- [Metadatos del modelo](models/metadata.json)

## Limitaciones

- Las estadísticas oficiales no representan todos los hechos de odio existentes debido, entre otros factores, a la infradenuncia.
- La categoría estadística agrupa orientación sexual e identidad de género.
- Existe una ruptura de comparabilidad entre 2014 y 2015.
- El histórico disponible es reducido para entrenar modelos predictivos.
- Las tasas poblacionales no representan tasas específicas de la población LGBT.
- No se dispone de tasas ni predicciones provinciales en el MVP.
- Las predicciones no incluyen intervalos calibrados de incertidumbre.
- La cronología histórica no es exhaustiva.
- El contexto político no permite establecer relaciones causales.

## Diseño y recursos de terceros

Los mockups se generaron mediante ChatGPT a partir de los requisitos y preferencias estéticas definidos por el autor, quien revisó las propuestas y seleccionó el diseño final.

El frontal utiliza iconos de [Lucide](https://lucide.dev/) y cartografía del IGN/CNIG simplificada para su representación.

La cartografía se atribuye al IGN/CNIG bajo licencia CC BY 4.0, según la documentación del proyecto. Los recursos de terceros mantienen sus correspondientes condiciones de licencia. La revisión de las condiciones de reutilización de las fuentes estadísticas queda pendiente.

## Estado del proyecto

MVP funcional desarrollado para su presentación académica. El proyecto se encuentra en fase de revisión técnica y documentación final.

## Autor

**Álvaro Martínez Flores**

Proyecto final del máster de Data Science e Inteligencia Artificial — Evolve, 2026.
