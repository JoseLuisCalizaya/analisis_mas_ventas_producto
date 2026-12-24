"""Pruebas de invariantes del dataset y de las salidas del análisis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest

from analisis_amazon import config
from analisis_amazon.__main__ import main
from analisis_amazon.datos import cargar_datos


@pytest.fixture(scope="module")
def datos():
    """DataFrame cargado y normalizado por el paquete."""
    return cargar_datos()


def test_dimensiones_del_dataset(datos):
    assert datos.shape == (550, 7)


def test_columnas_esperadas(datos):
    assert list(datos.columns) == [
        "titulo",
        "autor",
        "valoracion",
        "resenas",
        "precio",
        "anio",
        "genero",
    ]


def test_sin_valores_nulos(datos):
    assert int(datos.isna().sum().sum()) == 0


def test_libros_unicos(datos):
    assert datos[["titulo", "autor"]].drop_duplicates().shape[0] == 351


def test_autores_unicos(datos):
    assert datos["autor"].nunique() == 248


def test_generacion_de_artefactos(tmp_path, monkeypatch):
    """Ejecuta el flujo completo en un directorio temporal y cuenta las salidas."""
    output = tmp_path / "output"
    tablas = output / "tablas"
    graficos = output / "graficos"
    monkeypatch.setattr(config, "OUTPUT_DIR", output)
    monkeypatch.setattr(config, "TABLES_DIR", tablas)
    monkeypatch.setattr(config, "FIGURES_DIR", graficos)

    main()

    assert (output / "reporte.md").is_file()
    assert len(list(tablas.glob("*.csv"))) == 12
    assert len(list(graficos.glob("*.png"))) == 7
