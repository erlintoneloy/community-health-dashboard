-- =====================================================
-- COMMUNITY HEALTH DASHBOARD - 
-- Consultas Analíticas para el Dashboard
-- Fecha: 2024
-- =====================================================

USE community_health;

-- =====================================================
-- 1. ANÁLISIS DEMOGRÁFICO
-- =====================================================

-- 1.1 Resumen poblacional general
SELECT 
    'Resumen Poblacional' AS indicador,
    SUM(masculino) AS total_hombres,
    SUM(femenino) AS total_mujeres,
    SUM(total) AS poblacion_total,
    ROUND(SUM(masculino) * 100.0 / SUM(total), 2) AS porcentaje_hombres,
    ROUND(SUM(femenino) * 100.0 / SUM(total), 2) AS porcentaje_mujeres
FROM poblacion;

-- 1.2 Índices demográficos
SELECT 
    'Índice de Masculinidad' AS indicador,
    ROUND(SUM(masculino) * 100.0 / SUM(femenino), 2) AS valor
FROM poblacion
UNION ALL
SELECT 
    'Índice de Feminidad',
    ROUND(SUM(femenino) * 100.0 / SUM(masculino), 2)
FROM poblacion
UNION ALL
SELECT 
    'Población Adulta Mayor (60+)',
    ROUND(SUM(CASE WHEN grupo_etario IN ('60 a 64 años', '65 a 69 años', '71 a 75 años', '76 a 80 años', 'Más de 80 años') THEN total ELSE 0 END) * 100.0 / SUM(total), 2)
FROM poblacion;

-- 1.3 Top 5 grupos etarios más poblados
SELECT 
    grupo_etario,
    masculino,
    femenino,
    total,
    ROUND(total * 100.0 / (SELECT SUM(total) FROM poblacion), 2) AS porcentaje_poblacion
FROM poblacion
ORDER BY total DESC
LIMIT 5;

-- 1.4 Pirámide poblacional (datos para visualización)
SELECT 
    grupo_etario,
    masculino,
    femenino,
    total,
    ROUND(masculino * 100.0 / SUM(masculino) OVER(), 2) AS pct_masculino,
    ROUND(femenino * 100.0 / SUM(femenino) OVER(), 2) AS pct_femenino
FROM poblacion
ORDER BY 
    CASE grupo_etario
        WHEN 'Menores de 1 año' THEN 1
        WHEN '1 a 4 años' THEN 2
        WHEN '5 a 10 años' THEN 3
        WHEN '11 a 15 años' THEN 4
        WHEN '16 a 20 años' THEN 5
        WHEN '21 a 25 años' THEN 6
        WHEN '26 a 30 años' THEN 7
        WHEN '31 a 35 años' THEN 8
        WHEN '36 a 40 años' THEN 9
        WHEN '41 a 45 años' THEN 10
        WHEN '46 a 50 años' THEN 11
        WHEN '51 a 55 años' THEN 12
        WHEN '56 a 59 años' THEN 13
        WHEN '60 a 64 años' THEN 14
        WHEN '65 a 69 años' THEN 15
        WHEN '71 a 75 años' THEN 16
        WHEN '76 a 80 años' THEN 17
        WHEN 'Más de 80 años' THEN 18
    END;

-- =====================================================
-- 2. ANÁLISIS DE MORTALIDAD
-- =====================================================

-- 2.1 Causas de muerte (top 5)
SELECT 
    causa,
    masculino,
    femenino,
    total,
    ROUND(total * 100.0 / (SELECT SUM(total) FROM mortalidad), 2) AS porcentaje_mortalidad
FROM mortalidad
ORDER BY total DESC
LIMIT 5;

-- 2.2 Tasa de mortalidad bruta
SELECT 
    'Tasa de Mortalidad Bruta' AS indicador,
    ROUND((SELECT SUM(total) FROM mortalidad) * 1000.0 / (SELECT SUM(total) FROM poblacion), 2) AS valor,
    '(por 1000 habitantes)' AS unidad;

-- =====================================================
-- 3. ANÁLISIS DE MORBILIDAD
-- =====================================================

