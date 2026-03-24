"""
coeGini - Script CLI para descargar datos del Gini desde INDEC y generar Excel.

Este script automatiza la descarga de datos oficiales del coeficiente de Gini
desde datos.gob.ar, normaliza los datos y genera un Excel listo para usar.
"""

__version__ = "1.0.0"
__author__ = "coeGini"
__description__ = "CLI para descargar datos del Gini y generar Excel"

# URL del dataset de datos.gob.ar
GINI_DATA_URL = "https://infra.datos.gob.ar/catalog/sspm/dataset/65/distribution/65.1/download/indicadores-distribucion-ingreso-ocupacion-principal-e-ingreso-per-capita-familiar.csv"

# Archivo de salida
OUTPUT_FILE = "Gini_Salida.xlsx"
