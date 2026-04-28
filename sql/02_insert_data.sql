-- =====================================================
-- COMMUNITY HEALTH DASHBOARD - 
-- Inserción de datos desde el análisis situacional
-- Fuente: Documento PDF "Análisis Situacional de Salud"
-- Fecha: 2024
-- =====================================================

USE community_health;

-- =====================================================
-- 1. POBLACIÓN POR EDAD Y SEXO (Tabla página 15 del PDF)
-- =====================================================
TRUNCATE TABLE poblacion;

INSERT INTO poblacion (grupo_etario, masculino, femenino, total) VALUES
('Menores de 1 año', 3, 2, 5),
('1 a 4 años', 30, 20, 50),
('5 a 10 años', 40, 35, 75),
('11 a 15 años', 40, 50, 90),
('16 a 20 años', 68, 70, 138),
('21 a 25 años', 92, 50, 142),
('26 a 30 años', 98, 50, 148),
('31 a 35 años', 100, 80, 180),
('36 a 40 años', 140, 190, 330),
('41 a 45 años', 90, 286, 376),
('46 a 50 años', 170, 100, 270),
('51 a 55 años', 95, 50, 145),
('56 a 59 años', 100, 350, 450),
('60 a 64 años', 130, 130, 260),
('65 a 69 años', 75, 100, 175),
('71 a 75 años', 60, 40, 100),
('76 a 80 años', 80, 20, 100),
('Más de 80 años', 50, 20, 70);

-- =====================================================
-- 2. MORTALIDAD (Tabla página 18 del PDF)
-- =====================================================
TRUNCATE TABLE mortalidad;

INSERT INTO mortalidad (causa, masculino, femenino, total) VALUES
('Enfermedad coronaria', 2, 2, 4),
('Diabetes mellitus', 0, 1, 1),
('Tumores malignos', 1, 1, 2),
('Accidentes', 1, 0, 1),
('Shock séptico', 1, 0, 1),
('Paro respiratorio', 1, 2, 3),
('Covid-19 no confirmado', 0, 2, 2);

-- =====================================================
-- 3. ENFERMEDADES CRÓNICAS (Tabla página 30 del PDF)
-- =====================================================
TRUNCATE TABLE enfermedades_cronicas;

INSERT INTO enfermedades_cronicas (enfermedad, masculino, femenino, total, prevalencia) VALUES
('HTA', 235, 234, 469, 53.5),
('Asma Bronquial', 50, 56, 106, 14.6),
('Diabetes Mellitus', 40, 49, 89, 14.1),
('Hipertiroidismo', 2, 19, 21, 7.4),
('Epilepsia', 1, 2, 3, 3.6),
('Cardiopatía isquémica', 8, 9, 17, 3.0),
('ECV', 7, 5, 12, 0.5);

-- =====================================================
-- 4. ENFERMEDADES TRANSMISIBLES (Tabla página 31 del PDF)
-- =====================================================
TRUNCATE TABLE enfermedades_transmisibles;

INSERT INTO enfermedades_transmisibles (enfermedad, masculino, femenino, total, porcentaje) VALUES
('IRA', 200, 123, 323, 40.0),
('EDA', 100, 78, 178, 16.4),
('Enfermedades dermatológicas', 21, 26, 47, 8.9),
('Síndrome febril', 120, 142, 262, 10.0),
('Parasitismo intestinal', 10, 9, 19, 5.7),
('ITS', 3, 0, 3, 3.0),
('Síndrome viral', 231, 171, 402, 16.0);

-- =====================================================
-- 5. FACTORES DE RIESGO (Tabla página 29 del PDF)
-- =====================================================
TRUNCATE TABLE factores_riesgo;

INSERT INTO factores_riesgo (factor, masculino, femenino, total, porcentaje_poblacion) VALUES
('Sedentarismo', 200, 100, 300, 29.0),
('Malos hábitos alimentarios', 210, 59, 269, 8.0),
('Obesidad', 150, 40, 190, 5.0),
('Accidentes', 51, 1, 52, 2.0),
('Conducta sexual inadecuada', 15, 12, 27, 1.0);

-- =====================================================
-- 6. HÁBITOS TÓXICOS (Tabla página 28 del PDF)
-- =====================================================
TRUNCATE TABLE habitos_toxicos;

INSERT INTO habitos_toxicos (habito, masculino, femenino, total, porcentaje) VALUES
('Fumadores', 46, 30, 76, 28.4),
('Café', 99, 120, 219, 52.5),
('Alcohol', 50, 20, 70, 26.1),
('Drogas', 0, 0, 0, 0);

