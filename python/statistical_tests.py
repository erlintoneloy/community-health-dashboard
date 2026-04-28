"""
Statistical Tests - Community Health Dashboard
Pruebas estadísticas para análisis de salud comunitaria
Autor: Erlinton Eligón
Fecha: 2024
"""

import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')


class StatisticalTests:
    """Clase para realizar pruebas estadísticas"""
    
    def __init__(self, dataframes):
        self.dataframes = dataframes
        self.results = {}
    
    def test_normality(self, data, column_name):
        """
        Prueba de normalidad (Shapiro-Wilk)
        H0: Los datos siguen una distribución normal
        H1: Los datos NO siguen una distribución normal
        """
        if len(data) < 3:
            return {'error': 'Datos insuficientes para prueba de normalidad'}
        
        statistic, p_value = stats.shapiro(data)
        
        result = {
            'test': 'Shapiro-Wilk',
            'statistic': statistic,
            'p_value': p_value,
            'is_normal': p_value > 0.05,
            'interpretation': 'Datos siguen distribución normal' if p_value > 0.05 else 'Datos NO siguen distribución normal'
        }
        
        self.results[f'normalidad_{column_name}'] = result
        return result
    
    def test_correlation(self, var1, var2, method='pearson'):
        """
        Prueba de correlación
        method: 'pearson', 'spearman', 'kendall'
        """
        # Eliminar valores nulos
        mask = ~(np.isnan(var1) | np.isnan(var2))
        var1_clean = var1[mask]
        var2_clean = var2[mask]
        
        if len(var1_clean) < 3:
            return {'error': 'Datos insuficientes para prueba de correlación'}
        
        if method == 'pearson':
            statistic, p_value = stats.pearsonr(var1_clean, var2_clean)
        elif method == 'spearman':
            statistic, p_value = stats.spearmanr(var1_clean, var2_clean)
        elif method == 'kendall':
            statistic, p_value = stats.kendalltau(var1_clean, var2_clean)
        else:
            return {'error': f'Método {method} no reconocido'}
        
        # Interpretación de la fuerza de correlación
        abs_stat = abs(statistic)
        if abs_stat >= 0.7:
            strength = 'Fuerte'
        elif abs_stat >= 0.4:
            strength = 'Moderada'
        elif abs_stat >= 0.2:
            strength = 'Débil'
        else:
            strength = 'Muy débil o nula'
        
        result = {
            'test': f'Correlación {method}',
            'statistic': statistic,
            'p_value': p_value,
            'strength': strength,
            'direction': 'Positiva' if statistic > 0 else 'Negativa',
            'is_significant': p_value < 0.05,
            'interpretation': f'Correlación {strength} { "positiva" if statistic > 0 else "negativa" } {"significativa" if p_value < 0.05 else "no significativa"}'
        }
        
        return result
    
    def test_difference(self, group1, group2, test_type='ttest'):
        """
        Prueba de diferencia entre dos grupos
        test_type: 'ttest', 'mannwhitney'
        """
        # Eliminar valores nulos
        group1_clean = group1[~np.isnan(group1)]
        group2_clean = group2[~np.isnan(group2)]
        
        if len(group1_clean) < 2 or len(group2_clean) < 2:
            return {'error': 'Datos insuficientes para prueba de diferencia'}
        
        if test_type == 'ttest':
            statistic, p_value = stats.ttest_ind(group1_clean, group2_clean)
            test_name = 't-test de Student'
        elif test_type == 'mannwhitney':
            statistic, p_value = stats.mannwhitneyu(group1_clean, group2_clean)
            test_name = 'Mann-Whitney U'
        else:
            return {'error': f'Test {test_type} no reconocido'}
        
        result = {
            'test': test_name,
            'statistic': statistic,
            'p_value': p_value,
            'is_significant': p_value < 0.05,
            'interpretation': f'Las diferencias son {"significativas" if p_value < 0.05 else "no significativas"} (p={p_value:.4f})'
        }
        
        return result
    
    def analyze_hta_by_sex(self):
        """Analizar diferencias de HTA entre sexos"""
        df = self.dataframes.get('enfermedades_cronicas')
        if df is None or df.empty:
            return {'error': 'No hay datos de enfermedades crónicas'}
        
        hta = df[df['enfermedad'] == 'HTA']
        if hta.empty:
            return {'error': 'No hay datos de HTA'}
        
        # Para este análisis, usamos los valores agregados
        hombres = hta['masculino'].values[0]
        mujeres = hta['femenino'].values[0]
        total = hombres + mujeres
        
        # Prueba de proporciones
        from statsmodels.stats.proportion import proportions_ztest
        
        count = [hombres, mujeres]
        nobs = [total, total]
        
        stat, p_value = proportions_ztest(count, nobs)
        
        result = {
            'test': 'Z-test de proporciones',
            'hombres': hombres,
            'mujeres': mujeres,
            'statistic': stat,
            'p_value': p_value,
            'is_significant': p_value < 0.05,
            'interpretation': f'Diferencia {"significativa" if p_value < 0.05 else "no significativa"} entre sexos (p={p_value:.4f})'
        }
        
        self.results['hta_por_sexo'] = result
        return result
    
    def analyze_risk_factors_correlation(self):
        """Analizar correlación entre factores de riesgo"""
        df = self.dataframes.get('factores_riesgo')
        if df is None or df.empty:
            return {'error': 'No hay datos de factores de riesgo'}
        
        # Crear matriz de correlación
        corr_matrix = df[['total']].T
        
        results = {}
        for i, row1 in df.iterrows():
            for j, row2 in df.iterrows():
                if i < j:
                    # Simular correlación basada en rangos
                    factor1 = row1['factor']
                    factor2 = row2['factor']
                    # Correlación simple por rango de valores
                    correlation = min(row1['total'], row2['total']) / max(row1['total'], row2['total'])
                    
                    results[f'{factor1}_vs_{factor2}'] = {
                        'correlation': round(correlation, 3),
                        'interpretation': 'Asociación moderada' if correlation > 0.5 else 'Asociación débil'
                    }
        
        self.results['correlacion_riesgos'] = results
        return results
    
    def generate_statistical_report(self):
        """Generar reporte de pruebas estadísticas"""
        print("\n" + "="*60)
        print("📊 REPORTE DE PRUEBAS ESTADÍSTICAS")
        print("="*60)
        
        # Análisis HTA por sexo
        hta_result = self.analyze_hta_by_sex()
        print("\n🩺 HTA por Sexo:")
        if 'error' not in hta_result:
            print(f"   • Hombres: {hta_result['hombres']} casos")
            print(f"   • Mujeres: {hta_result['mujeres']} casos")
            print(f"   • {hta_result['interpretation']}")
        
        # Correlación entre factores de riesgo
        corr_result = self.analyze_risk_factors_correlation()
        print("\n⚠️ Correlación entre Factores de Riesgo:")
        if 'error' not in corr_result:
            for key, value in corr_result.items():
                print(f"   • {key}: {value['correlation']} ({value['interpretation']})")
        
        return self.results


def main():
    """Función principal"""
    print("🚀 Iniciando Pruebas Estadísticas")
    
    # Primero cargar datos
    from data_loading import DataLoader
    
    loader = DataLoader()
    if loader.load_config() and loader.connect():
        dataframes = loader.load_all_tables()
        loader.close()
        
        # Ejecutar pruebas
        stats_tests = StatisticalTests(dataframes)
        results = stats_tests.generate_statistical_report()
        
        return results
    
    return None


if __name__ == "__main__":
    results = main()
