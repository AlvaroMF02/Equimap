# Entrega 3 — Machine Learning

**Proyecto:** EquiMap  
**Autor:** Álvaro Martínez Flores  
**Máster:** Data Science e IA — Evolve  
**Fecha:** 3 de diciembre de 2026

## 1. Qué problema resuelve el modelo

EquiMap es un observatorio interactivo de los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género. Además de consultar su evolución histórica y distribución territorial, el producto pretende ofrecer una estimación de los registros del siguiente año.

El público prioritario son las asociaciones LGBT, aunque también puede resultar útil para investigadores, periodistas y administraciones. La estimación serviría como referencia adicional para explorar tendencias y orientar la planificación de actividades de sensibilización o análisis. La necesidad de estos usuarios todavía no se ha validado directamente.

Se plantea un problema de **regresión supervisada**: estimar el número anual de hechos conocidos por comunidad o ciudad autónoma. A partir de la predicción se obtiene también una indicación descriptiva de aumento, descenso o estabilidad respecto al último año observado. No se entrena un clasificador independiente.

El objetivo del experimento es comprobar si el aprendizaje automático aporta una mejora frente a utilizar directamente el último recuento disponible. No se pretende predecir la seguridad individual, medir la discriminación real ni explicar las causas de los cambios.

## 2. Datos de entrada y salida

Se utiliza el Gold autonómico construido en la [entrega 2](02_datos_y_preparacion.md): `data/gold/indicadores_comunidades.csv`, procedente del Portal Estadístico de Criminalidad del Ministerio del Interior. Cada fila representa un territorio y un año, dentro de la categoría agrupada de orientación sexual e identidad de género.

El Gold contiene 228 filas (19 territorios × 12 años, de 2014 a 2025). Tras el EDA se excluye 2014 del modelado inicial debido a la ruptura de comparabilidad observada entre 2014 y 2015, sin eliminarlo del Gold ni del análisis histórico. Se conservan 209 filas de 2015 a 2025, sin duplicados ni nulos en las columnas seleccionadas. Al construir tres retardos quedan 152 observaciones objetivo entre 2018 y 2025.

### Variables del modelo

| Variable | Tipo | Descripción para el año objetivo t |
|---|---|---|
| `territory` | Categórica | Comunidad o ciudad autónoma |
| `year` | Numérica | Año que se desea estimar |
| `lag_1` | Numérica | Hechos conocidos en t−1 |
| `lag_2` | Numérica | Hechos conocidos en t−2 |
| `lag_3` | Numérica | Hechos conocidos en t−3 |
| `previous_change` | Numérica | Diferencia entre `lag_1` y `lag_2` |
| `rolling_mean_3` | Numérica | Media de los tres retardos |
| `known_facts` | Objetivo | Número de hechos conocidos en t; no se utiliza como entrada |

Por ejemplo, para estimar Andalucía en 2025 se utilizan los recuentos de 2022 (68), 2023 (80) y 2024 (81). El valor de 2025 (82) se reserva como resultado real para evaluar la predicción.

Los retardos se calculan ordenando los datos por territorio y año y desplazando los recuentos dentro de cada territorio. Los primeros años sin suficiente histórico se descartan como objetivos, pero sus recuentos se aprovechan como entradas de años posteriores. Para estimar 2026 solo se requieren los registros de 2023–2025 y el territorio y año objetivo.

### Calidad, sesgos y disponibilidad

- Se utilizan exclusivamente variables disponibles antes del año objetivo. El preprocesamiento se ajusta dentro de cada fold con sus datos de entrenamiento.
- Se excluyen inicialmente las victimizaciones y el cociente de esclarecimiento por las limitaciones de comparabilidad observadas en el EDA. Tampoco se utilizan datos contemporáneos al objetivo.
- Los ceros son registros válidos, no valores ausentes. No implican necesariamente ausencia de discriminación.
- Los datos son recuentos oficiales registrados, afectados por infradenuncia, cambios de clasificación y posibles variaciones en las prácticas de registro. No se han incorporado denominadores poblacionales ni variables externas.
- La serie es corta y las observaciones de un mismo territorio o año no son independientes. No se han demostrado relaciones causales ni comparabilidad metodológica completa.

## 3. Baseline y selección de modelos

### Baseline de persistencia

