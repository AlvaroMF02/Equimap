# Entrega 02 · Datos y preparación

**EquiMap — Álvaro Martínez Flores**  
Máster en Data Science e IA · Evolve

## Cambio de propuesta

Después de valorar las tres ideas iniciales, empecé a trabajar en GameTox y posteriormente en un proyecto de predicción de resultados de partidas de The Binding of Isaac. Aunque conseguí registrar y transformar datos reales de partidas, no disponía de suficientes intentos representativos para entrenar y evaluar un modelo con garantías dentro del plazo del proyecto.

Por ello he recuperado la idea inicial de LGBTData, acotándola a los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género. El proyecto pasa a llamarse EquiMap. Su objetivo es facilitar la consulta de la evolución temporal y territorial de estos hechos mediante una aplicación interactiva y evaluar si es viable anticipar su evolución mediante Machine Learning.

## 1. Qué datos necesita el producto

El producto está orientado a asociaciones, investigadores y personas interesadas en consultar estadísticas sobre hechos de odio. Necesita un histórico anual comparable por comunidades autónomas y provincias, incluyendo Ceuta y Melilla.

Los indicadores seleccionados son:

- **Hechos conocidos:** hechos registrados por las autoridades. Constituyen el indicador principal porque el objetivo es analizar la evolución de los hechos registrados.
- **Hechos esclarecidos:** hechos cuyo esclarecimiento ha sido registrado. Permiten complementar el análisis de los hechos conocidos.
- **Victimizaciones:** registros de victimización, que no necesariamente representan personas únicas.

Las dimensiones imprescindibles son el territorio, el año, el ámbito y la cantidad registrada. La tipología penal, la calificación y el sexo registrado en las victimizaciones permiten ampliar el análisis descriptivo. Se ha seleccionado el ámbito `ORIENTACIÓN SEXUAL E IDENTIDAD DE GÉNERO`, que agrupa ambas motivaciones y no permite estudiarlas por separado.

En Gold, cada observación representa un territorio y un año, o un año en el caso nacional. El histórico seleccionado comprende 2014–2025. Como datos adicionales sería interesante incorporar población por territorio y año para calcular tasas comparables. Los datos de detenciones e investigados por tipo y nacionalidad se han descargado, pero quedan fuera del alcance inicial y se valorará su incorporación posteriormente.

## 2. Fuentes reales y viabilidad

La fuente utilizada es el Portal Estadístico de Criminalidad del Ministerio del Interior. Los datos se han obtenido mediante la descarga de tablas en CSV, sin necesidad de acceder a información individual ni utilizar una API.

