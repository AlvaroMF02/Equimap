# Model card — EquiMap

**Fecha:** 3 de diciembre de 2026  
**Autor:** Álvaro Martínez Flores  
**Estado:** modelo experimental para MVP local; no desplegado en producción.

## 1. Identificación y uso previsto

RandomForestRegressor de scikit-learn, integrado en un Pipeline con OneHotEncoder para territorio y StandardScaler para variables numéricas. Estima el número anual de hechos conocidos relacionados con la orientación sexual e identidad de género por comunidad o ciudad autónoma. La inferencia es batch y la salida se destina a una consulta descriptiva en EquiMap.

No se debe utilizar para estimar la seguridad individual, medir la discriminación real, establecer causalidad, clasificar territorios por peligrosidad o tomar decisiones sensibles sin información adicional.

## 2. Versiones

| Versión | Artefacto | Entrenamiento | Uso |
|---|---|---|---|
| v1 | `models/random_forest_v1_evaluation.joblib` | 2018–2024, 133 filas | Evaluación reservada de 2025 |
| v2 | `models/random_forest_v2_final.joblib` | 2018–2025, 152 filas | Estimaciones de 2026, aún sin evaluar |

Referencia inicial: persistencia (`lag_1`), calculada directamente en la notebook; no existe un artefacto independiente del baseline. Ambas versiones conservan la configuración seleccionada y se guardan junto a `models/metadata.json`. La notebook verifica que las predicciones de los modelos recargados coinciden numéricamente con las originales mediante `assert_allclose`.

## 3. Datos y contrato de entrada/salida

Fuente: [Portal Estadístico de Criminalidad](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html). Gold: `data/gold/indicadores_comunidades.csv` (19 territorios, 228 filas de 2014–2025). Se excluye 2014 del modelado por problemas de comparabilidad; quedan 209 filas históricas y 152 observaciones objetivo después de generar tres retardos.

| Entrada | Tipo esperado | Descripción |
|---|---|---|
| territory | Texto | Uno de los 19 territorios conocidos |
| year | Entero | Año objetivo |
| lag_1 | Numérico | Recuento del año anterior |
| lag_2 | Numérico | Recuento de dos años antes |
| lag_3 | Numérico | Recuento de tres años antes |
| previous_change | Numérico | lag_1 − lag_2 |
| rolling_mean_3 | Numérico | Media de los tres retardos |

Objetivo: `known_facts`. La salida del pipeline es una estimación numérica por fila; la notebook aplica un límite inferior de cero. No se redondea durante la evaluación. La tendencia se deriva de la diferencia respecto a `lag_1`: aumento si es ≥ 0,5; descenso si es ≤ −0,5; estable en otro caso. Es un umbral operativo, no validado estadísticamente. Este esquema está documentado, pero no constituye un contrato de inferencia validado automáticamente.

Salida batch: `reports/machine_learning/forecast_2026.csv`, con `territory`, `year`, `last_known_facts`, `prediction`, `predicted_change`, `predicted_trend`.

## 4. Entrenamiento y selección

Validación cronológica expansiva con años de validación 2021–2024 y entrenamiento desde 2018 hasta el año anterior. Comparación con persistencia, Linear Regression y Ridge. GridSearchCV: 48 configuraciones, cuatro folds, 192 ajustes de validación y reajuste final por MAE. 2025 no participa en la selección, aunque fue explorado descriptivamente en el EDA.

| Parámetro seleccionado | Valor |
|---|---|
| n_estimators | 200 |
| max_depth | None |
| min_samples_leaf | 3 |
| max_features | 1.0 |
| random_state | 42 |

## 5. Evaluación

| Modelo | MAE medio validación | RMSE medio anual validación |
|---|---:|---:|
| Persistencia | 8,395 | 12,134 |
| Linear Regression | 8,530 | 13,264 |
| Ridge | 8,301 | 12,565 |
| Random Forest original | 7,825 | 12,672 |
| Random Forest optimizado | 7,787 | 12,609 |

La configuración optimizada mejora el MAE de validación un 7,24 %, pero empeora el RMSE un 3,91 %. La selección utiliza MAE como criterio principal.

| Evaluación 2025 (19 territorios) | MAE | RMSE |
|---|---:|---:|
| Persistencia | 6,368 | 8,495 |
| Random Forest v1 | 5,737 | 7,825 |

Mejora: 9,91 % MAE y 7,89 % RMSE. Mejora en 9 territorios y empeora en 10; sesgo medio +0,37 hechos. Cataluña: error de 2 frente a 16 del baseline. País Vasco: predicción 62,58 frente a 40 reales, error 22,58. La tendencia acierta 13/19 (68,42 %), igual que predecir siempre aumento en ese año; no demuestra capacidad sólida de anticipar dirección. La importancia por impureza se concentra en lag_1 (55,902 %), rolling_mean_3 (25,727 %) y lag_2 (14,184 %); no implica causalidad.

## 6. Estimación de 2026 y limitaciones

La v2 genera 19 estimaciones cuya suma es 637,27 frente a 591 hechos autonómicos registrados en 2025 (+46,27; aproximadamente +7,83 %). Se estiman 14 aumentos y cinco descensos. No hay evaluación disponible para 2026 ni intervalos de predicción calibrados. La suma no es un modelo nacional independiente.

- Pocos años y observaciones dependientes entre territorios y periodos; riesgo de sobreajuste y cambios bruscos no anticipados.
- Infradenuncia y cambios de registro; la categoría agrupa orientación sexual e identidad de género.
- Sin población ni tasas comparables; los recuentos no miden riesgo individual.
- El Random Forest tiene capacidad limitada para extrapolar fuera del histórico. La importancia de variables correlacionadas debe interpretarse con cautela.
- La mejora en un solo año de test no garantiza resultados futuros. Las métricas de v1 no se atribuyen a v2.

## 7. Trazabilidad y mantenimiento

SHA-256 del Gold utilizado: `eed03734193ebf8ec8548dc65f122dfa2c7a86628c1539672a87a1dd19406808`.

Entorno registrado: Python 3.12.10, pandas 3.1.1, NumPy 2.5.5, scikit-learn 1.9.1, joblib 1.6.0. Véase [prueba de reproducibilidad](reproducibility.md) y [entrega 3](entregas/03_machine_learning.md).

Propuesta de mantenimiento: al publicarse un nuevo año, revisar comparabilidad, conservar la nueva versión del dataset, evaluar las predicciones anteriores antes de reentrenar y comparar de nuevo con persistencia. No hay monitorización ni promoción automática implementadas. Solo cargar artefactos joblib de confianza y con dependencias compatibles.
