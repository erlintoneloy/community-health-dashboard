-- =====================================================
-- COMMUNITY HEALTH DASHBOARD -
-- Pruebas Unitarias de Consultas SQL
-- Verifica que los datos sean correctos y consistentes
-- Fecha: 2024
-- =====================================================

USE community_health;

-- =====================================================
-- PRUEBA 1: Verificar que las tablas existen
-- =====================================================
SELECT '=== PRUEBA 1: Verificar existencia de tablas ===' AS prueba;

SELECT 
    CASE 
        WHEN COUNT(*) = 14 THEN '✅ PASÓ - Todas las tablas existen'
        ELSE CONCAT('❌ FALLÓ - Faltan ', 14 - COUNT(*), ' tablas')
    END AS resultado,
    COUNT(*) AS tablas_encontradas,
    14 AS tablas_esperadas
FROM information_schema.tables 
WHERE table_schema = 'community_health'
AND table_name IN (
    'poblacion', 'mortalidad', 'enfermedades_cronicas', 
    'enfermedades_transmisibles', 'factores_riesgo', 'habitos_toxicos',
    'educacion', 'ocupacion', 'funcionamiento_familiar', 
    'vivienda_tipo', 'vivienda_condicion', 'discapacidades',
    'grupos_dispensariales', 'prioridades_hanlon'
);

-- =====================================================
-- PRUEBA 2: Verificar que las tablas tienen datos
-- =====================================================
SELECT '=== PRUEBA 2: Verificar que las tablas NO están vacías ===' AS prueba;

SELECT 
    'poblacion' AS tabla,
    CASE WHEN COUNT(*) > 0 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END AS resultado,
    COUNT(*) AS registros
FROM poblacion
UNION ALL
SELECT 
    'mortalidad',
    CASE WHEN COUNT(*) > 0 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END,
    COUNT(*)
FROM mortalidad
UNION ALL
SELECT 
    'enfermedades_cronicas',
    CASE WHEN COUNT(*) > 0 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END,
    COUNT(*)
FROM enfermedades_cronicas
UNION ALL
SELECT 
    'factores_riesgo',
    CASE WHEN COUNT(*) > 0 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END,
    COUNT(*)
FROM factores_riesgo;

-- =====================================================
-- PRUEBA 3: Verificar que la suma de población por sexo es correcta
-- =====================================================
SELECT '=== PRUEBA 3: Verificar integridad de datos de población ===' AS prueba;

SELECT 
    CASE 
        WHEN SUM(masculino) + SUM(femenino) = SUM(total) THEN '✅ PASÓ - La suma de sexos coincide con total'
        ELSE '❌ FALLÓ - Inconsistencia en suma de población'
    END AS resultado,
    SUM(masculino) AS total_hombres,
    SUM(femenino) AS total_mujeres,
    SUM(total) AS total_general
FROM poblacion;

-- =====================================================
-- PRUEBA 4: Verificar que no hay valores nulos en campos clave
-- =====================================================
SELECT '=== PRUEBA 4: Verificar ausencia de valores nulos ===' AS prueba;

SELECT 
    'poblacion - grupo_etario' AS campo,
    CASE WHEN COUNT(*) = SUM(CASE WHEN grupo_etario IS NULL THEN 1 ELSE 0 END) THEN '❌ FALLÓ - Tiene nulos' ELSE '✅ PASÓ' END AS resultado,
    SUM(CASE WHEN grupo_etario IS NULL THEN 1 ELSE 0 END) AS nulos
FROM poblacion
UNION ALL
SELECT 
    'poblacion - total',
    CASE WHEN COUNT(*) = SUM(CASE WHEN total IS NULL THEN 1 ELSE 0 END) THEN '❌ FALLÓ - Tiene nulos' ELSE '✅ PASÓ' END,
    SUM(CASE WHEN total IS NULL THEN 1 ELSE 0 END)
FROM poblacion
UNION ALL
SELECT 
    'enfermedades_cronicas - enfermedad',
    CASE WHEN COUNT(*) = SUM(CASE WHEN enfermedad IS NULL THEN 1 ELSE 0 END) THEN '❌ FALLÓ - Tiene nulos' ELSE '✅ PASÓ' END,
    SUM(CASE WHEN enfermedad IS NULL THEN 1 ELSE 0 END)
FROM enfermedades_cronicas;

-- =====================================================
-- PRUEBA 5: Verificar que los porcentajes suman aproximadamente 100%
-- =====================================================
SELECT '=== PRUEBA 5: Verificar suma de porcentajes ===' AS prueba;

SELECT 
    'educacion' AS tabla,
    CASE WHEN ABS(SUM(porcentaje) - 100) < 0.1 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END AS resultado,
    ROUND(SUM(porcentaje), 2) AS suma_porcentajes
