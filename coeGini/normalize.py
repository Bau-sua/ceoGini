"""
Módulo de normalización de datos del Gini.
"""

import logging
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


def normalize_gini_data(csv_path: str) -> pd.DataFrame:
    """
    Load and normalize Gini data from CSV.

    Args:
        csv_path: Path to the CSV file.

    Returns:
        Cleaned DataFrame with columns:
            - fecha: datetime
            - gini: float
            - brecha: float (optional)
    """
    logger.info("Normalizando datos...")

    # Intentar múltiples encodings
    df = _read_csv_with_encoding_fallback(csv_path)

    # Renombrar columnas a nombres legibles
    df = _rename_columns(df)

    # Convertir períodos a formato fecha
    df = _parse_dates(df)

    # Ordenar por fecha
    df = df.sort_values("fecha", ascending=True)

    # Eliminar filas con valores nulos
    original_count = len(df)
    df = df.dropna(subset=["fecha", "gini"])
    removed_count = original_count - len(df)

    if removed_count > 0:
        logger.info(f"Filas eliminadas por valores nulos: {removed_count}")

    logger.info(f"Datos normalizados: {len(df)} registros")
    return df


def _read_csv_with_encoding_fallback(csv_path: str) -> pd.DataFrame:
    """
    Try to read CSV with multiple encodings.

    Args:
        csv_path: Path to the CSV file.

    Returns:
        DataFrame with the data.

    Raises:
        Exception: If all encoding attempts fail.
    """
    encodings = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]

    for encoding in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=encoding)
            logger.debug(f"CSV leído con encoding: {encoding}")
            return df
        except UnicodeDecodeError:
            continue
        except Exception as e:
            # Other errors (like file not found) should be raised
            if "encoding" not in str(e).lower():
                raise

    raise Exception("No se pudo leer el archivo CSV con ningún encoding conocido")


def _rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Rename columns to human-readable names.

    Args:
        df: DataFrame with original column names.

    Returns:
        DataFrame with renamed columns.
    """
    # Mapeo de columnas del INDEC (datos.gob.ar)
    column_mappings = {
        "indice_tiempo": "fecha",
        "tiempo": "fecha",
        "periodo": "fecha",
        "fecha": "fecha",
        # Gini IPCC = Ingreso Per Cápita Familiar (el oficial)
        "coeficiente_gini_ipcf": "gini",
        # Gini IOP = Ingreso de Ocupación Principal
        "coeficiente_gini_iop": "gini_iop",
        # Brecha IPCC
        "brecha_ingresos_ipcf": "brecha",
        # Brecha IOP
        "brecha_ingresos_iop": "brecha_iop",
    }

    # Aplicar mapeo (case-insensitive)
    df.columns = df.columns.str.strip()
    df = df.rename(columns=column_mappings)

    logger.debug(f"Columnas detectadas: {list(df.columns)}")
    return df


def _parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse date column to datetime format.

    Args:
        df: DataFrame with 'fecha' column.

    Returns:
        DataFrame with 'fecha' as datetime.
    """
    if "fecha" not in df.columns:
        logger.warning("No se encontró columna 'fecha'")
        return df

    # Intentar múltiples formatos de fecha
    date_formats = [
        "%Y-%m-%d",  # 2024-01-01
        "%Y/%m/%d",  # 2024/01/01
        "%Y%m",  # 202401
        "%Y-%m",  # 2024-01
        "%m/%Y",  # 01/2024
        "%d/%m/%Y",  # 01/01/2024
    ]

    fecha_series = df["fecha"].astype(str)

    for fmt in date_formats:
        try:
            df["fecha"] = pd.to_datetime(fecha_series, format=fmt)
            logger.debug(f"Fechas parseadas con formato: {fmt}")
            return df
        except Exception:
            continue

    # Si ningún formato funciona, usar infer
    try:
        df["fecha"] = pd.to_datetime(fecha_series, infer_datetime_format=True)
        logger.debug("Fechas inferidas automáticamente")
    except Exception as e:
        logger.warning(f"No se pudieron parsear las fechas: {e}")

    return df