Como referencia se utiliza el último valor observado (`lag_1`). Si un territorio registró 80 hechos el año anterior, el baseline estima 80 para el siguiente. No requiere entrenamiento y permite valorar si la complejidad adicional del ML está justificada.

### Modelos evaluados

| Modelo | Justificación y configuración inicial |
|---|---|
| Regresión lineal | Alternativa sencilla para estudiar relaciones lineales entre entradas y recuentos. |
| Ridge | Regresión lineal con regularización L2 (`alpha=1.0`), útil ante variables correlacionadas y riesgo de sobreajuste. |
| Random Forest | Conjunto de árboles que permite aprender relaciones no lineales. Configuración inicial: 200 árboles, profundidad máxima 5 y mínimo de 3 muestras por hoja. |

Se emplea un `ColumnTransformer` con `OneHotEncoder(handle_unknown="ignore")` para territorio y `StandardScaler` para las variables numéricas. El preprocesamiento y el estimador se integran en un `Pipeline` de scikit-learn, clonado y ajustado de nuevo en cada fold. El escalado facilita la comparación con los modelos lineales; no es necesario por sí mismo para Random Forest. Se fija la semilla aleatoria en 42.

### Optimización

Random Forest se selecciona como candidato para optimización por su menor MAE medio inicial. Se realiza una búsqueda acotada con `GridSearchCV`, respetando los cuatro folds temporales y sin utilizar 2025. Se prueban 48 combinaciones (192 ajustes de validación) y se selecciona por MAE.

| Hiperparámetro | Valores evaluados | Seleccionado |
|---|---|---|
| `n_estimators` | 100, 200 | 200 |
| `max_depth` | 3, 5, 8, None | None |
| `min_samples_leaf` | 2, 3, 5 | 3 |
| `max_features` | 1.0, sqrt | 1.0 |

La configuración seleccionada no tiene un límite explícito de profundidad, pero conserva el mínimo de tres muestras por hoja. La optimización mejora el MAE inicial de Random Forest apenas un 0,49 %, por lo que no se amplía la búsqueda. Reutilizar los folds para seleccionar hiperparámetros puede producir resultados de validación optimistas.

## 4. Validación y evaluación

### Estrategia de separación

Se utiliza validación cronológica expansiva, en lugar de una separación aleatoria, para reproducir la predicción de un año utilizando únicamente información anterior. El conjunto de desarrollo contiene 133 filas; el test final contiene las 19 correspondientes a 2025.

| Fase | Años de entrenamiento (objetivo) | Año de evaluación | Filas train | Filas evaluación |
|---|---|---|---:|---:|
| Fold 1 | 2018–2020 | 2021 | 57 | 19 |
| Fold 2 | 2018–2021 | 2022 | 76 | 19 |
| Fold 3 | 2018–2022 | 2023 | 95 | 19 |
| Fold 4 | 2018–2023 | 2024 | 114 | 19 |
| Test final | 2018–2024 | 2025 | 133 | 19 |

En cada fold se utilizan los recuentos reales disponibles hasta el año anterior, no predicciones recursivas. Los datos de 2025 no participan en el ajuste ni en la selección de hiperparámetros, aunque ya se habían explorado descriptivamente durante el EDA; por ello no constituyen una prueba completamente ciega. Tras la evaluación no se realizan nuevos ajustes de selección.

### Métricas

- **MAE (error absoluto medio):** mide cuántos hechos se desvía la estimación en promedio. Es la métrica principal por su interpretación directa.
- **RMSE (raíz del error cuadrático medio):** da más peso a los errores grandes y complementa el MAE.

Ambas se expresan en unidades de hechos conocidos; cuanto menores, mejor. No se utiliza MAPE por la presencia de recuentos iguales a cero. Las predicciones negativas se limitan a cero y se evalúan sin redondearlas. En validación se presenta la media de las métricas de los cuatro años (el RMSE medio anual no equivale al RMSE calculado sobre todas las predicciones agrupadas).

### Resultados de validación (2021–2024)

| Modelo | MAE medio | RMSE medio anual | Mejora MAE frente al baseline |
|---|---:|---:|---:|
| Random Forest optimizado | **7,787** | 12,609 | +7,238 % |
| Random Forest inicial | 7,825 | 12,672 | +6,785 % |
| Ridge | 8,301 | 12,565 | +1,118 % |
| Baseline | 8,395 | **12,134** | 0 % |
| Regresión lineal | 8,530 | 13,264 | −1,609 % |

