"""
Generador de Reporte Ejecutivo en PDF
Ejecutar: python reports/generate_executive_summary.py
"""

import sys
import os
from datetime import datetime

# Añadir directorio padre
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, KeepTogether, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
import mysql.connector
import yaml
import pandas as pd

# Configuración de fuentes (opcional - comentar si no tienes las fuentes)
try:
    pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Bold', 'arialbd.ttf'))
    FUENTE_NORMAL = 'Arial'
    FUENTE_NEGRITA = 'Arial-Bold'
except:
    FUENTE_NORMAL = 'Helvetica'
    FUENTE_NEGRITA = 'Helvetica-Bold'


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
        
        # Mortalidad
        df_mortalidad = pd.read_sql("SELECT causa, total FROM mortalidad ORDER BY total DESC LIMIT 5", conn)
        dataframes['mortalidad'] = df_mortalidad
        
        # Prioridades
        df_prioridades = pd.read_sql("SELECT problema, puntaje_total FROM prioridades_hanlon ORDER BY puntaje_total DESC", conn)
        dataframes['prioridades'] = df_prioridades
        
        conn.close()
        return dataframes
        
    except Exception as e:
        print(f"Error cargando datos: {e}")
        return None


class ExecutiveSummaryPDF:
    """Clase para generar PDF de reporte ejecutivo"""
    
    def __init__(self, filename, dataframes):
        self.filename = filename
        self.data = dataframes
        self.doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        self.styles = getSampleStyleSheet()
        self._setup_styles()
        self.story = []
    
    def _setup_styles(self):
        """Configurar estilos personalizados"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#2E86AB'),
            spaceAfter=30,
            alignment=1  # Centrado
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#1B4965'),
            spaceAfter=12,
            spaceBefore=20
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2E86AB'),
            spaceAfter=10,
            spaceBefore=15
        ))
        
        self.styles.add(ParagraphStyle(
            name='MetricNumber',
            parent=self.styles['Normal'],
            fontSize=28,
            textColor=colors.HexColor('#e74c3c'),
            alignment=1,
            fontName=FUENTE_NEGRITA
        ))
        
        self.styles.add(ParagraphStyle(
            name='MetricLabel',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            alignment=1
        ))
    
    def add_header(self):
        """Agregar encabezado del reporte"""
        self.story.append(Paragraph(
            "Análisis Situacional de Salud", 
            self.styles['CustomTitle']
        ))
        self.story.append(Paragraph(
            "Cagua | Municipio Sucre, Estado Aragua", 
            self.styles['Normal']
        ))
        self.story.append(Paragraph(
            f"Período: Enero - Agosto 2023 | Fecha de emisión: {datetime.now().strftime('%d/%m/%Y')}",
            self.styles['Normal']
        ))
        self.story.append(Spacer(1, 20))
        self.story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#2E86AB')))
        self.story.append(Spacer(1, 20))
    
    def add_kpi_cards(self):
        """Agregar tarjetas KPI"""
        df_pob = self.data.get('poblacion', pd.DataFrame())
        
        if df_pob.empty:
            return
        
        total_pop = df_pob['total'].sum()
        total_m = df_pob['masculino'].sum()
        total_f = df_pob['femenino'].sum()
        
        # Tabla de 2x2 para KPI
        kpi_data = [
            ['👥 Población Total', f"{total_pop:,}"],
            ['👨 Hombres', f"{total_m:,}"],
            ['👩 Mujeres', f"{total_f:,}"],
            ['📊 % Mujeres', f"{total_f/total_pop*100:.1f}%"]
        ]
        
        kpi_table = Table(kpi_data, colWidths=[2.5*inch, 1.5*inch])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#2E86AB')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.white),
            ('BACKGROUND', (1, 0), (1, -1), colors.HexColor('#f8f9fa')),
            ('FONTNAME', (0, 0), (0, -1), FUENTE_NEGRITA),
            ('FONTNAME', (1, 0), (1, -1), FUENTE_NORMAL),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        self.story.append(kpi_table)
        self.story.append(Spacer(1, 20))
    
    def add_demographic_section(self):
        """Agregar sección demográfica"""
        self.story.append(Paragraph("1. Análisis Demográfico", self.styles['CustomHeading1']))
        
        df_pob = self.data.get('poblacion', pd.DataFrame())
        
        if not df_pob.empty:
            total_pop = df_pob['total'].sum()
            
            # Calcular grupos etarios
            menores_15 = df_pob[df_pob['grupo_etario'].str.contains('Menores|1 a 4|5 a 10|11 a 15')]['total'].sum()
            adultos = df_pob[~df_pob['grupo_etario'].str.contains('Menores|1 a 4|5 a 10|11 a 15|65|71|76|M%s')]['total'].sum()
            mayores_65 = df_pob[df_pob['grupo_etario'].str.contains('65|71|76|M%s')]['total'].sum()
            
            # Tabla de estructura etaria
            age_data = [
                ['Indicador', 'Valor', 'Porcentaje'],
                ['Menores de 15 años', f"{menores_15:,}", f"{menores_15/total_pop*100:.1f}%"],
                ['Adultos (15-64 años)', f"{adultos:,}", f"{adultos/total_pop*100:.1f}%"],
                ['Adultos Mayores (65+)', f"{mayores_65:,}", f"{mayores_65/total_pop*100:.1f}%"],
            ]
            
            age_table = Table(age_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
            age_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E86AB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            
            self.story.append(age_table)
            
            # Índice de Rosset
            rosset = (mayores_65 / adultos) * 100
            self.story.append(Spacer(1, 10))
            self.story.append(Paragraph(
                f"<b>Índice de Rosset:</b> {rosset:.1f} - {'Vejez demográfica' if rosset > 15 else 'Población joven'}",
                self.styles['Normal']
            ))
        
        self.story.append(Spacer(1, 15))
    
    def add_morbidity_section(self):
        """Agregar sección de morbilidad"""
        self.story.append(Paragraph("2. Análisis de Morbilidad", self.styles['CustomHeading1']))
        
        df_cronicas = self.data.get('cronicas', pd.DataFrame())
        
        if not df_cronicas.empty:
            # Top enfermedades
            top_data = [['Enfermedad', 'Casos', 'Prevalencia']]
            for _, row in df_cronicas.nlargest(5, 'total').iterrows():
                top_data.append([row['enfermedad'], f"{row['total']}", f"{row['prevalencia']}%"])
            
            top_table = Table(top_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
            top_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fff5f5')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            
            self.story.append(top_table)
        
        self.story.append(Spacer(1, 15))
    
    def add_risk_factors_section(self):
        """Agregar sección de factores de riesgo"""
        self.story.append(Paragraph("3. Factores de Riesgo", self.styles['CustomHeading1']))
        
        df_riesgos = self.data.get('riesgos', pd.DataFrame())
        
        if not df_riesgos.empty:
            risk_data = [['Factor de Riesgo', 'Personas Afectadas', '% Población']]
            for _, row in df_riesgos.iterrows():
                risk_data.append([row['factor'], f"{row['total']}", f"{row['porcentaje_poblacion']}%"])
            
            risk_table = Table(risk_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
            risk_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f39c12')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fff8e7')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            
            self.story.append(risk_table)
        
        self.story.append(Spacer(1, 15))
    
    def add_mortality_section(self):
        """Agregar sección de mortalidad"""
        self.story.append(Paragraph("4. Causas de Mortalidad", self.styles['CustomHeading1']))
        
        df_mortalidad = self.data.get('mortalidad', pd.DataFrame())
        
        if not df_mortalidad.empty:
            mort_data = [['Causa', 'Total']]
            for _, row in df_mortalidad.iterrows():
                mort_data.append([row['causa'], f"{row['total']}"])
            
            mort_table = Table(mort_data, colWidths=[3*inch, 1*inch])
            mort_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ]))
            
            self.story.append(mort_table)
        
        self.story.append(Spacer(1, 15))
    
    def add_priorities_section(self):
        """Agregar sección de prioridades"""
        self.story.append(Paragraph("5. Prioridades de Intervención", self.styles['CustomHeading1']))
        
        df_prioridades = self.data.get('prioridades', pd.DataFrame())
        
        if not df_prioridades.empty:
            prior_data = [['Prioridad', 'Problema', 'Puntaje Hanlon']]
            for i, (_, row) in enumerate(df_prioridades.head(5).iterrows(), 1):
                prior_data.append([str(i), row['problema'], f"{row['puntaje_total']}"])
            
            prior_table = Table(prior_data, colWidths=[1*inch, 3*inch, 1.5*inch])
            prior_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), FUENTE_NEGRITA),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fff5f5')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),
                ('ALIGN', (2, 1), (2, -1), 'CENTER'),
            ]))
            
            self.story.append(prior_table)
        
        self.story.append(Spacer(1, 15))
    
    def add_recommendations(self):
        """Agregar recomendaciones"""
        self.story.append(Paragraph("6. Recomendaciones Clave", self.styles['CustomHeading1']))
        
        recommendations = [
            "1. Implementar programa comunitario de actividad física para abordar el sedentarismo (29% de la población)",
            "2. Establecer puntos de control de presión arterial semanal para control de HTA",
            "3. Realizar talleres de nutrición y alimentación saludable",
            "4. Fortalecer el círculo de abuelos con actividades recreativas y cognitivas",
            "5. Campaña de vacunación antigripal antes de temporada de lluvias"
        ]
        
        for rec in recommendations:
            self.story.append(Paragraph(rec, self.styles['Normal']))
            self.story.append(Spacer(1, 8))
    
    def add_footer(self):
        """Agregar pie de página"""
        self.story.append(Spacer(1, 30))
        self.story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
        self.story.append(Spacer(1, 5))
        self.story.append(Paragraph(
            f"Documento generado por el equipo de salud de Cagua | Página <pageNumber> de <pageCount>",
            self.styles['Normal']
        ))
    
    def generate(self):
        """Generar el PDF completo"""
        self.add_header()
        self.add_kpi_cards()
        self.add_demographic_section()
        self.add_morbidity_section()
        self.add_risk_factors_section()
        self.add_mortality_section()
        self.add_priorities_section()
        self.add_recommendations()
        self.add_footer()
        
        self.doc.build(self.story)
        print(f"✅ PDF generado: {self.filename}")


def main():
    """Función principal"""
    print("🚀 Generando Reporte Ejecutivo en PDF...")
    
    # Cargar datos
    dataframes = load_data_from_mysql()
    
    if dataframes is None:
        print("❌ No se pudieron cargar los datos")
        print("   Verifica que MySQL esté corriendo y la configuración sea correcta")
        return
    
    # Generar PDF
    pdf = ExecutiveSummaryPDF('reports/executive_summary.pdf', dataframes)
    pdf.generate()


if __name__ == "__main__":
    main()
