"""
Generar todos los reportes automáticamente
Ejecutar: python reports/generate_all_reports.py
"""

import subprocess
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def generate_all_reports():
    """Ejecutar todos los generadores de reportes"""
    
    print("="*60)
    print("📊 GENERANDO TODOS LOS REPORTES")
    print("="*60)
    
    # Crear directorio figures si no existe
    os.makedirs('reports/figures', exist_ok=True)
    
    # 1. Generar PDF
    print("\n1. Generando PDF...")
    try:
        subprocess.run(['python', 'reports/generate_executive_summary.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"   ⚠️ Error en PDF: {e}")
        print("   (Puede requerir instalar reportlab: pip install reportlab)")
    
    # 2. Generar HTML
    print("\n2. Generando HTML...")
    try:
        subprocess.run(['python', 'reports/generate_demographic_html.py'], check=True)
    except subprocess.CalledProcessError as e:
        print(f"   ⚠️ Error en HTML: {e}")
    
    print("\n" + "="*60)
    print("✅ Reportes generados en carpeta 'reports/'")
    print("   - reports/executive_summary.pdf")
    print("   - reports/demographic_analysis.html")
    print("="*60)


if __name__ == "__main__":
    generate_all_reports()
