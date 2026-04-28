# 🏥 Community Health Dashboard - Una Comunidad del Municipio Sucre - Edo. Aragua

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)](https://www.mysql.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

## ⚠️ Nota sobre los datos

**Este es un proyecto de portafolio.** Los datos han sido anonimizados y 
modificados para proteger la confidencialidad de la institución original. 
Los nombres de lugares y personas específicas han sido reemplazados 
con fines demostrativos.

**Lo que se demuestra en este proyecto:**
- ✅ Capacidad de análisis de datos de salud pública
- ✅ Implementación de pipeline ETL completo
- ✅ Dashboard interactivo con Streamlit
- ✅ Pruebas de calidad de datos
- ✅ Documentación profesional

**Lo que NO se incluye:**
- ❌ Datos reales de instituciones específicas
- ❌ Información identificable de pacientes
- ❌ Nombres de personal de salud

## 🎯 Propósito del proyecto

Demostrar habilidades en:
- Análisis de datos epidemiológicos
- Construcción de dashboards de salud
- Implementación de base de datos MySQL
- Visualización de datos con Plotly/Matplotlib
- Documentación técnica profesional

## 📊 Hallazgos del análisis (anonimizados)

| Indicador                         | Valor | Interpretación             |
|-----------------------------------|-------|----------------------------|
| Población total                   | 3,104 | Comunidad de tamaño medio  |
| Índice de envejecimiento (Rosset) | 21    | Vejez demográfica          |
| Prevalencia de HTA                | 53.5% | Alta prioridad             |
| Sedentarismo                      | 29%   | Principal factor de riesgo |

## 🔧 Stack tecnológico demostrado

- **Base de datos:** MySQL, SQL queries optimizadas
- **Backend:** Python (Pandas, NumPy, SQLAlchemy)
- **Visualización:** Streamlit, Plotly, Matplotlib, Seaborn
- **Pruebas:** pytest, validaciones de calidad de datos
- **Documentación:** Markdown, PDF automatizado, HTML

## 📁 Estructura del proyecto (simulando entorno real)

├── sql/ # Scripts DDL, DML, consultas analíticas
├── python/ # ETL, análisis estadístico
├── dashboards/ # Streamlit interactive dashboard
├── reports/ # PDF y HTML generados automáticamente
├── tests/ # Pruebas de calidad de datos
├── docs/ # Metodología, hallazgos, recomendaciones
└── notebooks / # Jupyter notebooks (EDA y análisis exploratorio)

## 📄 Licencia
MIT

## 👤 Autor

Erlinton Eligon
GitHub: [https://github.com/erlintoneloy]
LinkedIn: [www.linkedin.com/in/erlinton-eligon-1a5ab7302]


## 🚀 Cómo ejecutar este proyecto

```bash
# Clonar
git https://github.com/erlintoneloy/community-health-dashboard.git

# Entorno virtual (Python 3.11+)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Dependencias
pip install -r requirements.txt

# Configurar MySQL local
mysql -u root -p < sql/01_create_tables.sql
mysql -u root -p < sql/02_insert_data.sql

# Ejecutar dashboard
streamlit run dashboards/streamlit_app.py


