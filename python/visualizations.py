"""
Visualizations Module - Community Health Dashboard
Gráficos profesionales para análisis de salud
Autor: Erlinton Eligón
Fecha: 2024
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys
import yaml
import mysql.connector
from mysql.connector import Error
import warnings
warnings.filterwarnings('ignore')

# Configuración de estilo
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("Set2")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['figure.dpi'] = 150


def load_config(config_path='config/database.yaml'):
    """
    Cargar configuración desde archivo YAML
    
    Args:
        config_path: Ruta al archivo de configuración
        
    Returns:
        dict: Configuración de base de datos
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        db_config = config.get('database', {})
        print(f"✅ Configuración cargada desde {config_path}")
        print(f"   Host: {db_config.get('host', 'localhost')}")
        print(f"   Database: {db_config.get('database', 'community_health')}")
        return db_config
    except FileNotFoundError:
        print(f"❌ Error: No se encontró {config_path}")
        return None
    except yaml.YAMLError as e:
        print(f"❌ Error al parsear YAML: {e}")
        return None


def load_data_from_mysql(db_config):
    """
    Cargar datos desde MySQL
    
    Args:
        db_config: Configuración de conexión
        
    Returns:
        dict: DataFrames con los datos
    """
    dataframes = {}
    
    try:
        conn = mysql.connector.connect(**db_config)
        print("✅ Conexión a MySQL establecida")
        
        # Lista de tablas a cargar
        tables = [
            'poblacion',
            'enfermedades_cronicas',
            'factores_riesgo',
            'habitos_toxicos'
        ]
        
        for table in tables:
            try:
                query = f"SELECT * FROM {table}"
                df = pd.read_sql(query, conn)
                dataframes[table] = df
                print(f"   ✅ {table}: {len(df)} registros")
            except Error as e:
                print(f"   ⚠️ Error cargando {table}: {e}")
                dataframes[table] = pd.DataFrame()
        
        conn.close()
        return dataframes
        
    except Error as e:
        print(f"❌ Error de conexión: {e}")
        return None


