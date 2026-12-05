import pandas as pd
import streamlit as st
from frontend.components.header import render_header
from frontend.components.maps import render_map
from frontend.components.filters import render_filters, display_name, NATIONAL
from frontend.components.charts import render_evolution_chart
from frontend.services.data_loader import load_national, load_communities, load_provinces, load_forecast
from frontend.services.territories import COMMUNITY_CODES, add_territory_codes
from frontend.services.aggregations import filter_years, aggregate_by_territory, calculate_variation, get_ranking
from frontend.views.resources import render_events, render_resources, load_context
from frontend.views.political_context import render_political_context


def fmt(value, percent=False):
    if value is None or pd.isna(value): return '—'
    if percent: return f'{value:.2f}'.replace('.', ',')+' %'
    return f'{value:,.0f}'.replace(',', '.')


def value_at(df, year):
    values=df.loc[df.year==year,'known_facts']
    return values.iloc[0] if not values.empty else None


def render_home():
    #render_header('Hechos de odio registrados en España','Explora la evolución, distribución territorial y contexto de los hechos de odio por orientación sexual e identidad de género.')
    map_col, analysis_col, filters_col=st.columns([4.5,4,2.1],gap='medium')
    with filters_col:
        filters=render_filters()
        with st.container(border=True,key='notice_panel'):
            st.markdown('**Aviso metodológico**')
            st.caption('Los hechos registrados no representan toda la discriminación. Los recuentos absolutos no miden el riesgo individual.')
            if st.button('Fuentes y metodología',key='home_methodology',width='stretch'):
                st.switch_page(st.Page(render_resources,title='Contexto y recursos',url_path='recursos'))
    years=filters['years']
    if not years: return
    territory=filters['territory']; indicator=filters['indicator']; label=filters['indicator_label']; mode=filters['forecast_mode']
    national=territory==NATIONAL
    try:
        communities=load_communities()
        history=load_national() if national else communities[communities.territory==territory].copy()
        if mode: forecast=load_forecast()
        elif not national: provinces=load_provinces()
    except (OSError,ValueError) as exc:
        st.error(f'No se han podido cargar los datos: {exc}')
        return
    level='comunidades'; top_n=5 if national else 0; forecast_value=None
    if mode:
        selected=forecast if national else forecast[forecast.territory==territory]
        if selected.empty:
            st.warning('No hay estimación para este territorio.'); return
        map_data=selected.copy()
        forecast_value=selected.prediction.sum(min_count=1)
        previous=selected.last_known_facts.sum(min_count=1)
        change=calculate_variation(forecast_value,previous)
        metrics=[('Hechos estimados',fmt(forecast_value),'2026 · experimental'),('Variación estimada',fmt(change,True),'2025 → 2026'),('Territorios al alza',f'{(selected.predicted_change>0.5).sum()}/{len(selected)}','Umbral: > 0,5 hechos')] if national else [('Hechos estimados',fmt(forecast_value),'2026 · experimental'),('Variación estimada',fmt(change,True),'2025 → 2026'),('Hechos conocidos',fmt(previous),'Referencia 2025')]
        if national:
            history=communities.groupby('year',as_index=False)[['known_facts']].sum(min_count=1)
    else:
        selected=filter_years(history,years)
        if selected.empty: st.warning('No hay datos para esta consulta.'); return
        summary=aggregate_by_territory(selected).iloc[0]
        current=max(years); previous=min(years) if len(years)>1 else current-1
        change=calculate_variation(value_at(history,current),value_at(history,previous))
        metrics=[('Hechos conocidos',fmt(summary.known_facts),'Años incluidos'),('Variación',fmt(change,True),f'{previous} → {current}'),('Esclarecimiento',fmt(summary.clearance_rate,True),'Cociente de registros')]
        if national:
            map_data=aggregate_by_territory(filter_years(communities,years))
        else:
            p=add_territory_codes(filter_years(provinces,years),'provincias')
            p=p[p.territory_code.str.startswith(COMMUNITY_CODES[territory][:4])]
            if p.territory.nunique()>1 and indicator!='victimizations':
                level='provincias'; top_n=3; map_data=aggregate_by_territory(p)
            else: map_data=aggregate_by_territory(selected)
    with map_col:
        render_header(
            'Incidentes de odio registrados en España',
            'Distribución territorial, evolución y contexto de los incidentes registrados por las Fuerzas y Cuerpos de Seguridad del Estado'
        )
        with st.container(border=True,key='map_panel'):
            period = (
                str(years[0])
                if len(years) == 1
                else f'{min(years)}–{max(years)} · {len(years)} años incluidos'
            )

            rate_allowed = indicator != 'clearance_rate'

            with st.container(key='map_controls'):
                unit_col, labels_col = st.columns(
                    [3, 1.5],
                    vertical_alignment='center',
                    gap='small'
                )

                with unit_col:
                    if rate_allowed:
                        unit = st.segmented_control(
                            'Unidad',
                            ['Recuentos', 'Por 100.000 habitantes'],
                            default='Recuentos',
                            label_visibility='collapsed',
                            key='home_map_unit'
                        )
                    else:
                        st.caption('Cociente porcentual de registros')

                with labels_col:
                    show_labels = st.toggle(
                        'Mostrar etiquetas',
                        value=True,
                        key='home_map_labels'
                    )

            if rate_allowed and unit == 'Por 100.000 habitantes':

                if level == 'provincias':
                    level = 'comunidades'
                    top_n = 0
                    map_data = aggregate_by_territory(selected)
                    st.caption(
                        'Tasa autonómica: población provincial no disponible.'
                    )

                population = load_context('population')

                denominators = (
                    population[population.year.isin(years)]
                    .groupby('territory', as_index=False)
                    .population.sum()
                )

                map_data = map_data.merge(
                    denominators,
                    on='territory',
                    how='left',
                    validate='one_to_one'
                )

                map_data['population_rate'] = (
                    map_data[indicator]
                    / map_data.population.where(map_data.population > 0)
                    * 100000
                )

                indicator = 'population_rate'
                label = 'Tasa por 100.000 habitantes'

                if mode:
                    st.caption('Tasa estimada con población de 2026.')
            else:
                st.caption('Cociente porcentual de registros')
            if mode:
                st.caption('Estimación experimental por comunidad; no existe predicción provincial.')
            elif not national and indicator=='victimizations':
                st.caption('No hay desglose provincial de victimizaciones en Gold.')
            render_map(
                map_data,
                level=level,
                indicator=indicator,
                indicator_label=label,
                show_labels=show_labels,
                period_label=(
                    str(years[0])
                    if len(years) == 1
                    else f'{min(years)} - {max(years)}'
                )
            )
        if top_n:
            with st.container(border=True,key='ranking_panel'):
                st.subheader('Ranking territorial')
                st.caption(f'Top {top_n} · {label}')
                rank=get_ranking(map_data,indicator,top_n)
                for i,row in enumerate(rank.itertuples(index=False),1):
                    a,b=st.columns([4,1])
                    with a: st.markdown(f'**{i}.** {display_name(row.territory)}')
                    with b: st.markdown(f'**{(f"{getattr(row,indicator):.2f}".replace(".",",") if indicator=="population_rate" else fmt(getattr(row,indicator),indicator=="clearance_rate"))}**')
                if rank.empty: st.caption('Sin datos.')
    with analysis_col:
        for col,(title,value,caption) in zip(st.columns(3),metrics):
            with col:
                with st.container(border=True):
                    st.metric(title,value); st.caption(caption)
        if mode:
            st.caption('MAE 5,74 en test 2025 (v1). El modelo final v2 aún no está evaluado en 2026. Sin intervalos calibrados.')
        with st.container(border=True,key='timeline_panel'):
            st.subheader('Cronología y contexto')
            st.caption('Acontecimientos nacionales y autonómicos documentados')
            year=st.selectbox('Año de contexto',years,index=len(years)-1,key='home_context_year') if len(years)>1 else years[0]
            render_events(year, territory=territory, limit=3)
            if st.button('Ver cronología completa',key='home_resources',width='stretch'):
                st.switch_page(st.Page(render_resources,title='Contexto y recursos',url_path='recursos'))
        with st.container(border=True,key='evolution_panel'):
            st.subheader('Evolución histórica')
            if mode:
                chart_years=list(range(2014,2026)); series=['Conocidos']
                if national: st.caption('Histórico autonómico agregado para comparar con la estimación agregada.')
            else:
                chart_years=years
                series=st.pills('Series',['Conocidos','Esclarecidos','Victimizaciones'],selection_mode='multi',default=['Conocidos'],label_visibility='collapsed',key='home_evolution_series')
            render_evolution_chart(history,chart_years,series,forecast=forecast_value)
        with st.container(border=True,key='political_preview'):
            st.subheader('Contexto político')
            st.caption('Consulta las presidencias nacionales y autonómicas junto a la evolución histórica. La coincidencia temporal no implica causalidad.')
            if st.button('Explorar contexto político',key='home_political',width='stretch'):
                st.switch_page(st.Page(render_political_context,title='Contexto político',url_path='contexto-politico'))
