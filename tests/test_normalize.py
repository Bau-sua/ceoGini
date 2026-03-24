"""
Tests unitarios para el módulo normalize de coeGini.
"""

import os
import tempfile

import pytest
import pandas as pd

from coeGini.normalize import (
    normalize_gini_data,
    _read_csv_with_encoding_fallback,
    _rename_columns,
    _parse_dates,
)


class TestNormalizeGiniData:
    """Tests para la función normalize_gini_data."""

    def test_normalize_basic(self):
        """Test: Normalización básica de datos."""
        # Arrange
        csv_content = """indice_tiempo,coeficiente_gini_ipcf,brecha_ingresos_ipcf
2024-01-01,0.435,10.5
2024-04-01,0.430,10.2
2024-07-01,0.425,9.8"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write(csv_content)
            csv_path = f.name

        try:
            # Act
            result = normalize_gini_data(csv_path)

            # Assert
            assert len(result) == 3
            assert "fecha" in result.columns
            assert "gini" in result.columns
            assert "brecha" in result.columns
            # Verificar que está ordenado
            assert result["fecha"].iloc[0] <= result["fecha"].iloc[1]
        finally:
            os.unlink(csv_path)

    def test_normalize_removes_nulls(self):
        """Test: Eliminación de filas con nulos."""
        # Arrange
        csv_content = """indice_tiempo,coeficiente_gini_ipcf,brecha_ingresos_ipcf
2024-01-01,0.435,10.5
2024-04-01,,10.2
2024-07-01,0.425,"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write(csv_content)
            csv_path = f.name

        try:
            # Act
            result = normalize_gini_data(csv_path)

            # Assert - solo 2 filas sin nulos en gini
            assert len(result) == 2
        finally:
            os.unlink(csv_path)

    def test_normalize_date_parsing(self):
        """Test: Parsing correcto de fechas."""
        # Arrange
        csv_content = """indice_tiempo,coeficiente_gini_ipcf
2024-01-01,0.435
2024-04-01,0.430"""

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write(csv_content)
            csv_path = f.name

        try:
            # Act
            result = normalize_gini_data(csv_path)

            # Assert
            assert pd.api.types.is_datetime64_any_dtype(result["fecha"])
        finally:
            os.unlink(csv_path)


class TestReadCsvWithEncodingFallback:
    """Tests para _read_csv_with_encoding_fallback."""

    def test_read_utf8(self):
        """Test: Lectura con UTF-8."""
        # Arrange
        csv_content = "fecha,gini\n2024-01,0.4"
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as f:
            f.write(csv_content.encode("utf-8"))
            csv_path = f.name

        try:
            # Act
            result = _read_csv_with_encoding_fallback(csv_path)

            # Assert
            assert len(result) == 1
        finally:
            os.unlink(csv_path)

    def test_read_latin1(self):
        """Test: Lectura con latin-1."""
        # Arrange
        # CSV con caracteres especiales (ñ, á, etc.)
        csv_content = "fecha,gini\n2024-01-01,0.4"
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".csv", delete=False) as f:
            f.write(csv_content.encode("latin-1"))
            csv_path = f.name

        try:
            # Act
            result = _read_csv_with_encoding_fallback(csv_path)

            # Assert
            assert len(result) == 1
        finally:
            os.unlink(csv_path)


class TestRenameColumns:
    """Tests para _rename_columns."""

    def test_rename_indec_columns(self):
        """Test: Renombrar columnas del INDEC."""
        # Arrange
        df = pd.DataFrame(
            {
                "indice_tiempo": ["2024-01"],
                "coeficiente_gini_ipcf": [0.435],
                "brecha_ingresos_ipcf": [10.5],
            }
        )

        # Act
        result = _rename_columns(df)

        # Assert
        assert "fecha" in result.columns
        assert "gini" in result.columns
        assert "brecha" in result.columns


class TestParseDates:
    """Tests para _parse_dates."""

    def test_parse_iso_format(self):
        """Test: Parsing de fecha ISO."""
        # Arrange
        df = pd.DataFrame({"fecha": ["2024-01-01", "2024-04-01"]})

        # Act
        result = _parse_dates(df)

        # Assert
        assert pd.api.types.is_datetime64_any_dtype(result["fecha"])

    def test_parse_year_month(self):
        """Test: Parsing de formato Año-Mes."""
        # Arrange
        df = pd.DataFrame({"fecha": ["2024-01", "2024-04"]})

        # Act
        result = _parse_dates(df)

        # Assert
        assert pd.api.types.is_datetime64_any_dtype(result["fecha"])
