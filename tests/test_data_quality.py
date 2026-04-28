"""
Pruebas de Calidad de Datos - Community Health Dashboard
Ejecutar: python tests/test_data_quality.py

Verifica:
- Integridad referencial
- Consistencia de datos
- Rangos válidos
- Detección de anomalías

La configuración de conexión se lee desde config/database.yaml
"""

import mysql.connector
from mysql.connector import Error
import sys
import os
import yaml

# Añadir directorio padre para importar config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Ruta al archivo de configuración
CONFIG_PATH = os.path.join('config', 'database.yaml')


def cargar_configuracion():
    """
    Cargar configuración de base de datos desde database.yaml
    
    Returns:
        dict: Configuración de conexión a MySQL
    """
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as file:
            config = yaml.safe_load(file)
        
        # Extraer configuración de la base de datos
        db_config = config.get('database', {})
        
        # Validar que tiene las claves necesarias
        required_keys = ['host', 'user', 'database']
        missing_keys = [key for key in required_keys if key not in db_config]
        
        if missing_keys:
            print(f"❌ Error: Faltan claves en database.yaml: {missing_keys}")
            print("   El archivo debe tener: host, user, password, database, port")
            return None
        
        # Configurar valores por defecto si no existen
        db_config['password'] = db_config.get('password', '')
        db_config['port'] = db_config.get('port', 3306)
        
        print(f"✅ Configuración cargada desde {CONFIG_PATH}")
        print(f"   Host: {db_config['host']}")
        print(f"   Database: {db_config['database']}")
        
        return db_config
        
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo {CONFIG_PATH}")
        print("   Asegúrate de que el archivo existe en config/database.yaml")
        print("\n   Ejemplo de contenido de database.yaml:")
        print("   database:")
        print("     host: localhost")
        print("     user: root")
        print("     password: tu_contraseña")
        print("     database: community_health")
        print("     port: 3306")
        return None
    except yaml.YAMLError as e:
        print(f"❌ Error al parsear {CONFIG_PATH}: {e}")
        return None


