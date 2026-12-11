# Entrega 04 — Diseño del frontal y experiencia de usuario

**Proyecto:** EquiMap  
**Autor:** Álvaro Martínez Flores  
**Máster:** Data Science e Inteligencia Artificial — Evolve

## 1. Utilidad y valor del producto

EquiMap es un observatorio interactivo de los hechos de odio registrados en España relacionados con la orientación sexual y la identidad de género.

El proyecto surge de la dificultad de consultar e interpretar las estadísticas oficiales, que se encuentran distribuidas en diferentes archivos, periodos y niveles territoriales.

El público objetivo está formado principalmente por asociaciones LGBT, aunque también puede resultar útil para investigadores, periodistas, administraciones públicas y personas interesadas en conocer la evolución de estos hechos.

Las funcionalidades principales del MVP son:

- Consultar la distribución territorial de los hechos registrados mediante mapas interactivos.
- Analizar su evolución temporal entre 2014 y 2025.
- Comparar comunidades autónomas y provincias.
- Consultar recuentos absolutos y tasas por cada 100.000 habitantes, cuando existe información poblacional disponible.
- Explorar una estimación experimental para 2026 mediante Machine Learning.
- Consultar acontecimientos históricos, cambios legislativos y contexto político.
- Acceder a las fuentes originales y comprender las limitaciones de los indicadores.
- Comparar directamente dos comunidades o ciudades autónomas mediante recuentos y tasas poblacionales.
- Consultar los errores históricos del modelo para interpretar las estimaciones de 2026.

Estas funcionalidades permiten identificar tendencias, contextualizar cambios en los registros y orientar posibles investigaciones o actuaciones de sensibilización.

EquiMap no pretende medir toda la discriminación existente, determinar el riesgo individual ni establecer relaciones causales entre acontecimientos políticos y hechos de odio.

## 2. Flujo de usuario

La aplicación se organiza en cuatro páginas principales, accesibles desde una barra de navegación común.

### 2.1. Inicio

Es la página principal y el punto de entrada al observatorio.

El usuario puede:

1. Seleccionar el periodo que desea consultar.
2. Personalizar los años incluidos dentro del intervalo.
3. Elegir España o una comunidad autónoma.
4. Seleccionar el indicador estadístico.
5. Consultar el mapa, los indicadores, el ranking territorial y la evolución histórica.
6. Alternar entre recuentos absolutos y tasas poblacionales cuando estén disponibles.
7. Explorar los acontecimientos relacionados con el periodo seleccionado.
8. Activar el modo de predicción para consultar las estimaciones de 2026.

Los resultados se actualizan de forma interactiva en función de los filtros seleccionados.

### 2.2. Comparador territorial

Esta página permite comparar dos comunidades o ciudades autónomas dentro de un mismo periodo.

El usuario selecciona los dos territorios y los años que desea consultar. La aplicación muestra simultáneamente los hechos registrados, las tasas por cada 100.000 habitantes y sus respectivas evoluciones temporales.

Cuando se selecciona un único año, se utilizan gráficos de barras para facilitar la comparación directa.

La comparación mediante tasas poblacionales permite tener en cuenta las diferencias de población entre territorios.

### 2.3. Contexto político

Esta página permite consultar los periodos de presidencia nacionales y autonómicos junto con la evolución de los hechos conocidos.

El usuario selecciona el periodo, el ámbito territorial y el nivel de análisis. La aplicación muestra un mapa de las presidencias autonómicas, su distribución territorial, una gráfica de evolución histórica y los cambios de presidencia correspondientes.

La finalidad de esta página es proporcionar contexto institucional. La coincidencia temporal entre un gobierno y una variación estadística no implica causalidad.

### 2.4. Contexto y recursos

Esta página permite profundizar en la información presentada en el observatorio.

El usuario puede consultar una cronología histórica, seleccionar un año, acceder a las fuentes de los acontecimientos y consultar las definiciones de los principales conceptos estadísticos.

También dispone de enlaces a los organismos oficiales que proporcionan los datos utilizados.

### 2.5. Esquema de navegación

```mermaid
flowchart TD
    A[Acceso a EquiMap] --> B[Inicio]
    A --> C[Comparador territorial]
    A --> D[Contexto político]
    A --> E[Contexto y recursos]
    B --> F[Mapas e indicadores]
    B --> G[Predicción 2026 y evaluación]
    C --> H[Comparación de recuentos y tasas]
    D --> I[Periodos de presidencia]
    E --> J[Cronología, fuentes y glosario]
```

## 3. Diseño del frontal

### 3.1. Proceso de diseño

Antes de implementar el frontal se realizaron diferentes propuestas visuales para definir la identidad del producto, la distribución de los componentes y la navegación.

