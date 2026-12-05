import streamlit as st
from frontend.components.header import render_header
from frontend.components.filters import NATIONAL, display_name
from frontend.components.charts import render_evolution_chart
from frontend.services.data_loader import load_national, load_communities
from frontend.services.territories import COMMUNITY_CODES

SOURCE='https://www.lamoncloa.gob.es/presidente/presidentes-desde-1823/Paginas/index.aspx'

def render_political_context():
    render_header('Contexto político y periodos de gobierno','Consulta la evolución de los registros junto al contexto institucional nacional.')
    left,right=st.columns([1,2],gap='medium')
    with left:
        with st.container(border=True):
            st.subheader('Presidencia del Gobierno de España')
            st.markdown('**PP · Mariano Rajoy**')
            st.caption('21/12/2011 – 01/06/2018')
            st.markdown('**PSOE · Pedro Sánchez**')
            st.caption('Desde 02/06/2018, dentro del periodo histórico consultado hasta 2025.')
            st.markdown(f'[Fuente: La Moncloa]({SOURCE})')
            st.caption('Se identifica el partido de la presidencia, no la composición completa de cada gabinete.')
        st.info('Los periodos de gobiernos autonómicos aún no están incorporados. No se muestra un mapa político sin datos verificados.')
    with right:
        with st.container(border=True):
            a,b=st.columns(2)
            with a:
                start,end=st.slider('Periodo',2014,2025,(2014,2025),key='political_years')
            with b:
                territory=st.selectbox('Territorio',[NATIONAL,*sorted(COMMUNITY_CODES,key=display_name)],format_func=display_name,key='political_territory')
            df=load_national() if territory==NATIONAL else load_communities().query('territory == @territory')
            st.subheader('Hechos conocidos y presidencia nacional')
            st.caption('Azul: presidencia PP · Rosa: presidencia PSOE. Los puntos representan totales anuales, situados en julio solo para visualización.')
            render_evolution_chart(df,list(range(start,end+1)),['Conocidos'],government=True,key='political_chart')
        st.warning('La coincidencia temporal no implica causalidad. No se atribuyen los hechos de un año a un gobierno ni se utilizan estas variables en el modelo predictivo.')
