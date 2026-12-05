import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from frontend.components.header import render_header
from frontend.components.filters import NATIONAL, display_name
from frontend.components.charts import render_evolution_chart
from frontend.services.data_loader import load_national, load_communities, load_geojson
from frontend.services.territories import COMMUNITY_CODES
from frontend.views.resources import load_context

COLORS = {'PP':'#3069A5','PSOE':'#B83343','PSC':'#D65C70','CC':'#D0A32B','PRC':'#8A5738','CiU':'#8B79AC','JxSí':'#518E8A','JxCat':'#177F79','ERC':'#E3A52C','UPN':'#725B9F','Geroa Bai':'#88A650','PNV':'#478251','Cs':'#E77A36','Sin afiliación a Cs':'#716A64','Sin consignar':'#B9B0A8'}


def political_map(snapshot):
    geojson=load_geojson('comunidades')
    fig=go.Figure()
    for party, group in snapshot.groupby('party'):
        color=COLORS.get(party,'#B9B0A8')
        for inset in (False,True):
            part=group[(group.territory=='CANARIAS')==inset]
            if part.empty: continue
            fig.add_trace(go.Choropleth(geo='geo2' if inset else 'geo',geojson=geojson,featureidkey='properties.territory_code',locations=part.territory.map(COMMUNITY_CODES),z=[1]*len(part),zmin=0,zmax=1,colorscale=[[0,color],[1,color]],showscale=False,showlegend=False,marker_line_color='white',marker_line_width=.8,text=[f'{display_name(t)}<br>{p}<br>{party}' for t,p in zip(part.territory,part.president)],hovertemplate='%{text}<extra></extra>'))
    style=dict(projection_type='mercator',showland=True,landcolor='#E9E1D6',showocean=True,oceancolor='#FAF5EE',showcoastlines=False,showcountries=False,showframe=False,bgcolor='#FAF5EE')
    fig.update_layout(geo=dict(**style,lataxis_range=[35,44.5],lonaxis_range=[-10,5],domain=dict(x=[0,1],y=[.18,1])),geo2=dict(**style,lataxis_range=[27.4,29.6],lonaxis_range=[-18.5,-13.1],domain=dict(x=[.02,.35],y=[0,.20])),height=430,margin=dict(l=0,r=0,t=0,b=0),dragmode=False,paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig,width='stretch',key='political_map',config={'displayModeBar':False,'scrollZoom':False,'doubleClick':False})


def render_political_context():
    render_header('Contexto político y periodos de gobierno','Consulta las presidencias y la evolución de los registros. La coincidencia temporal no implica causalidad.')
    gov=load_context('governments').copy()
    gov['party']=gov.party.fillna('Sin consignar')
    gov['start_date']=pd.to_datetime(gov.start_date); gov['end_date']=pd.to_datetime(gov.end_date)
    with st.container(border=True):
        a,b,c=st.columns([2,1,2])
        with a: start,end=st.slider('Periodo',2014,2025,(2014,2025),key='political_years')
        with b: level=st.selectbox('Nivel de análisis',['Nacional','Autonómico'],key='political_level')
        with c: territory=st.selectbox('Territorio',[NATIONAL] if level=='Nacional' else sorted(COMMUNITY_CODES,key=display_name),format_func=display_name,key='political_territory')
    left,right=st.columns([1,1.6],gap='medium')
    ref=pd.Timestamp(f'{end}-12-31')
    snap=gov[(gov.level=='community')&(gov.start_date<=ref)&(gov.end_date>ref)]
    with left:
        with st.container(border=True):
            st.subheader('Presidencias autonómicas')
            st.caption(f'Situación a 31/12/{end} · partido de la presidencia')
            political_map(snap)
            st.subheader('Distribución territorial')
            for party,count in snap.party.value_counts().items():
                st.markdown(f'<span style="color:{COLORS.get(party,"#716A64")}">●</span> **{party}** · {count}',unsafe_allow_html=True)
            st.caption('No representa la composición completa de los gobiernos ni los apoyos parlamentarios.')
    periods=gov[(gov.territory==territory)&(gov.start_date<pd.Timestamp(f'{end+1}-01-01'))&(gov.end_date>pd.Timestamp(f'{start}-01-01'))].sort_values('start_date')
    df=load_national() if territory==NATIONAL else load_communities().query('territory == @territory')
    with right:
        with st.container(border=True):
            st.subheader(f'Evolución · {display_name(territory)}')
            st.caption('Bandas: periodos de presidencia. Puntos: totales anuales situados en julio, sin atribución a un gobierno.')
            render_evolution_chart(df,list(range(start,end+1)),['Conocidos'],government=True,key='political_chart',periods=periods,party_colors=COLORS)
        with st.container(border=True):
            st.subheader('Cambios de presidencia y contexto institucional')
            for row in periods.itertuples(index=False):
                st.markdown(f'**{row.start_date:%d/%m/%Y} – {row.end_date:%d/%m/%Y} · {row.party}**')
                st.write(row.president)
                st.caption(row.notes)
                st.markdown(f'[Fuente]({row.source_url})')
            st.caption('Fin de periodo exclusivo. Los extremos de cobertura no implican nombramiento o cese. Recopilación inicial; algunas transiciones y fechas requieren revisión.')
        st.warning('La coincidencia temporal no implica causalidad. Estas variables no forman parte del modelo predictivo.')
