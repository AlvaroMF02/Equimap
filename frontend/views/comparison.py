import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from frontend.components.filters import display_name
from frontend.components.header import render_header
from frontend.services.data_loader import load_communities
from frontend.views.resources import load_context

COLORS = ['#550000', '#B66B60']


def comparison_data(history, population, territories, years):
    index = pd.MultiIndex.from_product([territories, years], names=['territory', 'year']).to_frame(index=False)
    observed = history[['territory', 'year', 'known_facts']]
    pop = population.loc[population.level.eq('community'), ['territory', 'year', 'population']]
    data = index.merge(observed, on=['territory', 'year'], how='left', validate='one_to_one')
    data = data.merge(pop, on=['territory', 'year'], how='left', validate='one_to_one')
    data['population'] = data.population.where(data.population > 0)
    data['rate'] = data.known_facts / data.population * 100000
    return data


def format_number(value, decimals=0):
    if pd.isna(value):
        return 'Sin datos'
    return f'{value:,.{decimals}f}'.translate(str.maketrans(',.', '.,'))


def render_series(data, territories, column, label):
    fig = go.Figure()
    single_year = data.year.nunique() == 1
    for territory, color in zip(territories, COLORS):
        subset = data[data.territory.eq(territory)]
        if single_year:
            fig.add_bar(x=[display_name(territory)], y=subset[column], name=display_name(territory), marker_color=color, text=[format_number(subset[column].iloc[0], 2 if column == 'rate' else 0)], textposition='auto', hovertemplate='%{y:.2f}<extra>%{fullData.name}</extra>' if column == 'rate' else '%{y:.0f}<extra>%{fullData.name}</extra>')
            continue
        fig.add_scatter(x=subset.year, y=subset[column], name=display_name(territory), mode='lines+markers', line=dict(color=color, width=3), connectgaps=False, hovertemplate='%{y:.2f}<extra>%{fullData.name}</extra>' if column == 'rate' else '%{y:.0f}<extra>%{fullData.name}</extra>')
    fig.update_layout(height=320, margin=dict(l=10,r=10,t=15,b=45), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='#302323'), legend=dict(orientation='h', y=-.2), hovermode='x unified')
    if single_year:
        fig.update_xaxes(type='category', showgrid=False)
        fig.update_layout(showlegend=False, hovermode='closest')
    else:
        fig.update_xaxes(dtick=1, tickformat='d', showgrid=False)
    fig.update_yaxes(title=label, rangemode='tozero', gridcolor='#E8D9D0')
    st.plotly_chart(fig, width='stretch', key=f'compare_{column}', config={'displayModeBar':False})


def render_comparison():
    render_header('Comparador territorial', 'Compara los hechos de odio registrados y las tasas poblacionales de dos comunidades o ciudades autónomas.')
    try:
        history = load_communities()
        population = load_context('population')
        options = sorted(history.territory.unique(), key=display_name)
        available = sorted(history.year.unique().tolist())
        with st.container(border=True):
            a,b,c,d = st.columns(4)
            with a:
                first = st.selectbox('Territorio A', options, index=options.index('ANDALUCÍA') if 'ANDALUCÍA' in options else 0, format_func=display_name, key='cmp_a')
            with b:
                others = [x for x in options if x != first]
                second = st.selectbox('Territorio B', others, index=others.index('CATALUÑA') if 'CATALUÑA' in others else 0, format_func=display_name, key='cmp_b')
            with c:
                start = st.selectbox('Desde', available, index=available.index(2015) if 2015 in available else 0, key='cmp_start')
            with d:
                end = st.selectbox('Hasta', [y for y in available if y >= start], index=len([y for y in available if y >= start])-1, key='cmp_end')
        years = list(range(start, end+1))
        territories = [first, second]
        data = comparison_data(history, population, territories, years)
    except (OSError, ValueError, KeyError) as exc:
        st.error(f'No se puede cargar la comparación: {exc}')
        return
    for col, territory, color in zip(st.columns(2), territories, COLORS):
        with col, st.container(border=True):
            st.markdown(f'**{display_name(territory)}**')
            group = data[data.territory.eq(territory)]
            total = group.known_facts.sum(min_count=len(years))
            denominator = group.population.sum(min_count=len(years))
            rate = total / denominator * 100000 if pd.notna(denominator) and denominator > 0 else float('nan')
            x,y = st.columns(2)
            x.metric('Hechos registrados', format_number(total))
            y.metric('Por 100.000 habitantes', format_number(rate, 2))
            st.caption((str(start) if start == end else f'{start}–{end}') + ' · ' + ('Tasa anual' if start == end else 'Tasa media anual ponderada'))
    left,right = st.columns(2)
    with left, st.container(border=True):
        st.subheader('Hechos registrados' if start == end else 'Evolución de hechos registrados')
        render_series(data, territories, 'known_facts', 'Hechos')
    with right, st.container(border=True):
        st.subheader('Tasas por 100.000 habitantes' if start == end else 'Evolución de tasas')
        render_series(data, territories, 'rate', 'Por 100.000 habitantes')
    st.caption('Fuente: Ministerio del Interior e INE (población residente a 1 de enero). Para varios años, la tasa es la suma de hechos dividida por la suma de poblaciones anuales × 100.000. No representa la incidencia sobre población LGBT ni el riesgo individual.')
    if start == 2014 and end >= 2015:
        st.warning('2014–2015: limitación de comparabilidad histórica. Interpretar el salto con cautela.')
