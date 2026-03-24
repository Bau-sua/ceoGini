"""
Tests unitarios para el módulo download de coeGini.
"""

import os
import zipfile
import tempfile
from unittest.mock import patch, MagicMock

import pytest

from coeGini.download import (
    download_gini_data,
    _extract_csv_from_zip,
    cleanup_temp_file,
    DownloadError,
    ConnectionError,
)


class TestDownloadGiniData:
    """Tests para la función download_gini_data."""

    @patch("coeGini.download.requests.get")
    def test_download_csv_direct(self, mock_get):
        """Test: Download de CSV directo sin ZIP."""
        # Arrange
        mock_response = MagicMock()
        mock_response.headers.get.return_value = "text/csv"
        mock_response.content = b"col1,col2\nval1,val2"
        mock_get.return_value = mock_response

        # Act
        result = download_gini_data()

        # Assert
        assert result.endswith(".csv")
        assert mock_get.called

    @patch("coeGini.download.requests.get")
    def test_download_zip_file(self, mock_get):
        """Test: Download de archivo ZIP."""
        # Arrange
        # Crear un ZIP temporal con un CSV dentro
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
            with zipfile.ZipFile(tmp_zip.name, "w") as zf:
                zf.writestr("test_data.csv", "fecha,gini\n2024-01,0.4")
            zip_content = open(tmp_zip.name, "rb").read()

        mock_response = MagicMock()
        mock_response.headers.get.return_value = "application/zip"
        mock_response.content = zip_content
        mock_get.return_value = mock_response

        # Act
        result = download_gini_data()

        # Assert
        assert result.endswith(".csv")

        # Cleanup
        os.unlink(tmp_zip.name)
        if os.path.exists(result):
            os.unlink(result)

    @patch("coeGini.download.requests.get")
    def test_connection_error(self, mock_get):
        """Test: Error de conexión."""
        # Arrange
        import requests

        mock_get.side_effect = requests.exceptions.ConnectionError()

        # Act & Assert
        with pytest.raises(ConnectionError) as exc_info:
            download_gini_data()
        assert "Sin conexión a internet" in str(exc_info.value)

    @patch("coeGini.download.requests.get")
    def test_download_error(self, mock_get):
        """Test: Error general de download."""
        # Arrange
        import requests

        mock_get.side_effect = requests.exceptions.HTTPError("404 Not Found")

        # Act & Assert
        with pytest.raises(DownloadError):
            download_gini_data()


class TestExtractCsvFromZip:
    """Tests para la función _extract_csv_from_zip."""

    def test_extract_csv_from_zip(self):
        """Test: Extracción de CSV desde ZIP."""
        # Arrange
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
            with zipfile.ZipFile(tmp_zip.name, "w") as zf:
                zf.writestr("data.csv", "fecha,gini\n2024-01,0.4")
            zip_path = tmp_zip.name

        try:
            # Act
            result = _extract_csv_from_zip(zip_path, tempfile.gettempdir())

            # Assert
            assert os.path.exists(result)
            assert result.endswith(".csv")
        finally:
            # Cleanup
            if os.path.exists(result):
                os.unlink(result)
            os.unlink(zip_path)

    def test_extract_no_csv_found(self):
        """Test: Error cuando no hay CSV en el ZIP."""
        # Arrange
        with tempfile.NamedTemporaryFile(suffix=".zip", delete=False) as tmp_zip:
            with zipfile.ZipFile(tmp_zip.name, "w") as zf:
                zf.writestr("readme.txt", "some text")
            zip_path = tmp_zip.name

        try:
            # Act & Assert
            with pytest.raises(DownloadError) as exc_info:
                _extract_csv_from_zip(zip_path, tempfile.gettempdir())
            assert "No se encontró archivo CSV" in str(exc_info.value)
        finally:
            os.unlink(zip_path)


class TestCleanupTempFile:
    """Tests para la función cleanup_temp_file."""

    def test_cleanup_existing_file(self):
        """Test: Cleanup de archivo existente."""
        # Arrange
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = tmp.name

        # Act
        cleanup_temp_file(tmp_path)

        # Assert
        assert not os.path.exists(tmp_path)

    def test_cleanup_nonexistent_file(self):
        """Test: Cleanup de archivo que no existe."""
        # Should not raise exception
        cleanup_temp_file("/nonexistent/file.txt")
