import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components.header import render_header
from frontend.components.filters import NATIONAL, display_name
from frontend.components.charts import render_evolution_chart
from frontend.services.data_loader import load_national, load_communities, load_geojson
from frontend.services.territories import COMMUNITY_CODES
from frontend.views.resources import load_context
from frontend.components.icons import icon_heading, icon_label


COLORS = {
    'PP': '#3069A5',
    'PSOE': '#B83343',
    'PSC': '#D65C70',
    'CC': '#D0A32B',
    'PRC': '#8A5738',
    'CiU': '#8B79AC',
    'JxSí': '#518E8A',
    'JxCat': '#177F79',
    'ERC': '#E3A52C',
    'UPN': '#725B9F',
    'Geroa Bai': '#88A650',
    'PNV': '#478251',
    'Cs': '#E77A36',
    'Sin afiliación a Cs': '#716A64',
    'Sin consignar': '#B9B0A8'
}


def political_map(snapshot):
    geojson = load_geojson('comunidades')
    fig = go.Figure()

    for party, group in snapshot.groupby('party'):
        color = COLORS.get(party, '#B9B0A8')

        for inset in (False, True):
            part = group[(group.territory == 'CANARIAS') == inset]

            if part.empty:
                continue

            fig.add_trace(go.Choropleth(
                geo='geo2' if inset else 'geo',
                geojson=geojson,
                featureidkey='properties.territory_code',
                locations=part.territory.map(COMMUNITY_CODES),
                z=[1] * len(part),
                zmin=0,
                zmax=1,
                colorscale=[[0, color], [1, color]],
                showscale=False,
                showlegend=False,
                marker_line_color='white',
                marker_line_width=.8,
                text=[
                    f'{display_name(t)}<br>{p}<br>{party}'
                    for t, p in zip(part.territory, part.president)
                ],
                hovertemplate='%{text}<extra></extra>'
            ))

    style = dict(
        projection_type='mercator',
        showland=True,
        landcolor='#E9E1D6',
        showocean=True,
        oceancolor='#FAF5EE',
        showcoastlines=False,
        showcountries=False,
        showframe=False,
        bgcolor='#FAF5EE'
    )

    fig.update_layout(
        geo=dict(
            **style,
            projection_scale=1,
            lataxis_range=[35, 44.5],
            lonaxis_range=[-10, 5],
            domain=dict(
                x=[0, 1],
                y=[0.10, 1]
            )
        ),
        geo2=dict(
            **style,
            lataxis_range=[27.4, 29.6],
            lonaxis_range=[-18.5, -13.1],
            domain=dict(
                x=[0.01, 0.30],
                y=[0.02, 0.20]
            )
        ),
        height=500,
        margin=dict(l=0, r=0, t=0, b=0),
        dragmode=False,
        paper_bgcolor='rgba(0,0,0,0)'
    )

    st.plotly_chart(
        fig,
        width='stretch',
        key='political_map',
        config={
            'displayModeBar': False,
            'scrollZoom': False,
            'doubleClick': False
        }
    )


