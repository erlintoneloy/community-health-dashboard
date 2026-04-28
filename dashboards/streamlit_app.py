"""
Community Health Dashboard - Cagua
Dashboard interactivo para análisis de salud comunitaria
Autor: Erlinton Eligon
Fecha: 2024
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import mysql.connector
from mysql.connector import Error
import yaml
import os
import sys

# Añadir directorio padre para imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuración de página - DEBE SER EL PRIMER COMANDO STREAMLIT
st.set_page_config(
    page_title="Community Health Dashboard - Cagua",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #2E86AB 0%, #1B4965 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
        border-left: 4px solid #2E86AB;
    }
    .insight-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-left: 4px solid #00acc1;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3e0;
        padding: 1rem;
        border-left: 4px solid #ff9800;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .critical-box {
        background-color: #ffebee;
        padding: 1rem;
        border-left: 4px solid #e74c3c;
        border-radius: 5px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# =====================================================
# FUNCIONES DE CARGA DE DATOS
# =====================================================

@st.cache_resource
def load_config(config_path='config/database.yaml'):
    """Cargar configuración desde archivo YAML"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config.get('database', {})
    except FileNotFoundError:
        st.error(f"❌ No se encontró {config_path}")
        return None
    except yaml.YAMLError as e:
        st.error(f"❌ Error al parsear YAML: {e}")
        return None


@st.cache_resource
def init_connection(db_config):
    """Inicializar conexión a MySQL"""
    if db_config is None:
        return None
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except Error as e:
        st.error(f"❌ Error de conexión: {e}")
        return None


def limpiar_texto(texto):
    """Limpiar errores de codificación en textos"""
    if isinstance(texto, str):
        texto = texto.replace('a├▒os', 'años')
        texto = texto.replace('a├▒o', 'año')
        texto = texto.replace('├▒', 'ñ')
        texto = texto.replace('├í', 'á')
        texto = texto.replace('├⌐', 'é')
        texto = texto.replace('├│', 'ó')
        texto = texto.replace('├║', 'ú')
    return texto


@st.cache_data(ttl=3600)
def load_data():
    """Cargar todos los datos desde MySQL"""
    db_config = load_config()
    if db_config is None:
        return None
    
    conn = init_connection(db_config)
    if conn is None:
        return None
    
    dataframes = {}
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Cargar población
        cursor.execute("SELECT grupo_etario, masculino, femenino, total FROM poblacion")
        df_pob = pd.DataFrame(cursor.fetchall())
        if not df_pob.empty:
            df_pob['grupo_etario'] = df_pob['grupo_etario'].apply(limpiar_texto)
        dataframes['poblacion'] = df_pob
        
        # Cargar enfermedades crónicas
        cursor.execute("SELECT enfermedad, masculino, femenino, total, prevalencia FROM enfermedades_cronicas")
        df_cronicas = pd.DataFrame(cursor.fetchall())
        if not df_cronicas.empty:
            df_cronicas['enfermedad'] = df_cronicas['enfermedad'].apply(limpiar_texto)
        dataframes['enfermedades_cronicas'] = df_cronicas
        
        # Cargar enfermedades transmisibles
        cursor.execute("SELECT enfermedad, masculino, femenino, total, porcentaje FROM enfermedades_transmisibles")
        df_trans = pd.DataFrame(cursor.fetchall())
        if not df_trans.empty:
            df_trans['enfermedad'] = df_trans['enfermedad'].apply(limpiar_texto)
        dataframes['enfermedades_transmisibles'] = df_trans
        
        # Cargar factores de riesgo
        cursor.execute("SELECT factor, masculino, femenino, total, porcentaje_poblacion FROM factores_riesgo")
        df_riesgos = pd.DataFrame(cursor.fetchall())
        if not df_riesgos.empty:
            df_riesgos['factor'] = df_riesgos['factor'].apply(limpiar_texto)
        dataframes['factores_riesgo'] = df_riesgos
        
        # Cargar hábitos tóxicos
        cursor.execute("SELECT habito, masculino, femenino, total, porcentaje FROM habitos_toxicos WHERE total > 0")
        df_habitos = pd.DataFrame(cursor.fetchall())
        if not df_habitos.empty:
            df_habitos['habito'] = df_habitos['habito'].apply(limpiar_texto)
        dataframes['habitos_toxicos'] = df_habitos
        
        # Cargar mortalidad
        cursor.execute("SELECT causa, masculino, femenino, total FROM mortalidad")
        df_mortalidad = pd.DataFrame(cursor.fetchall())
        if not df_mortalidad.empty:
            df_mortalidad['causa'] = df_mortalidad['causa'].apply(limpiar_texto)
        dataframes['mortalidad'] = df_mortalidad
        
        # Cargar prioridades Hanlon
        cursor.execute("SELECT problema, magnitud, severidad, puntaje_total FROM prioridades_hanlon")
        df_prioridades = pd.DataFrame(cursor.fetchall())
        if not df_prioridades.empty:
            df_prioridades['problema'] = df_prioridades['problema'].apply(limpiar_texto)
        dataframes['prioridades_hanlon'] = df_prioridades
        
        # Cargar funcionamiento familiar
        cursor.execute("SELECT nivel, familias, porcentaje FROM funcionamiento_familiar")
        df_familia = pd.DataFrame(cursor.fetchall())
        if not df_familia.empty:
            df_familia['nivel'] = df_familia['nivel'].apply(limpiar_texto)
        dataframes['funcionamiento_familiar'] = df_familia
        
        cursor.close()
        conn.close()
        
        return dataframes
        
    except Error as e:
        st.error(f"❌ Error cargando datos: {e}")
        return None


