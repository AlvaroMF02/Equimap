import streamlit as st
from frontend.services.territories import COMMUNITY_CODES
from frontend.components.icons import icon_heading, icon_label

YEARS = list(range(2014, 2026))
NATIONAL = 'TOTAL NACIONAL'
NAMES = {'TOTAL NACIONAL': 'España (total)', 'ASTURIAS (PRINCIPADO DE)': 'Asturias', 'BALEARS (ILLES)': 'Islas Baleares', 'MADRID (COMUNIDAD DE)': 'Comunidad de Madrid', 'MURCIA (REGIÓN DE)': 'Murcia', 'NAVARRA (COMUNIDAD FORAL DE)': 'Navarra', 'RIOJA (LA)': 'La Rioja', 'CIUDAD AUTÓNOMA DE CEUTA': 'Ceuta', 'CIUDAD AUTÓNOMA DE MELILLA': 'Melilla', 'COMUNITAT VALENCIANA': 'Comunidad Valenciana', 'CASTILLA - LA MANCHA': 'Castilla-La Mancha', 'PAÍS VASCO': 'País Vasco', 'CASTILLA Y LEÓN': 'Castilla y León'}
INDICATORS = {'Hechos conocidos': 'known_facts', 'Hechos esclarecidos': 'cleared_facts', 'Victimizaciones': 'victimizations', 'Cociente de esclarecimiento': 'clearance_rate'}

def display_name(name):
    return NAMES.get(name, name.title())

def reset_filters():
    for key, value in {'eq_start': 2015, 'eq_end': 2025, 'eq_excluded': [], 'eq_territory': NATIONAL, 'eq_indicator': 'Hechos conocidos', 'eq_forecast': False}.items():
        st.session_state[key] = value

def change_start():
    if st.session_state.eq_start > st.session_state.eq_end:
        st.session_state.eq_end = st.session_state.eq_start
    st.session_state.eq_excluded = []

def change_end():
    if st.session_state.eq_end < st.session_state.eq_start:
        st.session_state.eq_start = st.session_state.eq_end
    st.session_state.eq_excluded = []

def render_filters():
    if 'eq_start' not in st.session_state:
        reset_filters()

    with st.container(border=True, key='filters_panel'):

        # st.html('<div class="filters-title">Filtros de análisis</div>')
        icon_heading('funnel', 'Filtros de análisis')

        st.divider()

        mode = st.session_state.eq_forecast

        # Periodo de consulta
        st.markdown('**Periodo de consulta**')

        a, b = st.columns(2, gap='small')

        with a:
            start = st.selectbox(
                'Desde', YEARS,
                key='eq_start',
                on_change=change_start,
                disabled=mode
            )

        with b:
            end = st.selectbox(
                'Hasta', YEARS,
                key='eq_end',
                on_change=change_end,
                disabled=mode
            )

        period = list(range(start, end + 1))

        with st.expander('Personalizar años'):
            excluded = st.multiselect(
                'Excluir años', period,
                key='eq_excluded',
                disabled=mode
            )

        years = [y for y in period if y not in excluded]

        st.divider()

        # Ámbito territorial
        territory = st.selectbox(
            'Ámbito territorial',
            [NATIONAL, *sorted(COMMUNITY_CODES, key=display_name)],
            format_func=display_name,
            key='eq_territory'
        )

        st.divider()

        # Indicador estadístico
        label = st.selectbox(
            'Indicador estadístico',
            list(INDICATORS),
            key='eq_indicator',
            disabled=mode
        )

        st.divider()

        # Predicción
        mode = st.toggle(
            'Predicción 2026',
            key='eq_forecast',
            help='Modelo Random Forest. MAE en test 2025: 5,74 hechos por comunidad (modelo v1).'
        )

        st.caption(
            'Explora una estimación experimental de los hechos '
            'que podrían registrarse en 2026 mediante un modelo Random Forest.'
        )

        st.divider()

        st.button(
            'Restablecer filtros',
            on_click=reset_filters,
            width='stretch',
            key='eq_reset'
        )

        if not years and not mode:
            st.warning('Selecciona al menos un año.')

    return dict(
        years=[2026] if mode else years,
        territory=territory,
        indicator='prediction' if mode else INDICATORS[label],
        indicator_label='Hechos estimados' if mode else label,
        forecast_mode=mode
    )