def render_political_context():

    gov = load_context('governments').copy()

    gov['party'] = gov.party.fillna('Sin consignar')
    gov['start_date'] = pd.to_datetime(gov.start_date)
    gov['end_date'] = pd.to_datetime(gov.end_date)

    left, right = st.columns([1, 2], gap='small')

    # Los filtros se ejecutan primero, aunque se muestran a la derecha.
    with right:

        with st.container(border=True, key='political_filters'):

            a, b, c = st.columns(
                [1.4, 1.2, 1],
                gap='small',
                vertical_alignment='bottom'
            )

            with a:

                icon_label('calendar', 'Periodo de consulta')

                years = list(range(2014, 2026))

                from_col, to_col = st.columns(2, gap='small')

                with from_col:

                    start = st.selectbox(
                        'Desde',
                        years,
                        index=0,
                        key='political_start'
                    )

                with to_col:

                    if st.session_state.get('political_end', 2025) < start:
                        st.session_state['political_end'] = start

                    end = st.selectbox(
                        'Hasta',
                        list(range(start, 2026)),
                        index=2025-start,
                        key='political_end'
                    )

            with c:

                icon_label('funnel', 'Nivel de análisis')

                level = st.selectbox(
                    'Nivel de análisis',
                    ['Nacional', 'Autonómico'],
                    label_visibility='collapsed',
                    key='political_level'
                )

            with b:

                icon_label('map-pin', 'Ámbito territorial')

                territory = st.selectbox(
                    'Territorio',
                    [NATIONAL] if level == 'Nacional'
                    else sorted(COMMUNITY_CODES, key=display_name),
                    format_func=display_name,
                    label_visibility='collapsed',
                    key='political_territory_new',
                    disabled=level == 'Nacional'
                )

    ref = pd.Timestamp(f'{end}-12-31')

    snap = gov[
        (gov.level == 'community') &
        (gov.start_date <= ref) &
        (gov.end_date > ref)
    ]

    # Columna izquierda: mapa y distribución territorial
    with left:

        st.html("""
            <div class="page-heading">
                <h1>Contexto político y periodos de gobierno</h1>
                <p>Consulta las presidencias y la evolución de los registros.
                La coincidencia temporal no implica causalidad.</p>
            </div>
        """)

        with st.container(border=True, key='political_map_panel'):

            icon_heading('map', 'Presidencias autonómicas')

            st.caption(
                f'Situación a 31/12/{end} · partido de la presidencia'
            )

            political_map(snap)

        with st.container(border=True, key='political_distribution_panel'):

            icon_heading('user-group', 'Distribución territorial')

            for party, count in snap.party.value_counts().items():

                st.markdown(
                    f'<span style="color:{COLORS.get(party, "#716A64")}">'
                    f'●</span> **{party}** · {count}',
                    unsafe_allow_html=True
                )

            st.caption(
                'No representa la composición completa de los gobiernos '
                'ni los apoyos parlamentarios.'
            )

    periods = gov[
        (gov.territory == territory) &
        (gov.start_date < pd.Timestamp(f'{end+1}-01-01')) &
        (gov.end_date > pd.Timestamp(f'{start}-01-01'))
    ].sort_values('start_date')

    df = (
        load_national()
        if territory == NATIONAL
        else load_communities().query('territory == @territory')
    )

    # Columna derecha: evolución y cambios de presidencia
    with right:

        with st.container(border=True, key='political_evolution_panel'):

            icon_heading(
                'chart-no-axes-column',
                f'Evolución · {display_name(territory)}'
            )

            st.caption(
                'Bandas: periodos de presidencia. '
                'Puntos: totales anuales situados en julio, '
                'sin atribución a un gobierno.'
            )

            render_evolution_chart(
                df,
                list(range(start, end+1)),
                ['Conocidos'],
                government=True,
                key='political_chart',
                periods=periods,
                party_colors=COLORS
            )

        with st.container(border=True, key='political_changes_panel'):

            icon_heading(
                'handshake',
                'Cambios de presidencia y contexto institucional'
            )

            for row in periods.itertuples(index=False):

                st.markdown(
                    f'**{row.start_date:%d/%m/%Y} – '
                    f'{row.end_date:%d/%m/%Y} · {row.party}**'
                )

                st.write(row.president)
                st.caption(row.notes)
                st.markdown(f'[Fuente]({row.source_url})')

            st.caption(
                'Fin de periodo exclusivo. Los extremos de cobertura '
                'no implican nombramiento o cese. Recopilación inicial; '
                'algunas transiciones y fechas requieren revisión.'
            )

        st.warning(
            'La coincidencia temporal no implica causalidad. '
            'Estas variables no forman parte del modelo predictivo.'
        )