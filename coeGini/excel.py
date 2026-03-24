"""
Módulo de generación de Excel con los datos del Gini.
"""

import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

logger = logging.getLogger(__name__)


METODOLOGIA_TEXT = """
COEFICIENTE DE GINI - METODOLOGÍA

Definición:
El Coeficiente de Gini es un indicador de la desigualdad en la distribución del ingreso.
Toma valores comprendidos entre 0 y 1, donde 0 representa la igualdad perfecta
(todos tienen el mismo ingreso) y 1 representa la desigualdad máxima
(una persona tiene todo el ingreso).

Fuente de datos:
Los datos son publicados por el INDEC (Instituto Nacional de Estadística y Censos)
a través de la Encuesta Permanente de Hogares (EPH).

Cálculo:
El INDEC calcula el Gini utilizando los microdatos de la EPH, considerando el
ingreso per cápita familiar de las personas en los 31 aglomerados urbanos.

Frecuencia de actualización:
Trimestral

Referencias:
- INDEC: www.indec.gob.ar
- Datos Argentina: datos.gob.ar
- EPH: Encuesta Permanente de Hogares
"""


def generate_excel(df: pd.DataFrame, output_path: str) -> None:
    """
    Generate Excel with 3 sheets:
        - 'Datos Históricos'
        - 'Último Valor'
        - 'Metodología'

    Args:
        df: DataFrame with normalized Gini data.
        output_path: Path where the Excel file will be saved.
    """
    logger.info("Generando Excel...")

    # Crear workbook
    wb = Workbook()

    # Eliminar la hoja por defecto si existe
    if wb.active:
        wb.remove(wb.active)

    # Hoja 1: Datos Históricos
    _create_historical_sheet(wb, df)

    # Hoja 2: Último Valor
    _create_last_value_sheet(wb, df)

    # Hoja 3: Metodología
    _create_methodology_sheet(wb)

    # Guardar archivo
    wb.save(output_path)
    logger.info(f"Excel guardado: {output_path}")


def _create_historical_sheet(wb: Workbook, df: pd.DataFrame) -> None:
    """
    Create 'Datos Históricos' sheet.

    Args:
        wb: Workbook instance.
        df: DataFrame with Gini data.
    """
    ws = wb.create_sheet("Datos Históricos")

    # Headers
    headers = ["Fecha", "Gini", "Brecha P90/P10"]
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(
            start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
        )

    # Data
    for row_idx, (_, row) in enumerate(df.iterrows(), start=2):
        ws.cell(row=row_idx, column=1, value=row["fecha"])
        ws.cell(row=row_idx, column=2, value=row["gini"])
        ws.cell(row=row_idx, column=3, value=row.get("brecha", None))

    # Ajustar anchos de columna
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 12
    ws.column_dimensions["C"].width = 18

    # Formato de números
    for row in range(2, len(df) + 2):
        ws.cell(row=row, column=2).number_format = "0.000"
        if ws.cell(row=row, column=3).value is not None:
            ws.cell(row=row, column=3).number_format = "0.00"


def _create_last_value_sheet(wb: Workbook, df: pd.DataFrame) -> None:
    """
    Create 'Último Valor' sheet with summary.

    Args:
        wb: Workbook instance.
        df: DataFrame with Gini data.
    """
    ws = wb.create_sheet("Último Valor")

    # Obtener el último valor
    last_row = df.iloc[-1]
    last_date = last_row["fecha"]
    last_gini = last_row["gini"]
    last_brecha = last_row.get("brecha", None)

    execution_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Título
    cell = ws.cell(row=1, column=1, value="RESUMEN - ÚLTIMO VALOR")
    cell.font = Font(bold=True, size=14)

    # Datos
    row = 3
    ws.cell(row=row, column=1, value="Último período:")
    ws.cell(row=row, column=2, value=str(last_date)[:10])
    row += 1

    ws.cell(row=row, column=1, value="Coeficiente de Gini:")
    ws.cell(row=row, column=2, value=float(last_gini))
    ws.cell(row=row, column=2).number_format = "0.000"
    row += 1

    if last_brecha is not None:
        ws.cell(row=row, column=1, value="Brecha P90/P10:")
        ws.cell(row=row, column=2, value=float(last_brecha))
        ws.cell(row=row, column=2).number_format = "0.00"
        row += 1

    # Fecha de ejecución
    row += 1
    ws.cell(row=row, column=1, value="Fecha de ejecución:")
    ws.cell(row=row, column=2, value=execution_date)

    # Ajustar anchos
    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 20


def _create_methodology_sheet(wb: Workbook) -> None:
    """
    Create 'Metodología' sheet with explanation.

    Args:
        wb: Workbook instance.
    """
    ws = wb.create_sheet("Metodología")

    # Título
    cell = ws.cell(row=1, column=1, value="METODOLOGÍA")
    cell.font = Font(bold=True, size=14)

    # Contenido
    lines = METODOLOGIA_TEXT.strip().split("\n")
    for idx, line in enumerate(lines, start=3):
        ws.cell(row=idx, column=1, value=line)

    # Ajustar ancho
    ws.column_dimensions["A"].width = 80
