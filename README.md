# CoeGini

Script CLI en Python que descarga automáticamente los datos oficiales del coeficiente de Gini del INDEC (Argentina) desde datos.gob.ar, los normaliza y genera un archivo Excel listo para usar.

> **Status: COMPLETED** ✅ — June 2026

## ¿Qué hace?

CoeGini automatiza el proceso de obtener los datos del Gini:

1. **Descarga** automáticamente el CSV más reciente desde datos.gob.ar
2. **Normaliza** los datos:
   - Renombra columnas a nombres legibles
   - Convierte períodos a formato fecha
   - Elimina filas con valores nulos
   - Ordena cronológicamente
3. **Genera** un Excel (`Gini_Salida.xlsx`) con 3 hojas:
   - **Datos Históricos**: Todos los registros normalizados
   - **Último Valor**: Resumen del Gini más reciente
   - **Metodología**: Explicación del cálculo del Gini

## ¿Cómo funciona?

```
datos.gob.ar → download.py → normalize.py → excel.py → Gini_Salida.xlsx
```

### Flujo

1. **Download**: Realiza HTTP GET a la API de datos.gob.ar y guarda el CSV
2. **Normalize**: Lee el CSV con manejo de encoding (UTF-8 → latin-1 → cp1252), renombra columnas, parsea fechas, elimina nulos
3. **Excel**: Crea un Excel con pandas/openpyxl y las 3 hojas especificadas

### Fuente de datos

- **URL**: https://infra.datos.gob.ar/catalog/sspm/dataset/65/distribution/65.1/download/indicadores-distribucion-ingreso-ocupacion-principal-e-ingreso-per-capita-familiar.csv
- **Fuente**: INDEC (Instituto Nacional de Estadística y Censos)
- **Actualización**: Trimestral

## Requisitos

- Python 3.8+
- requests
- pandas
- openpyxl
- pytest (para tests)

## Instalación

```bash
# Clonar el repositorio
git clone <repo-url>
cd coeGini

# Crear entorno virtual (recomendado)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Instalar dependencias
pip install -r requirements.txt
```

## Uso

```bash
# Ejecutar el script
python CoeGini.py

# Opciones
python CoeGini.py --help

# Output verbose
python CoeGini.py -v
```

## Output

El script genera `Gini_Salida.xlsx` en el directorio actual con:

| Hoja | Contenido |
|------|-----------|
| Datos Históricos | 85+ registros con Fecha, Gini, Brecha |
| Último Valor | Gini más reciente (0.431 - 2025-07-01) |
| Metodología | Explicación del cálculo |

### Ejemplo de output

```
19:37:21 - INFO - CoeGini - Iniciando...
19:37:21 - INFO - Paso 1: Descargando datos...
19:37:21 - INFO - Paso 2: Normalizando datos...
19:37:21 - INFO - Paso 3: Generando Excel...
19:37:21 - INFO - COMPLETADO!
19:37:21 - INFO - Archivo generado: Gini_Salida.xlsx
19:37:21 - INFO - Tiempo de ejecución: 0.20 segundos
```

## Tests

```bash
# Ejecutar tests unitarios
pytest tests/ -v
```

## Notas

- **Tiempo de ejecución**: < 1 segundo (mucho menos que el límite de 10s)
- **Encoding**: El script maneja automáticamente diferentes encodings (UTF-8, latin-1, cp1252)
- **Brecha de ingresos**: No disponible para los trimestres más recientes en la fuente de datos
- **El Gini usado es el IPCF** (Ingreso Per Cápita Familiar), que es el indicador oficial del INDEC

## Estructura del proyecto

```
coeGini/
├── CoeGini.py              # Entry point CLI
├── requirements.txt        # Dependencias
├── Gini_Salida.xlsx       # Output (generado)
├── coeGini/
│   ├── __init__.py        # Package metadata
│   ├── download.py         # Descarga de datos
│   ├── normalize.py        # Normalización
│   └── excel.py           # Generación Excel
└── tests/
    ├── test_download.py   # Tests download
    └── test_normalize.py  # Tests normalización
```

## Licencia

Uso interno / Personal.
