"""
Módulo de descarga de datos del Gini desde datos.gob.ar
"""

import os
import tempfile
import zipfile
import logging
from pathlib import Path

import requests

from coeGini import GINI_DATA_URL

logger = logging.getLogger(__name__)


class DownloadError(Exception):
    """Error específico para fallos en la descarga."""

    pass


class ConnectionError(Exception):
    """Error para problemas de conexión."""

    pass


def download_gini_data() -> str:
    """
    Download latest Gini data from datos.gob.ar.

    Returns:
        Path to downloaded CSV file.

    Raises:
        ConnectionError: If there's no internet connection.
        DownloadError: If the download fails.
    """
    logger.info("Descargando datos del Gini...")

    try:
        response = requests.get(GINI_DATA_URL, timeout=30)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise ConnectionError("Sin conexión a internet")
    except requests.exceptions.RequestException as e:
        raise DownloadError(f"Error al descargar: {e}")

    # Determinar el directorio temporal
    temp_dir = tempfile.gettempdir()

    # Determinar la extensión del archivo
    content_type = response.headers.get("Content-Type", "")
    if "zip" in content_type.lower() or GINI_DATA_URL.endswith(".zip"):
        # Es un ZIP, guardar y extraer
        zip_path = os.path.join(temp_dir, "gini_data.zip")
        with open(zip_path, "wb") as f:
            f.write(response.content)

        # Extraer el ZIP
        csv_path = _extract_csv_from_zip(zip_path, temp_dir)
        os.remove(zip_path)  # Limpiar ZIP temporal
    else:
        # Es directo (CSV)
        csv_path = os.path.join(temp_dir, "gini_data.csv")
        with open(csv_path, "wb") as f:
            f.write(response.content)

    logger.info(f"Datos descargados: {csv_path}")
    return csv_path


def _extract_csv_from_zip(zip_path: str, extract_dir: str) -> str:
    """
    Extract CSV file from ZIP archive.

    Args:
        zip_path: Path to the ZIP file.
        extract_dir: Directory to extract to.

    Returns:
        Path to the extracted CSV file.

    Raises:
        DownloadError: If no CSV/XLS file is found in the ZIP.
    """
    with zipfile.ZipFile(zip_path, "r") as zf:
        # Buscar archivos CSV o XLS
        file_names = zf.namelist()
        csv_files = [f for f in file_names if f.endswith(".csv")]
        xls_files = [f for f in file_names if f.endswith((".xls", ".xlsx"))]

        files_to_extract = csv_files or xls_files

        if not files_to_extract:
            raise DownloadError("No se encontró archivo CSV o XLS en el ZIP")

        # Extraer el primer archivo encontrado
        file_to_extract = files_to_extract[0]
        zf.extract(file_to_extract, extract_dir)

        return os.path.join(extract_dir, file_to_extract)


def cleanup_temp_file(file_path: str) -> None:
    """
    Elimina un archivo temporal.

    Args:
        file_path: Path to the file to delete.
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.debug(f"Archivo temporal eliminado: {file_path}")
    except Exception as e:
        logger.warning(f"No se pudo eliminar archivo temporal: {e}")