Los mockups fueron generados mediante ChatGPT, a partir de las ideas, requisitos funcionales y preferencias estéticas. Durante el proceso se realizaron varias iteraciones, revisando las propuestas y seleccionando los elementos que mejor se adaptaban a las necesidades de EquiMap.

La segunda propuesta inicial sirvió como principal referencia estética por su organización, limpieza visual y distribución de la información. Posteriormente, se desarrollaron tres mockups específicos para las páginas del MVP.

Las decisiones finales de diseño y funcionalidad fueron revisadas y seleccionadas durante el desarrollo de la aplicación.

Los datos, cifras y textos presentes en los mockups son ilustrativos y no deben interpretarse como resultados estadísticos reales.

### 3.2. Propuestas iniciales

**Primera propuesta de diseño**

![Primera propuesta de diseño](../mockups/01_propuesta_inicial.png)

Esta primera propuesta planteaba el mapa como elemento principal del observatorio, acompañado de indicadores estadísticos y controles de consulta.

**Segunda propuesta de diseño**

![Segunda propuesta de diseño](../mockups/02_propuesta_inicial.png)

La segunda propuesta permitió definir una distribución más organizada, con el mapa a la izquierda, los resultados y el contexto histórico en la zona central y los filtros a la derecha.

### 3.3. Mockups del MVP

#### Inicio

![Mockup de Inicio](../mockups/03_inicio.png)

La pantalla principal concentra las funcionalidades de análisis territorial, evolución histórica y predicción.

#### Contexto político

![Mockup de Contexto político](../mockups/04_contexto_politico.png)

Esta propuesta establece una separación visual entre la distribución territorial de las presidencias y la evolución temporal de los registros.

#### Contexto y recursos

![Mockup de Contexto y recursos](../mockups/05_contexto_recursos.png)

La página organiza los acontecimientos históricos, las fuentes y las definiciones necesarias para interpretar correctamente la información.

### 3.4. Resultado de la implementación

El frontal se ha desarrollado mediante Streamlit, Plotly, HTML y CSS personalizado.

Durante la implementación se realizaron ajustes respecto a los mockups originales para adaptar el diseño a las posibilidades de las herramientas utilizadas, mejorar la distribución del espacio y conectar los componentes con los datos reales.

**Comparador territorial**

![Comparador territorial](../screenshots/comparador.png)

**Estimación experimental y evaluación del modelo**

![Predicción 2026](../screenshots/prediccion_2026.png)

**Inicio**

![Captura real de Inicio](../screenshots/inicio.png)

**Contexto político**

![Captura real de Contexto político](../screenshots/contexto_politico.png)

**Contexto y recursos**

![Captura real de Contexto y recursos](../screenshots/contexto_recursos.png)

A diferencia de los mockups, estas capturas corresponden a la aplicación implementada y muestran información procedente de los datasets y resultados del modelo.

## 4. Experiencia de usuario

### 4.1. Identidad visual

Se ha elegido una identidad visual basada en tonos granates, coral y crema, buscando una apariencia profesional y una lectura cómoda de la información.

| Color | Código | Uso principal |
|---|---|---|
| Granate | `#550000` | Identidad, cabecera y elementos destacados |
| Granate suave | `#7C3C3C` | Elementos secundarios |
| Coral | `#D58D82` | Gráficos y escala cartográfica |
| Rosa crema | `#F3DED4` | Fondos secundarios |
| Crema | `#FAF5EE` | Fondo principal |
| Marrón oscuro | `#302323` | Texto |

Se han incorporado iconos vectoriales de Lucide para facilitar la identificación de los distintos apartados y mantener una estética coherente.

### 4.2. Organización de la información

La información se distribuye mediante contenedores diferenciados que agrupan funcionalidades relacionadas.

En la página principal, el mapa ocupa una posición destacada por su utilidad para identificar diferencias territoriales. Los indicadores y gráficos complementan esta información, mientras que los filtros se agrupan en un único panel.

Las páginas secundarias mantienen la misma identidad visual y navegación, evitando que el usuario tenga que aprender una estructura diferente en cada apartado.

La cronología de Inicio utiliza un contenedor de altura fija con desplazamiento vertical interno. Esta decisión permite consultar todos los acontecimientos disponibles sin ocupar un espacio excesivo ni desplazar innecesariamente los gráficos de evolución.

El comparador territorial mantiene los mismos colores para cada comunidad en ambas gráficas, facilitando la lectura simultánea de recuentos y tasas.

### 4.3. Elección de las visualizaciones

| Visualización | Justificación |
|---|---|
| Mapa coroplético | Facilita la identificación de diferencias territoriales. |
| Tarjetas de indicadores | Permiten consultar rápidamente los principales resultados. |
| Ranking de barras horizontales | Facilita la comparación entre territorios. |
| Gráfico de líneas | Permite observar cambios y tendencias temporales. |
| Cronología histórica | Proporciona contexto social, legislativo e institucional. |
| Mapa político categórico | Diferencia los partidos de las presidencias autonómicas sin utilizar una escala cuantitativa. |

