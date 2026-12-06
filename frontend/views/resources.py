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
        with st.container(border=True, key='resources_timeline'):

            title_col, year_col = st.columns(
                [3, 1],
                gap='small',
                vertical_alignment='center'
            )

            with title_col:
                st.subheader('Cronología histórica')
                st.caption(
                    'Selección no exhaustiva de acontecimientos '
                    'nacionales y autonómicos documentados. '
                    'No implica causalidad.'
                )

            with year_col:
                year = st.selectbox(
                    'Año',
                    ['Todos', *range(2026, 2013, -1)],
                    key='resources_year',
                    label_visibility='collapsed'
                )

            render_events(
                year=None if year == 'Todos' else year
            )
    with right:
        with st.container(border=True):
            st.subheader('Fuentes')
            st.markdown('[INE · población](https://www.ine.es/) · [Senado · documentación autonómica](https://www.senado.es/) · [La Moncloa](https://www.lamoncloa.gob.es/)')
            st.caption('Población residente a 1 de enero. Tasa anual ponderada: suma de registros / suma de poblaciones anuales × 100.000. No representa una tasa sobre población LGBT.')
            st.markdown('[Ministerio del Interior · delitos de odio](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio.html)')
            st.markdown('[IGN / CNIG · cartografía](https://centrodedescargas.cnig.es/CentroDescargas/limites-municipales-provinciales-autonomicos)')
            st.caption('BDDAE, geometrías simplificadas por EquiMap. Licencia CC BY 4.0.')
            st.markdown('[Licencia cartográfica](https://creativecommons.org/licenses/by/4.0/) · [BOE](https://www.boe.es/)')
        # with st.container(border=True):
        #     st.subheader('Glosario')
        #     for title,desc in [('Hechos conocidos','Hechos registrados por las autoridades, incluidos los tipos contemplados en la fuente.'),('Hechos esclarecidos','Hechos registrados como esclarecidos por las autoridades.'),('Victimizaciones','Registros de victimización; no necesariamente personas distintas.'),('Cociente de esclarecimiento','Hechos esclarecidos / conocidos × 100. Puede superar 100 %; no mide eficacia policial. Si el denominador es cero, no se calcula.')]:
        #         with st.expander(title): st.write(desc)
        with st.container(border=True, key='glossary_panel'):
            st.subheader('Glosario')

            glossary = {
                'Hechos conocidos': (
                    'Son los hechos registrados por las autoridades y clasificados '
                    'dentro del ámbito estadístico analizado. Incluyen infracciones '
                    'penales, administrativas y otros incidentes contemplados en la '
                    'fuente. No representan todos los hechos de odio existentes, '
                    'debido, entre otros factores, a la infradenuncia.'
                ),

                'Hechos esclarecidos': (
                    'Son los hechos que las autoridades consideran esclarecidos '
                    'conforme a sus criterios estadísticos. Pueden corresponder a '
                    'hechos registrados en periodos anteriores. El esclarecimiento '
                    'no implica necesariamente una condena judicial.'
                ),

                'Victimizaciones': (
                    'Son los registros de victimización asociados a los hechos '
                    'conocidos. Una misma persona puede aparecer en varios registros '
                    'y un hecho puede afectar a varias personas. Por tanto, no '
                    'equivalen necesariamente al número de víctimas distintas.'
                ),

                'Cociente de esclarecimiento': (
                    'Se calcula dividiendo los hechos esclarecidos entre los '
                    'conocidos y multiplicando por 100. Por ejemplo, 75 hechos '
                    'esclarecidos y 100 conocidos producen un cociente del 75 %. '
                    'Puede superar el 100 % y no mide directamente la eficacia '
                    'policial. Si no existen hechos conocidos, no se calcula.'
                ),

                'Tasa por 100.000 habitantes': (
                    'Permite comparar territorios con poblaciones diferentes. '
                    'Se calcula dividiendo el número de registros entre la población '
                    'y multiplicando por 100.000. Para varios años se utiliza la '
                    'suma de las poblaciones anuales. No representa una tasa '
                    'específica de la población LGBT ni el riesgo individual.'
                ),

                'Infradenuncia': (
                    'Hace referencia a los hechos que no llegan a conocimiento '
                    'de las autoridades. Por este motivo, las estadísticas '
                    'oficiales reflejan únicamente una parte de los hechos de '
                    'odio existentes.'
                )
            }

            def close_other_items(selected):
                if st.session_state[selected]:
                    for i in range(len(glossary)):
                        key = f'glossary_{i}'
                        if key != selected:
                            st.session_state[key] = False

            for i, (title, description) in enumerate(glossary.items()):
                key = f'glossary_{i}'

                with st.expander(
                    title,
                    key=key,
                    on_change=close_other_items,
                    args=(key,)
                ):
                    st.write(description)