El baseline obtiene su mayor MAE en 2021 (11,263), seguido de 2023 (10,474), años con aumentos relevantes en el EDA. El Random Forest inicial mejora el MAE en esos dos años, pero empeora en 2022 y 2024. Ninguna alternativa mejora el RMSE medio anual del baseline.

El Random Forest optimizado obtiene un MAE medio de entrenamiento de 3,681 frente a 7,787 en validación (diferencia de 4,106). Esta diferencia sugiere riesgo de sobreajuste; no prueba por sí sola que toda la diferencia se deba a él, ya que también pueden existir cambios temporales.

### Evaluación final de 2025

Se evalúa el candidato seleccionado, reajustado con todo el conjunto de desarrollo, frente al baseline.

| Modelo | MAE | RMSE |
|---|---:|---:|
| Baseline | 6,368 | 8,495 |
| Random Forest optimizado | **5,737** | **7,825** |
| Reducción relativa del error | **9,91 %** | **7,89 %** |

El modelo mejora ambas métricas en 2025. Sin embargo, solo mejora el error absoluto del baseline en 9 de los 19 territorios y empeora en los otros 10. El residuo medio (predicción menos valor real) es +0,37 hechos; este valor pequeño puede ocultar errores de signos opuestos.

### Análisis de errores territoriales

| Territorio | Real 2025 | Baseline | Predicción ML | Error absoluto ML |
|---|---:|---:|---:|---:|
| Cataluña | 100 | 116 | 98,00 | 2,00 |
| Galicia | 28 | 18 | 30,04 | 2,04 |
| Comunidad Valenciana | 78 | 59 | 66,67 | 11,33 |
| País Vasco | 40 | 54 | 62,58 | 22,58 |
| Canarias | 27 | 26 | 37,62 | 10,62 |
| Castilla y León | 20 | 17 | 30,28 | 10,28 |

Cataluña es un caso favorable: el error se reduce de 16 a 2 hechos. En País Vasco, por el contrario, el modelo anticipa un aumento cuando se produce un descenso y presenta el mayor error del test. Canarias y Castilla y León también muestran sobreestimaciones relevantes. Los gráficos de residuos de la notebook permiten visualizar estas diferencias; con 19 observaciones no se pueden establecer conclusiones firmes sobre la distribución de los errores.

### Importancia de variables y dirección del cambio

Las importancias por reducción de impureza de Random Forest atribuyen el 55,90 % a `lag_1`, el 25,73 % a `rolling_mean_3` y el 14,18 % a `lag_2`: conjuntamente, aproximadamente el 95,81 %. El modelo utiliza sobre todo los recuentos históricos recientes. La importancia no implica causalidad y puede repartirse entre variables correlacionadas.

Como análisis complementario se clasifica la diferencia predicha frente al último recuento: aumento si es ≥ 0,5 hechos, descenso si es ≤ −0,5 y estabilidad en los demás casos. Es un umbral descriptivo, no validado estadísticamente.

| Tendencia real en 2025 | Aciertos | Total |
|---|---:|---:|
| Aumento | 11 | 13 |
| Descenso | 2 | 5 |
| Estable | 0 | 1 |
| Total | 13 | 19 |

La exactitud de tendencia es 68,42 %. La persistencia, que siempre indica estabilidad, acierta 1 de 19 (5,26 %). Sin embargo, predecir siempre aumento habría acertado igualmente 13 de 19 en 2025; esta última comparación es descriptiva a posteriori, no una referencia seleccionada prospectivamente. No se demuestra una ventaja clara para anticipar la dirección del cambio.

## 5. Decisión y uso en el producto

Se selecciona **Random Forest optimizado para el MVP experimental** por obtener el menor MAE en validación y reducir tanto MAE como RMSE frente a persistencia en 2025. La mejora observada es suficiente para explorar su uso como apoyo descriptivo, pero no para recomendar decisiones de alto impacto basadas únicamente en el modelo. Se conserva la persistencia como referencia.

Una vez cerrado el test, se reentrena la misma configuración con las 152 observaciones objetivo de 2018–2025. Se conserva por separado el modelo evaluado hasta 2024 y el reentrenado hasta 2025. Con el segundo se generan estimaciones de 2026 utilizando los registros de 2023–2025.

### Resultado que consumirá el frontal