- [Portal Estadístico de Criminalidad — Delitos de odio](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html)
- [Serie histórica 2014–2020](https://estadisticasdecriminalidad.ses.mir.es/sec/dynPx/inebase/index.htm?file=pcaxis&path=%2FDatos6historico%2F&type=pcaxis)
- [Acceso a series anuales (consultar también el bloque 2025-actualidad)](https://estadisticasdecriminalidad.ses.mir.es/sec/dynPx/inebase/index.htm?file=pcaxis&path=%2FDatos6%2F&type=pcaxis)

Se dispone de 26 CSV originales, organizados en seis grupos: comunidades y provincias para 2014–2020, 2021–2024 y 2025. Se utilizan 18 para construir los indicadores seleccionados. Los ocho restantes corresponden a detenciones e investigados del histórico. El 2 de diciembre de 2026 se incorporaron seis CSV de 2025, disponibles en el nuevo bloque «DELITOS DE ODIO 2.025 - ACTUALIDAD» del portal.

La cobertura es anual y el proyecto trabaja con una copia local del histórico hasta 2025. No son datos en tiempo real. La fuente es oficial, aunque pueden producirse revisiones, cambios metodológicos o modificaciones en la estructura de las tablas. La fecha exacta de descarga del histórico inicial no se ha registrado; la incorporación de 2025 se realizó el 2 de diciembre de 2026. Si el portal deja de estar disponible, se utilizará la copia original conservada localmente y se podrán consultar los informes anuales del Ministerio, previa comprobación de la equivalencia de sus indicadores.

## 3. Uso, privacidad y datos personales

Los archivos contienen estadísticas agregadas por territorio, periodo y categorías, sin identificadores individuales. Para el objetivo del producto no es necesario recopilar nombres, direcciones ni información personal adicional.

Se identificará al Ministerio del Interior como fuente de los datos. Las condiciones específicas de reutilización de las tablas están pendientes de confirmación; el acceso público no implica por sí mismo una licencia de redistribución sin restricciones. Los CSV originales y procesados permanecen en local y el repositorio incluye instrucciones de acceso y el catálogo de integridad, en lugar de publicar los archivos completos.

## 4. Del dato bruto al dato utilizable

El procesamiento sigue una arquitectura de tres capas: Raw → Silver → Gold. La exploración inicial se documenta en notebooks y las transformaciones reutilizables se han trasladado a módulos Python para automatizar el proceso.

### Bronze / Raw

Los 26 CSV se conservan sin modificaciones en `data/raw/`. Para reproducir la adquisición, descargar los cinco tipos de tablas para cada nivel territorial de 2014–2020 y 2021–2024, y los tres indicadores seleccionados (hechos conocidos, esclarecidos y victimizaciones) para 2025 desde el nuevo bloque del portal. Seleccionar todas las categorías de las tablas por tipo de hecho y conservar los nombres y formatos originales utilizados en el catálogo:

```text
data/raw/
├── Delitos de odio por comunidades 2014-2020/
├── Delitos de odio por comunidades 2021 - 2024/
├── Delitos de odio por comunidades 2025/
├── Delitos de odio por provincia 2014-2020/
├── Delitos de odio por provincia 2021 - 2024/
└── Delitos de odio por provincia 2025/
```

El archivo [`data/catalog.json`](../../data/catalog.json) contiene las rutas relativas, tamaños y hashes SHA-256 de los originales. Permite identificar la versión de los archivos utilizada y comprobar su integridad. Si una descarga posterior no coincide con los hashes, no debe sustituirse silenciosamente el histórico original.

### Silver

Los CSV se leen con separador `;` y codificación `utf-8-sig`. Se filtra el ámbito de estudio, se unifican los nombres de columnas y las etiquetas de totales, se normalizan los textos y se convierten las cantidades a enteros después de comprobar que no contienen negativos ni decimales. Se concatenan los periodos manteniendo separados los indicadores y niveles territoriales.

Se conservan los ceros y los distintos niveles de agregación para permitir análisis posteriores. Los controles de calidad comprueban nulos, duplicados, unicidad de claves, cantidades y coherencia de las sumas territoriales con los totales nacionales publicados.

En victimizaciones se detectaron 3.960 duplicados exactos presentes en los originales, asociados a la tipología `CONTRA EL PATRIMONIO HISTÓRICO`. Se eliminaron las copias adicionales, sin sumar sus cantidades. Los archivos históricos superaron las validaciones posteriores. Los seis nuevos CSV de 2025 también superaron los controles del pipeline; la equivalencia metodológica de las nuevas tipologías sigue pendiente de revisión.

| Archivo Silver | Filas |
|---|---:|
| `hechos_conocidos_comunidades.csv` | 130.086 |
| `hechos_conocidos_provincias.csv` | 325.215 |
| `hechos_esclarecidos_comunidades.csv` | 130.020 |
| `hechos_esclarecidos_provincias.csv` | 325.050 |
| `victimizaciones_comunidades.csv` | 167.970 |
| `victimizaciones_provincias.csv` | 385.000 |

Se comprobaron los totales nacionales de las victimizaciones directamente en Raw y se observaron estas diferencias:

| Año | Serie autonómica | Serie provincial |
|---|---:|---:|
| 2014 | 558 | Sin datos |
| 2015 | 190 | 558 |
| 2021 | 558 | 325 |

No se han corregido las cifras ni reasignado años sin evidencia. Se conserva la serie provincial en Silver, pero se excluye de Gold hasta contrastarla con la documentación oficial. La serie autonómica se utiliza provisionalmente.

### Gold

Se seleccionan los totales oficiales de tipología, calificación y sexo cuando corresponda, evitando sumar simultáneamente categorías detalladas y sus totales. Se integran los indicadores mediante uniones uno a uno por `territory` y `year`, tomando los hechos conocidos como base. Se separa el total nacional y se excluyen las categorías `EN EL EXTRANJERO` y `DESCONOCIDO` de los conjuntos geográficos, conservándolas en Silver.

| Archivo Gold | Granularidad | Filas |
|---|---|---:|
| `indicadores_nacionales.csv` | Año | 12 |
| `indicadores_comunidades.csv` | Comunidad o ciudad autónoma y año | 228 |
| `indicadores_provincias.csv` | Provincia o ciudad autónoma y año | 624 |

Los tres archivos contienen 864 filas en conjunto, correspondientes a niveles territoriales distintos que no deben sumarse entre sí.

| Variable | Significado |
|---|---|
| `territory` | Territorio o total nacional. |
| `year` | Año de referencia (2014–2025). |
| `known_facts` | Número de hechos conocidos, incluyendo las calificaciones agregadas. |
| `cleared_facts` | Número de hechos esclarecidos. |
| `victimizations` | Número de victimizaciones; disponible únicamente en Gold nacional y autonómico. |
| `clearance_rate` | Cociente entre hechos esclarecidos y conocidos, multiplicado por 100. |

El cociente de esclarecimiento queda sin definir cuando el denominador es cero. En la versión inicial 2014–2024 se identificaron 149 cocientes no definidos y 16 superiores al 100 % entre los tres archivos; queda pendiente actualizar estos recuentos con 2025. Se conservan sin alterar: no representan una probabilidad de resolver un delito y su interpretación requiere confirmar la metodología de registro. Por ejemplo, Andalucía registró 15 hechos conocidos y 16 esclarecidos en 2015, lo que produce un cociente de 106,67 %.

Gold ha superado los controles de cobertura temporal y territorial, unicidad de claves, cantidades no negativas y ausencia de nulos no justificados en los indicadores originales. Será la base del EDA y de la fase de Machine Learning; las variables predictivas y el objetivo definitivo se definirán en la entrega 3.

### Reproducibilidad y ejecución

El código se encuentra en [`src/equimap/`](../../src/equimap/), separado en `cleaning.py`, `validation.py` y `pipeline.py`. Los notebooks documentan la exploración, las incidencias y las decisiones de preparación.

Desde la raíz del repositorio, con el entorno virtual Python 3.12 activado y los archivos originales disponibles:

```bash
python -m pip install pandas numpy
python -m pip install -e .
python -m equimap.pipeline
```

El pipeline verifica los hashes de los 26 originales antes de procesar los 18 seleccionados, ejecuta las validaciones y exporta los seis CSV Silver (1.463.341 filas) y los tres CSV Gold (864 filas). La ejecución local ha finalizado correctamente con las dimensiones indicadas. Se compararon los hashes SHA-256 de los nueve CSV antes y después de repetir el pipeline mediante `diff`, sin diferencias. Esto acredita la reproducibilidad de las salidas con los mismos datos, código y entorno. Queda pendiente fijar las versiones exactas de dependencias para reproducir el entorno completo. Los notebooks iniciales documentan el procesamiento de 2014–2024; la ampliación a 2025 se realizó mediante el pipeline, adaptando el número de periodos y la cobertura esperada en Gold.

La evidencia de hashes puede conservarse en `reports/dataset_hashes.txt`.

## 5. Riesgos y limitaciones

- Las estadísticas reflejan hechos registrados, no toda la discriminación existente; la infradenuncia y los cambios de registro pueden afectar al histórico.
- La comparabilidad metodológica entre años requiere revisión, especialmente alrededor de los cambios pronunciados de la serie y las nuevas tipologías de 2025. Solo se dispone de doce años de histórico.
- Las victimizaciones provinciales presentan discrepancias y no incluyen 2014; no se incorporan a Gold. Los cocientes de esclarecimiento requieren cautela interpretativa.
- No se dispone aún de denominadores poblacionales compatibles. Si la fuente deja de estar disponible, se recurrirá a los originales locales verificados y, cuando sea viable, a los informes oficiales.
