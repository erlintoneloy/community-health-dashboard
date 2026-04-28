-- =====================================================
-- COMMUNITY HEALTH DASHBOARD - 
-- Vistas Materializadas para Reportes Rápidos
-- Fecha: 2024
-- =====================================================

USE community_health;

-- =====================================================
-- VISTA 1: Reporte Ejecutivo General
-- =====================================================
DROP VIEW IF EXISTS vw_reporte_ejecutivo;
CREATE VIEW vw_reporte_ejecutivo AS
SELECT 
    (SELECT SUM(total) FROM poblacion) AS poblacion_total,
    (SELECT SUM(total) FROM mortalidad) AS total_muertes,
    ROUND((SELECT SUM(total) FROM mortalidad) * 1000.0 / (SELECT SUM(total) FROM poblacion), 2) AS tasa_mortalidad,
    (SELECT prevalencia FROM enfermedades_cronicas WHERE enfermedad = 'HTA') AS prevalencia_hta,
    (SELECT SUM(total) FROM factores_riesgo) AS total_riesgos,
    (SELECT ROUND(SUM(CASE WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN familias ELSE 0 END) * 100.0 / SUM(familias), 2) FROM funcionamiento_familiar) AS pct_hogares_funcionales,
    (SELECT ROUND(100 - (SELECT porcentaje FROM educacion WHERE nivel = 'Analfabeta'), 2)) AS tasa_alfabetismo;

-- =====================================================
-- VISTA 2: Top Enfermedades (Crónicas + Transmisibles)
-- =====================================================
DROP VIEW IF EXISTS vw_top_enfermedades;
CREATE VIEW vw_top_enfermedades AS
SELECT 
    enfermedad AS nombre,
    total AS casos,
    'Crónica' AS tipo,
    prevalencia AS tasa
FROM enfermedades_cronicas
UNION ALL
SELECT 
    enfermedad,
    total,
    'Transmisible',
    porcentaje
FROM enfermedades_transmisibles
ORDER BY casos DESC
LIMIT 10;

-- =====================================================
-- VISTA 3: Resumen de Factores de Riesgo
-- =====================================================
DROP VIEW IF EXISTS vw_resumen_riesgos;
CREATE VIEW vw_resumen_riesgos AS
SELECT 
    factor,
    total,
    porcentaje_poblacion,
    CASE 
        WHEN total > 200 THEN 'Crítico'
        WHEN total BETWEEN 100 AND 200 THEN 'Alto'
        WHEN total BETWEEN 50 AND 99 THEN 'Moderado'
        ELSE 'Bajo'
    END AS nivel_prioridad
FROM factores_riesgo
ORDER BY total DESC;

-- =====================================================
-- VISTA 4: Perfil Demográfico por Grupos de Edad
-- =====================================================
DROP VIEW IF EXISTS vw_perfil_demografico;
CREATE VIEW vw_perfil_demografico AS
SELECT 
    CASE 
        WHEN grupo_etario IN ('Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años') THEN '0-15 años'
        WHEN grupo_etario IN ('16 a 20 años', '21 a 25 años', '26 a 30 años', '31 a 35 años', '36 a 40 años', '41 a 45 años', '46 a 50 años', '51 a 55 años', '56 a 59 años') THEN '16-59 años'
        ELSE '60 años y más'
    END AS grupo_grande,
    SUM(masculino) AS hombres,
    SUM(femenino) AS mujeres,
    SUM(total) AS total,
    ROUND(SUM(total) * 100.0 / (SELECT SUM(total) FROM poblacion), 2) AS porcentaje
FROM poblacion
GROUP BY 
    CASE 
        WHEN grupo_etario IN ('Menores de 1 año', '1 a 4 años', '5 a 10 años', '11 a 15 años') THEN '0-15 años'
        WHEN grupo_etario IN ('16 a 20 años', '21 a 25 años', '26 a 30 años', '31 a 35 años', '36 a 40 años', '41 a 45 años', '46 a 50 años', '51 a 55 años', '56 a 59 años') THEN '16-59 años'
        ELSE '60 años y más'
    END;

-- =====================================================
-- VISTA 5: Indicadores de Salud Priorizados (Hanlon)
-- =====================================================
DROP VIEW IF EXISTS vw_prioridades_salud;
CREATE VIEW vw_prioridades_salud AS
SELECT 
    problema,
    puntaje_total,
    RANK() OVER (ORDER BY puntaje_total DESC) AS prioridad,
    CASE 
        WHEN puntaje_total >= 10 THEN 'Intervención inmediata'
        WHEN puntaje_total BETWEEN 5 AND 9 THEN 'Intervención programada'
        ELSE 'Monitoreo'
    END AS nivel_urgencia
