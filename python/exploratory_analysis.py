"""
Exploratory Data Analysis - Community Health Dashboard
Análisis exploratorio completo de los datos de salud
Autor: Erlinton Eligon
Fecha: 2024
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Configuración de estilo profesional
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 12


class ExploratoryAnalysis:
    """Clase para análisis exploratorio de datos de salud comunitaria"""
    
    def __init__(self, dataframes):
        self.dataframes = dataframes
        self.results = {}
    
    def demographic_analysis(self):
        """Análisis demográfico completo"""
        df = self.dataframes.get('poblacion')
        if df is None or df.empty:
            print("❌ No hay datos de población")
            return {}
        
        total_pop = df['total'].sum()
        total_male = df['masculino'].sum()
        total_female = df['femenino'].sum()
        
        # Índices demográficos
        masculinity = (total_male / total_female) * 100
        femininity = (total_female / total_male) * 100
        
        # Grupos etarios
        menores_15 = df[df['grupo_etario'].isin(['Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años'])]['total'].sum()
        adultos = df[~df['grupo_etario'].isin(['Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años', '65 a 69 años', '71 a 75 años', '76 a 80 años', 'Más de 80 años'])]['total'].sum()
        mayores_65 = df[df['grupo_etario'].isin(['65 a 69 años', '71 a 75 años', '76 a 80 años', 'Más de 80 años'])]['total'].sum()
        
        # Índice de Rosset (vejez demográfica)
        rosset = (mayores_65 / adultos) * 100
        
        results = {
            'poblacion_total': total_pop,
            'total_hombres': total_male,
            'total_mujeres': total_female,
            'indice_masculinidad': round(masculinity, 2),
            'indice_feminidad': round(femininity, 2),
            'menores_15': menores_15,
            'adultos': adultos,
            'mayores_65': mayores_65,
            'porcentaje_mayores_65': round((mayores_65 / total_pop) * 100, 2),
            'indice_rosset': round(rosset, 2),
            'vejez_demografica': rosset > 15
        }
        
        self.results['demografia'] = results
        return results
    
    def morbidity_analysis(self):
        """Análisis de morbilidad"""
        df_cronicas = self.dataframes.get('enfermedades_cronicas')
        df_transmisibles = self.dataframes.get('enfermedades_transmisibles')
        
        results = {}
        
        if df_cronicas is not None and not df_cronicas.empty:
            total_cronicas = df_cronicas['total'].sum()
            top_cronicas = df_cronicas.nlargest(3, 'total')[['enfermedad', 'total', 'prevalencia']]
            
            results['cronicas'] = {
                'total_casos': total_cronicas,
                'top_3': top_cronicas.to_dict('records'),
                'hta_casos': df_cronicas[df_cronicas['enfermedad'] == 'HTA']['total'].values[0] if len(df_cronicas[df_cronicas['enfermedad'] == 'HTA']) > 0 else 0,
                'asma_casos': df_cronicas[df_cronicas['enfermedad'] == 'Asma Bronquial']['total'].values[0] if len(df_cronicas[df_cronicas['enfermedad'] == 'Asma Bronquial']) > 0 else 0,
                'diabetes_casos': df_cronicas[df_cronicas['enfermedad'] == 'Diabetes Mellitus']['total'].values[0] if len(df_cronicas[df_cronicas['enfermedad'] == 'Diabetes Mellitus']) > 0 else 0
            }
        
        if df_transmisibles is not None and not df_transmisibles.empty:
            total_transmisibles = df_transmisibles['total'].sum()
            top_transmisibles = df_transmisibles.nlargest(3, 'total')[['enfermedad', 'total', 'porcentaje']]
            
            results['transmisibles'] = {
                'total_casos': total_transmisibles,
                'top_3': top_transmisibles.to_dict('records'),
                'ira_casos': df_transmisibles[df_transmisibles['enfermedad'] == 'IRA']['total'].values[0] if len(df_transmisibles[df_transmisibles['enfermedad'] == 'IRA']) > 0 else 0
            }
        
        self.results['morbilidad'] = results
        return results
    
    def risk_factors_analysis(self):
        """Análisis de factores de riesgo"""
        df_riesgos = self.dataframes.get('factores_riesgo')
        df_habitos = self.dataframes.get('habitos_toxicos')
        
        results = {}
        
        if df_riesgos is not None and not df_riesgos.empty:
            total_riesgo = df_riesgos['total'].sum()
            principal_riesgo = df_riesgos.loc[df_riesgos['total'].idxmax(), 'factor'] if not df_riesgos.empty else None
            
            results['factores_riesgo'] = {
                'total_afectados': total_riesgo,
                'principal_factor': principal_riesgo,
                'sedentarismo': df_riesgos[df_riesgos['factor'] == 'Sedentarismo']['total'].values[0] if len(df_riesgos[df_riesgos['factor'] == 'Sedentarismo']) > 0 else 0,
                'malos_habitos': df_riesgos[df_riesgos['factor'] == 'Malos hábitos alimentarios']['total'].values[0] if len(df_riesgos[df_riesgos['factor'] == 'Malos hábitos alimentarios']) > 0 else 0,
                'obesidad': df_riesgos[df_riesgos['factor'] == 'Obesidad']['total'].values[0] if len(df_riesgos[df_riesgos['factor'] == 'Obesidad']) > 0 else 0
            }
        
        if df_habitos is not None and not df_habitos.empty:
            results['habitos_toxicos'] = df_habitos[['habito', 'total', 'porcentaje']].to_dict('records')
        
        self.results['factores_riesgo'] = results
        return results
    
    def social_determinants_analysis(self):
        """Análisis de determinantes sociales"""
        df_educacion = self.dataframes.get('educacion')
        df_vivienda = self.dataframes.get('vivienda_condicion')
        df_familia = self.dataframes.get('funcionamiento_familiar')
        
        results = {}
        
        if df_educacion is not None and not df_educacion.empty:
            alfabetismo = 100 - df_educacion[df_educacion['nivel'] == 'Analfabeta']['porcentaje'].values[0] if len(df_educacion[df_educacion['nivel'] == 'Analfabeta']) > 0 else 0
            secundaria = df_educacion[df_educacion['nivel'].isin(['Secundaria terminada', 'TSU', 'Universitario'])]['porcentaje'].sum()
            
            results['educacion'] = {
                'tasa_alfabetismo': round(alfabetismo, 2),
                'educacion_superior': round(secundaria, 2)
            }
        
        if df_vivienda is not None and not df_vivienda.empty:
            vivienda_buena = df_vivienda[df_vivienda['condicion'] == 'Buena']['porcentaje'].values[0] if len(df_vivienda[df_vivienda['condicion'] == 'Buena']) > 0 else 0
            results['vivienda'] = {'porcentaje_buen_estado': round(vivienda_buena, 2)}
        
        if df_familia is not None and not df_familia.empty:
            funcional = df_familia[df_familia['nivel'] == 'Funcional']['porcentaje'].values[0] if len(df_familia[df_familia['nivel'] == 'Funcional']) > 0 else 0
            disfuncional = df_familia[df_familia['nivel'].isin(['Disfuncional', 'Severamente disfuncional'])]['porcentaje'].sum()
            results['familia'] = {'funcional': round(funcional, 2), 'disfuncional': round(disfuncional, 2)}
        
        self.results['determinantes_sociales'] = results
        return results
    
    def generate_full_report(self):
        """Generar reporte completo de análisis"""
        print("\n" + "="*60)
        print("📊 REPORTE DE ANÁLISIS EXPLORATORIO")
        print("="*60)
        
        # Demografía
        demo = self.demographic_analysis()
        print("\n👥 ANÁLISIS DEMOGRÁFICO:")
        print(f"   • Población total: {demo['poblacion_total']:,}")
        print(f"   • Índice de masculinidad: {demo['indice_masculinidad']} hombres x 100 mujeres")
        print(f"   • Adultos mayores (65+): {demo['porcentaje_mayores_65']}%")
        print(f"   • Índice de Rosset: {demo['indice_rosset']} {'(Vejez demográfica)' if demo['vejez_demografica'] else ''}")
        
        # Morbilidad
        morb = self.morbidity_analysis()
        print("\n🩺 ANÁLISIS DE MORBILIDAD:")
        if 'cronicas' in morb:
            print(f"   • Enfermedades crónicas: {morb['cronicas']['total_casos']:,} casos")
            print(f"   • HTA: {morb['cronicas']['hta_casos']} casos (principal causa)")
        if 'transmisibles' in morb:
            print(f"   • Enfermedades transmisibles: {morb['transmisibles']['total_casos']:,} casos")
            print(f"   • IRA: {morb['transmisibles']['ira_casos']} casos")
        
        # Factores de riesgo
        riesgos = self.risk_factors_analysis()
        print("\n⚠️ FACTORES DE RIESGO:")
        if 'factores_riesgo' in riesgos:
            fr = riesgos['factores_riesgo']
            print(f"   • Principal factor: {fr['principal_factor']} ({fr['sedentarismo']} personas)")
            print(f"   • Malos hábitos alimentarios: {fr['malos_habitos']} personas")
            print(f"   • Obesidad: {fr['obesidad']} personas")
        
        # Determinantes sociales
        sociales = self.social_determinants_analysis()
        print("\n🏠 DETERMINANTES SOCIALES:")
        if 'educacion' in sociales:
            print(f"   • Tasa de alfabetismo: {sociales['educacion']['tasa_alfabetismo']}%")
        if 'vivienda' in sociales:
            print(f"   • Viviendas en buen estado: {sociales['vivienda']['porcentaje_buen_estado']}%")
        if 'familia' in sociales:
            print(f"   • Hogares funcionales: {sociales['familia']['funcional']}%")
        
        return self.results


def main():
    """Función principal"""
    print("🚀 Iniciando Análisis Exploratorio")
    
    # Primero cargar datos
    from data_loading import DataLoader
    
    loader = DataLoader()
    if loader.load_config() and loader.connect():
        dataframes = loader.load_all_tables()
        loader.close()
        
        # Ejecutar análisis
        analysis = ExploratoryAnalysis(dataframes)
        results = analysis.generate_full_report()
        
        return results
    
    return None


if __name__ == "__main__":
    results = main()
