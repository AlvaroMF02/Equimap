# Prueba de reproducibilidad — EquiMap

**Fecha:** 3 de diciembre de 2026  
**Autor:** Álvaro Martínez Flores

## Objetivo

Comprobar que se pueden recuperar los datos originales desde el repositorio, ejecutar el pipeline y reproducir los experimentos en un segundo ordenador Windows sin copiar manualmente los CSV.

## Procedimiento e incidencias

Se utilizó un portátil como entorno original y un sobremesa como entorno de reproducción. En el segundo se instaló Python 3.12, se creó un entorno virtual, se instalaron las dependencias y el paquete EquiMap en modo editable. La primera ejecución del pipeline falló por ausencia de los CSV Raw. Se incorporaron `data/sources.json` y `scripts/download_data.py`, manteniendo el catálogo original intacto. Tras subir los cambios se descargaron los 26 CSV y se ejecutó el pipeline. Una ejecución sin el entorno virtual activo produjo un error de importación, resuelto al utilizar el entorno correcto.

Comandos de reproducción desde el repositorio clonado (Windows, Git Bash):

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m pip install -e .
python scripts/download_data.py
python -m equimap.pipeline
```

Después se ejecutaron `notebooks/04_eda.ipynb` y `notebooks/05_machine_learning.ipynb` con el kernel del entorno virtual. El autor confirmó que ambas finalizaron correctamente.

## Evidencia del pipeline

La salida de terminal aportada por el autor en el sobremesa confirma `Integridad verificada: 26 archivos` y `Pipeline completado correctamente.` Se verificaron los hashes de los 26 originales y se generaron nueve CSV con los mismos recuentos que en el portátil.

| Silver | Filas |
|---|---:|
| hechos_conocidos_comunidades | 130.086 |
| hechos_esclarecidos_comunidades | 130.020 |
| victimizaciones_comunidades | 167.970 |
| hechos_conocidos_provincias | 325.215 |
| hechos_esclarecidos_provincias | 325.050 |
| victimizaciones_provincias | 385.000 |
| Total | 1.463.341 |

| Gold | Filas |
|---|---:|
| indicadores_nacionales | 12 |
| indicadores_comunidades | 228 |
| indicadores_provincias | 624 |

## Comparación de Machine Learning

Se compararon las salidas guardadas de la notebook comentada del portátil y la notebook ejecutada del sobremesa. Los metadatos coinciden excepto la fecha de creación (UTC: 14:44:21 y 20:22:19 del 3 de diciembre). Los parámetros seleccionados son 200 árboles, max_depth=None, min_samples_leaf=3, max_features=1.0 y semilla 42.

| Métrica | Portátil | Sobremesa |
|---|---:|---:|
| MAE validación | 7.787123997347683 | 7.787123997347683 |
| RMSE medio anual validación | 12.609280994309671 | 12.609280994309671 |
| MAE baseline 2025 | 6.368421052631579 | 6.368421052631579 |
| RMSE baseline 2025 | 8.49458031552131 | 8.49458031552131 |
| MAE modelo 2025 | 5.737118203799127 | 5.737118203799127 |
| RMSE modelo 2025 | 7.8245481233035274 | 7.8245481233035274 |
| Accuracy tendencia | 0.6842105263157895 | 0.6842105263157895 |
| Suma estimada 2026 (redondeada) | 637,27 | 637,27 |

Las tablas de importancia de variables, errores territoriales y las 19 predicciones de 2026 coinciden en la precisión mostrada. En ambos equipos consta la verificación de recarga de los dos modelos.

## Integridad del Gold y entorno

En ambas notebooks el SHA-256 registrado para `data/gold/indicadores_comunidades.csv` es:

```text
eed03734193ebf8ec8548dc65f122dfa2c7a86628c1539672a87a1dd19406808
```

| Dependencia | Portátil | Sobremesa |
|---|---|---|
| Python | 3.12.10 | 3.12.10 |
| pandas | 3.1.1 | 3.1.1 |
| NumPy | 2.5.5 | 2.5.5 |
| scikit-learn | 1.9.1 | 1.9.1 |
| joblib | 1.6.0 | 1.6.0 |

## Resultado y alcance

Prueba satisfactoria de ejecución local en dos equipos y reproducción de los resultados observados de ML. Los originales coinciden con el catálogo y el Gold autonómico coincide según los hashes registrados en ambas notebooks.

No se han comparado los hashes de los otros ocho CSV procesados, los binarios joblib, ni los CSV de predicciones a precisión completa entre ordenadores. Tampoco se ha realizado una comparación exhaustiva de todas las salidas del EDA o de todas las dependencias transitivas. No se afirma reproducibilidad bit a bit de todos los artefactos ni compatibilidad con otros sistemas operativos.

Como evidencia adicional, conviene conservar en el repositorio las salidas de la prueba (log del pipeline y metadatos de ambos equipos), sin rutas personales, y registrar el commit utilizado. Estos archivos de evidencia independientes y el identificador de commit aún no se han recopilado aquí. La disponibilidad futura de los CSV depende del portal; una modificación en origen debe tratarse como una nueva versión de datos, no como una coincidencia de hashes.
