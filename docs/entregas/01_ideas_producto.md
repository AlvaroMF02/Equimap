# Entrega 1 - Propuesta inicial de ideas de producto

**Autor:** Álvaro Martínez Flores

Este documento recoge tres ideas iniciales de proyecto planteadas a partir de problemas reales que podrían abordarse mediante análisis de datos, Data Science, inteligencia artificial o visualización. En esta fase el objetivo no es definir todavía una arquitectura técnica definitiva, sino valorar el problema, su motivación, las personas a las que afecta y el valor que podría aportar una solución basada en datos.

## Idea 1 - GameTox: análisis y detección de toxicidad en videojuegos competitivos

### Problema que resuelve

Los videojuegos competitivos cuentan con comunidades muy activas en las que la comunicación entre jugadores forma parte de la experiencia. Sin embargo, también pueden aparecer comportamientos tóxicos como insultos, acoso, comentarios machistas, homófobos o tránsfobos y otras formas de discriminación.

El problema no es únicamente que existan estos mensajes, sino que analizarlos manualmente a gran escala resulta difícil. Además, disponer de datos sobre qué tipos de toxicidad aparecen, con qué frecuencia y en qué contextos podría ayudar a comprender mejor el problema y apoyar procesos de moderación.

La idea consistiría en centrar el estudio en uno o dos videojuegos o en sus comunidades asociadas, siempre que sea posible obtener datos suficientemente actuales y utilizables. A partir de mensajes o publicaciones se podría analizar su contenido y, si la calidad de los datos lo permite, desarrollar un sistema que clasifique distintos tipos de toxicidad mediante técnicas de procesamiento de lenguaje natural.

No se plantea como un simple ejercicio de clasificación de textos. El objetivo sería utilizar los datos para entender mejor un problema real de convivencia digital y valorar hasta qué punto un sistema automático puede servir como apoyo a la detección y análisis de comportamientos tóxicos.

### Motivación para realizar el proyecto

La toxicidad en comunidades online es un problema relevante porque afecta directamente a la experiencia de los jugadores y puede provocar que determinadas personas reduzcan su participación o abandonen una comunidad.

El proyecto resulta especialmente interesante desde el punto de vista técnico y profesional porque permitiría trabajar con limpieza de datos, análisis exploratorio, procesamiento de lenguaje natural, clasificación, visualización y evaluación de modelos. Además, podría terminar en un dashboard que mostrase patrones de toxicidad o en un pequeño prototipo capaz de analizar un texto.

La principal condición de viabilidad será encontrar una fuente de datos adecuada, actualizable y suficientemente representativa. Por ello, antes de avanzar con esta idea habría que comprobar qué datos pueden obtenerse de forma legítima mediante APIs, datasets públicos o comunidades asociadas a los videojuegos seleccionados.

### A quién impacta

- Jugadores que participan en comunidades competitivas y están expuestos a comportamientos tóxicos.
- Personas que pueden recibir ataques por su género, orientación sexual, identidad de género u otras características.
- Equipos de moderación y responsables de comunidades online.
- Empresas desarrolladoras de videojuegos interesadas en mejorar la experiencia y seguridad de sus comunidades.

### Por qué tiene valor

- Permite medir y comprender mejor diferentes formas de toxicidad en comunidades de videojuegos.
- Puede servir como apoyo para detectar mensajes potencialmente problemáticos a gran escala.
- Facilita la identificación de patrones que serían difíciles de detectar mediante revisión manual.
- Puede mejorar procesos de moderación y ayudar a priorizar casos que requieran revisión humana.
- Genera conocimiento sobre un problema social presente en espacios digitales.
- Permite construir un proyecto completo que combine análisis de datos, NLP, Machine Learning y visualización.

## Idea 2 - AquaAdvisor: asistente de compatibilidad para acuarios de principiantes

### Problema que resuelve

Las personas que comienzan en la acuariofilia tienen que tomar muchas decisiones antes de introducir animales en un acuario. Cada especie puede necesitar unos rangos concretos de temperatura, pH, dureza del agua, espacio, alimentación o convivencia, y dos especies que por separado son sencillas de mantener pueden no ser adecuadas para compartir el mismo acuario.

La información necesaria suele estar repartida entre diferentes fichas, páginas y recomendaciones, lo que hace que una persona principiante pueda cometer errores al seleccionar peces, gambas, caracoles u otros animales acuáticos. Estos errores no solo implican pérdida de tiempo o dinero, sino que pueden afectar directamente al bienestar de los animales.

La propuesta sería crear un sistema que reúna información relevante sobre distintas especies y analice su compatibilidad. El usuario podría indicar, por ejemplo, el volumen de su acuario, las características del agua, su nivel de experiencia y las especies que quiere mantener. El sistema podría señalar incompatibilidades o recomendar alternativas más adecuadas.

El proyecto no se limitaría a mostrar fichas de especies. El valor estaría en relacionar los requisitos de cada animal y convertirlos en ayuda para una decisión concreta: qué especies son apropiadas para un determinado acuario y cuáles deberían evitarse.

### Motivación para realizar el proyecto

La idea tiene una motivación práctica y de bienestar animal. Para una persona sin experiencia resulta difícil interpretar todos los parámetros de un acuario y entender los matices de cada especie. Centralizar y analizar esa información podría hacer el inicio en la acuariofilia más sencillo y reducir decisiones inadecuadas.

