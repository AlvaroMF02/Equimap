import pandas as pd
import plotly.graph_objects as go
import streamlit as st

SERIES_CONFIG = {'Conocidos': ('known_facts', 'Hechos conocidos', '#550000'), 'Esclarecidos': ('cleared_facts', 'Hechos esclarecidos', '#7C3C3C'), 'Victimizaciones': ('victimizations', 'Victimizaciones', '#D58D82')}

def render_evolution_chart(df, years, selected_series, forecast=None, government=False, key='home_evolution_chart', periods=None, party_colors=None):
    if not years or not selected_series:
        st.info('Selecciona al menos un año y una serie.')
        return
    all_years = list(range(min(years), max(years)+1))
    data = df[df.year.isin(years)].set_index('year').reindex(all_years)
    x = pd.to_datetime([f'{y}-07-01' for y in all_years]) if government else all_years
    fig = go.Figure()
    for series in selected_series:
        column, label, color = SERIES_CONFIG[series]
        if column in data:
            fig.add_trace(go.Scatter(x=x, y=data[column], name=label, mode='lines+markers', connectgaps=False, line=dict(color=color, width=2.5), marker=dict(size=6), hovertemplate='%{y:,.0f}<extra>%{fullData.name}</extra>'))
    if forecast is not None:
        last = df.loc[df.year == 2025, 'known_facts']
        if not last.empty:
            fig.add_trace(go.Scatter(x=[2025, 2026], y=[last.iloc[0], forecast], name='Estimación experimental', mode='lines+markers', line=dict(color='#A65C59', dash='dash', width=3), marker=dict(size=8, symbol='diamond'), hovertemplate='%{y:,.2f}<extra>%{fullData.name}</extra>'))
    if not fig.data:
        st.info('No hay datos disponibles.')
        return
    if government:
        # Las fechas de presidencia se muestran como contexto, no como reparto de los hechos.
        bands = [] if periods is None else [(r.start_date,r.end_date,(party_colors or {}).get(r.party,'#B9B0A8'),r.party) for r in periods.itertuples(index=False)]
        for start, end, color, label in bands:
            left=max(pd.Timestamp(start),pd.Timestamp(f'{min(years)}-01-01'))
            right=min(pd.Timestamp(end),pd.Timestamp(f'{max(years)+1}-01-01'))
            if left < right:
                fig.add_vrect(x0=left,x1=right,fillcolor=color,opacity=.20,line_width=0,layer='below')
                fig.add_trace(go.Scatter(x=[None],y=[None],mode='markers',marker=dict(color=color,size=10,symbol='square'),name=label,hoverinfo='skip',showlegend=True))
        fig.update_xaxes(range=[f'{min(years)}-01-01',f'{max(years)+1}-01-01'],dtick='M12',tickformat='%Y',tick0=f'{min(years)}-07-01',hoverformat='%Y')
    else:
        fig.update_xaxes(tickmode='linear',dtick=1,tickformat='d',range=[min(years)-.3,(2026 if forecast is not None else max(years))+.3])
    fig.update_layout(height=350 if government else 230,margin=dict(l=8,r=12,t=15,b=65),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Arial',color='#302323',size=11),hovermode='x unified',dragmode=False,legend=dict(orientation='h',y=-.25,x=.5,xanchor='center'))
    fig.update_xaxes(showgrid=False,fixedrange=True,tickangle=-45)
    fig.update_yaxes(rangemode='tozero',gridcolor='#E8D9D0',zeroline=False,fixedrange=True)
    st.plotly_chart(fig,width='stretch',key=key,config={'displayModeBar':False,'displaylogo':False,'scrollZoom':False,'doubleClick':False})
    if 2014 in years and max(years)>=2015:
        st.caption('2014–2015: limitación de comparabilidad histórica; interpretar el salto con cautela.')
