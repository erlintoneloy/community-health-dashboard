"""
Generador de Reporte Demográfico en HTML
Ejecutar: python reports/generate_demographic_html.py
"""

import sys
import os
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector
import yaml
import pandas as pd


def load_config(config_path='config/database.yaml'):
    """Cargar configuración desde YAML"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config.get('database', {})
    except:
        return None


def load_data_from_mysql():
    """Cargar datos desde MySQL"""
    db_config = load_config()
    if not db_config:
        return None
    
    try:
        conn = mysql.connector.connect(**db_config)
        
        dataframes = {}
        
        # Población
        df_pob = pd.read_sql("SELECT grupo_etario, masculino, femenino, total FROM poblacion", conn)
        dataframes['poblacion'] = df_pob
        
        # Enfermedades crónicas
        df_cronicas = pd.read_sql("SELECT enfermedad, total, prevalencia FROM enfermedades_cronicas", conn)
        dataframes['cronicas'] = df_cronicas
        
        # Factores de riesgo
        df_riesgos = pd.read_sql("SELECT factor, total, porcentaje_poblacion FROM factores_riesgo", conn)
        dataframes['riesgos'] = df_riesgos
        
        conn.close()
        return dataframes
        
    except Exception as e:
        print(f"Error cargando datos: {e}")
        return None


def generate_html(dataframes):
    """Generar contenido HTML del reporte"""
    
    df_pob = dataframes.get('poblacion', pd.DataFrame())
    df_cronicas = dataframes.get('cronicas', pd.DataFrame())
    df_riesgos = dataframes.get('riesgos', pd.DataFrame())
    
    # Calcular métricas
    if not df_pob.empty:
        total_pop = df_pob['total'].sum()
        total_m = df_pob['masculino'].sum()
        total_f = df_pob['femenino'].sum()
        
        menores_15 = df_pob[df_pob['grupo_etario'].str.contains('Menores|1 a 4|5 a 10|11 a 15')]['total'].sum()
        mayores_65 = df_pob[df_pob['grupo_etario'].str.contains('65|71|76|M%s')]['total'].sum()
        
        rosset = (mayores_65 / (total_pop - menores_15 - mayores_65)) * 100 if (total_pop - menores_15 - mayores_65) > 0 else 0
        
        # Tabla de población para gráfico
        poblacion_data = df_pob.to_dict('records')
    
    # Tabla de enfermedades
    enfermedades_data = df_cronicas.to_dict('records') if not df_cronicas.empty else []
    
    # Tabla de factores de riesgo
    riesgos_data = df_riesgos.to_dict('records') if not df_riesgos.empty else []
    
    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reporte Demográfico - Cagua</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f5f7fa;
            color: #333;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2E86AB 0%, #1B4965 100%);
            color: white;
            padding: 40px;
            border-radius: 15px;
            margin-bottom: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .kpi-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-left: 4px solid #2E86AB;
        }}
        
        .kpi-number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #2E86AB;
        }}
        
        .kpi-label {{
            font-size: 0.9em;
            color: #666;
            margin-top: 5px;
        }}
        
        .section {{
            background: white;
            padding: 25px;
            border-radius: 10px;
            margin-bottom: 25px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        
        .section h2 {{
            color: #1B4965;
            border-bottom: 2px solid #2E86AB;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        
        .section h3 {{
            color: #2E86AB;
            margin: 20px 0 10px 0;
        }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}
        
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        
        th {{
            background-color: #2E86AB;
            color: white;
        }}
        
        tr:hover {{
            background-color: #f5f5f5;
        }}
        
        .insight-box {{
            background-color: #e8f4f8;
            padding: 15px;
            border-left: 4px solid #00acc1;
            border-radius: 5px;
            margin: 15px 0;
        }}
        
        .warning-box {{
            background-color: #fff3e0;
            padding: 15px;
            border-left: 4px solid #ff9800;
            border-radius: 5px;
            margin: 15px 0;
        }}
        
        .footer {{
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.8em;
            border-top: 1px solid #ddd;
            margin-top: 30px;
        }}
        
        .chart-container {{
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>📊 Reporte Demográfico y de Salud</h1>
            <p>Cagua | Municipio Sucre, Estado Aragua</p>
            <p>Período: Enero - Agosto 2023 | Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>
        </div>
        
        <!-- KPI Cards -->
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-number">{total_pop:,}</div>
                <div class="kpi-label">👥 Población Total</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-number">{total_f/total_pop*100:.1f}%</div>
                <div class="kpi-label">👩 Porcentaje Mujeres</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-number">{total_m/total_pop*100:.1f}%</div>
                <div class="kpi-label">👨 Porcentaje Hombres</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-number">{rosset:.1f}</div>
                <div class="kpi-label">📊 Índice de Rosset</div>
            </div>
        </div>
        
        <!-- Gráfico de Población -->
        <div class="section">
            <h2>📈 Distribución de la Población</h2>
            <div id="populationChart" class="chart-container"></div>
        </div>
        
        <!-- Estructura Etaria -->
        <div class="section">
            <h2>👶👵 Estructura Etaria</h2>
            <div class="kpi-grid">
                <div class="kpi-card">
                    <div class="kpi-number">{menores_15:,}</div>
                    <div class="kpi-label">Menores de 15 años</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-number">{total_pop - menores_15 - mayores_65:,}</div>
                    <div class="kpi-label">Adultos (15-64 años)</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-number">{mayores_65:,}</div>
                    <div class="kpi-label">Adultos Mayores (65+)</div>
                </div>
            </div>
            
            <div class="insight-box">
                <strong>📊 Indicador de Envejecimiento:</strong> El Índice de Rosset de {rosset:.1f} indica 
                {'<strong>vejez demográfica</strong>' if rosset > 15 else 'población joven'}. 
                Esto implica mayor demanda de servicios de salud para adultos mayores.
            </div>
        </div>
        
        <!-- Enfermedades Crónicas -->
        <div class="section">
            <h2>🩺 Enfermedades Crónicas</h2>
            <div id="morbidityChart" class="chart-container"></div>
            <table>
                <thead>
                    <tr>
                        <th>Enfermedad</th>
                        <th>Casos</th>
                        <th>Prevalencia</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join([f'<tr><td>{e["enfermedad"]}</td><td>{e["total"]}</td><td>{e["prevalencia"]}%</td></tr>' for e in enfermedades_data])}
                </tbody>
            </table>
        </div>
        
        <!-- Factores de Riesgo -->
        <div class="section">
            <h2>⚠️ Factores de Riesgo Modificables</h2>
            <div id="riskChart" class="chart-container"></div>
            <table>
                <thead>
                    <tr>
                        <th>Factor de Riesgo</th>
                        <th>Personas Afectadas</th>
                        <th>% de la Población</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join([f'<tr><td>{r["factor"]}</td><td>{r["total"]}</td><td>{r["porcentaje_poblacion"]}%</td></tr>' for r in riesgos_data])}
                </tbody>
            </table>
            
            <div class="warning-box">
                <strong>⚠️ Alerta:</strong> El sedentarismo afecta al {riesgos_data[0]["porcentaje_poblacion"] if riesgos_data else "29"}% de la población. 
                Se recomienda implementar un programa de actividad física comunitaria.
            </div>
        </div>
        
        <!-- Conclusiones -->
        <div class="section">
            <h2>📌 Conclusiones</h2>
            <ul style="margin-left: 20px;">
                <li>La comunidad presenta un perfil de <strong>envejecimiento poblacional</strong> (Índice Rosset = {rosset:.1f})</li>
                <li>La <strong>Hipertensión Arterial</strong> es el principal problema de salud con una prevalencia del {enfermedades_data[0]["prevalencia"] if enfermedades_data else "53.5"}%</li>
                <li>El <strong>sedentarismo</strong> afecta al {riesgos_data[0]["porcentaje_poblacion"] if riesgos_data else "29"}% de la población - principal factor de riesgo modificable</li>
                <li>Se requiere fortalecer los programas de <strong>promoción de salud</strong> y <strong>prevención de enfermedades</strong></li>
            </ul>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p>Documento generado por el equipo de salud de Cagua</p>
            <p>Reporte Demográfico y de Salud - Cagua | {datetime.now().year}</p>
        </div>
    </div>
    
    <script>
        // Gráfico de población
        const poblacionData = {poblacion_data_json};
        
        const fig1 = {{
            data: [
                {{
                    y: poblacionData.map(d => d.grupo_etario),
                    x: poblacionData.map(d => d.masculino),
                    name: 'Masculino',
                    type: 'bar',
                    orientation: 'h',
                    marker: {{ color: '#3498db' }}
                }},
                {{
                    y: poblacionData.map(d => d.grupo_etario),
                    x: poblacionData.map(d => -d.femenino),
                    name: 'Femenino',
                    type: 'bar',
                    orientation: 'h',
                    marker: {{ color: '#e74c3c' }}
                }}
            ],
            layout: {{
                title: 'Pirámide Poblacional',
                barmode: 'relative',
                height: 600,
                template: 'plotly_white'
            }}
        }};
        
        Plotly.newPlot('populationChart', fig1.data, fig1.layout);
        
        // Gráfico de morbilidad
        const enfermedadesData = {enfermedades_data_json};
        
        const fig2 = {{
            data: [
                {{
                    y: enfermedadesData.slice(0,5).map(d => d.enfermedad),
                    x: enfermedadesData.slice(0,5).map(d => d.total),
                    type: 'bar',
                    orientation: 'h',
                    marker: {{ color: '#e74c3c' }},
                    text: enfermedadesData.slice(0,5).map(d => d.total),
                    textposition: 'outside'
                }}
            ],
            layout: {{
                title: 'Top 5 Enfermedades Crónicas',
                height: 400,
                template: 'plotly_white'
            }}
        }};
        
        Plotly.newPlot('morbidityChart', fig2.data, fig2.layout);
        
        // Gráfico de factores de riesgo
        const riesgosData = {riesgos_data_json};
        
        const fig3 = {{
            data: [
                {{
                    y: riesgosData.map(d => d.factor),
                    x: riesgosData.map(d => d.total),
                    type: 'bar',
                    orientation: 'h',
                    marker: {{ color: '#f39c12' }},
                    text: riesgosData.map(d => d.total),
                    textposition: 'outside'
                }}
            ],
            layout: {{
                title: 'Factores de Riesgo Modificables',
                height: 400,
                template: 'plotly_white'
            }}
        }};
        
        Plotly.newPlot('riskChart', fig3.data, fig3.layout);
    </script>
</body>
</html>'''
    
    return html


def main():
    """Función principal"""
    print("🚀 Generando Reporte Demográfico en HTML...")
    
    # Cargar datos
    dataframes = load_data_from_mysql()
    
    if dataframes is None:
        print("❌ No se pudieron cargar los datos")
        return
    
    df_pob = dataframes.get('poblacion', pd.DataFrame())
    
    # Preparar datos para JSON
    poblacion_data = df_pob.to_dict('records') if not df_pob.empty else []
    
    # Limpiar textos para JSON
    for item in poblacion_data:
        if 'grupo_etario' in item:
            item['grupo_etario'] = item['grupo_etario'].replace('a├▒os', 'años')
            item['grupo_etario'] = item['grupo_etario'].replace('a├▒o', 'año')
    
    # Crear variables globales para el template
    import json
    global poblacion_data_json, enfermedades_data_json, riesgos_data_json
    poblacion_data_json = json.dumps(poblacion_data, ensure_ascii=False)
    enfermedades_data_json = json.dumps(dataframes.get('cronicas', pd.DataFrame()).to_dict('records'), ensure_ascii=False)
    riesgos_data_json = json.dumps(dataframes.get('riesgos', pd.DataFrame()).to_dict('records'), ensure_ascii=False)
    
    # Generar HTML
    html_content = generate_html(dataframes)
    
    # Guardar archivo
    output_path = 'reports/demographic_analysis.html'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ HTML generado: {output_path}")


if __name__ == "__main__":
    main()