class HealthVisualizations:
    """
    Clase para crear visualizaciones profesionales de datos de salud
    """
    
    def __init__(self, dataframes, output_dir='reports/figures'):
        """
        Inicializar con DataFrames
        
        Args:
            dataframes: Diccionario con DataFrames
            output_dir: Directorio para guardar figuras
        """
        self.data = dataframes
        self.output_dir = output_dir
        
        # Crear directorio si no existe
        os.makedirs(output_dir, exist_ok=True)
        
    def save_figure(self, filename):
        """Guardar figura actual"""
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"   💾 Figura guardada: {filepath}")
        
    def create_population_pyramid(self):
        """Crear pirámide poblacional"""
        print("\n📊 Creando pirámide poblacional...")
        
        df = self.data.get('poblacion')
        if df is None or df.empty:
            print("❌ No hay datos de población")
            return None
        
        # Ordenar grupos etarios
        order = [
            'Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años',
            '16 a 20 años', '21 a 25 años', '26 a 30 años', '31 a 35 años',
            '36 a 40 años', '41 a 45 años', '46 a 50 años', '51 a 55 años',
            '56 a 59 años', '60 a 64 años', '65 a 69 años', '71 a 75 años',
            '76 a 80 años', 'Más de 80 años'
        ]
        df['grupo_etario'] = pd.Categorical(df['grupo_etario'], categories=order, ordered=True)
        df = df.sort_values('grupo_etario')
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Barras horizontales
        ax.barh(df['grupo_etario'], df['masculino'], color='#3498db', label='Masculino')
        ax.barh(df['grupo_etario'], -df['femenino'], color='#e74c3c', label='Femenino')
        
        ax.set_xlabel('Población')
        ax.set_ylabel('Grupo Etario')
        ax.set_title('Pirámide Poblacional - Cagua', fontsize=16, fontweight='bold')
        ax.legend()
        
        # Formatear eje X
        max_val = max(df['masculino'].max(), df['femenino'].max())
        ax.set_xlim(-max_val - 50, max_val + 50)
        
        # Etiquetas en el eje X
        xticks = ax.get_xticks()
        ax.set_xticklabels([abs(int(x)) for x in xticks])
        
        plt.tight_layout()
        self.save_figure('population_pyramid.png')
        plt.show()
        
        return fig
    
    def create_morbidity_chart(self):
        """Crear gráfico de morbilidad"""
        print("\n📊 Creando gráfico de morbilidad...")
        
        df_cronicas = self.data.get('enfermedades_cronicas')
        
        if df_cronicas is None or df_cronicas.empty:
            print("❌ No hay datos de enfermedades crónicas")
            return None
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        
        # Gráfico 1: Top enfermedades crónicas
        top_cronicas = df_cronicas.nlargest(5, 'total')
        colors = ['#e74c3c', '#e67e22', '#f39c12', '#2ecc71', '#3498db']
        
        axes[0].barh(top_cronicas['enfermedad'], top_cronicas['total'], color=colors)
        axes[0].set_xlabel('Número de casos')
        axes[0].set_title('Top 5 Enfermedades Crónicas', fontweight='bold')
        
        for i, (_, row) in enumerate(top_cronicas.iterrows()):
            axes[0].text(row['total'] + 5, i, str(row['total']), va='center', fontweight='bold')
        
        # Gráfico 2: Distribución de casos crónicos
        axes[1].pie(top_cronicas['total'], labels=top_cronicas['enfermedad'], 
                    autopct='%1.1f%%', colors=colors, startangle=90)
        axes[1].set_title('Distribución de Casos Crónicos', fontweight='bold')
        
        plt.tight_layout()
        self.save_figure('morbidity_chart.png')
        plt.show()
        
        return fig
    
    def create_risk_factors_chart(self):
        """Crear gráfico de factores de riesgo"""
        print("\n📊 Creando gráfico de factores de riesgo...")
        
        df_riesgos = self.data.get('factores_riesgo')
        
        if df_riesgos is None or df_riesgos.empty:
            print("❌ No hay datos de factores de riesgo")
            return None
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        colors = ['#e74c3c', '#e67e22', '#f39c12', '#3498db', '#2ecc71']
        bars = ax.bar(df_riesgos['factor'], df_riesgos['total'], color=colors, edgecolor='black')
        
        ax.set_xlabel('Factor de Riesgo')
        ax.set_ylabel('Número de personas afectadas')
        ax.set_title('Factores de Riesgo Modificables', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        
        for bar, total in zip(bars, df_riesgos['total']):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                    f'{total}', ha='center', fontweight='bold')
        
        plt.tight_layout()
        self.save_figure('risk_factors.png')
        plt.show()
        
        return fig
    
    def create_comparative_chart(self):
        """Crear gráfico comparativo hombres vs mujeres"""
        print("\n📊 Creando gráfico comparativo por sexo...")
        
        df_cronicas = self.data.get('enfermedades_cronicas')
        
        if df_cronicas is None or df_cronicas.empty:
            print("❌ No hay datos")
            return None
        
        top_3 = df_cronicas.nlargest(3, 'total')
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        x = np.arange(len(top_3))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, top_3['masculino'], width, label='Masculino', color='#3498db')
        bars2 = ax.bar(x + width/2, top_3['femenino'], width, label='Femenino', color='#e74c3c')
        
        ax.set_xlabel('Enfermedad')
        ax.set_ylabel('Número de casos')
        ax.set_title('Comparación de Enfermedades por Sexo', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(top_3['enfermedad'])
        ax.legend()
        
        # Añadir valores
        for bar in bars1:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    f'{int(bar.get_height())}', ha='center', fontweight='bold', fontsize=10)
        for bar in bars2:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2,
                    f'{int(bar.get_height())}', ha='center', fontweight='bold', fontsize=10)
        
        plt.tight_layout()
        self.save_figure('comparative_by_sex.png')
        plt.show()
        
        return fig
    
    def generate_all_visualizations(self):
        """Generar todas las visualizaciones"""
        print("\n" + "="*60)
        print("📊 GENERANDO VISUALIZACIONES")
        print("="*60)
        
        self.create_population_pyramid()
        self.create_morbidity_chart()
        self.create_risk_factors_chart()
        self.create_comparative_chart()
        
        print("\n✅ Todas las visualizaciones generadas")
        print(f"📁 Directorio de salida: {self.output_dir}")


def main():
    """Función principal"""
    print("\n🚀 Iniciando generación de visualizaciones")
    print("="*50)
    
    # Cargar configuración
    db_config = load_config()
    
    if db_config is None:
        print("❌ No se pudo cargar la configuración")
        print("   Verifica que config/database.yaml existe")
        return None
    
    # Cargar datos
    dataframes = load_data_from_mysql(db_config)
    
    if dataframes is None:
        print("❌ No se pudo conectar a la base de datos")
        return None
    
    # Verificar que hay datos
    if dataframes.get('poblacion', pd.DataFrame()).empty:
        print("❌ No hay datos en la tabla 'poblacion'")
        print("   Ejecuta primero los scripts SQL en orden")
        return None
    
    # Generar visualizaciones
    viz = HealthVisualizations(dataframes)
    viz.generate_all_visualizations()
    
    return viz


if __name__ == "__main__":
    main()
