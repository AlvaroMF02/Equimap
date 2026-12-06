import streamlit as st
from frontend.components.header import render_header

from pathlib import Path
import pandas as pd
from frontend.components.filters import display_name, NATIONAL

@st.cache_data
def load_context(name):
    return pd.read_csv(Path(__file__).resolve().parents[2] / 'data' / 'context' / f'{name}.csv')


def render_events(year=None, category=None, territory=None, limit=None, compact = False):
    events=load_context('events').copy()
    events['date']=pd.to_datetime(events.date)
    if year is not None: events=events[events.date.dt.year==year]
    if category is not None: events=events[events.category==category]
    if territory is not None and territory!=NATIONAL: events=events[events.territory.isin([NATIONAL,territory])]
    events=events.sort_values('date',ascending=False)
    if limit is not None: events=events.head(limit)
    if events.empty: st.caption('No hay acontecimientos recopilados para esta selección. No implica que no ocurrieran.')
    for row in events.itertuples(index=False):

        if compact:
            st.markdown(
                f'**{row.date:%d/%m/%Y} · {row.title}**  \n'
                f'{row.description}  \n'
                f'[{row.source}]({row.url})'
            )
            st.caption(
                f'{row.category} · {display_name(row.territory)}'
            )

        else:
            st.markdown(f'**{row.date:%d/%m/%Y} · {row.title}**')
            st.caption(f'{row.category} · {display_name(row.territory)}')
            st.write(row.description)
            st.markdown(f'[{row.source}]({row.url})')
            st.divider()

def render_resources():
    render_header('Contexto y recursos','Acontecimientos, fuentes y metodología de EquiMap.')
    left,right=st.columns([2,1],gap='medium')
    with left:
        with st.container(border=True):
            st.subheader('Cronología histórica')
            st.caption('Selección no exhaustiva de acontecimientos nacionales y autonómicos documentados. No implica causalidad.')
            a,b=st.columns(2)
            with a:
                year=st.selectbox('Año',['Todos',*range(2026,2013,-1)],key='resources_year')
            with b:
                cat=st.selectbox('Categoría',['Todas',*sorted(load_context('events').category.unique())],key='resources_category')
            render_events(None if year=='Todos' else year,None if cat=='Todas' else cat)
    with right:
        with st.container(border=True):
            st.subheader('Fuentes')
            st.markdown('[INE · población](https://www.ine.es/) · [Senado · documentación autonómica](https://www.senado.es/) · [La Moncloa](https://www.lamoncloa.gob.es/)')
            st.caption('Población residente a 1 de enero. Tasa anual ponderada: suma de registros / suma de poblaciones anuales × 100.000. No representa una tasa sobre población LGBT.')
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
