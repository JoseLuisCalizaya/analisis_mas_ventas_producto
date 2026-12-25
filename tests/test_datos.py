"""Pruebas de carga, normalización, validación y limpieza de datos."""

from __future__ import annotations

import pandas as pd
import pytest

from analisis_amazon import config
from analisis_amazon.datos import cargar_datos, limpiar_salidas, validar_datos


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
    assert datos["autor"].nunique() == 246


def test_normalizacion_de_autores_y_titulo(datos):
    autores = set(datos["autor"])
    assert "J.K. Rowling" in autores
    assert "J. K. Rowling" not in autores
    assert "George R. R. Martin" in autores
    assert "George R.R. Martin" not in autores
    assert (datos["autor"] == "J.K. Rowling").sum() == 8
    titulo = datos.loc[datos["titulo"].str.contains("Marlon Bundo"), "titulo"].iloc[0]
    assert "Children’s Book" in titulo
    assert "\x92" not in titulo


def test_validar_datos_rechaza_valores_invalidos(datos):
    invalido = datos.copy()
    invalido.loc[0, "valoracion"] = 6.0
    with pytest.raises(ValueError, match="valoracion"):
        validar_datos(invalido)

    invalido = datos.copy()
    invalido.loc[0, "precio"] = -1
    with pytest.raises(ValueError, match="precio negativo"):
        validar_datos(invalido)

    invalido = datos.copy()
    invalido.loc[0, "resenas"] = 0
    with pytest.raises(ValueError, match="resenas"):
        validar_datos(invalido)

    invalido = datos.copy()
    invalido.loc[0, "genero"] = "Otro"
    with pytest.raises(ValueError, match="géneros"):
        validar_datos(invalido)

    invalido = datos.copy()
    invalido.loc[0, "anio"] = 2020
    with pytest.raises(ValueError, match="anio"):
        validar_datos(invalido)

    invalido = datos.copy()
    invalido.loc[0, "valoracion"] = float("nan")
    with pytest.raises(ValueError, match="nulos"):
        validar_datos(invalido)


def test_cargar_datos_valida_csv_invalido(tmp_path):
    ruta = tmp_path / "invalido.csv"
    pd.DataFrame(
        [
            {
                "Name": "Libro",
                "Author": "Autor",
                "User Rating": 6.0,
                "Reviews": 10,
                "Price": 5,
                "Year": 2019,
                "Genre": "Fiction",
            }
        ]
    ).to_csv(ruta, index=False)
    with pytest.raises(ValueError, match="valoracion"):
        cargar_datos(ruta)


def test_cargar_datos_rechaza_nulos_en_texto(tmp_path):
    ruta = tmp_path / "nulo.csv"
    pd.DataFrame(
        [
            {
                "Name": "Libro",
                "Author": None,
                "User Rating": 4.5,
                "Reviews": 10,
                "Price": 5,
                "Year": 2019,
                "Genre": "Fiction",
            }
        ]
    ).to_csv(ruta, index=False)
    with pytest.raises(ValueError, match="nulos.*autor"):
        cargar_datos(ruta)


def test_cargar_datos_archivo_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="No se encontró el archivo"):
        cargar_datos(tmp_path / "no_existe.csv")


def test_cargar_datos_columnas_faltantes(tmp_path):
    ruta = tmp_path / "incompleto.csv"
    pd.DataFrame([{"Name": "Libro", "Author": "Autor"}]).to_csv(ruta, index=False)
    with pytest.raises(ValueError, match="Faltan columnas"):
        cargar_datos(ruta)


def test_limpiar_salidas_elimina_archivos_huerfanos(tmp_path, monkeypatch):
    tablas = tmp_path / "tablas"
    graficos = tmp_path / "graficos"
    tablas.mkdir()
    graficos.mkdir()
    (tablas / "huerfano.csv").write_text("dato", encoding="utf-8")
    (graficos / "huerfano.png").write_bytes(b"png")
    monkeypatch.setattr(config, "TABLES_DIR", tablas)
    monkeypatch.setattr(config, "FIGURES_DIR", graficos)
    limpiar_salidas()
    assert not tablas.exists()
    assert not graficos.exists()