La cartografía utilizada procede del Instituto Geográfico Nacional y se ha simplificado para facilitar su visualización en la aplicación.

### 4.4. Controles e interacción

Se han utilizado desplegables, selectores, interruptores y botones para permitir una interacción sencilla.

Los filtros actualizan los resultados sin necesidad de navegar a otra pantalla. Además, existe una opción para restablecer la consulta inicial.

Se ha priorizado el uso de controles nativos de Streamlit, complementados con estilos personalizados.

### 4.5. Gestión de errores e incertidumbre

Debido a la naturaleza de los datos y del modelo predictivo, se han incorporado diferentes mecanismos para evitar interpretaciones incorrectas:

- Avisos metodológicos sobre la infradenuncia y las limitaciones de los registros oficiales.
- Mensajes cuando no existe información para una consulta.
- Restricciones en los indicadores que no pueden calcularse para determinados niveles territoriales.
- Diferenciación entre datos históricos observados y estimaciones experimentales.
- Información sobre las métricas y limitaciones del modelo predictivo.
- Avisos sobre la ausencia de causalidad en el contexto político.
- Acceso a un glosario y a las fuentes originales.

El modelo de Machine Learning no proporciona intervalos de predicción calibrados, por lo que sus resultados deben interpretarse como estimaciones orientativas.

El diseño se ha orientado principalmente al uso en ordenadores de escritorio. La adaptación completa a dispositivos móviles y una evaluación formal de accesibilidad quedan como posibles mejoras futuras.

La estimación experimental de 2026 dispone de un bloque independiente que incluye las métricas obtenidas durante la evaluación de 2025, explicaciones en lenguaje sencillo y una tabla desplegable con los errores absolutos por territorio.

Esta información permite al usuario valorar la utilidad y las limitaciones del modelo antes de interpretar sus estimaciones. Se diferencia explícitamente entre el modelo evaluado en 2025 (v1) y el modelo final utilizado para estimar 2026 (v2).

## 5. Continuidad hacia el MVP final

### 5.1. Integración con los datos y Machine Learning

El frontal utiliza directamente los datasets Gold generados durante la segunda entrega y los resultados obtenidos durante la tercera entrega.

| Fuente | Función en el frontal |
|---|---|
| `indicadores_nacionales.csv` | Indicadores y evolución nacional |
| `indicadores_comunidades.csv` | Análisis autonómico |
| `indicadores_provincias.csv` | Distribución provincial |
| `forecast_2026.csv` | Estimaciones experimentales para 2026 |
| `population.csv` | Cálculo de tasas poblacionales |
| `governments.csv` | Contexto político |
| `events.csv` | Cronología histórica |
| Archivos GeoJSON | Representación cartográfica |
| `test_metrics_2025.csv` | Métricas de evaluación del modelo |
| `test_predictions_2025.csv` | Resultados y errores individuales por territorio |

El modelo Random Forest se entrena previamente y genera las estimaciones mediante inferencia batch.

La aplicación consume los resultados almacenados, evitando entrenar el modelo cada vez que el usuario accede al observatorio.

```mermaid
flowchart TD
    A[Ministerio del Interior] --> B[Raw]
    B --> C[Silver]
    C --> D[Gold]
    D --> E[Machine Learning]
    E --> F[Predicciones 2026]
    D --> G[EquiMap - Streamlit]
    F --> G
    H[Población - INE] --> G
    I[Contexto político e histórico] --> G
    J[Cartografía - IGN] --> G
```

### 5.2. Funcionalidades del MVP

Para la presentación final se han implementado las cuatro páginas del observatorio, incluyendo:

- Mapas autonómicos y provinciales.
- Filtros temporales y territoriales.
- Indicadores y rankings.
- Gráficos de evolución histórica.
- Tasas poblacionales nacionales y autonómicas.
- Predicciones experimentales para 2026.
- Contexto político nacional y autonómico.
- Cronología histórica.
- Fuentes, glosario y avisos metodológicos.
- Comparador territorial de recuentos y tasas poblacionales.
- Visualización de los errores históricos del modelo predictivo.

### 5.3. Mejoras futuras

Se han identificado posibles ampliaciones que quedan fuera del alcance del MVP:

- Incorporación de población provincial.
- Desarrollo y evaluación de un modelo predictivo provincial.
- Análisis descriptivo de los datos de detenciones e investigados.
- Automatización de la actualización de los datos.
- Incorporación de nuevos acontecimientos históricos.
- Mejora de la adaptación a dispositivos móviles.
- Validación de la experiencia de usuario con asociaciones y otros usuarios potenciales.

El objetivo de la versión actual es disponer de un observatorio funcional, integrado y reproducible que permita consultar los datos y comprender sus resultados y limitaciones.
