"""Generación del informe Markdown del análisis."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from analisis_amazon import config
from analisis_amazon.analisis import detectar_inconsistencias_entre_anios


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


def _valor_correlacion(
    tabla: pd.DataFrame, variable_1: str, variable_2: str, metodo: str
) -> float:
    """Obtiene una correlación de la tabla larga sin depender del orden del par."""
    mascara = (
        (tabla["variable_1"] == variable_1) & (tabla["variable_2"] == variable_2)
    ) | ((tabla["variable_1"] == variable_2) & (tabla["variable_2"] == variable_1))
    return float(tabla.loc[mascara, metodo].iloc[0])


def generar_reporte(
    df: pd.DataFrame,
    diagnostico_df: pd.DataFrame,
    duplicados: pd.DataFrame,
    resumen: pd.DataFrame,
    tablas: dict[str, pd.DataFrame],
    graficos: list[Path],
) -> Path:
    """Escribe un informe Markdown con los resultados principales."""
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ruta = config.OUTPUT_DIR / "reporte.md"

    pearson_precio_rating = _valor_correlacion(
        tablas["correlaciones"], "precio", "valoracion", "pearson"
    )
    spearman_precio_rating = _valor_correlacion(
        tablas["correlaciones"], "precio", "valoracion", "spearman"
    )
    pearson_precio_resenas = _valor_correlacion(
        tablas["correlaciones"], "precio", "resenas", "pearson"
    )
    spearman_precio_resenas = _valor_correlacion(
        tablas["correlaciones"], "precio", "resenas", "spearman"
    )
    fila_genero = tablas["por_genero"].set_index("genero")
    top_libro = tablas["top_libros_resenas"].iloc[0]
    top_autor = tablas["autores_apariciones"].iloc[0]
    anio_max_precio = tablas["por_anio"].loc[tablas["por_anio"]["precio_medio"].idxmax()]
    anio_min_precio = tablas["por_anio"].loc[tablas["por_anio"]["precio_medio"].idxmin()]
    anio_max_rating = tablas["por_anio"].loc[tablas["por_anio"]["valoracion_media"].idxmax()]
    correlaciones_md = tablas["correlaciones"]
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
    r_precio_rating = numero_es(pearson_precio_rating, 2)
    rho_precio_rating = numero_es(spearman_precio_rating, 2)
    r_precio_resenas = numero_es(pearson_precio_resenas, 2)
    rho_precio_resenas = numero_es(spearman_precio_resenas, 2)
    min_resenas_top = f"{config.MIN_RESENAS_TOP_VALORACION:,}".replace(",", " ")
    libros_gratuitos = int(
        resumen.loc[resumen["metrica"] == "Libros gratuitos (precio 0)", "valor"].iloc[0]
    )
    apariciones_consolidadas = int(
        resumen.loc[
            resumen["metrica"] == "Apariciones consolidadas (libro-año)", "valor"
        ].iloc[0]
    )
    libros_unicos_total = int(
        resumen.loc[
            resumen["metrica"] == "Libros únicos (título + autor)", "valor"
        ].iloc[0]
    )
    magnitud_correlaciones = max(
        abs(pearson_precio_rating),
        abs(spearman_precio_rating),
        abs(pearson_precio_resenas),
        abs(spearman_precio_resenas),
    )
    if magnitud_correlaciones < 0.3:
        fuerza_correlaciones = "débiles"
    elif magnitud_correlaciones < 0.5:
        fuerza_correlaciones = "moderadas"
    else:
        fuerza_correlaciones = "fuertes"

    inconsistencias = detectar_inconsistencias_entre_anios(df)
    if inconsistencias.empty:
        texto_inconsistencias = (
            "- No se detectaron libros con reseñas o valoración distintas entre años."
        )
    else:
        lista = "; ".join(
            f"*{fila.titulo}* ({fila.autor})"
            for fila in inconsistencias.itertuples(index=False)
        )
        cantidad = len(inconsistencias)
        etiqueta = "libro" if cantidad == 1 else "libros"
        texto_inconsistencias = (
            f"- Se detectaron **{cantidad} {etiqueta}** con reseñas o valoración distintas "
            f"entre años ({lista}); para las métricas de libros se usa su última aparición."
        )

    contenido = f"""# Análisis de los libros más vendidos de Amazon (2009–2019)

## 1. Carga y diagnóstico

- **Fuente:** Amazon Top 50 Bestselling Books 2009–2019 (Kaggle).
- **Archivo:** `data/amazon_bestsellers.csv`.
- Se cargaron **{len(df)} registros** y **{df.shape[1]} columnas** con `pandas.read_csv`.
- Hay **{int(df.isna().sum().sum())} valores nulos** y **{int(df.duplicated().sum())} duplicados exactos**.
- Se detectaron **{pares_duplicados} pares repetidos ({len(duplicados)} filas) por título + autor + año** con distinto precio; se consolidan promediando el precio, lo que deja **{apariciones_consolidadas} apariciones libro-año** (documentadas en `output/tablas/02_duplicados_titulo_autor_anio.csv`).
{texto_inconsistencias}
- Los rankings de libros usan una fila por título + autor con su última aparición (**{libros_unicos_total} libros únicos**); las métricas de autores, géneros y correlaciones se calculan sobre esas unidades según se indica en cada sección.
- Se normalizaron espacios y Unicode en títulos/autores, se corrigieron los caracteres de control `U+0085` (dos autores) y `U+0092` (un título) y se unificaron alias de autores.
- Hay **{int((df['precio'] == 0).sum())} apariciones con precio 0** (**{libros_gratuitos} libros únicos gratuitos**); se informa el precio medio general y el de pago, ambos sobre libros únicos.