-- 3.1 Prevalencia de enfermedades crónicas (ordenado)
SELECT 
    enfermedad,
    masculino,
    femenino,
    total,
    prevalencia,
    RANK() OVER (ORDER BY prevalencia DESC) AS ranking
FROM enfermedades_cronicas
ORDER BY prevalencia DESC;

-- 3.2 Enfermedades transmisibles más frecuentes
SELECT 
    enfermedad,
    total,
    porcentaje,
    RANK() OVER (ORDER BY total DESC) AS ranking
FROM enfermedades_transmisibles
ORDER BY total DESC;

-- 3.3 Comparación HTA por sexo
SELECT 
    'HTA' AS enfermedad,
    masculino,
    femenino,
    total,
    ROUND(masculino * 100.0 / total, 2) AS pct_hombres,
    ROUND(femenino * 100.0 / total, 2) AS pct_mujeres
FROM enfermedades_cronicas
WHERE enfermedad = 'HTA';

-- 3.4 Resumen de morbilidad general
SELECT 
    'Enfermedades Crónicas' AS tipo,
    COUNT(*) AS cantidad_enfermedades,
    SUM(total) AS total_casos
FROM enfermedades_cronicas
UNION ALL
SELECT 
    'Enfermedades Transmisibles',
    COUNT(*),
    SUM(total)
FROM enfermedades_transmisibles;

-- =====================================================
-- 4. FACTORES DE RIESGO Y HÁBITOS TÓXICOS
-- =====================================================

-- 4.1 Factores de riesgo modificables (top 3)
SELECT 
    factor,
    masculino,
    femenino,
    total,
    porcentaje_poblacion,
    CASE 
        WHEN factor IN ('Sedentarismo', 'Malos hábitos alimentarios', 'Obesidad') THEN 'Alta prioridad'
        WHEN factor = 'Accidentes' THEN 'Media prioridad'
        ELSE 'Baja prioridad'
    END AS nivel_intervencion
FROM factores_riesgo
ORDER BY total DESC;

-- 4.2 Hábitos tóxicos más comunes
SELECT 
    habito,
    masculino,
    femenino,
    total,
    porcentaje
FROM habitos_toxicos
WHERE total > 0
ORDER BY total DESC;

-- 4.3 Población total en riesgo
SELECT 
    'Total población con factores de riesgo' AS indicador,
    SUM(total) AS total_afectados,
    ROUND(SUM(total) * 100.0 / (SELECT SUM(total) FROM poblacion), 2) AS porcentaje_poblacion
FROM factores_riesgo;

-- =====================================================
-- 5. ANÁLISIS SOCIAL Y EDUCACIONAL
-- =====================================================

-- 5.1 Nivel educacional (excluyendo analfabetas para mejor visualización)
SELECT 
    nivel,
    cantidad,
    porcentaje,
    ROUND(cantidad * 100.0 / (SELECT SUM(cantidad) FROM educacion), 2) AS pct_del_total
FROM educacion
ORDER BY cantidad DESC;

-- 5.2 Tasa de alfabetismo
SELECT 
    'Tasa de Alfabetismo' AS indicador,
    ROUND(100 - (SELECT porcentaje FROM educacion WHERE nivel = 'Analfabeta'), 2) AS valor,
    '%' AS unidad;

-- 5.3 Ocupación predominante
SELECT 
    ocupacion,
    total,
    porcentaje
FROM ocupacion
ORDER BY total DESC;

-- =====================================================
-- 6. ANÁLISIS DE VIVIENDA Y FAMILIA
-- =====================================================

-- 6.1 Condiciones de vivienda
SELECT 
    condicion,
    cantidad,
    porcentaje
FROM vivienda_condicion
WHERE cantidad > 0;

-- 6.2 Tipo de vivienda predominante
SELECT 
    tipo,
    cantidad,
    porcentaje
FROM vivienda_tipo
WHERE cantidad > 0;

-- 6.3 Funcionamiento familiar
SELECT 
    nivel,
    familias,
    porcentaje,
    CASE 
        WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN 'Favorable'
        ELSE 'Requiere intervención'
    END AS evaluacion
