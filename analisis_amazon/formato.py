"""Utilidades de formato para el informe Markdown."""

from __future__ import annotations

import numpy as np
import pandas as pd


def numero_es(valor: float | int, decimales: int = 2) -> str:
    """Formatea un número con separador de miles y coma decimal en español."""
    texto = f"{valor:,.{decimales}f}".replace(",", "_").replace(".", ",")
    return texto.replace("_", ".")


def tabla_markdown(df: pd.DataFrame) -> str:
    """Convierte un DataFrame pequeño en una tabla Markdown sin dependencias extra."""
    columnas = [str(col) for col in df.columns]
    lineas = [
        "| " + " | ".join(columnas) + " |",
        "| " + " | ".join(["---"] * len(columnas)) + " |",
    ]
    for i in range(len(df)):
        celdas = []
        for col in df.columns:
            serie = df[col]
            valor = serie.iloc[i]
            if pd.isna(valor):
                texto = "—"
            elif pd.api.types.is_integer_dtype(serie.dtype) or (
                isinstance(valor, (int, np.integer)) and not isinstance(valor, bool)
            ):
                texto = (
                    str(int(valor))
                    if col == "anio"
                    else f"{int(valor):,}".replace(",", ".")
                )
            elif isinstance(valor, (float, np.floating)) or pd.api.types.is_float_dtype(
                serie.dtype
            ):
                if col.startswith("p_"):
                    if float(valor) < 0.0001:
                        texto = "<0,0001"
                    else:
                        texto = numero_es(float(valor), 4)
                else:
                    decimales = (
                        3
                        if col == "valoracion_ponderada"
                        else 1 if col == "porcentaje" else 2
                    )
                    texto = numero_es(float(valor), decimales)
                    if texto.startswith("-") and float(texto.replace(",", ".")) == 0:
                        texto = texto[1:]
            else:
                texto = str(valor)
            celdas.append(texto.replace("|", "\\|").replace("\n", " "))
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def valor_correlacion(
    tabla: pd.DataFrame, variable_1: str, variable_2: str, metodo: str
) -> float:
    """Obtiene una correlación de la tabla larga sin depender del orden del par."""
    mascara = (
        (tabla["variable_1"] == variable_1) & (tabla["variable_2"] == variable_2)
    ) | ((tabla["variable_1"] == variable_2) & (tabla["variable_2"] == variable_1))
    return float(tabla.loc[mascara, metodo].iloc[0])
