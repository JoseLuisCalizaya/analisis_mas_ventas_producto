"""Fixtures compartidas por las pruebas."""

from __future__ import annotations

import pytest

from analisis_amazon.analisis import preparar_datos
from analisis_amazon.datos import cargar_datos


@pytest.fixture(scope="module")
def datos():
    """DataFrame cargado y normalizado por el paquete."""
    return cargar_datos()


@pytest.fixture(scope="module")
def preparados(datos):
    """Unidades de análisis derivadas, calculadas una sola vez."""
    return preparar_datos(datos)
