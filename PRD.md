
# CoeGini
--- 
1. Resumen:

Crear un script que se ejecute desde terminal, busque automáticamente los datos oficiales más actuales de Argentina (INDEC), los extraiga, normalice (limpieza de fechas, eliminación de nulos, orden cronológico), “calcule”/presente el Gini (usando el valor oficial calculado por INDEC con microdatos) y entregue un Excel listo para usar o compartir.

2. Alcance: 

Solo consola + 1 archivo Excel de salida. Sin dashboards, sin gráficos, sin APIs pagas.

3. Fuente de datos: 

Excel oficial del INDEC → se actualiza trimestralmente con los datos más recientes (hasta 2025 en este momento). Es la fuente oficial argentina.
https://www.indec.gob.ar/indec/web/Institucional-Indec-BasesDeDatos -> scrapear para obtener bases de microdatos formato xls se descarga un zip. descomprimir y utilizar los datos.

4. Requisitos funcionales:

Ejecutar con python CoeGini.py
Descargar automáticamente el archivo más actual
Normalizar: renombrar columnas, convertir período a fecha legible, ordenar, eliminar filas vacías
Calcular/presentar: mostrar el último Gini + histórico completo
Salida: archivo Gini_Salida.xlsx con 3 hojas:
Datos Históricos (limpio y ordenado)
Último Valor (resumen con fecha de ejecución)
Metodología (fórmula + explicación)

Dependencias mínimas: solo requests, pandas, openpyxl (para los xlsx), Explorar si se necesitan mas paquetes.

4.1 No funcional: microdatos completos de EPH (demasiado pesado para versión simple). Usamos el Gini ya calculado por INDEC (igual que hacen todos los analistas).
4.2 Criterios de éxito: El script debe correr en < 10 segundos y generar el Excel sin intervención manual.