# =====================================================
# FUNCIONES DE VISUALIZACIÓN
# =====================================================

def show_header():
    """Mostrar cabecera del dashboard"""
    st.markdown("""
    <div class="main-header">
        <h1>🏥 Análisis Situacional de Salud</h1>
        <p>Cagua | Municipio Sucre, Estado Aragua | Período 2023</p>
    </div>
    """, unsafe_allow_html=True)


def show_kpi_metrics(dataframes):
    """Mostrar tarjetas KPI"""
    df_pob = dataframes.get('poblacion', pd.DataFrame())
    df_cronicas = dataframes.get('enfermedades_cronicas', pd.DataFrame())
    df_riesgos = dataframes.get('factores_riesgo', pd.DataFrame())
    df_mortalidad = dataframes.get('mortalidad', pd.DataFrame())
    
    if df_pob.empty:
        return
    
    total_pop = df_pob['total'].sum()
    total_m = df_pob['masculino'].sum()
    total_f = df_pob['femenino'].sum()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>👥 Población Total</h3>
            <h2>{total_pop:,}</h2>
            <p>Hombres: {total_m:,} | Mujeres: {total_f:,}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if not df_cronicas.empty:
            total_casos = df_cronicas['total'].sum()
            st.markdown(f"""
            <div class="metric-card">
                <h3>🩺 Enfermedades Crónicas</h3>
                <h2>{total_casos:,}</h2>
                <p>{total_casos/total_pop*100:.1f}% de la población</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col3:
        if not df_riesgos.empty:
            total_riesgo = df_riesgos['total'].sum()
            st.markdown(f"""
            <div class="metric-card">
                <h3>⚠️ Factores de Riesgo</h3>
                <h2>{total_riesgo:,}</h2>
                <p>{total_riesgo/total_pop*100:.1f}% en riesgo</p>
            </div>
            """, unsafe_allow_html=True)
    
    with col4:
        if not df_mortalidad.empty:
            total_muertes = df_mortalidad['total'].sum()
            tasa = (total_muertes / total_pop) * 1000
            st.markdown(f"""
            <div class="metric-card">
                <h3>⚰️ Tasa Mortalidad</h3>
                <h2>{tasa:.1f}‰</h2>
                <p>{total_muertes} fallecidos</p>
            </div>
            """, unsafe_allow_html=True)


def show_demographic_analysis(dataframes):
    """Mostrar análisis demográfico"""
    st.markdown("## 📈 Análisis Demográfico")
    
    df_pob = dataframes.get('poblacion', pd.DataFrame())
    if df_pob.empty:
        st.warning("No hay datos de población")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Pirámide poblacional
        order = [
            'Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años',
            '16 a 20 años', '21 a 25 años', '26 a 30 años', '31 a 35 años',
            '36 a 40 años', '41 a 45 años', '46 a 50 años', '51 a 55 años',
            '56 a 59 años', '60 a 64 años', '65 a 69 años', '71 a 75 años',
            '76 a 80 años', 'Más de 80 años'
        ]
        
        # Filtrar solo los grupos que existen en los datos
        existing_groups = [g for g in order if g in df_pob['grupo_etario'].values]
        df_pob_filtrado = df_pob[df_pob['grupo_etario'].isin(existing_groups)].copy()
        df_pob_filtrado['grupo_etario'] = pd.Categorical(df_pob_filtrado['grupo_etario'], 
                                                          categories=existing_groups, ordered=True)
        df_pob_filtrado = df_pob_filtrado.sort_values('grupo_etario')
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            y=df_pob_filtrado['grupo_etario'],
            x=df_pob_filtrado['masculino'],
            name='Masculino',
            orientation='h',
            marker_color='#3498db'
        ))
        
        fig.add_trace(go.Bar(
            y=df_pob_filtrado['grupo_etario'],
            x=-df_pob_filtrado['femenino'],
            name='Femenino',
            orientation='h',
            marker_color='#e74c3c'
        ))
        
        fig.update_layout(
            title="Pirámide Poblacional",
            xaxis_title="Población",
            yaxis_title="Grupo Etario",
            barmode='relative',
            height=600,
            template='plotly_white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Distribución por sexo
        total_m = df_pob['masculino'].sum()
        total_f = df_pob['femenino'].sum()
        
        fig_pie = go.Figure(data=[go.Pie(
            labels=['Femenino', 'Masculino'],
            values=[total_f, total_m],
            hole=.3,
            marker_colors=['#e74c3c', '#3498db'],
            textinfo='label+percent'
        )])
        fig_pie.update_layout(title="Distribución por Sexo", height=400)
        st.plotly_chart(fig_pie, use_container_width=True)
        
        # Top grupos etarios
        top_etarios = df_pob.nlargest(5, 'total')[['grupo_etario', 'total']]
        fig_bar = px.bar(top_etarios, x='grupo_etario', y='total', 
                         title="Top 5 Grupos Etarios",
                         color='total',
                         color_continuous_scale='Viridis')
        st.plotly_chart(fig_bar, use_container_width=True)
        
        # Indicadores clave
        total_pop = df_pob['total'].sum()
        mayores_65 = df_pob[df_pob['grupo_etario'].str.contains('6[5-9]|7[1-9]|8[0-9]|M%s')]['total'].sum() if not df_pob.empty else 0
        
        st.markdown(f"""
        <div class="insight-box">
            <strong>📊 Indicadores Clave:</strong><br>
            • Índice de Masculinidad: {(total_m/total_f)*100:.1f} hombres/100 mujeres<br>
            • Población adulta mayor (65+): {mayores_65:,} ({mayores_65/total_pop*100:.1f}%)<br>
            • Grupo etario más poblado: {top_etarios.iloc[0]['grupo_etario']} ({top_etarios.iloc[0]['total']:,} personas)
        </div>
        """, unsafe_allow_html=True)


def show_morbidity_analysis(dataframes):
    """Mostrar análisis de morbilidad"""
    st.markdown("## 🩺 Análisis de Morbilidad")
    
    df_cronicas = dataframes.get('enfermedades_cronicas', pd.DataFrame())
    df_transmisibles = dataframes.get('enfermedades_transmisibles', pd.DataFrame())
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not df_cronicas.empty:
            top_cronicas = df_cronicas.nlargest(5, 'total')
            fig = px.bar(top_cronicas, 
                        x='total', 
                        y='enfermedad',
                        orientation='h',
                        color='total',
                        color_continuous_scale='Reds',
                        title="Enfermedades Crónicas",
                        text='total')
            fig.update_layout(height=500, template='plotly_white')
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if not df_transmisibles.empty:
            top_trans = df_transmisibles.nlargest(5, 'total')
            fig = px.bar(top_trans,
                        x='total',
                        y='enfermedad',
                        orientation='h',
                        color='total',
                        color_continuous_scale='Oranges',
                        title="Enfermedades Transmisibles",
                        text='total')
            fig.update_layout(height=500, template='plotly_white')
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
    
    # Alertas
    if not df_cronicas.empty:
        hta = df_cronicas[df_cronicas['enfermedad'].str.contains('HTA', case=False, na=False)]
        if not hta.empty:
            hta_casos = hta['total'].values[0]
            st.markdown(f"""
            <div class="critical-box">
                <strong>⚠️ ALERTA EPIDEMIOLÓGICA:</strong><br>
                • Hipertensión Arterial: {hta_casos} casos ({hta_casos/3204*100:.1f}% de la población)<br>
                • Requiere intervención prioritaria y monitoreo constante
            </div>
            """, unsafe_allow_html=True)


def show_risk_factors_analysis(dataframes):
    """Mostrar análisis de factores de riesgo"""
    st.markdown("## ⚠️ Factores de Riesgo")
    
    df_riesgos = dataframes.get('factores_riesgo', pd.DataFrame())
    df_habitos = dataframes.get('habitos_toxicos', pd.DataFrame())
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not df_riesgos.empty:
            fig = px.bar(df_riesgos,
                        x='total',
                        y='factor',
                        orientation='h',
                        color='total',
                        color_continuous_scale='Oranges',
                        title="Factores de Riesgo Modificables",
                        text='total')
            fig.update_layout(height=400, template='plotly_white')
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        if not df_habitos.empty:
            fig = px.pie(df_habitos, 
                        values='total', 
                        names='habito',
                        title="Hábitos Tóxicos",
                        color_discrete_sequence=px.colors.qualitative.Set2)
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    # Sedentarismo
    if not df_riesgos.empty:
        sedentarismo = df_riesgos[df_riesgos['factor'].str.contains('Sedentarismo', case=False, na=False)]
        if not sedentarismo.empty:
            sed = sedentarismo.iloc[0]
            st.markdown(f"""
            <div class="warning-box">
                <strong>🏃‍♂️ Sedentarismo - Prioridad de Intervención:</strong><br>
                • Afecta a {sed['total']} personas ({sed['porcentaje_poblacion']}% de la población)<br>
                • Hombres: {sed['masculino']} | Mujeres: {sed['femenino']}<br>
                • Recomendación: Implementar programa de actividad física comunitaria
            </div>
            """, unsafe_allow_html=True)


def show_priorities_analysis(dataframes):
    """Mostrar prioridades según método Hanlon"""
    st.markdown("## 🎯 Prioridades de Intervención")
    
    df_prioridades = dataframes.get('prioridades_hanlon', pd.DataFrame())
    
    if not df_prioridades.empty:
        # Ordenar por puntaje
        df_prioridades = df_prioridades.sort_values('puntaje_total', ascending=False)
        
        fig = px.bar(df_prioridades,
                    x='puntaje_total',
                    y='problema',
                    orientation='h',
                    color='puntaje_total',
                    color_continuous_scale='RdYlGn_r',
                    title="Método Hanlon - Priorización de Problemas",
                    text='puntaje_total')
        fig.update_layout(height=400, template='plotly_white')
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
        
        # Tabla de prioridades
        st.markdown("### 📋 Tabla de Prioridades")
        st.dataframe(
            df_prioridades[['problema', 'magnitud', 'severidad', 'puntaje_total']].head(5),
            use_container_width=True,
            hide_index=True
        )
        
        # Recomendación principal
        top_problema = df_prioridades.iloc[0]['problema']
        st.markdown(f"""
        <div class="critical-box">
            <strong>🚨 PRIORIDAD MÁXIMA:</strong><br>
            El problema prioritario es <strong>{top_problema}</strong>.<br>
            Se requiere intervención inmediata con plan de acción en los próximos 30 días.
        </div>
        """, unsafe_allow_html=True)


def show_executive_summary(dataframes):
    """Mostrar resumen ejecutivo"""
    st.markdown("## 📊 Resumen Ejecutivo")
    
    col1, col2, col3 = st.columns(3)
    
    df_pob = dataframes.get('poblacion', pd.DataFrame())
    df_cronicas = dataframes.get('enfermedades_cronicas', pd.DataFrame())
    df_riesgos = dataframes.get('factores_riesgo', pd.DataFrame())
    
    if not df_pob.empty:
        total_pop = df_pob['total'].sum()
        total_m = df_pob['masculino'].sum()
        total_f = df_pob['femenino'].sum()
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <h4>👥 Demografía</h4>
                <p><b>Total:</b> {total_pop:,}</p>
                <p><b>Mujeres:</b> {total_f:,} ({total_f/total_pop*100:.1f}%)</p>
                <p><b>Hombres:</b> {total_m:,} ({total_m/total_pop*100:.1f}%)</p>
            </div>
            """, unsafe_allow_html=True)
    
    if not df_cronicas.empty:
        hta = df_cronicas[df_cronicas['enfermedad'].str.contains('HTA', case=False, na=False)]
        hta_casos = hta['total'].values[0] if not hta.empty else 0
        asma = df_cronicas[df_cronicas['enfermedad'].str.contains('Asma', case=False, na=False)]
        asma_casos = asma['total'].values[0] if not asma.empty else 0
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <h4>🩺 Morbilidad</h4>
                <p><b>HTA:</b> {hta_casos} casos</p>
                <p><b>Asma:</b> {asma_casos} casos</p>
                <p><b>Diabetes:</b> {df_cronicas[df_cronicas['enfermedad'].str.contains('Diabetes', case=False, na=False)]['total'].values[0] if not df_cronicas[df_cronicas['enfermedad'].str.contains('Diabetes', case=False, na=False)].empty else 0} casos</p>
            </div>
            """, unsafe_allow_html=True)
    
    if not df_riesgos.empty:
        sedentarismo = df_riesgos[df_riesgos['factor'].str.contains('Sedentarismo', case=False, na=False)]
        sed_casos = sedentarismo['total'].values[0] if not sedentarismo.empty else 0
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <h4>⚠️ Factores de Riesgo</h4>
                <p><b>Sedentarismo:</b> {sed_casos}</p>
                <p><b>Malos hábitos:</b> {df_riesgos[df_riesgos['factor'].str.contains('Malos', case=False, na=False)]['total'].values[0] if not df_riesgos[df_riesgos['factor'].str.contains('Malos', case=False, na=False)].empty else 0}</p>
                <p><b>Obesidad:</b> {df_riesgos[df_riesgos['factor'].str.contains('Obesidad', case=False, na=False)]['total'].values[0] if not df_riesgos[df_riesgos['factor'].str.contains('Obesidad', case=False, na=False)].empty else 0}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Conclusiones
    st.markdown("### 📌 Conclusiones y Recomendaciones")
    
    st.markdown("""
    <div class="insight-box">
        <strong>✅ Hallazgos Principales:</strong><br>
        • La comunidad presenta un perfil de <strong>envejecimiento poblacional</strong> con alta prevalencia de enfermedades crónicas<br>
        • La <strong>Hipertensión Arterial</strong> afecta a más del 50% de la población diagnosticada<br>
        • El <strong>sedentarismo</strong> es el principal factor de riesgo modificable<br>
        • Los hábitos tóxicos como café, tabaco y alcohol requieren intervención educativa
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="warning-box">
        <strong>💡 Recomendaciones Prioritarias:</strong><br>
        1. Implementar programa comunitario de actividad física (abordar sedentarismo)<br>
        2. Establecer puntos de control de presión arterial semanal<br>
        3. Realizar talleres de nutrición y alimentación saludable<br>
        4. Fortalecer el círculo de abuelos con actividades recreativas<br>
        5. Campañas de prevención de enfermedades respiratorias
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# MAIN
# =====================================================

