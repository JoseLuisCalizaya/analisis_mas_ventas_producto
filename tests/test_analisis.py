"""Pruebas de invariantes del dataset y de las salidas del análisis."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import pytest
from scipy import stats

from analisis_amazon import config
from analisis_amazon.__main__ import main
from analisis_amazon.analisis import (
    calcular_analisis,
    calcular_resumen,
    consolidar_apariciones,
    detectar_inconsistencias_entre_anios,
    diagnostico,
    obtener_libros_unicos,
)
from analisis_amazon.datos import cargar_datos, limpiar_salidas, validar_datos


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


def test_consolidar_apariciones(datos):
    apariciones = consolidar_apariciones(datos)
    assert len(apariciones) == 547
    assert not apariciones.duplicated(subset=["titulo", "autor", "anio"]).any()
    assert list(apariciones.columns) == [
        "titulo",
        "autor",
        "valoracion",
        "resenas",
        "precio",
        "anio",
        "genero",
    ]
    fault = apariciones[
        (apariciones["titulo"] == "The Fault in Our Stars") & (apariciones["anio"] == 2014)
    ]
    assert fault["precio"].iloc[0] == 10
    assert fault["valoracion"].iloc[0] == 4.7
    assert fault["resenas"].iloc[0] == 50_482
    assert fault["genero"].iloc[0] == "Ficción"
    help_ = apariciones[
        (apariciones["titulo"] == "The Help") & (apariciones["anio"] == 2011)
    ]
    assert help_["precio"].iloc[0] == 7.5
    unbroken = apariciones[
        apariciones["titulo"].str.startswith("Unbroken") & (apariciones["anio"] == 2014)
    ]
    assert unbroken["precio"].iloc[0] == 14.5


def test_consolidar_apariciones_rechaza_inconsistencias(datos):
    for columna, valor in [
        ("valoracion", 5.0),
        ("resenas", 999),
        ("genero", "No ficción"),
    ]:
        invalido = datos.copy()
        indices = invalido[
            (invalido["titulo"] == "The Fault in Our Stars") & (invalido["anio"] == 2014)
        ].index
        invalido.loc[indices[0], columna] = valor
        with pytest.raises(ValueError, match=columna):
            consolidar_apariciones(invalido)


def test_obtener_libros_unicos(datos):
    apariciones = consolidar_apariciones(datos)
    libros = obtener_libros_unicos(apariciones)
    assert len(libros) == 351
    assert not libros.duplicated(subset=["titulo", "autor"]).any()
    assert libros["anio"].max() == 2019
    habitos = libros[libros["titulo"].str.startswith("The 7 Habits")]
    assert habitos["anio"].iloc[0] == 2017
    assert habitos["resenas"].iloc[0] == 4725
    assert habitos["valoracion"].iloc[0] == 4.7
    fault = libros[libros["titulo"] == "The Fault in Our Stars"]
    assert len(fault) == 1
    assert fault["anio"].iloc[0] == 2014
    assert fault["precio"].iloc[0] == 10


def test_diagnostico(datos):
    metricas, duplicados = diagnostico(datos)
    valores = dict(zip(metricas["metrica"], metricas["valor"]))
    assert valores["Filas del CSV"] == 550
    assert valores["Apariciones consolidadas (libro-año)"] == 547
    assert valores["Libros únicos (título + autor)"] == 351
    assert valores["Autores únicos"] == 246
    assert valores["Pares repetidos (título + autor + año)"] == 3
    assert valores["Filas repetidas (título + autor + año)"] == 6
    assert valores["Libros con reseñas o valoración variables entre años"] == 1
    assert len(duplicados) == 6


def test_detectar_inconsistencias_entre_anios(datos):
    inconsistencias = detectar_inconsistencias_entre_anios(datos)
    assert len(inconsistencias) == 1
    assert inconsistencias["titulo"].iloc[0].startswith("The 7 Habits")
    assert inconsistencias["autor"].iloc[0] == "Stephen R. Covey"


def test_calcular_resumen_libros_unicos(datos):
    resumen = calcular_resumen(datos)
    valores = dict(zip(resumen["metrica"], resumen["valor"]))
    assert valores["Filas del CSV"] == 550
    assert valores["Apariciones consolidadas (libro-año)"] == 547
    assert valores["Libros únicos (título + autor)"] == 351
    assert valores["Autores únicos"] == 246
    assert valores["Reseñas totales (última aparición por libro)"] == 3_435_089
    assert valores["Valoración media (libros únicos)"] == pytest.approx(4.61)
    assert valores["Valoración mediana (libros únicos)"] == pytest.approx(4.6)
    assert valores["Reseñas promedio (libros únicos)"] == pytest.approx(9786.58)
    assert valores["Reseñas medianas (libros únicos)"] == pytest.approx(6310.0)
    assert valores["Precio medio (libros únicos)"] == pytest.approx(12.98)
    assert valores["Precio mediano (libros únicos)"] == pytest.approx(11.0)
    assert valores["Precio medio sin libros gratuitos (libros únicos)"] == pytest.approx(13.29)
    assert valores["Libros gratuitos (precio 0)"] == 8


def test_rankings_de_libros(datos):
    tablas = calcular_analisis(datos)

    top_resenas = tablas["top_libros_resenas"]
    assert len(top_resenas) == config.TOP_N
    assert top_resenas["titulo"].iloc[0] == "Where the Crawdads Sing"
    assert top_resenas["resenas"].iloc[0] == 87_841
    assert top_resenas["resenas"].is_monotonic_decreasing
    assert not top_resenas.duplicated(subset=["titulo", "autor"]).any()
    fault = top_resenas[top_resenas["titulo"] == "The Fault in Our Stars"].iloc[0]
    assert fault["anio"] == 2014
    assert fault["precio"] == 10.0

    top_valoracion = tablas["top_libros_valoracion"]
    assert list(top_valoracion.columns) == [
        "titulo",
        "autor",
        "valoracion",
        "valoracion_ponderada",
        "resenas",
        "precio",
        "anio",
        "genero",
    ]
    assert len(top_valoracion) == config.TOP_N
    assert (top_valoracion["resenas"] >= config.MIN_RESENAS_TOP_VALORACION).all()
    assert top_valoracion["valoracion_ponderada"].is_monotonic_decreasing
    assert top_valoracion["titulo"].iloc[0] == "Oh, the Places You'll Go!"
    assert top_valoracion["titulo"].iloc[5] == "Where the Crawdads Sing"
    assert top_valoracion["valoracion_ponderada"].iloc[0] == pytest.approx(4.809, abs=0.001)


def test_autores_apariciones(datos):
    tablas = calcular_analisis(datos)
    autores = tablas["autores_apariciones"]
    assert list(autores["autor"]) == [
        "Jeff Kinney",
        "Gary Chapman",
        "Rick Riordan",
        "Suzanne Collins",
        "American Psychological Association",
        "Dr. Seuss",
        "Gallup",
        "J.K. Rowling",
        "Rob Elliott",
        "Bill O'Reilly",
    ]
    valores = dict(zip(autores["autor"], autores["apariciones"]))
    assert valores["Jeff Kinney"] == 12
    assert valores["J.K. Rowling"] == 8


def test_autores_resenas(datos):
    tablas = calcular_analisis(datos)
    autores = tablas["autores_resenas"]
    assert list(autores.columns) == [
        "autor",
        "apariciones",
        "libros_unicos",
        "resenas_totales",
        "valoracion_media",
    ]
    assert list(autores["autor"]) == [
        "E L James",
        "Suzanne Collins",
        "J.K. Rowling",
        "Delia Owens",
        "Paula Hawkins",
        "Jeff Kinney",
        "Michelle Obama",
        "John Grisham",
        "John Green",
        "Dan Brown",
    ]
    valores = autores.set_index("autor")
    assert valores.loc["E L James", "resenas_totales"] == 130_746
    assert valores.loc["Suzanne Collins", "resenas_totales"] == 130_548
    assert valores.loc["Suzanne Collins", "libros_unicos"] == 5
    assert valores.loc["J.K. Rowling", "resenas_totales"] == 91_764
    assert autores["resenas_totales"].is_monotonic_decreasing


def test_por_genero(datos):
    tablas = calcular_analisis(datos)
    tabla = tablas["por_genero"]
    assert list(tabla.columns) == [
        "genero",
        "porcentaje",
        "apariciones",
        "libros_unicos",
        "valoracion_media",
        "valoracion_mediana",
        "resenas_promedio",
        "resenas_totales",
        "precio_medio",
        "precio_mediano",
    ]
    genero = tabla.set_index("genero")
    assert genero["apariciones"].sum() == 547
    assert genero["porcentaje"].sum() == pytest.approx(100.0)
    assert genero.loc["No ficción", "apariciones"] == 309
    assert genero.loc["No ficción", "porcentaje"] == pytest.approx(56.5)
    assert genero.loc["No ficción", "libros_unicos"] == 191
    assert genero.loc["No ficción", "resenas_totales"] == 1_337_318
    assert genero.loc["No ficción", "precio_medio"] == pytest.approx(13.71)
    assert genero.loc["No ficción", "valoracion_media"] == pytest.approx(4.6)
    assert genero.loc["Ficción", "apariciones"] == 238
    assert genero.loc["Ficción", "porcentaje"] == pytest.approx(43.5)
    assert genero.loc["Ficción", "libros_unicos"] == 160
    assert genero.loc["Ficción", "resenas_totales"] == 2_097_771
    assert genero.loc["Ficción", "precio_medio"] == pytest.approx(12.12)
    assert genero.loc["Ficción", "valoracion_media"] == pytest.approx(4.62)
    assert genero["resenas_totales"].sum() == 3_435_089


def test_por_anio_y_genero_por_anio(datos):
    tablas = calcular_analisis(datos)
    por_anio = tablas["por_anio"]
    assert list(por_anio.columns) == [
        "anio",
        "apariciones",
        "valoracion_media",
        "resenas_promedio_anio",
        "resenas_totales_anio",
        "precio_medio",
        "precio_mediano",
    ]
    assert len(por_anio) == 11
    assert por_anio["apariciones"].sum() == 547
    valores = por_anio.set_index("anio")
    assert valores.loc[2011, "apariciones"] == 49
    assert valores.loc[2014, "apariciones"] == 48
    assert valores.drop(index=[2011, 2014])["apariciones"].eq(50).all()

    genero_por_anio = tablas["genero_por_anio"]
    assert list(genero_por_anio.columns) == ["anio", "Ficción", "No ficción"]
    assert genero_por_anio["Ficción"].sum() == 238
    assert genero_por_anio["No ficción"].sum() == 309
    fila_2014 = genero_por_anio.set_index("anio").loc[2014]
    assert fila_2014["Ficción"] + fila_2014["No ficción"] == 48


def test_correlaciones(datos):
    tablas = calcular_analisis(datos)
    correlaciones = tablas["correlaciones"]
    assert list(correlaciones.columns) == [
        "variable_1",
        "variable_2",
        "pearson",
        "spearman",
        "p_pearson",
        "p_spearman",
    ]
    assert len(correlaciones) == 6
    pares = set(zip(correlaciones["variable_1"], correlaciones["variable_2"]))
    assert pares == {
        ("valoracion", "resenas"),
        ("valoracion", "precio"),
        ("valoracion", "anio"),
        ("resenas", "precio"),
        ("resenas", "anio"),
        ("precio", "anio"),
    }
    libros = obtener_libros_unicos(consolidar_apariciones(datos))
    columnas = ["valoracion", "resenas", "precio", "anio"]
    esperado_pearson = libros[columnas].corr().round(3)
    esperado_spearman = libros[columnas].corr(method="spearman").round(3)
    for fila in correlaciones.itertuples(index=False):
        x = libros[fila.variable_1]
        y = libros[fila.variable_2]
        pearson = stats.pearsonr(x, y)
        spearman = stats.spearmanr(x, y)
        assert fila.pearson == pytest.approx(
            esperado_pearson.loc[fila.variable_1, fila.variable_2]
        )
        assert fila.spearman == pytest.approx(
            esperado_spearman.loc[fila.variable_1, fila.variable_2]
        )
        assert fila.p_pearson == pytest.approx(float(f"{pearson.pvalue:.6g}"))
        assert fila.p_spearman == pytest.approx(float(f"{spearman.pvalue:.6g}"))
    por_par = correlaciones.set_index(["variable_1", "variable_2"])
    assert por_par.loc[("valoracion", "precio"), "pearson"] == pytest.approx(-0.026)
    assert por_par.loc[("valoracion", "precio"), "spearman"] == pytest.approx(-0.087)
    assert por_par.loc[("valoracion", "precio"), "p_pearson"] == pytest.approx(
        0.632716, abs=1e-9
    )
    assert por_par.loc[("valoracion", "precio"), "p_spearman"] == pytest.approx(
        0.101763, abs=1e-9
    )
    assert por_par.loc[("resenas", "anio"), "spearman"] == pytest.approx(0.478)
    assert por_par.loc[("resenas", "anio"), "p_spearman"] < 0.0001


def test_desempates_de_rankings_son_deterministas():
    df = pd.DataFrame(
        [
            {
                "titulo": "Libro A",
                "autor": "Zeta",
                "valoracion": 4.5,
                "resenas": 100,
                "precio": 10.0,
                "anio": 2019,
                "genero": "Ficción",
            },
            {
                "titulo": "Libro B",
                "autor": "Alfa",
                "valoracion": 4.0,
                "resenas": 100,
                "precio": 12.0,
                "anio": 2018,
                "genero": "No ficción",
            },
            {
                "titulo": "Libro C",
                "autor": "Beta",
                "valoracion": 4.2,
                "resenas": 50,
                "precio": 11.0,
                "anio": 2019,
                "genero": "Ficción",
            },
        ]
    )
    tablas = calcular_analisis(df)
    assert list(tablas["autores_apariciones"]["autor"]) == ["Alfa", "Beta", "Zeta"]
    assert list(tablas["autores_resenas"]["autor"]) == ["Alfa", "Zeta", "Beta"]
    assert list(tablas["top_libros_resenas"]["titulo"]) == [
        "Libro B",
        "Libro A",
        "Libro C",
    ]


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
    encabezado = (tablas / "11_correlaciones.csv").read_text(encoding="utf-8").splitlines()[0]
    assert encabezado == "variable_1,variable_2,pearson,spearman,p_pearson,p_spearman"
    reporte = (output / "reporte.md").read_text(encoding="utf-8")
    assert "3.435.089" in reporte
    assert "6.574.305" not in reporte
    assert "## 9. Correlaciones" in reporte
