"""Punto de entrada para ejecutar el análisis con ``python3 -m analisis_amazon``."""

from __future__ import annotations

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


def main() -> None:
    df = cargar_datos()
    preparados = preparar_datos(df)
    diagnostico_df, duplicados = diagnostico(preparados)
    resumen = calcular_resumen(preparados)
    tablas = calcular_analisis(preparados)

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
    guardar_tabla(tablas["correlaciones"], "11_correlaciones.csv")
    guardar_tabla(tablas["precios_extremos"], "12_precios_extremos.csv")

    graficos = generar_graficos(preparados, tablas)
    reporte = generar_reporte(
        preparados, diagnostico_df, duplicados, resumen, tablas, graficos
    )

    print(f"Análisis completado: {len(df)} registros, {len(graficos)} gráficos.")
    print(f"Informe: {reporte}")
    print(f"Tablas: {config.TABLES_DIR}")
    print(f"Gráficos: {config.FIGURES_DIR}")


if __name__ == "__main__":
    main()
