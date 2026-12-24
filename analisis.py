
from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "amazon_bestsellers.csv"
OUTPUT_DIR = BASE_DIR / "output"
TABLES_DIR = OUTPUT_DIR / "tablas"
FIGURES_DIR = OUTPUT_DIR / "graficos"

RENOMBRAR_COLUMNAS = {
    "Name": "titulo",
    "Author": "autor",
    "User Rating": "valoracion",
    "Reviews": "resenas",
    "Price": "precio",
    "Year": "anio",
    "Genre": "genero",
}

GENEROS_ES = {
    "Fiction": "Ficción",
    "Non Fiction": "No ficción",
}


def cargar_datos(ruta: Path = DATA_PATH) -> pd.DataFrame:
    """Carga el CSV, renombra columnas y normaliza textos básicos."""
    if not ruta.exists():
        raise FileNotFoundError(
            f"No se encontró el archivo {ruta}. Descarga el dataset de Kaggle o "
            "colócalo en data/amazon_bestsellers.csv."
        )

    df = pd.read_csv(ruta)
    df = df.rename(columns=RENOMBRAR_COLUMNAS)

    columnas_esperadas = ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]
    faltantes = [col for col in columnas_esperadas if col not in df.columns]
    if faltantes:
        raise ValueError(f"Faltan columnas en el CSV: {', '.join(faltantes)}")

    # El dataset original trae el carácter de control U+0085 en dos autores
    # (artefacto de codificación); se sustituye por puntos suspensivos.
    df["autor"] = (
        df["autor"]
        .astype(str)
        .str.replace("\x85", "…", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    df["titulo"] = (
        df["titulo"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    )
    df["genero"] = df["genero"].astype(str).str.strip().map(GENEROS_ES).fillna(df["genero"])
    df["valoracion"] = pd.to_numeric(df["valoracion"], errors="coerce")
    df["resenas"] = pd.to_numeric(df["resenas"], errors="coerce").astype("Int64")
    df["precio"] = pd.to_numeric(df["precio"], errors="coerce")
    df["anio"] = pd.to_numeric(df["anio"], errors="coerce").astype("Int64")

    return df[columnas_esperadas]


def guardar_tabla(df: pd.DataFrame, nombre: str, index: bool = False) -> Path:
    """Guarda una tabla en CSV dentro de output/tablas/."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    ruta = TABLES_DIR / nombre
    df.to_csv(ruta, index=index, encoding="utf-8")
    return ruta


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
                texto = str(int(valor)) if col == "anio" else f"{int(valor):,}".replace(",", ".")
            elif isinstance(valor, (float, np.floating)) or pd.api.types.is_float_dtype(
                serie.dtype
            ):
                decimales = 1 if col == "porcentaje" else 2
                texto = numero_es(float(valor), decimales)
                if texto.startswith("-") and float(texto.replace(",", ".")) == 0:
                    texto = texto[1:]
            else:
                texto = str(valor)
            celdas.append(texto.replace("|", "\\|").replace("\n", " "))
        lineas.append("| " + " | ".join(celdas) + " |")
    return "\n".join(lineas)


def acortar(texto: str, maximo: int = 42) -> str:
    """Acorta un título para que quepa en un gráfico."""
    texto = str(texto)
    return texto if len(texto) <= maximo else texto[: maximo - 1].rstrip() + "…"


def diagnostico(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve métricas de calidad y las filas repetidas por título/autor/año."""
    duplicados = df[
        df.duplicated(subset=["titulo", "autor", "anio"], keep=False)
    ].sort_values(["titulo", "anio", "precio"])
    libros_unicos = df.sort_values(["titulo", "autor", "anio"]).drop_duplicates(
        subset=["titulo", "autor"]
    )

    metricas = pd.DataFrame(
        {
            "metrica": [
                "Filas",
                "Columnas",
                "Años",
                "Rango de años",
                "Libros únicos (título + autor)",
                "Autores únicos",
                "Géneros",
                "Valores nulos",
                "Duplicados exactos",
                "Repetidos título + autor + año",
                "Libros con precio 0",
                "Valoración mínima",
                "Valoración máxima",
                "Precio mínimo",
                "Precio máximo",
                "Reseñas mínimas",
                "Reseñas máximas",
            ],
            "valor": [
                len(df),
                df.shape[1],
                df["anio"].nunique(),
                f"{int(df['anio'].min())}–{int(df['anio'].max())}",
                len(libros_unicos),
                df["autor"].nunique(),
                ", ".join(sorted(df["genero"].unique())),
                int(df.isna().sum().sum()),
                int(df.duplicated().sum()),
                int(len(duplicados)),
                int((df["precio"] == 0).sum()),
                df["valoracion"].min(),
                df["valoracion"].max(),
                df["precio"].min(),
                df["precio"].max(),
                int(df["resenas"].min()),
                int(df["resenas"].max()),
            ],
        }
    )
    return metricas, duplicados


def calcular_resumen(df: pd.DataFrame) -> pd.DataFrame:
    """Métricas generales del dataset."""
    libros_unicos = df.sort_values(["titulo", "autor", "anio"]).drop_duplicates(
        subset=["titulo", "autor"]
    )
    pagados = df[df["precio"] > 0]

    return pd.DataFrame(
        {
            "metrica": [
                "Registros (apariciones anuales en el top 50)",
                "Años analizados",
                "Libros únicos (título + autor)",
                "Autores únicos",
                "Valoración media",
                "Valoración mediana",
                "Reseñas totales",
                "Reseñas promedio",
                "Reseñas medianas",
                "Precio medio",
                "Precio mediano",
                "Precio medio (sin libros gratuitos)",
                "Libros con precio 0",
            ],
            "valor": [
                len(df),
                f"{int(df['anio'].min())}–{int(df['anio'].max())}",
                len(libros_unicos),
                df["autor"].nunique(),
                round(df["valoracion"].mean(), 2),
                round(df["valoracion"].median(), 2),
                int(df["resenas"].sum()),
                round(df["resenas"].mean(), 2),
                round(df["resenas"].median(), 2),
                round(df["precio"].mean(), 2),
                round(df["precio"].median(), 2),
                round(pagados["precio"].mean(), 2),
                int((df["precio"] == 0).sum()),
            ],
        }
    )


def calcular_analisis(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Calcula las tablas de análisis por libros, autores, géneros y años."""
    libros_unicos = df.sort_values(["titulo", "autor", "anio"]).drop_duplicates(
        subset=["titulo", "autor"]
    )

    top_libros_resenas = libros_unicos.nlargest(10, "resenas")[
        ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]
    ].reset_index(drop=True)

    top_libros_valoracion = (
        libros_unicos[libros_unicos["resenas"] >= 10_000]
        .sort_values(["valoracion", "resenas"], ascending=[False, False])
        .head(10)
        .loc[:, ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]]
        .reset_index(drop=True)
    )

    autores_apariciones = (
        df["autor"]
        .value_counts()
        .rename_axis("autor")
        .reset_index(name="apariciones")
        .head(10)
    )

    autores_resenas = (
        df.groupby("autor", as_index=False)
        .agg(
            apariciones=("titulo", "size"),
            libros_unicos=("titulo", "nunique"),
            resenas_totales=("resenas", "sum"),
            valoracion_media=("valoracion", "mean"),
        )
        .sort_values(["resenas_totales", "apariciones"], ascending=[False, False])
        .head(10)
        .round({"valoracion_media": 2})
        .reset_index(drop=True)
    )

    por_genero = (
        df.groupby("genero", as_index=False)
        .agg(
            apariciones=("titulo", "size"),
            libros_unicos=("titulo", "nunique"),
            valoracion_media=("valoracion", "mean"),
            valoracion_mediana=("valoracion", "median"),
            resenas_promedio=("resenas", "mean"),
            resenas_totales=("resenas", "sum"),
            precio_medio=("precio", "mean"),
            precio_mediano=("precio", "median"),
        )
        .sort_values("apariciones", ascending=False)
    )
    por_genero.insert(
        1, "porcentaje", (por_genero["apariciones"] / len(df) * 100).round(1)
    )
    por_genero = por_genero.round(
        {
            "valoracion_media": 2,
            "valoracion_mediana": 2,
            "resenas_promedio": 2,
            "precio_medio": 2,
            "precio_mediano": 2,
        }
    )

    por_anio = (
        df.groupby("anio", as_index=False)
        .agg(
            apariciones=("titulo", "size"),
            libros_unicos=("titulo", "nunique"),
            valoracion_media=("valoracion", "mean"),
            resenas_promedio=("resenas", "mean"),
            resenas_totales=("resenas", "sum"),
            precio_medio=("precio", "mean"),
            precio_mediano=("precio", "median"),
        )
        .sort_values("anio")
        .round(
            {
                "valoracion_media": 2,
                "resenas_promedio": 2,
                "precio_medio": 2,
                "precio_mediano": 2,
            }
        )
        .reset_index(drop=True)
    )

    genero_por_anio = pd.crosstab(df["anio"], df["genero"]).reset_index()

    correlaciones = df[["valoracion", "resenas", "precio", "anio"]].corr().round(3)

    precios_extremos = df[df["precio"] > 50][
        ["titulo", "autor", "anio", "precio", "genero"]
    ].sort_values("precio", ascending=False)

    return {
        "top_libros_resenas": top_libros_resenas,
        "top_libros_valoracion": top_libros_valoracion,
        "autores_apariciones": autores_apariciones,
        "autores_resenas": autores_resenas,
        "por_genero": por_genero,
        "por_anio": por_anio,
        "genero_por_anio": genero_por_anio,
        "correlaciones": correlaciones,
        "precios_extremos": precios_extremos,
    }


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
    azul = "#0369a1"
    cian = "#0891b2"
    naranja = "#d97706"
    colores_genero = {"Ficción": azul, "No ficción": naranja}
    rutas: list[Path] = []
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    def guardar(fig: plt.Figure, nombre: str) -> None:
        ruta = FIGURES_DIR / nombre
        fig.savefig(ruta, dpi=150, bbox_inches="tight")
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
    ax.bar_label(barras, fmt="%.1f mil", padding=3, fontsize=8, color="#334155")
    ax.set_title("Top 10 libros por número de reseñas")
    ax.set_xlabel("Reseñas (miles)")
    ax.set_ylabel("")
    ax.margins(x=0.16)
    guardar(fig, "01_top_libros_resenas.png")

    # 2. Distribución de precios
    fig, ax = plt.subplots(figsize=(8, 4.8))
    sns.histplot(df["precio"], bins=24, color=cian, ax=ax)
    media = df["precio"].mean()
    mediana = df["precio"].median()
    ax.axvline(media, color=naranja, linestyle="--", linewidth=2, label=f"Media: ${media:.2f}")
    ax.axvline(mediana, color=azul, linestyle="-", linewidth=2, label=f"Mediana: ${mediana:.2f}")
    ax.set_title("Distribución de precios de los libros")
    ax.set_xlabel("Precio (USD)")
    ax.set_ylabel("Frecuencia")
    ax.legend(frameon=False)
    guardar(fig, "02_distribucion_precios.png")

    # 3. Precio por género
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    sns.boxplot(
        data=df,
        x="genero",
        y="precio",
        palette=colores_genero,
        hue="genero",
        legend=False,
        ax=ax,
    )
    ax.set_title("Precio por género")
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
    ax2.set_ylim(4.45, 4.8)
    fig.tight_layout()
    guardar(fig, "04_evolucion_anual.png")

    # 5. Comparativa por género
    por_genero = tablas["por_genero"]
    fig, ejes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, columna, titulo, ylabel in [
        (ejes[0], "apariciones", "Apariciones en el ranking", "Apariciones"),
        (ejes[1], "resenas_promedio", "Reseñas promedio", "Reseñas"),
        (ejes[2], "precio_medio", "Precio medio", "Precio (USD)"),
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

    # 6. Relación precio-valoración
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="precio",
        y="valoracion",
        hue="genero",
        palette=colores_genero,
        alpha=0.65,
        ax=ax,
    )
    r = tablas["correlaciones"].loc["precio", "valoracion"]
    ax.set_title(f"Precio vs valoración (correlación r = {r:.2f})")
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


def generar_reporte(
    df: pd.DataFrame,
    diagnostico_df: pd.DataFrame,
    duplicados: pd.DataFrame,
    resumen: pd.DataFrame,
    tablas: dict[str, pd.DataFrame],
    graficos: list[Path],
) -> Path:
    """Escribe un informe Markdown con los resultados principales."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ruta = OUTPUT_DIR / "reporte.md"

    correlacion_precio_rating = tablas["correlaciones"].loc["precio", "valoracion"]
    correlacion_precio_resenas = tablas["correlaciones"].loc["precio", "resenas"]
    fila_genero = tablas["por_genero"].set_index("genero")
    top_libro = tablas["top_libros_resenas"].iloc[0]
    top_autor = tablas["autores_apariciones"].iloc[0]
    anio_max_precio = tablas["por_anio"].loc[tablas["por_anio"]["precio_medio"].idxmax()]
    anio_min_precio = tablas["por_anio"].loc[tablas["por_anio"]["precio_medio"].idxmin()]
    anio_max_rating = tablas["por_anio"].loc[tablas["por_anio"]["valoracion_media"].idxmax()]
    correlaciones_md = (
        tablas["correlaciones"].reset_index().rename(columns={"index": "variable"})
    )
    pares_duplicados = len(
        duplicados[["titulo", "autor", "anio"]].drop_duplicates()
        if not duplicados.empty
        else duplicados
    )
    resenas_top = numero_es(int(top_libro["resenas"]), 0)
    valoracion_top = numero_es(float(top_libro["valoracion"]), 2)
    apariciones_top_autor = numero_es(int(top_autor["apariciones"]), 0)
    ficcion = fila_genero.loc["Ficción"]
    no_ficcion = fila_genero.loc["No ficción"]
    precio_max_anio = numero_es(float(anio_max_precio["precio_medio"]), 2)
    precio_min_anio = numero_es(float(anio_min_precio["precio_medio"]), 2)
    precio_ficcion = numero_es(float(ficcion["precio_medio"]), 2)
    precio_no_ficcion = numero_es(float(no_ficcion["precio_medio"]), 2)
    rating_ficcion = numero_es(float(ficcion["valoracion_media"]), 2)
    rating_no_ficcion = numero_es(float(no_ficcion["valoracion_media"]), 2)
    rating_max_anio = numero_es(float(anio_max_rating["valoracion_media"]), 2)
    r_precio_rating = numero_es(float(correlacion_precio_rating), 2)
    r_precio_resenas = numero_es(float(correlacion_precio_resenas), 2)

    contenido = f"""# Análisis de los libros más vendidos de Amazon (2009–2019)

## 1. Carga y diagnóstico

- **Fuente:** Amazon Top 50 Bestselling Books 2009–2019 (Kaggle).
- **Archivo:** `data/amazon_bestsellers.csv`.
- Se cargaron **{len(df)} registros** y **{df.shape[1]} columnas** con `pandas.read_csv`.
- Hay **{int(df.isna().sum().sum())} valores nulos** y **{int(df.duplicated().sum())} duplicados exactos**.
- Se detectaron **{pares_duplicados} pares repetidos ({len(duplicados)} filas) por título + autor + año** (mismo libro con distinto precio); se conservaron porque representan ediciones/precios distintos del mismo año. Para los rankings de libros únicos se usa una fila por título + autor.
- Se normalizaron espacios en títulos/autores y se corrigió el carácter `U+0085` presente en dos nombres de autor del CSV original.
- Hay **{int((df['precio'] == 0).sum())} libros con precio 0**; se informan tanto el precio medio general como el de pago.

{tabla_markdown(diagnostico_df)}

## 2. Resumen general

{tabla_markdown(resumen)}

## 3. Hallazgos principales

- El libro con más reseñas es **{top_libro['titulo']}** de **{top_libro['autor']}**, con **{resenas_top} reseñas** y valoración **{valoracion_top}**.
- El autor con más apariciones anuales es **{top_autor['autor']}**, con **{apariciones_top_autor} apariciones** en el top 50.
- **Ficción** concentra **{int(ficcion['apariciones'])} apariciones ({numero_es(float(ficcion['porcentaje']), 1)}%)** y una valoración media de **{rating_ficcion}**, frente a **No ficción** con {int(no_ficcion['apariciones'])} apariciones y valoración media {rating_no_ficcion}.
- **No ficción** tiene un precio medio más alto (**${precio_no_ficcion}**) que **Ficción** (${precio_ficcion}).
- El año con mayor precio medio es **{int(anio_max_precio['anio'])}** (${precio_max_anio}) y el de menor precio medio **{int(anio_min_precio['anio'])}** (${precio_min_anio}).
- La valoración media más alta se registra en **{int(anio_max_rating['anio'])}** ({rating_max_anio}).
- Las correlaciones son débiles: precio–valoración **r = {r_precio_rating}** y precio–reseñas **r = {r_precio_resenas}**; no se puede afirmar causalidad.

## 4. Top libros por reseñas

{tabla_markdown(tablas['top_libros_resenas'])}

## 5. Top libros mejor valorados (mínimo 10 000 reseñas)

{tabla_markdown(tablas['top_libros_valoracion'])}

## 6. Autores destacados

### Por apariciones en el ranking

{tabla_markdown(tablas['autores_apariciones'])}

### Por reseñas acumuladas

{tabla_markdown(tablas['autores_resenas'])}

## 7. Comparativa por género

{tabla_markdown(tablas['por_genero'])}

## 8. Evolución por año

{tabla_markdown(tablas['por_anio'])}

## 9. Correlaciones

{tabla_markdown(correlaciones_md)}

## 10. Gráficos

"""
    titulos_graficos = {
        "01_top_libros_resenas": "Top 10 libros por reseñas",
        "02_distribucion_precios": "Distribución de precios",
        "03_precio_por_genero": "Precio por género",
        "04_evolucion_anual": "Evolución anual de precio y valoración",
        "05_comparativa_generos": "Comparativa Ficción vs No ficción",
        "06_precio_vs_valoracion": "Precio vs valoración",
        "07_top_autores": "Autores con más apariciones",
    }
    for i, grafico in enumerate(graficos, start=1):
        titulo = titulos_graficos.get(grafico.stem, grafico.stem.replace("_", " ").capitalize())
        contenido += f"### Gráfico {i}: {titulo}\n\n![{grafico.stem}](graficos/{grafico.name})\n\n"

    contenido += """## 11. Limitaciones

- Los datos representan el top 50 anual de Amazon, no unidades de venta reales.
- Un libro puede aparecer varios años; se distingue entre apariciones y libros únicos.
- Los precios son históricos (2009–2019) y pueden incluir libros gratuitos.
- Las valoraciones son altas y poco dispersas; la relación con el precio es débil y no causal.

## 12. Cómo reproducir

```bash
python3 -m pip install -r requirements.txt
python3 analisis.py
```
"""
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def limpiar_salidas() -> None:
    """Vacía las carpetas de tablas y gráficos para evitar archivos huérfanos."""
    for directorio in (TABLES_DIR, FIGURES_DIR):
        if directorio.exists():
            shutil.rmtree(directorio)


def main() -> None:
    df = cargar_datos()
    diagnostico_df, duplicados = diagnostico(df)
    resumen = calcular_resumen(df)
    tablas = calcular_analisis(df)

    limpiar_salidas()

    guardar_tabla(diagnostico_df, "01_diagnostico.csv")
    guardar_tabla(duplicados, "02_duplicados_titulo_autor_anio.csv")
    guardar_tabla(resumen, "03_resumen_general.csv")
    guardar_tabla(tablas["top_libros_resenas"], "04_top_libros_resenas.csv")
    guardar_tabla(tablas["top_libros_valoracion"], "05_top_libros_valoracion.csv")
    guardar_tabla(tablas["autores_apariciones"], "06_autores_apariciones.csv")
    guardar_tabla(tablas["autores_resenas"], "07_autores_resenas.csv")
    guardar_tabla(tablas["por_genero"], "08_resumen_por_genero.csv")
    guardar_tabla(tablas["por_anio"], "09_resumen_por_anio.csv")
    guardar_tabla(tablas["genero_por_anio"], "10_genero_por_anio.csv")
    guardar_tabla(tablas["correlaciones"], "11_correlaciones.csv", index=True)
    guardar_tabla(tablas["precios_extremos"], "12_precios_extremos.csv")

    graficos = generar_graficos(df, tablas)
    reporte = generar_reporte(df, diagnostico_df, duplicados, resumen, tablas, graficos)

    print(f"Análisis completado: {len(df)} registros, {len(graficos)} gráficos.")
    print(f"Informe: {reporte}")
    print(f"Tablas: {TABLES_DIR}")
    print(f"Gráficos: {FIGURES_DIR}")


if __name__ == "__main__":
    main()