{tabla_markdown(diagnostico_df)}

## 2. Resumen general

{tabla_markdown(resumen)}

## 3. Hallazgos principales

- El libro con más reseñas es **{top_libro['titulo']}** de **{top_libro['autor']}**, con **{resenas_top} reseñas** y valoración **{valoracion_top}** (libro único, última aparición).
- El autor con más apariciones anuales es **{top_autor['autor']}**, con **{apariciones_top_autor} apariciones libro-año** en el top 50.
- **Ficción** concentra **{int(ficcion['apariciones'])} apariciones ({numero_es(float(ficcion['porcentaje']), 1)} %)** y una valoración media de **{rating_ficcion}**; **No ficción** suma **{int(no_ficcion['apariciones'])} apariciones** con valoración media **{rating_no_ficcion}** (valoración sobre libros únicos).
- Precio medio sobre libros únicos: **No ficción ${precio_no_ficcion}** y **Ficción ${precio_ficcion}**.
- En la serie anual, el año con mayor precio medio es **{int(anio_max_precio['anio'])}** (${precio_max_anio}) y el de menor precio medio **{int(anio_min_precio['anio'])}** (${precio_min_anio}).
- La valoración media más alta se registra en **{int(anio_max_rating['anio'])}** ({rating_max_anio}).
- Las correlaciones sobre libros únicos son {fuerza_correlaciones}: precio–valoración Pearson **r = {r_precio_rating}** y Spearman **ρ = {rho_precio_rating}**; precio–reseñas Pearson **r = {r_precio_resenas}** y Spearman **ρ = {rho_precio_resenas}**; no se puede afirmar causalidad.

## 4. Top libros por reseñas (libros únicos, última aparición)

{tabla_markdown(tablas['top_libros_resenas'])}

## 5. Top libros mejor valorados (libros únicos, mínimo {min_resenas_top} reseñas; valoración ponderada bayesiana)

La valoración ponderada combina la valoración del libro con la media global de los libros únicos, usando como peso el mínimo de reseñas exigido. El top se ordena por esa valoración ponderada.

{tabla_markdown(tablas['top_libros_valoracion'])}

## 6. Autores destacados

### Por apariciones en el ranking (apariciones consolidadas libro-año)

{tabla_markdown(tablas['autores_apariciones'])}

### Por reseñas acumuladas (libros únicos, última aparición)

`apariciones` cuenta libro-año; `libros_unicos`, títulos distintos del autor; `resenas_totales`, la suma de las reseñas de la última aparición de cada libro; `valoracion_media`, la media sobre libros únicos.

{tabla_markdown(tablas['autores_resenas'])}

## 7. Comparativa por género

Las apariciones y su porcentaje se calculan sobre apariciones consolidadas (libro-año); valoración, reseñas y precios, sobre libros únicos (última aparición).

{tabla_markdown(tablas['por_genero'])}

## 8. Evolución por año

Cada fila corresponde a las apariciones consolidadas (libro-año) de ese año; las reseñas son el valor registrado en ese año (no acumulado entre años).

{tabla_markdown(tablas['por_anio'])}

## 9. Correlaciones

Correlaciones de Pearson y Spearman calculadas sobre libros únicos (n = {libros_unicos_total}, última aparición), con p-valores bilaterales.

{tabla_markdown(correlaciones_md)}

## 10. Gráficos

"""
    titulos_graficos = {
        "01_top_libros_resenas": "Top 10 libros por reseñas",
        "02_distribucion_precios": "Distribución de precios (libros únicos)",
        "03_precio_por_genero": "Precio por género (libros únicos)",
        "04_evolucion_anual": "Evolución anual de precio y valoración",
        "05_comparativa_generos": "Comparativa Ficción vs No ficción",
        "06_precio_vs_valoracion": "Precio vs valoración (libros únicos; Spearman y Pearson)",
        "07_top_autores": "Autores con más apariciones",
    }
    for i, grafico in enumerate(graficos, start=1):
        titulo = titulos_graficos.get(grafico.stem, grafico.stem.replace("_", " ").capitalize())
        contenido += f"### Gráfico {i}: {titulo}\n\n![{grafico.stem}](graficos/{grafico.name})\n\n"

    contenido += """## 11. Limitaciones

- Los datos representan el top 50 anual de Amazon, no unidades de venta reales.
- Un libro puede aparecer varios años; las apariciones se consolidan por libro-año y las métricas de libros usan la última aparición.
- Algunos libros presentan reseñas o valoración distintas entre años; las métricas de libros usan la última aparición.
- Las reseñas son contadores acumulados por libro; no se suman entre años, por lo que los totales usan la última aparición de cada libro único.
- Los 3 pares repetidos por título + autor + año con distinto precio se consolidan promediando el precio.
- Los precios son históricos (2009–2019) y pueden incluir libros gratuitos.
- Las valoraciones son altas y poco dispersas; las correlaciones son débiles y no implican causalidad.

## 12. Cómo reproducir

```bash
python3 -m pip install -r requirements.txt
python3 -m analisis_amazon
```
"""
    ruta.write_text(contenido, encoding="utf-8")
    return ruta