-- =====================================================
-- 7. NIVEL EDUCACIONAL (Tabla página 19 del PDF)
-- =====================================================
TRUNCATE TABLE educacion;

INSERT INTO educacion (nivel, cantidad, porcentaje) VALUES
('Analfabeta', 1, 0.2),
('Preescolar', 50, 9.5),
('Primaria sin terminar', 149, 11.0),
('Primaria terminada', 532, 26.0),
('Secundaria sin terminar', 591, 14.0),
('Secundaria terminada', 776, 27.6),
('TSU', 500, 5.2),
('Universitario', 600, 6.7);

-- =====================================================
-- 8. OCUPACIÓN (Tabla página 19 del PDF)
-- =====================================================
TRUNCATE TABLE ocupacion;

INSERT INTO ocupacion (ocupacion, total, porcentaje) VALUES
('Desempleados', 177, 11.0),
('Ama de casa', 565, 35.0),
('Obrero/Empleado', 403, 25.0),
('Jubilado/Pensionados', 468, 29.0);

-- =====================================================
-- 9. FUNCIONAMIENTO FAMILIAR (Tabla página 22 del PDF)
-- =====================================================
TRUNCATE TABLE funcionamiento_familiar;

INSERT INTO funcionamiento_familiar (nivel, familias, porcentaje) VALUES
('Funcional', 462, 56.0),
('Moderadamente funcional', 256, 31.0),
('Disfuncional', 83, 10.0),
('Severamente disfuncional', 25, 3.0);

-- =====================================================
-- 10. TIPO DE VIVIENDA (Tabla página 24 del PDF)
-- =====================================================
TRUNCATE TABLE vivienda_tipo;

INSERT INTO vivienda_tipo (tipo, cantidad, porcentaje) VALUES
('Mampostería y placa', 787, 80.9),
('Mampostería y teja o fibro', 38, 10.1),
('Madera y teja o fibro', 0, 0),
('Madera y otro material', 0, 0);

-- =====================================================
-- 11. CONDICIÓN DE VIVIENDA (Tabla página 25 del PDF)
-- =====================================================
TRUNCATE TABLE vivienda_condicion;

INSERT INTO vivienda_condicion (condicion, cantidad, porcentaje) VALUES
('Buena', 650, 70.9),
('Regular', 175, 29.1),
('Mala', 0, 0.0);

-- =====================================================
-- 12. DISCAPACIDADES (Tabla página 32 del PDF)
-- =====================================================
TRUNCATE TABLE discapacidades;

INSERT INTO discapacidades (tipo, masculino, femenino, total, porcentaje) VALUES
('Motoras', 2, 5, 7, 37.2),
('Sensoriales', 0, 1, 1, 1.9),
('Psíquicas', 2, 0, 2, 20.4),
('Mixtas', 4, 4, 8, 40.5);

-- =====================================================
-- 13. GRUPOS DISPENSARIALES (Tabla página 33 del PDF)
-- =====================================================
TRUNCATE TABLE grupos_dispensariales;

INSERT INTO grupos_dispensariales (grupo, pacientes, porcentaje) VALUES
('Grupo I', 0, 0),
('Grupo II', 2469, 65.4),
('Grupo III', 703, 24.6),
('Grupo IV', 32, 10.0);

-- =====================================================
-- 14. PRIORIDADES HANLON (Tabla página 41 del PDF)
-- =====================================================
TRUNCATE TABLE prioridades_hanlon;

INSERT INTO prioridades_hanlon (problema, magnitud, severidad, resolutividad, factibilidad, puntaje_total) VALUES
('HTA', 4, 7, 0.5, 1, 12.0),
('Diabetes Mellitus', 4, 6, 1, 1, 11.0),
('Malos hábitos alimentarios', 4, 7, 1, 1, 11.0),
('IRA', 4, 8, 0.5, 0.5, 13.0),
('Tabaquismo', 2, 1, 0.5, 1, 4.5),
('Alcoholismo', 2, 1, 0.5, 1, 4.5);

-- =====================================================
-- MENSAJE DE CONFIRMACIÓN
-- =====================================================
SELECT '✅ Datos insertados exitosamente' AS Mensaje;
SELECT 
    (SELECT COUNT(*) FROM poblacion) AS poblacion_registros,
    (SELECT COUNT(*) FROM enfermedades_cronicas) AS cronicas_registros,
    (SELECT COUNT(*) FROM factores_riesgo) AS riesgo_registros,
    (SELECT COUNT(*) FROM mortalidad) AS mortalidad_registros;
