"""Carga, limpieza y persistencia de datos del proyecto."""

from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

from analisis_amazon import config

ALIAS_AUTORES = {
    "J. K. Rowling": "J.K. Rowling",
    "George R.R. Martin": "George R. R. Martin",
}


def _limpiar_texto(serie: pd.Series) -> pd.Series:
    """Normaliza Unicode, corrige caracteres de control y colapsa espacios."""
    return (
        serie.astype(str)
        .str.normalize("NFKC")
        # U+0085 (dos autores) y U+0092 (un título) son artefactos del CSV original.
        .str.replace("\x85", "…", regex=False)
        .str.replace("\x92", "’", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def cargar_datos(ruta: Path | None = None) -> pd.DataFrame:
    """Carga el CSV, renombra columnas, normaliza textos y unifica alias de autores.

    Si no se indica ``ruta``, usa ``data/amazon_bestsellers.csv``.
    """
    ruta = config.DATA_PATH if ruta is None else Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo {ruta}. Descarga el dataset de Kaggle o "
            "colócalo en data/amazon_bestsellers.csv."
        )

    df = pd.read_csv(ruta)
    df = df.rename(columns=config.RENOMBRAR_COLUMNAS)

    columnas_esperadas = ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]
    faltantes = [col for col in columnas_esperadas if col not in df.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas en el CSV: {', '.join(faltantes)}")

    df["autor"] = _limpiar_texto(df["autor"]).replace(ALIAS_AUTORES)
    df["titulo"] = _limpiar_texto(df["titulo"])
    df["genero"] = (
        df["genero"]
        .astype(str)
        .str.strip()
        .map(config.GENEROS_ES)
        .fillna(df["genero"])
    )
    df["valoracion"] = pd.to_numeric(df["valoracion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").astype("Int64")
    df["precio"] = pd.to_numeric(df["precio"], errors="coerce")
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")

    return df[columnas_esperadas]


def guardar_tabla(df: pd.DataFrame, nombre: str, index: bool = False) -> Path:
    """Guarda una tabla en CSV dentro de output/tablas/."""
    config.TABLES_DIR.mkdir(parents=True, exist_ok=True)
    ruta = config.TABLES_DIR / nombre
    df.to_csv(ruta, index=index, encoding="utf-8")
    return ruta


def limpiar_salidas() -> None:
    """Vacía las carpetas de tablas y gráficos para evitar archivos huérfanos."""
    for directorio in (config.TABLES_DIR, config.FIGURES_DIR):
        if directorio.exists():
            shutil.rmtree(directorio)
