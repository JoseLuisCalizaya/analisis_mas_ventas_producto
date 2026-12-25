"""Diagnóstico y cálculos analíticos del proyecto."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from scipy import stats

from analisis_amazon import config


def consolidar_apariciones(df: pd.DataFrame) -> pd.DataFrame:
    """Colapsa duplicados por título + autor + año promediando el precio.

    Valoración, reseñas y género deben coincidir dentro de cada grupo; si no,
    se lanza ``ValueError``. Devuelve una fila por aparición (libro-año).
    """
    claves = ["titulo", "autor", "anio"]
    columnas = ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]
    for columna in ("valoracion", "resenas", "genero"):
        distintos = df.groupby(claves, dropna=False)[columna].nunique(dropna=False)
        if (distintos > 1).any():
            raise ValueError(
                f"Hay duplicados por título + autor + año con {columna} distinta"
            )
    consolidado = df.groupby(claves, as_index=False, sort=True).agg(
        valoracion=("valoracion", "first"),
        resenas=("resenas", "first"),
        precio=("precio", "mean"),
        genero=("genero", "first"),
    )
    return consolidado[columnas]


def obtener_libros_unicos(apariciones: pd.DataFrame) -> pd.DataFrame:
    """Devuelve una fila por libro (título + autor) con su última aparición."""
    return (
        apariciones.sort_values(["titulo", "autor", "anio"])
        .drop_duplicates(subset=["titulo", "autor"], keep="last")
        .reset_index(drop=True)
    )


def detectar_inconsistencias_entre_anios(df: pd.DataFrame) -> pd.DataFrame:
    """Lista libros cuyas reseñas o valoración cambian entre apariciones."""
    agrupado = df.groupby(["titulo", "autor"], as_index=False).agg(
        resenas_distintas=("resenas", "nunique"),
        valoracion_distinta=("valoracion", "nunique"),
    )
    return agrupado[
        (agrupado["resenas_distintas"] > 1) | (agrupado["valoracion_distinta"] > 1)
    ][["titulo", "autor"]].reset_index(drop=True)


@dataclass(frozen=True)
class DatosPreparados:
    """Dataset original junto con las unidades de análisis derivadas."""

    df: pd.DataFrame
    apariciones: pd.DataFrame
    libros_unicos: pd.DataFrame
    inconsistencias: pd.DataFrame


def preparar_datos(df: pd.DataFrame) -> DatosPreparados:
    """Calcula una sola vez las unidades de análisis derivadas."""
    apariciones = consolidar_apariciones(df)
    return DatosPreparados(
        df=df,
        apariciones=apariciones,
        libros_unicos=obtener_libros_unicos(apariciones),
        inconsistencias=detectar_inconsistencias_entre_anios(df),
    )


@dataclass(frozen=True)
class TablasAnalisis:
    """Tablas resultantes del análisis, con acceso tipado por atributo."""

    top_libros_resenas: pd.DataFrame
    top_libros_valoracion: pd.DataFrame
    autores_apariciones: pd.DataFrame
    autores_resenas: pd.DataFrame
    por_genero: pd.DataFrame
    por_anio: pd.DataFrame
    genero_por_anio: pd.DataFrame
    correlaciones: pd.DataFrame
    precios_extremos: pd.DataFrame


def diagnostico(preparados: DatosPreparados) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve métricas de calidad y las filas repetidas por título/autor/año."""
    df = preparados.df
    apariciones = preparados.apariciones
    libros_unicos = preparados.libros_unicos
    inconsistencias = preparados.inconsistencias
    duplicados = df[
        df.duplicated(subset=["titulo", "autor", "anio"], keep=False)
    ].sort_values(["titulo", "anio", "precio"])
    pares_duplicados = len(duplicados[["titulo", "autor", "anio"]].drop_duplicates())

    metricas = pd.DataFrame(
        {
            "metrica": [
                "Filas del CSV",
                "Apariciones consolidadas (libro-año)",
                "Columnas",
                "Años",
                "Rango de años",
                "Libros únicos (título + autor)",
                "Autores únicos",
                "Géneros",
                "Valores nulos",
                "Duplicados exactos",
                "Pares repetidos (título + autor + año)",
                "Filas repetidas (título + autor + año)",
                "Libros con reseñas o valoración variables entre años",
                "Apariciones con precio 0",
                "Valoración mínima",
                "Valoración máxima",
                "Precio mínimo",
                "Precio máximo",
                "Reseñas mínimas",
                "Reseñas máximas",
            ],
            "valor": [
                len(df),
                len(apariciones),
                df.shape[1],
                df["anio"].nunique(),
                f"{int(df['anio'].min())}–{int(df['anio'].max())}",
                len(libros_unicos),
                df["autor"].nunique(),
                ", ".join(sorted(df["genero"].unique())),
                int(df.isna().sum().sum()),
                int(df.duplicated().sum()),
                int(pares_duplicados),
                int(len(duplicados)),
                int(len(inconsistencias)),
                int((apariciones["precio"] == 0).sum()),
                apariciones["valoracion"].min(),
                apariciones["valoracion"].max(),
                apariciones["precio"].min(),
                apariciones["precio"].max(),
                int(apariciones["resenas"].min()),
                int(apariciones["resenas"].max()),
            ],
        }
    )
    return metricas, duplicados


