"""
Data Loading Module - Community Health Dashboard
Carga de datos desde MySQL a DataFrames
Autor: Erlinton Eligón
Fecha: 2024
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error
import yaml
import os
import sys

# Configuración de rutas
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG_PATH = os.path.join('config', 'database.yaml')


class DataLoader:
    """Clase para cargar datos desde MySQL"""
    
    def __init__(self):
        self.config = None
        self.conn = None
        self.dataframes = {}
    
    def load_config(self):
        """Cargar configuración desde database.yaml"""
        try:
            with open(CONFIG_PATH, 'r', encoding='utf-8') as file:
                self.config = yaml.safe_load(file)['database']
            print(f"✅ Configuración cargada desde {CONFIG_PATH}")
            print(f"   Host: {self.config['host']}")
            print(f"   Database: {self.config['database']}")
            return True
        except FileNotFoundError:
            print(f"❌ No se encontró {CONFIG_PATH}")
            return False
        except yaml.YAMLError as e:
            print(f"❌ Error al leer YAML: {e}")
            return False
    
    def connect(self):
        """Establecer conexión con MySQL"""
        if not self.config:
            print("❌ Primero ejecuta load_config()")
            return False
        
        try:
            self.conn = mysql.connector.connect(**self.config)
            print("✅ Conexión a MySQL establecida")
            return True
        except Error as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    def load_table(self, table_name):
        """Cargar una tabla completa a DataFrame"""
        if not self.conn:
            print("❌ Primero ejecuta connect()")
            return None
        
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute(f"SELECT * FROM {table_name}")
            data = cursor.fetchall()
            cursor.close()
            
            df = pd.DataFrame(data)
            print(f"   ✅ {table_name}: {len(df)} registros")
            return df
        except Error as e:
            print(f"   ❌ Error cargando {table_name}: {e}")
            return pd.DataFrame()
    
    def load_all_tables(self):
        """Cargar todas las tablas principales"""
        tables = [
            'poblacion',
            'mortalidad',
            'enfermedades_cronicas',
            'enfermedades_transmisibles',
            'factores_riesgo',
            'habitos_toxicos',
            'educacion',
            'ocupacion',
            'funcionamiento_familiar',
            'vivienda_tipo',
            'vivienda_condicion',
            'discapacidades',
            'grupos_dispensariales',
            'prioridades_hanlon'
        ]
        
        print("\n📊 Cargando tablas...")
        for table in tables:
            self.dataframes[table] = self.load_table(table)
        
        return self.dataframes
    
    def get_summary(self):
        """Obtener resumen de los datos cargados"""
        summary = {}
        for name, df in self.dataframes.items():
            if not df.empty:
                summary[name] = {
                    'registros': len(df),
                    'columnas': list(df.columns),
                    'nulos': df.isnull().sum().sum()
                }
        return summary
    
    def close(self):
        """Cerrar conexión"""
        if self.conn:
            self.conn.close()
            print("\n🔌 Conexión cerrada")


def main():
    """Función principal para probar el módulo"""
    print("="*50)
    print("🚀 Data Loading Module - Community Health Dashboard")
    print("="*50)
    
    loader = DataLoader()
    
    if loader.load_config():
        if loader.connect():
            loader.load_all_tables()
            
            print("\n📊 Resumen de datos cargados:")
            for name, info in loader.get_summary().items():
                print(f"   - {name}: {info['registros']} registros")
            
            loader.close()
            
            # Retornar dataframes para uso en otros scripts
            return loader.dataframes
    
    return None


if __name__ == "__main__":
    dataframes = main()