class TestDataQuality:
    """Clase para ejecutar pruebas de calidad de datos"""
    
    def __init__(self, config):
        self.config = config
        self.conn = None
        self.cursor = None
        self.pasadas = 0
        self.fallidas = 0
        self.resultados = []
    
    def connect(self):
        """Establecer conexión con la base de datos"""
        try:
            self.conn = mysql.connector.connect(**self.config)
            self.cursor = self.conn.cursor()
            print("✅ Conexión a base de datos establecida")
            return True
        except Error as e:
            print(f"❌ Error de conexión: {e}")
            print("\n   Verifica:")
            print("   1. MySQL está corriendo")
            print("   2. Las credenciales en config/database.yaml son correctas")
            print("   3. La base de datos 'community_health' existe")
            return False
    
    def close(self):
        """Cerrar conexión"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("\n🔌 Conexión cerrada")
    
    def ejecutar_prueba(self, nombre, query, valor_esperado=None, rango_min=None, rango_max=None, no_nulo=False):
        """
        Ejecutar una prueba SQL y registrar resultado
        
        Args:
            nombre: Nombre de la prueba
            query: Consulta SQL
            valor_esperado: Valor exacto esperado
            rango_min: Valor mínimo esperado (para rangos)
            rango_max: Valor máximo esperado (para rangos)
            no_nulo: Verificar que el resultado no sea nulo
        """
        try:
            self.cursor.execute(query)
            resultado = self.cursor.fetchone()
            valor = resultado[0] if resultado else None
            
            # Evaluar según el tipo de prueba
            if valor_esperado is not None:
                exito = (valor == valor_esperado)
            elif rango_min is not None and rango_max is not None:
                exito = (rango_min <= valor <= rango_max)
            elif no_nulo:
                exito = valor is not None
            else:
                exito = True
            
            if exito:
                self.pasadas += 1
                estado = "✅ PASÓ"
            else:
                self.fallidas += 1
                estado = "❌ FALLÓ"
            
            self.resultados.append({
                'prueba': nombre,
                'estado': estado,
                'resultado': valor,
                'esperado': valor_esperado,
                'rango': f"{rango_min}-{rango_max}" if rango_min is not None else None
            })
            
            print(f"{estado} - {nombre}")
            if not exito and valor is not None:
                print(f"     → Valor obtenido: {valor}")
            
        except Error as e:
            self.fallidas += 1
            print(f"❌ ERROR en {nombre}: {e}")
            self.resultados.append({
                'prueba': nombre,
                'estado': "❌ ERROR",
                'resultado': str(e),
                'esperado': None
            })
    
    def ejecutar_todas_pruebas(self):
        """Ejecutar todas las pruebas de calidad"""
        
        print("\n" + "="*60)
        print("🔍 EJECUTANDO PRUEBAS DE CALIDAD DE DATOS")
        print("="*60 + "\n")
        
        # ============================================
        # PRUEBA 1: Población total correcta
        # ============================================
        self.ejecutar_prueba(
            "Población total debe ser 3204",
            "SELECT SUM(total) FROM poblacion",
            valor_esperado=3204
        )
        
        # ============================================
        # PRUEBA 2: Suma de grupos dispensariales = población total
        # ============================================
        self.ejecutar_prueba(
            "Grupos dispensariales suman población total",
            "SELECT SUM(pacientes) FROM grupos_dispensariales",
            valor_esperado=3204
        )
        
        # ============================================
        # PRUEBA 3: Prevalencia de HTA entre 0 y 100
        # ============================================
        self.ejecutar_prueba(
            "Prevalencia de HTA en rango válido (0-100)",
            "SELECT prevalencia FROM enfermedades_cronicas WHERE enfermedad = 'HTA'",
            rango_min=0,
            rango_max=100
        )
        
        # ============================================
        # PRUEBA 4: No hay registros negativos en población
        # ============================================
        self.ejecutar_prueba(
            "No hay valores negativos en población",
            "SELECT MIN(masculino) FROM poblacion",
            rango_min=0,
            rango_max=10000
        )
        
        # ============================================
        # PRUEBA 5: Total de viviendas = 825
        # ============================================
        self.ejecutar_prueba(
            "Total de viviendas debe ser 825",
            "SELECT SUM(cantidad) FROM vivienda_condicion",
            valor_esperado=825
        )
        
        # ============================================
        # PRUEBA 6: Total de familias = 825
        # ============================================
        self.ejecutar_prueba(
            "Total de familias debe ser 825",
            "SELECT SUM(familias) FROM funcionamiento_familiar",
            valor_esperado=825
        )
        
        # ============================================
        # PRUEBA 7: Porcentajes de educación suman ~100
        # ============================================
        self.ejecutar_prueba(
            "Porcentajes de educación suman aproximadamente 100",
            "SELECT ROUND(SUM(porcentaje), 2) FROM educacion",
            rango_min=99.9,
            rango_max=100.1
        )
        
        # ============================================
        # PRUEBA 8: Porcentajes de ocupación suman ~100
        # ============================================
        self.ejecutar_prueba(
            "Porcentajes de ocupación suman aproximadamente 100",
            "SELECT ROUND(SUM(porcentaje), 2) FROM ocupacion",
            rango_min=99.9,
            rango_max=100.1
        )
        
        # ============================================
        # PRUEBA 9: Tasas de mortalidad positivas
        # ============================================
        self.ejecutar_prueba(
            "Casos de mortalidad son positivos",
            "SELECT MIN(total) FROM mortalidad",
            rango_min=0,
            rango_max=1000
        )
        
        # ============================================
        # PRUEBA 10: Existe al menos una enfermedad crónica
        # ============================================
        self.ejecutar_prueba(
            "Existen registros de enfermedades crónicas",
            "SELECT COUNT(*) FROM enfermedades_cronicas WHERE total > 0",
            rango_min=1,
            rango_max=100
        )
        
        # ============================================
        # PRUEBA 11: Existen factores de riesgo registrados
        # ============================================
        self.ejecutar_prueba(
            "Existen registros de factores de riesgo",
            "SELECT COUNT(*) FROM factores_riesgo WHERE total > 0",
            rango_min=1,
            rango_max=100
        )
        
        # ============================================
        # PRUEBA 12: El sedentarismo es el factor de riesgo principal
        # ============================================
        self.ejecutar_prueba(
            "Sedentarismo es el factor de riesgo con más casos",
            "SELECT factor FROM factores_riesgo ORDER BY total DESC LIMIT 1",
            valor_esperado="Sedentarismo"
        )
        
        # ============================================
        # PRUEBA 13: HTA es la enfermedad crónica más prevalente
        # ============================================
        self.ejecutar_prueba(
            "HTA es la enfermedad crónica más prevalente",
            "SELECT enfermedad FROM enfermedades_cronicas ORDER BY total DESC LIMIT 1",
            valor_esperado="HTA"
        )
        
        # ============================================
        # PRUEBA 14: No hay valores nulos en campos clave
        # ============================================
        self.ejecutar_prueba(
            "No hay valores nulos en grupo_etario",
            "SELECT COUNT(*) FROM poblacion WHERE grupo_etario IS NULL",
            valor_esperado=0
        )
        
        # ============================================
        # PRUEBA 15: Las vistas existen
        # ============================================
        self.ejecutar_prueba(
            "La vista vw_reporte_ejecutivo existe",
            "SELECT COUNT(*) FROM information_schema.views WHERE table_schema = DATABASE() AND table_name = 'vw_reporte_ejecutivo'",
            rango_min=1,
            rango_max=1
        )
        
        # ============================================
        # PRUEBA 16: Verificar que hay datos en la vista
        # ============================================
        self.ejecutar_prueba(
            "La vista vw_reporte_ejecutivo tiene datos",
            "SELECT COUNT(*) FROM vw_reporte_ejecutivo",
            rango_min=1,
            rango_max=10
        )
    
    def generar_reporte(self):
        """Generar reporte de resultados"""
        print("\n" + "="*60)
        print("📊 REPORTE DE CALIDAD DE DATOS")
        print("="*60)
        
        total_pruebas = self.pasadas + self.fallidas
        porcentaje_pase = (self.pasadas / total_pruebas) * 100 if total_pruebas > 0 else 0
        
        print(f"\n✅ Pruebas pasadas: {self.pasadas}")
        print(f"❌ Pruebas fallidas: {self.fallidas}")
        print(f"📈 Porcentaje de éxito: {porcentaje_pase:.1f}%")
        
        if self.fallidas > 0:
            print("\n🔴 PRUEBAS FALLIDAS:")
            for r in self.resultados:
                if "FALLÓ" in r['estado']:
                    print(f"   - {r['prueba']}")
                    if r['resultado'] is not None:
                        print(f"     Resultado: {r['resultado']}")
                    if r['esperado'] is not None:
                        print(f"     Esperado: {r['esperado']}")
                    if r['rango'] is not None:
                        print(f"     Rango esperado: {r['rango']}")
        
        # Determinar si la calidad es aceptable
        print("\n" + "="*60)
        if porcentaje_pase >= 90:
            print("🎉 CALIDAD DE DATOS: ACEPTABLE")
            print("   El conjunto de datos cumple con los estándares mínimos")
            return True
        elif porcentaje_pase >= 70:
            print("⚠️ CALIDAD DE DATOS: REGULAR")
            print("   Se requieren revisiones en algunas tablas")
            return False
        else:
            print("❌ CALIDAD DE DATOS: CRÍTICA")
            print("   Se requieren correcciones urgentes")
            return False


def verificar_configuracion():
    """Verificar que el archivo database.yaml existe y es válido"""
    print("\n🔍 Verificando configuración...")
    
    if not os.path.exists(CONFIG_PATH):
        print(f"❌ No se encuentra {CONFIG_PATH}")
        
        # Crear directorio config si no existe
        os.makedirs('config', exist_ok=True)
        
        print("\n📝 Creando archivo de ejemplo en config/database.yaml")
        ejemplo_config = {
            'database': {
                'host': 'localhost',
                'user': 'root',
                'password': '',
                'database': 'community_health',
                'port': 3306
            }
        }
        
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            yaml.dump(ejemplo_config, f, default_flow_style=False, allow_unicode=True)
        
        print("✅ Archivo de ejemplo creado. Por favor, actualiza la contraseña si es necesario.")
        return False
    
    return True


def main():
    """Función principal"""
    print("\n🚀 Iniciando pruebas de calidad de datos")
    print("📁 Proyecto: Community Health Dashboard")
    
    # Verificar configuración
    verificar_configuracion()
    
    # Cargar configuración desde database.yaml
    db_config = cargar_configuracion()
    
    if db_config is None:
        print("\n❌ No se pudo cargar la configuración")
        sys.exit(1)
    
    # Ejecutar pruebas
    tester = TestDataQuality(db_config)
    
    if tester.connect():
        tester.ejecutar_todas_pruebas()
        calidad_aceptable = tester.generar_reporte()
        tester.close()
        
        # Código de salida para CI/CD
        sys.exit(0 if calidad_aceptable else 1)
    else:
        print("\n❌ No se pudo conectar a la base de datos")
        print("   Verifica que MySQL esté corriendo y las credenciales en config/database.yaml")
        sys.exit(1)


if __name__ == "__main__":
    main()