def calcular_resumen(preparados: DatosPreparados) -> pd.DataFrame:
    """Métricas generales sobre libros únicos (última aparición)."""
    df = preparados.df
    apariciones = preparados.apariciones
    libros = preparados.libros_unicos
    pagados = libros[libros["precio"] > 0]

    return pd.DataFrame(
        {
            "metrica": [
                "Filas del CSV",
                "Apariciones consolidadas (libro-año)",
                "Años analizados",
                "Libros únicos (título + autor)",
                "Autores únicos",
                "Valoración media (libros únicos)",
                "Valoración mediana (libros únicos)",
                "Reseñas totales (última aparición por libro)",
                "Reseñas promedio (libros únicos)",
                "Reseñas medianas (libros únicos)",
                "Precio medio (libros únicos)",
                "Precio mediano (libros únicos)",
                "Precio medio sin libros gratuitos (libros únicos)",
                "Libros gratuitos (precio 0)",
            ],
            "valor": [
                len(df),
                len(apariciones),
                f"{int(df['anio'].min())}–{int(df['anio'].max())}",
                len(libros),
                libros["autor"].nunique(),
                round(libros["valoracion"].mean(), 2),
                round(libros["valoracion"].median(), 2),
                int(libros["resenas"].sum()),
                round(libros["resenas"].mean(), 2),
                round(libros["resenas"].median(), 2),
                round(libros["precio"].mean(), 2),
                round(libros["precio"].median(), 2),
                round(pagados["precio"].mean(), 2),
                int((libros["precio"] == 0).sum()),
            ],
        }
    )


