-- =====================================================
-- COMMUNITY HEALTH DASHBOARD - 
-- Creación de Base de Datos y Tablas
-- Fecha: 2024
-- =====================================================

-- Crear base de datos
CREATE DATABASE IF NOT EXISTS community_health;
USE community_health;

-- =====================================================
-- 1. TABLA DE POBLACIÓN
-- =====================================================
DROP TABLE IF EXISTS poblacion;
CREATE TABLE poblacion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    grupo_etario VARCHAR(50) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 2. TABLA DE MORTALIDAD
-- =====================================================
DROP TABLE IF EXISTS mortalidad;
CREATE TABLE mortalidad (
    id INT AUTO_INCREMENT PRIMARY KEY,
    causa VARCHAR(100) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 3. TABLA DE ENFERMEDADES CRÓNICAS NO TRANSMISIBLES
-- =====================================================
DROP TABLE IF EXISTS enfermedades_cronicas;
CREATE TABLE enfermedades_cronicas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    enfermedad VARCHAR(100) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    prevalencia DECIMAL(5,2) DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 4. TABLA DE ENFERMEDADES TRANSMISIBLES
-- =====================================================
DROP TABLE IF EXISTS enfermedades_transmisibles;
CREATE TABLE enfermedades_transmisibles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    enfermedad VARCHAR(100) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 5. TABLA DE FACTORES DE RIESGO
-- =====================================================
DROP TABLE IF EXISTS factores_riesgo;
CREATE TABLE factores_riesgo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    factor VARCHAR(100) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    porcentaje_poblacion DECIMAL(5,2) DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 6. TABLA DE HÁBITOS TÓXICOS
-- =====================================================
DROP TABLE IF EXISTS habitos_toxicos;
CREATE TABLE habitos_toxicos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    habito VARCHAR(50) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0,
    anio YEAR DEFAULT 2023
);

-- =====================================================
-- 7. TABLA DE NIVEL EDUCACIONAL
-- =====================================================
DROP TABLE IF EXISTS educacion;
CREATE TABLE educacion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nivel VARCHAR(50) NOT NULL,
    cantidad INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 8. TABLA DE OCUPACIÓN
-- =====================================================
DROP TABLE IF EXISTS ocupacion;
CREATE TABLE ocupacion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ocupacion VARCHAR(50) NOT NULL,
    total INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 9. TABLA DE FUNCIONAMIENTO FAMILIAR (FF-SIL)
-- =====================================================
DROP TABLE IF EXISTS funcionamiento_familiar;
CREATE TABLE funcionamiento_familiar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nivel VARCHAR(50) NOT NULL,
    familias INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 10. TABLA DE TIPO DE VIVIENDA
-- =====================================================
DROP TABLE IF EXISTS vivienda_tipo;
CREATE TABLE vivienda_tipo (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tipo VARCHAR(50) NOT NULL,
    cantidad INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 11. TABLA DE CONDICIÓN DE VIVIENDA
-- =====================================================
DROP TABLE IF EXISTS vivienda_condicion;
CREATE TABLE vivienda_condicion (
    id INT AUTO_INCREMENT PRIMARY KEY,
    condicion VARCHAR(20) NOT NULL,
    cantidad INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 12. TABLA DE DISCAPACIDADES
-- =====================================================
DROP TABLE IF EXISTS discapacidades;
CREATE TABLE discapacidades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tipo VARCHAR(50) NOT NULL,
    masculino INT DEFAULT 0,
    femenino INT DEFAULT 0,
    total INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 13. TABLA DE GRUPOS DISPENSARIALES
-- =====================================================
DROP TABLE IF EXISTS grupos_dispensariales;
CREATE TABLE grupos_dispensariales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    grupo VARCHAR(20) NOT NULL,
    pacientes INT DEFAULT 0,
    porcentaje DECIMAL(5,2) DEFAULT 0
);

-- =====================================================
-- 14. TABLA DE PRIORIDADES (MÉTODO HANLON)
-- =====================================================
DROP TABLE IF EXISTS prioridades_hanlon;
CREATE TABLE prioridades_hanlon (
    id INT AUTO_INCREMENT PRIMARY KEY,
    problema VARCHAR(100) NOT NULL,
    magnitud INT DEFAULT 0,
    severidad INT DEFAULT 0,
    resolutividad DECIMAL(3,1) DEFAULT 0,
    factibilidad DECIMAL(3,1) DEFAULT 0,
    puntaje_total DECIMAL(10,2) DEFAULT 0
);

-- =====================================================
-- MENSAJE DE CONFIRMACIÓN
-- =====================================================
SELECT '✅ Base de datos y tablas creadas exitosamente' AS Mensaje;
