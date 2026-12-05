import streamlit as st
from frontend.components.header import render_header

EVENTS = [
 (2015, 'Legislación', 'Reforma del Código Penal', 'La Ley Orgánica 1/2015 modifica, entre otros, preceptos relativos a la discriminación y al odio. No demuestra por sí sola la causa del descenso observado en los registros.', 'https://www.boe.es/eli/es/lo/2015/03/30/1'),
 (2022, 'Políticas públicas', 'II Plan de Acción contra los Delitos de Odio', 'Interior desarrolla medidas de prevención, asistencia y apoyo a víctimas para el periodo 2022–2024.', 'https://www.interior.gob.es/opencms/es/detalle/articulo/Interior-pone-en-marcha-el-II-Plan-de-Accion-de-Lucha-contra-los-Delitos-de-Odio/'),
 (2022, 'Legislación', 'Ley integral de igualdad de trato', 'La Ley 15/2022 establece un marco general de protección frente a la discriminación.', 'https://www.boe.es/eli/es/l/2022/07/12/15'),
 (2023, 'Legislación', 'Ley 4/2023', 'Establece medidas para la igualdad efectiva de las personas trans y la garantía de derechos de las personas LGTBI.', 'https://www.boe.es/eli/es/l/2023/02/28/4'),
 (2025, 'Políticas públicas', 'III Plan de Acción contra los Delitos de Odio', 'Presentado el 24 de marzo de 2025, abarca el periodo 2025–2028 y contempla medidas contra los delitos y discursos de odio.', 'https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/interior/paginas/2025/240325-marlaska-delitos-discursos-odio.aspx?mode=Dark'),
]

def render_events(year=None, category=None):
    events=[e for e in EVENTS if (year is None or e[0]==year) and (category is None or e[1]==category)]
    if not events:
        st.caption('No hay acontecimientos recopilados para esta selección. No implica que no ocurrieran.')
    for y, cat, title, description, url in sorted(events,key=lambda e:e[0],reverse=True):
        st.markdown(f'**{y} · {title}**')
        st.caption(cat)
        st.write(description)
        st.markdown(f'[Fuente oficial]({url})')
        st.divider()

def render_resources():
    render_header('Contexto y recursos','Acontecimientos, fuentes y metodología de EquiMap.')
    left,right=st.columns([2,1],gap='medium')
    with left:
        with st.container(border=True):
            st.subheader('Cronología histórica')
            st.caption('Selección no exhaustiva de acontecimientos nacionales documentados. No implica causalidad.')
            a,b=st.columns(2)
            with a:
                year=st.selectbox('Año',['Todos',*range(2026,2013,-1)],key='resources_year')
            with b:
                cat=st.selectbox('Categoría',['Todas','Legislación','Políticas públicas'],key='resources_category')
            render_events(None if year=='Todos' else year,None if cat=='Todas' else cat)
    with right:
        with st.container(border=True):
            st.subheader('Fuentes')
            st.markdown('[Ministerio del Interior · delitos de odio](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html)')
            st.markdown('[IGN / CNIG · cartografía](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos)')
            st.caption('BDDAE, geometrías simplificadas por EquiMap. Licencia CC BY 4.0.')
            st.markdown('[Licencia cartográfica](https://creativecommons.org/licenses/by/4.0/) · [BOE](https://www.boe.es/)')
        with st.container(border=True):
            st.subheader('Glosario')
            for title,desc in [('Hechos conocidos','Hechos registrados por las autoridades, incluidos los tipos contemplados en la fuente.'),('Hechos esclarecidos','Hechos registrados como esclarecidos por las autoridades.'),('Victimizaciones','Registros de victimización; no necesariamente personas distintas.'),('Cociente de esclarecimiento','Hechos esclarecidos / conocidos × 100. Puede superar 100 %; no mide eficacia policial. Si el denominador es cero, no se calcula.')]:
                with st.expander(title): st.write(desc)
    with st.container(border=True):
        st.subheader('Metodología y limitaciones')
        st.write('Datos anuales 2014–2025 de orientación sexual e identidad de género, categoría conjunta. Los registros no miden toda la discriminación: existe infradenuncia. Los valores absolutos dependen, entre otros factores, del tamaño poblacional. Las victimizaciones autonómicas son provisionales y no hay datos provinciales de este indicador en Gold.')
        st.write('Random Forest estima 2026 por comunidad autónoma. La versión evaluada en 2025 obtuvo MAE 5,74 y RMSE 7,82 hechos por territorio; la versión final reentrenada no está evaluada en 2026. No hay intervalos de incertidumbre calibrados ni predicción provincial.')
        st.write('No se puede inferir causalidad a partir de coincidencias políticas o temporales. Las diferencias entre totales nacionales y territoriales se conservan según la fuente.')
