"""Carga, limpieza y persistencia de datos del proyecto."""

from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd

from analisis_amazon import config


def _limpiar_texto(serie: pd.Series) -> pd.Series:
    """Normaliza Unicode, corrige caracteres de control y colapsa espacios.

    Conserva los valores ausentes como ``pd.NA`` para que ``validar_datos`` los detecte.
    """
    resultado = serie.astype("string").str.normalize("NFKC")
    for origen, destino in config.REEMPLAZOS_TEXTO.items():
        resultado = resultado.str.replace(origen, destino, regex=False)
    return resultado.str.replace(r"\s+", " ", regex=True).str.strip()


def validar_datos(df: pd.DataFrame) -> None:
    """Valida reglas de dominio del dataset normalizado; lanza ValueError si falla."""
    errores: list[str] = []

    nulos = df.isna().sum()
    if int(nulos.sum()) > 0:
        detalle = ", ".join(
            f"{columna}={int(cantidad)}" for columna, cantidad in nulos.items() if cantidad > 0
        )
        errores.append(f"hay valores nulos ({detalle})")
    if (
        not df["valoracion"]
        .dropna()
        .between(config.VALORACION_MIN, config.VALORACION_MAX)
        .all()
    ):
        errores.append(
            f"valoracion fuera del rango {config.VALORACION_MIN}–{config.VALORACION_MAX}"
        )
    if not (df["precio"].dropna() >= config.PRECIO_MIN).all():
        errores.append("precio negativo")
    if not (df["resenas"].dropna() >= config.RESENAS_MIN).all():
        errores.append("resenas debe ser mayor que 0")
    generos_validos = set(config.GENEROS_ES.values())
    generos_invalidos = sorted(set(df["genero"].dropna()) - generos_validos)
    if generos_invalidos:
        errores.append(f"géneros no permitidos: {', '.join(map(str, generos_invalidos))}")
    if not df["anio"].dropna().between(config.ANIO_MIN, config.ANIO_MAX).all():
        errores.append(f"anio fuera del rango {config.ANIO_MIN}–{config.ANIO_MAX}")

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

    faltantes = [col for col in config.COLUMNAS_ESPERADAS if col not in df.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas en el CSV: {', '.join(faltantes)}")

    df["autor"] = _limpiar_texto(df["autor"]).replace(config.ALIAS_AUTORES)
    df["titulo"] = _limpiar_texto(df["titulo"])
    genero_original = df["genero"].astype("string").str.strip()
    df["genero"] = genero_original.map(config.GENEROS_ES).fillna(genero_original)
    df["valoracion"] = pd.to_numeric(df["valoracion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").astype("Int64")
    df["precio"] = pd.to_numeric(df["precio"], errors="coerce")
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")

    resultado = df[config.COLUMNAS_ESPERADAS]
    validar_datos(resultado)
    return resultado


def guardar_tabla(
    df: pd.DataFrame, nombre: str, directorio: Path, index: bool = False
) -> Path:
    """Guarda una tabla en CSV dentro del directorio de tablas indicado."""
    directorio.mkdir(parents=True, exist_ok=True)
    ruta = directorio / nombre
    df.to_csv(ruta, index=index, encoding="utf-8")
    return ruta


def limpiar_salidas(tables_dir: Path, figures_dir: Path) -> None:
    """Vacía las carpetas de tablas y gráficos para evitar archivos huérfanos."""
    for directorio in (tables_dir, figures_dir):
        if directorio.exists():
            shutil.rmtree(directorio)
