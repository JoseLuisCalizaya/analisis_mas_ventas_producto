"""Visualizaciones del análisis."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from analisis_amazon import config
from analisis_amazon.analisis import DatosPreparados, TablasAnalisis

AZUL = config.COLORES["principal"]
CIAN = config.COLORES["secundario"]
NARANJA = config.COLORES["acento"]
COLOR_ETIQUETA = config.COLORES["etiqueta"]
COLORES_GENERO = config.COLORES["genero"]


def acortar(texto: str, maximo: int = config.ACORTAR_TITULO_MAX) -> str:
    """Acorta un título para que quepa en un gráfico."""
    texto = str(texto)
    return texto if len(texto) <= maximo else texto[: maximo - 1].rstrip() + "…"


def _guardar_figura(
    fig: plt.Figure, nombre: str, figures_dir: Path, rutas: list[Path]
) -> None:
    """Guarda una figura PNG en el directorio de gráficos y registra su ruta."""
    ruta = figures_dir / nombre
    fig.savefig(ruta, dpi=config.DPI_GRAFICOS, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta)


def _grafico_top_libros_resenas(tablas: TablasAnalisis) -> plt.Figure:
    top_libros = tablas.top_libros_resenas.iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    barras = ax.barh(
        [acortar(t, 38) for t in top_libros["titulo"]],
        top_libros["resenas"] / 1000,
        color=AZUL,
    )
    ax.bar_label(
        barras,
        fmt="%.1f mil",
        padding=3,
        fontsize=8,
        color=COLOR_ETIQUETA,
    )
    ax.set_title("Top 10 libros por número de reseñas")
    ax.set_xlabel("Reseñas (miles)")
    ax.set_ylabel("")
    ax.margins(x=0.16)
    return fig


def _grafico_distribucion_precios(libros_unicos: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.histplot(libros_unicos["precio"], bins=config.BINS_PRECIO, color=CIAN, ax=ax)
    media = libros_unicos["precio"].mean()
    mediana = libros_unicos["precio"].median()
    ax.axvline(media, color=NARANJA, linestyle="--", linewidth=2, label=f"Media: ${media:.2f}")
    ax.axvline(mediana, color=AZUL, linestyle="-", linewidth=2, label=f"Mediana: ${mediana:.2f}")
    ax.set_title("Distribución de precios de los libros únicos")
    ax.set_xlabel("Precio (USD)")
    ax.set_ylabel("Frecuencia")
    ax.legend(frameon=False)
    return fig


def _grafico_precio_por_genero(libros_unicos: pd.DataFrame) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    sns.boxplot(
        data=libros_unicos,
        x="genero",
        y="precio",
        palette=COLORES_GENERO,
        hue="genero",
        legend=False,
        ax=ax,
    )
    ax.set_title("Precio por género (libros únicos)")
    ax.set_xlabel("")
    ax.set_ylabel("Precio (USD)")
    return fig


def _grafico_evolucion_anual(tablas: TablasAnalisis) -> plt.Figure:
    por_anio = tablas.por_anio
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5))
    ax1.plot(
        por_anio["anio"],
        por_anio["precio_medio"],
        marker="o",
        color=AZUL,
        linewidth=2,
    )
    ax1.set_title("Precio medio por año")
    ax1.set_xlabel("Año")
    ax1.set_ylabel("Precio medio (USD)")
    ax1.set_xticks(por_anio["anio"])

    ax2.plot(
        por_anio["anio"],
        por_anio["valoracion_media"],
        marker="o",
        color=NARANJA,
        linewidth=2,
    )
    ax2.set_title("Valoración media por año")
    ax2.set_xlabel("Año")
    ax2.set_ylabel("Valoración media (1–5)")
    ax2.set_xticks(por_anio["anio"])
    ax2.set_ylim(*config.YLIM_VALORACION)
    fig.tight_layout()
    return fig


def _grafico_comparativa_generos(tablas: TablasAnalisis) -> plt.Figure:
    por_genero = tablas.por_genero
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, columna, titulo, ylabel in [
        (ejes[0], "apariciones", "Apariciones en el ranking", "Apariciones (libro-año)"),
        (ejes[1], "resenas_promedio", "Reseñas promedio", "Reseñas (libros únicos)"),
        (ejes[2], "precio_medio", "Precio medio", "Precio (USD, libros únicos)"),
    ]:
        barras = ax.bar(
            por_genero["genero"],
            por_genero[columna],
            color=[COLORES_GENERO[g] for g in por_genero["genero"]],
        )
        ax.bar_label(
            barras,
            fmt="%.1f" if columna != "apariciones" else "%.0f",
            padding=3,
            fontsize=8,
        )
        ax.set_title(titulo)
        ax.set_xlabel("")
        ax.set_ylabel(ylabel)
        ax.margins(y=0.15)
    fig.suptitle("Comparativa Ficción vs No ficción", fontweight="bold", y=1.03)
    fig.tight_layout()
    return fig


def _grafico_precio_vs_valoracion(
    libros_unicos: pd.DataFrame, tablas: TablasAnalisis
) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(
        data=libros_unicos,
        x="precio",
        y="valoracion",
        hue="genero",
        palette=COLORES_GENERO,
        alpha=0.65,
        ax=ax,
    )
    correlaciones = tablas.correlaciones
    fila = correlaciones[
        (correlaciones["variable_1"] == "valoracion")
        & (correlaciones["variable_2"] == "precio")
    ].iloc[0]
    r = fila["pearson"]
    rho = fila["spearman"]
    ax.set_title(
        "Precio vs valoración – libros únicos\n"
        f"Spearman ρ = {rho:.2f} · Pearson r = {r:.2f}"
    )
    ax.set_xlabel("Precio (USD)")
    ax.set_ylabel("Valoración media")
    ax.legend(title="Género", frameon=False)
    return fig


def _grafico_top_autores(tablas: TablasAnalisis) -> plt.Figure:
    autores = tablas.autores_apariciones.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    barras = ax.barh(autores["autor"], autores["apariciones"], color=CIAN)
    ax.bar_label(barras, padding=3, fontsize=9)
    ax.set_title("Autores con más apariciones en el top 50")
    ax.set_xlabel("Apariciones (2009–2019)")
    ax.set_ylabel("")
    ax.margins(x=0.15)
    return fig


def generar_graficos(
    preparados: DatosPreparados, tablas: TablasAnalisis, figures_dir: Path
) -> list[Path]:
    """Configura el estilo, genera los 7 gráficos y devuelve sus rutas."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "font.size": 10,
        }
    )
    libros_unicos = preparados.libros_unicos
    rutas: list[Path] = []
    figures_dir.mkdir(parents=True, exist_ok=True)

    _guardar_figura(
        _grafico_top_libros_resenas(tablas),
        "01_top_libros_resenas.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_distribucion_precios(libros_unicos),
        "02_distribucion_precios.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_precio_por_genero(libros_unicos),
        "03_precio_por_genero.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_evolucion_anual(tablas),
        "04_evolucion_anual.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_comparativa_generos(tablas),
        "05_comparativa_generos.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_precio_vs_valoracion(libros_unicos, tablas),
        "06_precio_vs_valoracion.png",
        figures_dir,
        rutas,
    )
    _guardar_figura(
        _grafico_top_autores(tablas),
        "07_top_autores.png",
        figures_dir,
        rutas,
    )
    return rutas
