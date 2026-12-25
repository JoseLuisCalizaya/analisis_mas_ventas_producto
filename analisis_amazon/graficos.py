"""Visualizaciones del análisis."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from analisis_amazon import config
from analisis_amazon.analisis import consolidar_apariciones, obtener_libros_unicos


def acortar(texto: str, maximo: int = config.ACORTAR_TITULO_MAX) -> str:
    """Acorta un título para que quepa en un gráfico."""
    texto = str(texto)
    return texto if len(texto) <= maximo else texto[: maximo - 1].rstrip() + "…"


def generar_graficos(df: pd.DataFrame, tablas: dict[str, pd.DataFrame]) -> list[Path]:
    """Genera y guarda los gráficos del análisis."""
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
    azul = config.COLORES["principal"]
    cian = config.COLORES["secundario"]
    naranja = config.COLORES["acento"]
    colores_genero = config.COLORES["genero"]
    libros_unicos = obtener_libros_unicos(consolidar_apariciones(df))
    rutas: list[Path] = []
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    def guardar(fig: plt.Figure, nombre: str) -> None:
        ruta = config.FIGURES_DIR / nombre
        fig.savefig(ruta, dpi=config.DPI_GRAFICOS, bbox_inches="tight")
        plt.close(fig)
        rutas.append(ruta)

    # 1. Top libros por reseñas
    top_libros = tablas["top_libros_resenas"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    barras = ax.barh(
        [acortar(t, 38) for t in top_libros["titulo"]],
        top_libros["resenas"] / 1000,
        color=azul,
    )
    ax.bar_label(
        barras,
        fmt="%.1f mil",
        padding=3,
        fontsize=8,
        color=config.COLORES["etiqueta"],
    )
    ax.set_title("Top 10 libros por número de reseñas")
    ax.set_xlabel("Reseñas (miles)")
    ax.set_ylabel("")
    ax.margins(x=0.16)
    guardar(fig, "01_top_libros_resenas.png")

    # 2. Distribución de precios (libros únicos)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.histplot(libros_unicos["precio"], bins=config.BINS_PRECIO, color=cian, ax=ax)
    media = libros_unicos["precio"].mean()
    mediana = libros_unicos["precio"].median()
    ax.axvline(media, color=naranja, linestyle="--", linewidth=2, label=f"Media: ${media:.2f}")
    ax.axvline(mediana, color=azul, linestyle="-", linewidth=2, label=f"Mediana: ${mediana:.2f}")
    ax.set_title("Distribución de precios de los libros únicos")
    ax.set_xlabel("Precio (USD)")
    ax.set_ylabel("Frecuencia")
    ax.legend(frameon=False)
    guardar(fig, "02_distribucion_precios.png")

    # 3. Precio por género (libros únicos)
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    sns.boxplot(
        data=libros_unicos,
        x="genero",
        y="precio",
        palette=colores_genero,
        hue="genero",
        legend=False,
        ax=ax,
    )
    ax.set_title("Precio por género (libros únicos)")
    ax.set_xlabel("")
    ax.set_ylabel("Precio (USD)")
    guardar(fig, "03_precio_por_genero.png")

    # 4. Evolución anual de precio y valoración
    por_anio = tablas["por_anio"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.5))
    ax1.plot(
        por_anio["anio"],
        por_anio["precio_medio"],
        marker="o",
        color=azul,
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
        color=naranja,
        linewidth=2,
    )
    ax2.set_title("Valoración media por año")
    ax2.set_xlabel("Año")
    ax2.set_ylabel("Valoración media (1–5)")
    ax2.set_xticks(por_anio["anio"])
    ax2.set_ylim(*config.YLIM_VALORACION)
    fig.tight_layout()
    guardar(fig, "04_evolucion_anual.png")

    # 5. Comparativa por género
    por_genero = tablas["por_genero"]
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, columna, titulo, ylabel in [
        (ejes[0], "apariciones", "Apariciones en el ranking", "Apariciones (libro-año)"),
        (ejes[1], "resenas_promedio", "Reseñas promedio", "Reseñas (libros únicos)"),
        (ejes[2], "precio_medio", "Precio medio", "Precio (USD, libros únicos)"),
    ]:
        barras = ax.bar(
            por_genero["genero"],
            por_genero[columna],
            color=[colores_genero[g] for g in por_genero["genero"]],
        )
        ax.bar_label(barras, fmt="%.1f" if columna != "apariciones" else "%.0f", padding=3, fontsize=8)
        ax.set_title(titulo)
        ax.set_xlabel("")
        ax.set_ylabel(ylabel)
        ax.margins(y=0.15)
    fig.suptitle("Comparativa Ficción vs No ficción", fontweight="bold", y=1.03)
    fig.tight_layout()
    guardar(fig, "05_comparativa_generos.png")

    # 6. Relación precio-valoración (libros únicos)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(
        data=libros_unicos,
        x="precio",
        y="valoracion",
        hue="genero",
        palette=colores_genero,
        alpha=0.65,
        ax=ax,
    )
    correlaciones = tablas["correlaciones"]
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
    guardar(fig, "06_precio_vs_valoracion.png")

    # 7. Autores con más apariciones
    autores = tablas["autores_apariciones"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    barras = ax.barh(autores["autor"], autores["apariciones"], color=cian)
    ax.bar_label(barras, padding=3, fontsize=9)
    ax.set_title("Autores con más apariciones en el top 50")
    ax.set_xlabel("Apariciones (2009–2019)")
    ax.set_ylabel("")
    ax.margins(x=0.15)
    guardar(fig, "07_top_autores.png")

    return rutas