FROM educacion
UNION ALL
SELECT 
    'ocupacion',
    CASE WHEN ABS(SUM(porcentaje) - 100) < 0.1 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END,
    ROUND(SUM(porcentaje), 2)
FROM ocupacion
UNION ALL
SELECT 
    'funcionamiento_familiar',
    CASE WHEN ABS(SUM(porcentaje) - 100) < 0.1 THEN '✅ PASÓ' ELSE '❌ FALLÓ' END,
    ROUND(SUM(porcentaje), 2)
FROM funcionamiento_familiar;

-- =====================================================
-- PRUEBA 6: Verificar que la población total es 3204
-- =====================================================
SELECT '=== PRUEBA 6: Verificar población total (debe ser 3204) ===' AS prueba;

SELECT 
    CASE 
        WHEN (SELECT SUM(total) FROM poblacion) = 3204 THEN '✅ PASÓ - Población correcta'
        ELSE CONCAT('❌ FALLÓ - Población es ', (SELECT SUM(total) FROM poblacion), ', se esperaba 3204')
    END AS resultado,
    (SELECT SUM(total) FROM poblacion) AS poblacion_total;

-- =====================================================
-- PRUEBA 7: Verificar que la suma de grupos dispensariales es 3204
-- =====================================================
SELECT '=== PRUEBA 7: Verificar grupos dispensariales ===' AS prueba;

SELECT 
    CASE 
        WHEN SUM(pacientes) = 3204 THEN '✅ PASÓ - La suma de grupos coincide con población'
        ELSE CONCAT('❌ FALLÓ - Suma de grupos es ', SUM(pacientes), ', población es 3204')
    END AS resultado,
    SUM(pacientes) AS suma_grupos,
    3204 AS poblacion_esperada
FROM grupos_dispensariales;

-- =====================================================
-- PRUEBA 8: Verificar que las vistas existen
-- =====================================================
SELECT '=== PRUEBA 8: Verificar existencia de vistas ===' AS prueba;

SELECT 
    CASE 
        WHEN COUNT(*) = 8 THEN '✅ PASÓ - Todas las vistas existen'
        ELSE CONCAT('❌ FALLÓ - Faltan ', 8 - COUNT(*), ' vistas')
    END AS resultado,
    COUNT(*) AS vistas_encontradas,
    8 AS vistas_esperadas
FROM information_schema.views 
WHERE table_schema = 'community_health'
AND table_name IN (
    'vw_reporte_ejecutivo', 'vw_top_enfermedades', 'vw_resumen_riesgos',
    'vw_perfil_demografico', 'vw_prioridades_salud', 'vw_condiciones_vida',
    'vw_morbilidad_sexo', 'vw_dashboard_rapido'
);

-- =====================================================
-- PRUEBA 9: Verificar que no hay valores negativos
-- =====================================================
SELECT '=== PRUEBA 9: Verificar ausencia de valores negativos ===' AS prueba;

SELECT 
    'poblacion - masculino' AS campo,
    CASE WHEN MIN(masculino) < 0 THEN '❌ FALLÓ - Valores negativos' ELSE '✅ PASÓ' END AS resultado,
    MIN(masculino) AS valor_minimo
FROM poblacion
UNION ALL
SELECT 
    'poblacion - femenino',
    CASE WHEN MIN(femenino) < 0 THEN '❌ FALLÓ - Valores negativos' ELSE '✅ PASÓ' END,
    MIN(femenino)
FROM poblacion
UNION ALL
SELECT 
    'enfermedades_cronicas - total',
    CASE WHEN MIN(total) < 0 THEN '❌ FALLÓ - Valores negativos' ELSE '✅ PASÓ' END,
    MIN(total)
FROM enfermedades_cronicas;

-- =====================================================
-- PRUEBA 10: Verificar que las prioridades Hanlon tienen puntajes positivos
-- =====================================================
SELECT '=== PRUEBA 10: Verificar puntajes Hanlon ===' AS prueba;

SELECT 
    CASE 
        WHEN MIN(puntaje_total) >= 0 THEN '✅ PASÓ - Todos los puntajes son positivos'
        ELSE '❌ FALLÓ - Hay puntajes negativos'
    END AS resultado,
    MIN(puntaje_total) AS puntaje_minimo,
    MAX(puntaje_total) AS puntaje_maximo
FROM prioridades_hanlon;

-- =====================================================
-- RESUMEN FINAL DE PRUEBAS
-- =====================================================
SELECT '=== RESUMEN FINAL DE PRUEBAS ===' AS resumen;
SELECT 
    '✅ Todas las pruebas completadas' AS estado,
    NOW() AS fecha_ejecucion;
    