def _calcular_ranking_libros(
    libros_unicos: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve el top de libros por reseñas y por valoración ponderada."""
    top_libros_resenas = (
        libros_unicos.sort_values(
            ["resenas", "autor", "titulo"], ascending=[False, True, True]
        )
        .head(config.TOP_N)
        .loc[:, ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]]
        .reset_index(drop=True)
    )

    media_global = libros_unicos["valoracion"].mean()
    peso_prior = config.MIN_RESENAS_TOP_VALORACION
    candidatos_valoracion = libros_unicos[
        libros_unicos["resenas"] >= config.MIN_RESENAS_TOP_VALORACION
    ].copy()
    candidatos_valoracion["valoracion_ponderada"] = (
        candidatos_valoracion["resenas"] * candidatos_valoracion["valoracion"]
        + peso_prior * media_global
    ) / (candidatos_valoracion["resenas"] + peso_prior)
    top_libros_valoracion = (
        candidatos_valoracion.sort_values(
            ["valoracion_ponderada", "valoracion", "resenas", "autor", "titulo"],
            ascending=[False, False, False, True, True],
        )
        .head(config.TOP_N)
        .loc[
            :,
            [
                "titulo",
                "autor",
                "valoracion",
                "valoracion_ponderada",
                "resenas",
                "precio",
                "anio",
                "genero",
            ],
        ]
        .round({"valoracion_ponderada": 3})
        .reset_index(drop=True)
    )
    return top_libros_resenas, top_libros_valoracion


def _calcular_rankings_autores(
    apariciones: pd.DataFrame, libros_unicos: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve el top de autores por apariciones y por reseñas de sus libros."""
    apariciones_autor = (
        apariciones.groupby("autor", as_index=False)
        .size()
        .rename(columns={"size": "apariciones"})
    )
    autores_apariciones = (
        apariciones_autor.sort_values(
            ["apariciones", "autor"], ascending=[False, True]
        )
        .head(config.TOP_N)
        .reset_index(drop=True)
    )
    resenas_autor = libros_unicos.groupby("autor", as_index=False).agg(
        libros_unicos=("titulo", "size"),
        resenas_totales=("resenas", "sum"),
        valoracion_media=("valoracion", "mean"),
    )
    autores_resenas = (
        resenas_autor.merge(apariciones_autor, on="autor", how="left")
        .loc[
            :,
            ["autor", "apariciones", "libros_unicos", "resenas_totales", "valoracion_media"],
        ]
        .sort_values(
            ["resenas_totales", "libros_unicos", "autor"],
            ascending=[False, False, True],
        )
        .head(config.TOP_N)
        .round({"valoracion_media": 2})
        .reset_index(drop=True)
    )
    return autores_apariciones, autores_resenas


def _calcular_resumen_genero(
    apariciones: pd.DataFrame, libros_unicos: pd.DataFrame
) -> pd.DataFrame:
    """Combina apariciones consolidadas y métricas de libros únicos por género."""
    apariciones_genero = (
        apariciones.groupby("genero", as_index=False)
        .size()
        .rename(columns={"size": "apariciones"})
    )
    apariciones_genero["porcentaje"] = (
        apariciones_genero["apariciones"] / len(apariciones) * 100
    ).round(1)
    libros_genero = libros_unicos.groupby("genero", as_index=False).agg(
        libros_unicos=("titulo", "size"),
        valoracion_media=("valoracion", "mean"),
        valoracion_mediana=("valoracion", "median"),
        resenas_promedio=("resenas", "mean"),
        resenas_totales=("resenas", "sum"),
        precio_medio=("precio", "mean"),
        precio_mediano=("precio", "median"),
    )
    return (
        apariciones_genero.merge(libros_genero, on="genero", how="left")
        .loc[
            :,
            [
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
            ],
        ]
        .sort_values("apariciones", ascending=False)
        .round(
            {
                "valoracion_media": 2,
                "valoracion_mediana": 2,
                "resenas_promedio": 2,
                "precio_medio": 2,
                "precio_mediano": 2,
            }
        )
        .reset_index(drop=True)
    )


def _calcular_resumen_anual(
    apariciones: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve métricas anuales y la tabla cruzada género × año."""
    por_anio = (
        apariciones.groupby("anio", as_index=False)
        .agg(
            apariciones=("titulo", "size"),
            valoracion_media=("valoracion", "mean"),
            resenas_promedio_anio=("resenas", "mean"),
            resenas_totales_anio=("resenas", "sum"),
            precio_medio=("precio", "mean"),
            precio_mediano=("precio", "median"),
        )
        .sort_values("anio")
        .round(
            {
                "valoracion_media": 2,
                "resenas_promedio_anio": 2,
                "precio_medio": 2,
                "precio_mediano": 2,
            }
        )
        .reset_index(drop=True)
    )
    genero_por_anio = pd.crosstab(
        apariciones["anio"], apariciones["genero"]
    ).reset_index()
    return por_anio, genero_por_anio


def _calcular_correlaciones(libros_unicos: pd.DataFrame) -> pd.DataFrame:
    """Calcula Pearson y Spearman con p-valores para los pares de variables."""
    variables_correlacion = ["valoracion", "resenas", "precio", "anio"]
    filas_correlacion: list[dict[str, object]] = []
    for i, variable_1 in enumerate(variables_correlacion):
        for variable_2 in variables_correlacion[i + 1 :]:
            pearson = stats.pearsonr(
                libros_unicos[variable_1], libros_unicos[variable_2]
            )
            spearman = stats.spearmanr(
                libros_unicos[variable_1], libros_unicos[variable_2]
            )
            filas_correlacion.append(
                {
                    "variable_1": variable_1,
                    "variable_2": variable_2,
                    "pearson": round(float(pearson.statistic), 3),
                    "spearman": round(float(spearman.statistic), 3),
                    "p_pearson": float(f"{pearson.pvalue:.6g}"),
                    "p_spearman": float(f"{spearman.pvalue:.6g}"),
                }
            )
    return pd.DataFrame(filas_correlacion)


def calcular_analisis(preparados: DatosPreparados) -> TablasAnalisis:
    """Calcula las tablas de análisis por libros, autores, géneros y años."""
    df = preparados.df
    apariciones = preparados.apariciones
    libros_unicos = preparados.libros_unicos

    top_libros_resenas, top_libros_valoracion = _calcular_ranking_libros(
        libros_unicos
    )
    autores_apariciones, autores_resenas = _calcular_rankings_autores(
        apariciones, libros_unicos
    )
    por_genero = _calcular_resumen_genero(apariciones, libros_unicos)
    por_anio, genero_por_anio = _calcular_resumen_anual(apariciones)
    correlaciones = _calcular_correlaciones(libros_unicos)
    precios_extremos = df[df["precio"] > config.PRECIO_EXTREMO][
        ["titulo", "autor", "anio", "precio", "genero"]
    ].sort_values("precio", ascending=False)

    return TablasAnalisis(
        top_libros_resenas=top_libros_resenas,
        top_libros_valoracion=top_libros_valoracion,
        autores_apariciones=autores_apariciones,
        autores_resenas=autores_resenas,
        por_genero=por_genero,
        por_anio=por_anio,
        genero_por_anio=genero_por_anio,
        correlaciones=correlaciones,
        precios_extremos=precios_extremos,
    )