FROM prioridades_hanlon
ORDER BY puntaje_total DESC;

-- =====================================================
-- VISTA 6: Condiciones de Vida
-- =====================================================
DROP VIEW IF EXISTS vw_condiciones_vida;
CREATE VIEW vw_condiciones_vida AS
SELECT 
    'Viviendas en buen estado' AS indicador,
    (SELECT porcentaje FROM vivienda_condicion WHERE condicion = 'Buena') AS porcentaje
UNION ALL
SELECT 
    'Viviendas tipo mampostería',
    (SELECT porcentaje FROM vivienda_tipo WHERE tipo = 'Mampostería y placa')
UNION ALL
SELECT 
    'Hogares funcionales',
    (SELECT porcentaje FROM funcionamiento_familiar WHERE nivel = 'Funcional')
UNION ALL
SELECT 
    'Población con educación secundaria o superior',
    (SELECT SUM(porcentaje) FROM educacion WHERE nivel IN ('Secundaria terminada', 'TSU', 'Universitario'));

-- =====================================================
-- VISTA 7: Resumen de Morbilidad por Sexo
-- =====================================================
DROP VIEW IF EXISTS vw_morbilidad_sexo;
CREATE VIEW vw_morbilidad_sexo AS
SELECT 
    'Crónicas' AS tipo,
    SUM(masculino) AS total_hombres,
    SUM(femenino) AS total_mujeres,
    ROUND(SUM(masculino) * 100.0 / (SUM(masculino) + SUM(femenino)), 2) AS pct_hombres,
    ROUND(SUM(femenino) * 100.0 / (SUM(masculino) + SUM(femenino)), 2) AS pct_mujeres
FROM enfermedades_cronicas
UNION ALL
SELECT 
    'Transmisibles',
    SUM(masculino),
    SUM(femenino),
    ROUND(SUM(masculino) * 100.0 / (SUM(masculino) + SUM(femenino)), 2),
    ROUND(SUM(femenino) * 100.0 / (SUM(masculino) + SUM(femenino)), 2)
FROM enfermedades_transmisibles;

-- =====================================================
-- VISTA 8: Dashboard Rápido para Streamlit
-- =====================================================
DROP VIEW IF EXISTS vw_dashboard_rapido;
CREATE VIEW vw_dashboard_rapido AS
SELECT 
    'poblacion_total' AS clave,
    CAST(SUM(total) AS CHAR) AS valor
FROM poblacion
UNION ALL
SELECT 
    'tasa_mortalidad',
    CAST(ROUND((SELECT SUM(total) FROM mortalidad) * 1000.0 / (SELECT SUM(total) FROM poblacion), 2) AS CHAR)
UNION ALL
SELECT 
    'prevalencia_hta',
    CAST((SELECT prevalencia FROM enfermedades_cronicas WHERE enfermedad = 'HTA') AS CHAR)
UNION ALL
SELECT 
    'total_riesgos',
    CAST((SELECT SUM(total) FROM factores_riesgo) AS CHAR)
UNION ALL
SELECT 
    'hogares_funcionales',
    CAST((SELECT ROUND(SUM(CASE WHEN nivel IN ('Funcional', 'Moderadamente funcional') THEN familias ELSE 0 END) * 100.0 / SUM(familias), 2) FROM funcionamiento_familiar) AS CHAR)
UNION ALL
SELECT 
    'alfabetismo',
    CAST(ROUND(100 - (SELECT porcentaje FROM educacion WHERE nivel = 'Analfabeta'), 2) AS CHAR)
UNION ALL
SELECT 
    'prioridad_uno',
    (SELECT problema FROM prioridades_hanlon ORDER BY puntaje_total DESC LIMIT 1);

-- =====================================================
-- MOSTRAR VISTAS CREADAS
-- =====================================================
SELECT '✅ Vistas creadas exitosamente:' AS Mensaje;
SHOW FULL TABLES WHERE Table_type = 'VIEW';

-- =====================================================
-- EJEMPLO DE CONSULTA RÁPIDA CON VISTAS
-- =====================================================
-- SELECT * FROM vw_reporte_ejecutivo;
-- SELECT * FROM vw_top_enfermedades;
-- SELECT * FROM vw_prioridades_salud;
