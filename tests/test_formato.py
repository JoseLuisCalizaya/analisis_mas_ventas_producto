"""Pruebas unitarias de las utilidades de formato."""

from __future__ import annotations

import pandas as pd
import pytest

from analisis_amazon.formato import numero_es, tabla_markdown, valor_correlacion


def test_numero_es():
    assert numero_es(1234.5) == "1.234,50"
    assert numero_es(3435089, 0) == "3.435.089"
    assert numero_es(-0.5, 1) == "-0,5"


def test_tabla_markdown_formatea_tipos():
    df = pd.DataFrame(
        [
            {
                "anio": 2019,
                "porcentaje": 43.5,
                "p_pearson": 0.00001,
                "valoracion_ponderada": 4.8086,
                "texto": "a|b\nc",
                "nulo": None,
            },
            {
                "anio": 2020,
                "porcentaje": 56.5,
                "p_pearson": 0.632716,
                "valoracion_ponderada": 4.5,
                "texto": "Ficción",
                "nulo": "dato",
            },
        ]
    )
    lineas = tabla_markdown(df).splitlines()
    assert lineas[0] == "| anio | porcentaje | p_pearson | valoracion_ponderada | texto | nulo |"
    assert lineas[1] == "| --- | --- | --- | --- | --- | --- |"
    assert lineas[2] == "| 2019 | 43,5 | <0,0001 | 4,809 | a\\|b c | — |"
    assert lineas[3] == "| 2020 | 56,5 | 0,6327 | 4,500 | Ficción | dato |"


def test_valor_correlacion_sin_importar_orden_del_par():
    tabla = pd.DataFrame(
        [
            {
                "variable_1": "valoracion",
                "variable_2": "precio",
                "pearson": -0.026,
                "spearman": -0.087,
            }
        ]
    )
    assert valor_correlacion(tabla, "valoracion", "precio", "pearson") == pytest.approx(-0.026)
    assert valor_correlacion(tabla, "precio", "valoracion", "spearman") == pytest.approx(-0.087)