FROM funcionamiento_familiar
ORDER BY familias DESC;

-- 6.4 Porcentaje de hogares funcionales vs disfuncionales
SELECT 
    'Funcionales' AS categoria,
    SUM(CASE WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN familias ELSE 0 END) AS total_familias,
    ROUND(SUM(CASE WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN familias ELSE 0 END) * 100.0 / SUM(familias), 2) AS porcentaje
FROM funcionamiento_familiar
UNION ALL
SELECT 
    'Disfuncionales',
    SUM(CASE WHEN nivel IN ('Disfuncional', 'Severamente disfuncional') THEN familias ELSE 0 END),
    ROUND(SUM(CASE WHEN nivel IN ('Disfuncional', 'Severamente disfuncional') THEN familias ELSE 0 END) * 100.0 / SUM(familias), 2)
FROM funcionamiento_familiar;

-- =====================================================
-- 7. ANÁLISIS DE DISCAPACIDADES
-- =====================================================

SELECT 
    tipo,
    masculino,
    femenino,
    total,
    porcentaje
FROM discapacidades
ORDER BY total DESC;

-- =====================================================
-- 8. ANÁLISIS DE DISPENSARIZACIÓN
-- =====================================================

SELECT 
    grupo,
    pacientes,
    porcentaje,
    CASE 
        WHEN grupo = 'Grupo II' THEN 'Sano con riesgo - Requiere promoción de salud'
        WHEN grupo = 'Grupo III' THEN 'Enfermo - Requiere tratamiento'
        WHEN grupo = 'Grupo IV' THEN 'Discapacitado - Requiere cuidados especiales'
        ELSE 'Sin datos'
    END AS interpretacion
FROM grupos_dispensariales
WHERE pacientes > 0;

-- =====================================================
-- 9. PRIORIDADES SEGÚN MÉTODO HANLON
-- =====================================================

SELECT 
    problema,
    magnitud,
    severidad,
    resolutividad,
    factibilidad,
    puntaje_total,
    RANK() OVER (ORDER BY puntaje_total DESC) AS prioridad
FROM prioridades_hanlon
ORDER BY puntaje_total DESC;

-- =====================================================
-- 10. REPORTE EJECUTIVO COMPLETO
-- =====================================================

SELECT '📊 REPORTE EJECUTIVO DE SALUD - ' AS reporte;
SELECT '==================================================' AS separador;

-- Métricas clave en una sola vista
SELECT 
    'Población total' AS metrica,
    CAST(SUM(total) AS CHAR) AS valor
FROM poblacion
UNION ALL
SELECT 
    'Total de viviendas',
    (SELECT SUM(cantidad) FROM vivienda_condicion)
UNION ALL
SELECT 
    'Total de familias',
    (SELECT SUM(familias) FROM funcionamiento_familiar)
UNION ALL
SELECT 
    'Tasa de mortalidad (x1000)',
    ROUND((SELECT SUM(total) FROM mortalidad) * 1000.0 / (SELECT SUM(total) FROM poblacion), 2)
UNION ALL
SELECT 
    'Prevalencia de HTA (%)',
    (SELECT prevalencia FROM enfermedades_cronicas WHERE enfermedad = 'HTA')
UNION ALL
SELECT 
    'Tasa de alfabetismo (%)',
    ROUND(100 - (SELECT porcentaje FROM educacion WHERE nivel = 'Analfabeta'), 2)
UNION ALL
SELECT 
    'Hogares funcionales (%)',
    (SELECT ROUND(SUM(CASE WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN familias ELSE 0 END) * 100.0 / SUM(familias), 2) FROM funcionamiento_familiar)
UNION ALL
SELECT 
    'Población con factores de riesgo (%)',
    ROUND((SELECT SUM(total) FROM factores_riesgo) * 100.0 / (SELECT SUM(total) FROM poblacion), 2);

-- =====================================================
-- MENSAJE FINAL
-- =====================================================
SELECT '✅ Consultas analíticas ejecutadas exitosamente' AS Mensaje;