| Indicador | Resultado |
|---|---:|
| Suma de hechos conocidos territoriales en 2025 | 591 |
| Suma de estimaciones territoriales para 2026 | 637,27 |
| Diferencia estimada | +46,27 (+7,83 %) |
| Territorios con aumento estimado | 14 |
| Territorios con descenso estimado | 5 |
| Territorios estables según el umbral | 0 |

La estimación agregada es una suma de predicciones autonómicas, no la salida de un modelo nacional independiente. País Vasco presenta el mayor aumento estimado (+22,98), pero también fue el territorio con mayor error en 2025; este resultado requiere especial cautela.

La aplicación local prevista consumirá `reports/machine_learning/forecast_2026.csv` mediante inferencia batch, sin reentrenar al iniciar el frontal. El fichero incluye:

| Campo | Significado |
|---|---|
| `territory` | Territorio seleccionado |
| `year` | Año estimado |
| `last_known_facts` | Último recuento real y referencia de persistencia |
| `prediction` | Estimación numérica del modelo |
| `predicted_change` | Diferencia respecto al último recuento |
| `predicted_trend` | Etiqueta descriptiva de la dirección estimada |

Se propone mostrar los datos históricos y las estimaciones claramente diferenciados, con acceso a las métricas de evaluación y una advertencia visible sobre sus limitaciones. Se pueden redondear las estimaciones para facilitar la lectura, manteniendo los valores originales para cálculos y agregaciones.

Las predicciones no son cifras oficiales, probabilidades individuales ni medidas de la prevalencia real de discriminación. No se han calculado intervalos predictivos calibrados; el MAE no debe interpretarse como uno. El modelo no genera predicciones provinciales en esta versión y la utilidad predictiva de la versión reentrenada todavía no se ha comprobado con datos comparables de 2026.

### Código, resultados y reproducibilidad

El experimento completo está en [05_machine_learning.ipynb](../../notebooks/05_machine_learning.ipynb). La notebook contiene las transformaciones, entrenamiento, validación, optimización, análisis gráfico, inferencia y exportación. Las salidas guardadas acreditan la generación de los siguientes artefactos en el entorno original:

| Archivo (desde la raíz del proyecto) | Contenido |
|---|---|
| `models/random_forest_v1_evaluation.joblib` | Pipeline entrenado hasta 2024 y evaluado en 2025 |
| `models/random_forest_v2_final.joblib` | Pipeline reentrenado hasta 2025 para inferencia de 2026 |
| `models/metadata.json` | Hash del Gold, versiones, configuración y métricas |
| `reports/machine_learning/validation_metrics.csv` | Métricas por año de los modelos iniciales y baseline |
| `reports/machine_learning/model_comparison.csv` | Comparación agregada, incluido el modelo optimizado |
| `reports/machine_learning/grid_search_results.csv` | Configuraciones y resultados de la búsqueda |
| `reports/machine_learning/test_metrics_2025.csv` | Métricas finales del test |
| `reports/machine_learning/test_predictions_2025.csv` | Predicciones, errores y tendencias por territorio |
| `reports/machine_learning/feature_importance.csv` | Importancias agrupadas de las variables |
| `reports/machine_learning/forecast_2026.csv` | Estimaciones destinadas al frontal |

La notebook verifica mediante `joblib.load` y `np.testing.assert_allclose` que ambos modelos recuperados reproducen las predicciones originales. El seguimiento de experimentos se realiza mediante archivos CSV y metadatos, sin necesidad de desplegar MLflow para esta versión.

**Identificación del Gold:** SHA-256 `eed03734193ebf8ec8548dc65f122dfa2c7a86628c1539672a87a1dd19406808`.

**Entorno registrado en la ejecución:** Python 3.12.10, pandas 3.1.1, NumPy 2.5.5, scikit-learn 1.9.1 y joblib 1.6.0. Son las versiones reflejadas en la salida de `metadata.json`; falta contrastar el entorno completo y fijar las demás dependencias.

Para reproducir el experimento, recuperar los datos según la entrega 2, generar o recuperar el Gold correspondiente, preparar el entorno del proyecto y ejecutar la notebook de principio a fin desde la raíz o desde `notebooks/`. Comparar las métricas y comprobar la recarga de los modelos. La ejecución completa en un segundo ordenador y la disponibilidad de los artefactos en GitHub todavía están pendientes de verificación.

El siguiente paso será conectar los resultados con el diseño del frontal de la entrega 4, manteniendo el modelo como una funcionalidad experimental del observatorio.
