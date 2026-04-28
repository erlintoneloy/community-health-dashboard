# Notas de Calidad de Datos

## Discrepancias identificadas

### 1. Población total
- **Informe original:** 3,204 habitantes
- **Datos digitalizados:** 3,104 habitantes
- **Diferencia:** 100 habitantes
- **Razón probable:** Faltan algunos grupos etarios en la tabla `poblacion` 
  (posiblemente '46-50', '51-55', '56-59', etc.)
- **Acción:** Se documenta la discrepancia. Los análisis se basan en 
  los datos disponibles (3,104 habitantes), aproximadamente el 97% 
  de la población reportada.

### 2. Total de familias
- **Informe original:** 825 familias
- **Datos digitalizados:** 826 familias
- **Diferencia:** +1 familia
- **Razón probable:** Posible duplicado o error de tipeo en fuente original
- **Acción:** Se mantiene el valor digitalizado (826) documentando 
  la diferencia con el informe original.

### 3. Porcentajes de educación
- **Suma esperada:** 100%
- **Suma actual:** 100.2%
- **Diferencia:** +0.2%
- **Razón probable:** Error de redondeo aritmético en el informe original
- **Acción:** Los porcentajes se mantienen según el informe original.
  Para análisis que requieran suma exacta, se normaliza el último valor.

## Conclusión
Las discrepancias son mínimas (menos del 3% de diferencia) y no afectan 
significativamente las conclusiones del análisis. Se recomienda para 
futuras recolecciones de datos estandarizar el proceso de digitalización.
