"""
Script para probar conexión con MySQL
Ejecutar: python test_connection.py
"""

import mysql.connector
from mysql.connector import Error
import getpass

def test_connection():
    """Probar diferentes métodos de conexión"""
    
    print("="*50)
    print("🔌 Probando conexión con MySQL")
    print("="*50)
    
    # Método 1: Conexión sin contraseña (root sin pass)
    print("\n1️⃣ Probando conexión sin contraseña...")
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            port=3306
        )
        if conn.is_connected():
            print("   ✅ Conexión exitosa SIN contraseña")
            print(f"   📊 Versión MySQL: {conn.get_server_info()}")
            conn.close()
            return '', 'root'
    except Error as e:
        print(f"   ❌ Falló: {e}")
    
    # Método 2: Conexión con contraseña (preguntar al usuario)
    print("\n2️⃣ Probando con contraseña...")
    try:
        password = getpass.getpass("   Ingresa tu contraseña de MySQL (sin ver caracteres): ")
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password=password,
            port=3306
        )
        if conn.is_connected():
            print("   ✅ Conexión exitosa CON contraseña")
            print(f"   📊 Versión MySQL: {conn.get_server_info()}")
            conn.close()
            return password, 'root'
    except Error as e:
        print(f"   ❌ Falló: {e}")
    
    # Método 3: Usuario sin contraseña
    print("\n3️⃣ Probando con usuario 'root' y contraseña vacía...")
    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='',
            port=3306
        )
        if conn.is_connected():
            print("   ✅ Conexión exitosa")
            conn.close()
            return '', 'root'
    except Error as e:
        print(f"   ❌ Falló: {e}")
    
    print("\n❌ No se pudo conectar a MySQL")
    print("\n💡 Soluciones:")
    print("   1. Verifica que MySQL esté instalado")
    print("   2. Inicia el servicio de MySQL")
    print("   3. Si usas XAMPP/WAMP, inicia Apache y MySQL")
    print("   4. Verifica el puerto (3306 por defecto)")
    
    return None, None

def check_mysql_service():
    """Verificar si el servicio MySQL está corriendo en Windows"""
    import subprocess
    import platform
    
    if platform.system() == "Windows":
        try:
            result = subprocess.run(['sc', 'query', 'MySQL'], 
                                   capture_output=True, 
                                   text=True)
            if 'RUNNING' in result.stdout:
                print("✅ Servicio MySQL está corriendo")
                return True
            else:
                print("❌ Servicio MySQL NO está corriendo")
                print("   Inicia MySQL desde: Services.msc o XAMPP Control Panel")
                return False
        except:
            print("⚠️ No se pudo verificar el servicio")
            return False
    return True

if __name__ == "__main__":
    print("\n🔍 Verificando entorno...")
    print(f"📦 mysql-connector-python versión: {mysql.connector.__version__}")
    
    check_mysql_service()
    password, user = test_connection()
    
    if password is not None:
        print("\n" + "="*50)
        print("✅ Configuración guardada para usar en .env")
        print("="*50)
        print(f"""
Crea un archivo .env con:
DB_HOST=localhost
DB_USER={user}
DB_PASSWORD={password}
DB_NAME=community_health
DB_PORT=3306
        """)
