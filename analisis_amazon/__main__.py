"""Punto de entrada para ejecutar el análisis con ``python3 -m analisis_amazon``."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from analisis_amazon import config
from analisis_amazon.analisis import (
    calcular_analisis,
    calcular_resumen,
    diagnostico,
    preparar_datos,
)
from analisis_amazon.datos import cargar_datos, guardar_tabla, limpiar_salidas
from analisis_amazon.graficos import generar_graficos
from analisis_amazon.reporte import generar_reporte


def _crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m analisis_amazon",
        description=(
            "Analiza el CSV de libros más vendidos de Amazon y genera tablas, "
            "gráficos e informe."
        ),
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=config.DATA_PATH,
        help="Ruta del CSV de entrada (por defecto: data/amazon_bestsellers.csv).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=config.OUTPUT_DIR,
        help="Carpeta de salida (por defecto: output/).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = _crear_parser().parse_args([] if argv is None else list(argv))
    data_path: Path = args.data
    output_dir: Path = args.output
    tables_dir = output_dir / "tablas"
    figures_dir = output_dir / "graficos"

    df = cargar_datos(data_path)
    preparados = preparar_datos(df)
    diagnostico_df, duplicados = diagnostico(preparados)
    resumen = calcular_resumen(preparados)
    tablas = calcular_analisis(preparados)

    limpiar_salidas(tables_dir, figures_dir)

    guardar_tabla(diagnostico_df, "01_diagnostico.csv", tables_dir)
    guardar_tabla(duplicados, "02_duplicados_titulo_autor_anio.csv", tables_dir)
    guardar_tabla(resumen, "03_resumen_general.csv", tables_dir)
    guardar_tabla(tablas.top_libros_resenas, "04_top_libros_resenas.csv", tables_dir)
    guardar_tabla(
        tablas.top_libros_valoracion, "05_top_libros_valoracion.csv", tables_dir
    )
    guardar_tabla(
        tablas.autores_apariciones, "06_autores_apariciones.csv", tables_dir
    )
    guardar_tabla(tablas.autores_resenas, "07_autores_resenas.csv", tables_dir)
    guardar_tabla(tablas.por_genero, "08_resumen_por_genero.csv", tables_dir)
    guardar_tabla(tablas.por_anio, "09_resumen_por_anio.csv", tables_dir)
    guardar_tabla(tablas.genero_por_anio, "10_genero_por_anio.csv", tables_dir)
    guardar_tabla(tablas.correlaciones, "11_correlaciones.csv", tables_dir)
    guardar_tabla(tablas.precios_extremos, "12_precios_extremos.csv", tables_dir)

    graficos = generar_graficos(preparados, tablas, figures_dir)
    reporte = generar_reporte(
        preparados, diagnostico_df, duplicados, resumen, tablas, graficos, output_dir
    )

    print(f"Análisis completado: {len(df)} registros, {len(graficos)} gráficos.")
    print(f"Informe: {reporte}")
    print(f"Tablas: {tables_dir}")
    print(f"Gráficos: {figures_dir}")


if __name__ == "__main__":
    main(sys.argv[1:])
