import pandas as pd
import streamlit as st

from frontend.components.filters import NATIONAL, display_name
from frontend.services.data_loader import ML_DIR, load_forecast


@st.cache_data
def load_evaluation():
    return pd.read_csv(ML_DIR / 'test_predictions_2025.csv'), pd.read_csv(ML_DIR / 'test_metrics_2025.csv')


def fmt(value):
    return f'{value:.2f}'.replace('.', ',')


def render_forecast_panel(territory):
    with st.container(border=True, key='forecast_panel'):
        st.subheader('Estimación experimental · 2026')
        st.caption('Resultado del modelo final v2, separado de los registros oficiales.')
        try:
            forecast = load_forecast()
            selected = forecast if territory == NATIONAL else forecast[forecast.territory.eq(territory)]
            if selected.empty:
                st.info('No hay estimación para este territorio.')
                return
            prediction = selected.prediction.sum(min_count=1)
            previous = selected.last_known_facts.sum(min_count=1)
            a,b,c = st.columns(3)
            a.metric('Registrados en 2025', f'{previous:,.0f}'.replace(',', '.'))
            b.metric('Estimados en 2026', f'{prediction:,.0f}'.replace(',', '.'))
            c.metric('Variación estimada', f'{fmt((prediction-previous)/previous*100)} %' if previous else 'No disponible')
            st.divider()
            st.markdown('**¿Cómo funcionó el modelo en 2025?**')
            evaluation, metrics = load_evaluation()
            rf = metrics.loc[metrics.model.eq('Random Forest Optimized')].iloc[0]
            baseline = metrics.loc[metrics.model.eq('Baseline')].iloc[0]
            a,b,c = st.columns(3)
            a.metric(
                'Error medio del modelo (MAE)',
                fmt(rf.MAE),
                help='Desviación absoluta media entre los hechos estimados y los registrados.'
            )

            b.metric(
                'Error medio de referencia',
                fmt(baseline.MAE),
                help='Error obtenido al utilizar los registros del año anterior como predicción.'
            )

            c.metric(
                'RMSE',
                fmt(rf.RMSE),
                help='Raíz del error cuadrático medio. Penaliza especialmente los errores grandes.'
            )
            improvement = (1 - rf.MAE / baseline.MAE) * 100

            st.markdown(
                f'En la evaluación de 2025, las estimaciones del modelo '
                f'se desviaron una media de **{fmt(rf.MAE)} hechos por territorio** '
                f'respecto a los registros oficiales. El modelo redujo '
                f'el error absoluto medio un **{fmt(improvement)} %** frente a '
                f'utilizar los valores del año anterior como predicción.'
            )

            st.caption(
                'Evaluación realizada sobre los 19 territorios autonómicos '
                'con el modelo v1, entrenado hasta 2024.'
            )
            if territory != NATIONAL:
                row = evaluation.loc[evaluation.territory.eq(territory)]
                if not row.empty:
                    r = row.iloc[0]
                    st.markdown(f'**{display_name(territory)} · evaluación de 2025**')
                    a,b,c = st.columns(3)
                    a.metric('Registrados en 2025', f'{r.actual:,.0f}'.replace(',', '.'))
                    b.metric('Estimados para 2025', fmt(r.model_prediction))
                    c.metric('Error absoluto', fmt(r.model_error))
            else:
                with st.expander('Ver errores por comunidad'):
                    table = evaluation[['territory','actual','model_prediction','model_error']].copy()
                    table['territory'] = table.territory.map(display_name)
                    table = table.rename(columns={
                        'territory': 'Territorio',
                        'actual': 'Registrados en 2025',
                        'model_prediction': 'Estimados para 2025',
                        'model_error': 'Error absoluto'
                    })
                    st.dataframe(table.round(2), hide_index=True, width='stretch')
            st.warning('El modelo v2 se reentrenó con los datos de 2025. Todavía no está evaluado en 2026. Estos errores históricos no son intervalos de predicción ni garantizan el error futuro.')
        except (OSError, ValueError, KeyError, IndexError) as exc:
            st.error(f'No se pueden cargar los resultados del modelo: {exc}')
