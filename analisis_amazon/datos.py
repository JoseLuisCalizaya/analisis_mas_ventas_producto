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
    """Normaliza Unicode, corrige caracteres de control y colapsa espacios.

    Conserva los valores ausentes como ``pd.NA`` para que ``validar_datos`` los detecte.
    """
    return (
        serie.astype("string")
        .str.normalize("NFKC")
        # U+0085 (dos autores) y U+0092 (un título) son artefactos del CSV original.
        .str.replace("\x85", "…", regex=False)
        .str.replace("\x92", "’", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def validar_datos(df: pd.DataFrame) -> None:
    """Valida reglas de dominio del dataset normalizado; lanza ValueError si falla."""
    errores: list[str] = []

    nulos = df.isna().sum()
    if int(nulos.sum()) > 0:
        detalle = ", ".join(
            f"{columna}={int(cantidad)}" for columna, cantidad in nulos.items() if cantidad > 0
        )
        errores.append(f"hay valores nulos ({detalle})")
    if not df["valoracion"].dropna().between(1, 5).all():
        errores.append("valoracion fuera del rango 1–5")
    if not (df["precio"].dropna() >= 0).all():
        errores.append("precio negativo")
    if not (df["resenas"].dropna() > 0).all():
        errores.append("resenas debe ser mayor que 0")
    generos_validos = set(config.GENEROS_ES.values())
    generos_invalidos = sorted(set(df["genero"].dropna()) - generos_validos)
    if generos_invalidos:
        errores.append(f"géneros no permitidos: {', '.join(map(str, generos_invalidos))}")
    if not df["anio"].dropna().between(2009, 2019).all():
        errores.append("anio fuera del rango 2009–2019")

    if errores:
        raise ValueError("Datos inválidos: " + "; ".join(errores))


def cargar_datos(ruta: Path | None = None) -> pd.DataFrame:
    """Carga el CSV, renombra columnas, normaliza textos, valida y unifica alias.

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
    genero_original = df["genero"].astype("string").str.strip()
    df["genero"] = genero_original.map(config.GENEROS_ES).fillna(genero_original)
    df["valoracion"] = pd.to_numeric(df["valoracion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").astype("Int64")
    df["precio"] = pd.to_numeric(df["precio"], errors="coerce")
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")

    resultado = df[columnas_esperadas]
    validar_datos(resultado)
    return resultado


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