Desde el punto de vista técnico, permitiría trabajar con recopilación y estructuración de datos, reglas de compatibilidad, análisis de restricciones y sistemas de recomendación. También podría evolucionar hacia una aplicación donde el usuario introduzca las características de su acuario y reciba diferentes configuraciones compatibles.

A diferencia de otros proyectos que dependen de datos en tiempo real, gran parte de la información necesaria estaría relacionada con requisitos biológicos y ambientales de las especies. Aun así, sería necesario utilizar fuentes fiables y documentar correctamente los rangos y criterios empleados.

### A quién impacta

- Personas que quieren montar su primer acuario y tienen poca experiencia.
- Aficionados que desean introducir nuevas especies y comprobar su compatibilidad.
- Tiendas de acuariofilia que quieran orientar de forma más estructurada a sus clientes.
- Los propios animales, al reducirse el riesgo de mantenerlos en condiciones inadecuadas.

### Por qué tiene valor

- Simplifica la toma de decisiones para personas principiantes.
- Ayuda a prevenir combinaciones de especies o condiciones ambientales inadecuadas.
- Puede contribuir al bienestar animal mediante recomendaciones basadas en requisitos conocidos.
- Centraliza información que normalmente está dispersa entre múltiples fuentes.
- Puede evolucionar hacia un sistema de recomendación personalizado según volumen, parámetros del agua y experiencia.
- Permite desarrollar un producto útil combinando datos, lógica de negocio, recomendación y visualización.

## Idea 3 - LGBTData: análisis de discriminación hacia personas LGBT

### Problema que resuelve

La discriminación por orientación sexual o identidad de género puede aparecer en ámbitos muy distintos, como el trabajo, la educación, los espacios públicos, las redes sociales o el ocio. Sin embargo, comprender su dimensión no siempre es sencillo porque la información puede encontrarse repartida entre estudios, encuestas, estadísticas oficiales y otras fuentes.

La idea consistiría en recopilar y analizar datos relacionados con discriminación, acoso, violencia o percepción de seguridad de personas LGBT. El objetivo sería estudiar patrones y diferencias entre periodos, territorios, grupos o ámbitos, siempre dependiendo de las variables disponibles en las fuentes seleccionadas.

Este proyecto podría abordarse inicialmente desde la analítica de datos y la visualización. Si posteriormente se dispusiera de datos textuales adecuados, también podría ampliarse con técnicas de procesamiento de lenguaje natural para estudiar discurso discriminatorio en determinados entornos digitales.

No se trataría simplemente de representar estadísticas, sino de organizar la información de forma que permita identificar dónde existen mayores problemas, cómo evolucionan determinados indicadores y qué aspectos requieren más atención.

### Motivación para realizar el proyecto

Se trata de un problema con relevancia social y con utilidad potencial para comprender mejor experiencias de discriminación que pueden resultar difíciles de observar únicamente mediante casos individuales.

Desde el punto de vista profesional, el proyecto permitiría trabajar con integración de distintas fuentes, limpieza de datos, análisis estadístico, visualización y creación de indicadores. También podría ser una buena oportunidad para construir un dashboard que facilite la exploración de los datos por año, territorio, ámbito o tipo de discriminación.

La viabilidad dependerá de localizar estudios, encuestas o fuentes oficiales con datos suficientemente detallados y comparables. En una fase posterior habría que decidir si el proyecto se centra en España, en una comparación europea o en un ámbito concreto.

### A quién impacta

- Personas LGBT que puedan verse afectadas por situaciones de discriminación, acoso o violencia.
- Asociaciones y organizaciones que trabajan en igualdad y prevención de la discriminación.
- Investigadores y profesionales que necesiten explorar este tipo de información de forma estructurada.
- Administraciones u organizaciones que puedan utilizar los resultados como apoyo para comprender tendencias y necesidades.

### Por qué tiene valor

- Transforma información dispersa en indicadores más fáciles de analizar e interpretar.
- Permite estudiar tendencias temporales y diferencias entre grupos o territorios cuando los datos lo permitan.
- Puede ayudar a detectar ámbitos en los que la discriminación aparece con mayor frecuencia.
- Facilita la comunicación de resultados mediante visualizaciones y dashboards.
- Puede servir como base para análisis posteriores más específicos.
- Permite aplicar técnicas de Data Analytics y, si los datos lo permiten, ampliar el proyecto hacia NLP o Machine Learning.

## Valoración inicial de las tres ideas

Las tres propuestas parten de problemas diferentes y permiten aplicar contenidos del máster.

GameTox destaca por su componente de NLP y Machine Learning, aunque su principal riesgo es la disponibilidad de datos actuales y adecuados. AquaAdvisor tiene un enfoque muy orientado a producto y a la toma de decisiones, con la ventaja de que puede construirse a partir de información relativamente estable sobre especies y condiciones ambientales. LGBTData tiene un fuerte componente de análisis y visualización y dependerá principalmente de la calidad, detalle y comparabilidad de las fuentes disponibles.

En la siguiente fase será necesario estudiar con más detalle las posibles fuentes de datos de cada propuesta para determinar cuál de ellas ofrece el mejor equilibrio entre interés personal, utilidad, disponibilidad de datos y alcance razonable para el proyecto.
