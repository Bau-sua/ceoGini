#!/usr/bin/env python3
"""
CoeGini - CLI para descargar datos del Gini y generar Excel.

Este script automatiza la descarga de datos oficiales del coeficiente de Gini
desde datos.gob.ar, normaliza los datos y genera un Excel listo para usar.

Usage:
    python CoeGini.py
"""

import sys
import time
import logging
import argparse
from pathlib import Path

from coeGini import OUTPUT_FILE
from coeGini.download import (
    download_gini_data,
    cleanup_temp_file,
    DownloadError,
    ConnectionError,
)
from coeGini.normalize import normalize_gini_data
from coeGini.excel import generate_excel


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the script."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%H:%M:%S",
    )


def main() -> int:
    """
    Main entry point for the script.

    Returns:
        0 on success, 1 on error.
    """
    parser = argparse.ArgumentParser(
        description="Descargar datos del Gini y generar Excel"
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Modo verbose (mostrar logs de debug)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=OUTPUT_FILE,
        help=f"Archivo de salida (default: {OUTPUT_FILE})",
    )
    args = parser.parse_args()

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    logger.info("=" * 50)
    logger.info("CoeGini - Iniciando...")
    logger.info("=" * 50)

    start_time = time.time()
    csv_path = None

    try:
        # Step 1: Download
        logger.info("=" * 50)
        logger.info("Paso 1: Descargando datos...")
        csv_path = download_gini_data()

        # Step 2: Normalize
        logger.info("=" * 50)
        logger.info("Paso 2: Normalizando datos...")
        df = normalize_gini_data(csv_path)

        # Step 3: Generate Excel
        logger.info("=" * 50)
        logger.info("Paso 3: Generando Excel...")
        output_path = Path.cwd() / args.output
        generate_excel(df, str(output_path))

        # Calculate elapsed time
        elapsed_time = time.time() - start_time

        logger.info("=" * 50)
        logger.info("COMPLETADO!")
        logger.info(f"Archivo generado: {output_path}")
        logger.info(f"Tiempo de ejecución: {elapsed_time:.2f} segundos")
        logger.info("=" * 50)

        # Cleanup temp file
        if csv_path:
            cleanup_temp_file(csv_path)

        # Verify performance
        if elapsed_time > 10:
            logger.warning(
                f"Advertencia: La ejecución tardó más de 10 segundos ({elapsed_time:.2f}s)"
            )

        return 0

    except ConnectionError as e:
        logger.error(f"Error de conexión: {e}")
        logger.error("Verifique su conexión a internet")
        return 1

    except DownloadError as e:
        logger.error(f"Error al descargar: {e}")
        return 1

    except FileNotFoundError as e:
        logger.error(f"Archivo no encontrado: {e}")
        return 1

    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        return 1

    finally:
        # Always cleanup temp file
        if csv_path:
            try:
                cleanup_temp_file(csv_path)
            except Exception:
                pass


if __name__ == "__main__":
    sys.exit(main())