def main():
    """Función principal del dashboard"""
    
    # Cabecera
    show_header()
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/health-department.png", width=80)
        st.markdown("## 📊 Panel de Control")
        
        analysis_type = st.radio(
            "Seleccione análisis:",
            ["📈 Demográfico", "🩺 Morbilidad", "⚠️ Factores de Riesgo", "🎯 Prioridades", "📊 Resumen Ejecutivo"]
        )
        
        st.markdown("---")
        st.markdown("### 📅 Período")
        st.markdown("**Enero - Agosto 2023**")
        
        st.markdown("---")
        st.markdown("### 👥 Equipo Técnico")
        st.markdown("""
        - Erlinton Eligon
        """)
        
        st.markdown("---")
        st.markdown("### 📍 Ubicación")
        st.markdown("**Cagua**")
        st.markdown("Municipio Sucre, Estado Aragua")
    
    # Cargar datos
    with st.spinner("Cargando datos..."):
        dataframes = load_data()
    
    if dataframes is None:
        st.error("""
        ❌ No se pudieron cargar los datos.
        
        **Posibles soluciones:**
        1. Verifica que MySQL esté corriendo
        2. Confirma que `config/database.yaml` tiene las credenciales correctas
        3. Ejecuta los scripts SQL en orden: `sql/01_create_tables.sql` y `sql/02_insert_data.sql`
        """)
        return
    
    # Mostrar KPI metrics
    show_kpi_metrics(dataframes)
    st.markdown("---")
    
    # Mostrar análisis según selección
    if analysis_type == "📈 Demográfico":
        show_demographic_analysis(dataframes)
    elif analysis_type == "🩺 Morbilidad":
        show_morbidity_analysis(dataframes)
    elif analysis_type == "⚠️ Factores de Riesgo":
        show_risk_factors_analysis(dataframes)
    elif analysis_type == "🎯 Prioridades":
        show_priorities_analysis(dataframes)
    else:
        show_executive_summary(dataframes)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: gray;'>Dashboard desarrollado con ❤️ para La Ciudad de Cagua</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
