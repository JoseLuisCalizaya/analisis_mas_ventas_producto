# Índice de artefactos de `output/`

Este directorio contiene las salidas generadas por `python3 -m analisis_amazon` a partir de `data/amazon_bestsellers.csv`. No editar los artefactos a mano: se regeneran en cada ejecución del paquete (ver «Salidas generadas» en el [README principal](../README.md)).

- Informe principal: [reporte.md](reporte.md).
- La numeración de tablas (01–12) y de gráficos (01–07) es independiente; este índice permite relacionarlos con las secciones del informe.

## Tablas (`tablas/`)

| Archivo | Contenido | Sección del informe |
| --- | --- | --- |
| [01_diagnostico.csv](tablas/01_diagnostico.csv) | Métricas de calidad: filas del CSV, apariciones consolidadas (libro-año), columnas, años, libros y autores únicos, géneros, nulos, pares y filas repetidas, libros con reseñas o valoración variables entre años, precios 0 y rangos. | 1. Carga y diagnóstico |
| [02_duplicados_titulo_autor_anio.csv](tablas/02_duplicados_titulo_autor_anio.csv) | Filas repetidas por título + autor + año con distinto precio (3 pares, 6 filas); se consolidan promediando el precio. | 1. Carga y diagnóstico (mención) |
| [03_resumen_general.csv](tablas/03_resumen_general.csv) | Resumen general sobre libros únicos (última aparición): filas, apariciones, años, libros, autores, valoración, reseñas y precios. | 2. Resumen general |
| [04_top_libros_resenas.csv](tablas/04_top_libros_resenas.csv) | Top 10 libros por número de reseñas (libros únicos, última aparición). | 4. Top libros por reseñas |
| [05_top_libros_valoracion.csv](tablas/05_top_libros_valoracion.csv) | Top 10 libros mejor valorados (libros únicos, mínimo 10 000 reseñas) según valoración ponderada bayesiana. | 5. Top libros mejor valorados |
| [06_autores_apariciones.csv](tablas/06_autores_apariciones.csv) | Top 10 autores por apariciones en el ranking (apariciones consolidadas libro-año). | 6. Autores destacados → Por apariciones |
| [07_autores_resenas.csv](tablas/07_autores_resenas.csv) | Top 10 autores por reseñas acumuladas de sus libros únicos (última aparición) y valoración media. | 6. Autores destacados → Por reseñas acumuladas |
| [08_resumen_por_genero.csv](tablas/08_resumen_por_genero.csv) | Apariciones consolidadas y porcentaje, junto con libros únicos, valoración, reseñas y precios por género. | 7. Comparativa por género |
| [09_resumen_por_anio.csv](tablas/09_resumen_por_anio.csv) | Apariciones, valoración, reseñas del año y precios por año (apariciones consolidadas libro-año). | 8. Evolución por año |
| [10_genero_por_anio.csv](tablas/10_genero_por_anio.csv) | Conteo de apariciones por género y año sobre apariciones consolidadas (tabla cruzada). | No incluida en el informe |
| [11_correlaciones.csv](tablas/11_correlaciones.csv) | Correlaciones de Pearson y Spearman por par de variables con p-valores (libros únicos). | 9. Correlaciones |
| [12_precios_extremos.csv](tablas/12_precios_extremos.csv) | Apariciones con precio superior a 50 USD. | No incluida en el informe |

## Gráficos (`graficos/`)

| Archivo | Contenido | Sección del informe | Tabla relacionada |
| --- | --- | --- | --- |
| [01_top_libros_resenas.png](graficos/01_top_libros_resenas.png) | Barras horizontales del top 10 de libros por reseñas (libros únicos). | 10. Gráficos → Gráfico 1 | 04 |
| [02_distribucion_precios.png](graficos/02_distribucion_precios.png) | Histograma de precios de los libros únicos con media y mediana. | 10. Gráficos → Gráfico 2 | 03 |
| [03_precio_por_genero.png](graficos/03_precio_por_genero.png) | Diagrama de cajas del precio por género (libros únicos). | 10. Gráficos → Gráfico 3 | 08 |
| [04_evolucion_anual.png](graficos/04_evolucion_anual.png) | Evolución anual del precio medio y de la valoración media (apariciones consolidadas). | 10. Gráficos → Gráfico 4 | 09 |
| [05_comparativa_generos.png](graficos/05_comparativa_generos.png) | Comparativa Ficción vs No ficción: apariciones consolidadas, reseñas promedio y precio medio de libros únicos. | 10. Gráficos → Gráfico 5 | 08 |
| [06_precio_vs_valoracion.png](graficos/06_precio_vs_valoracion.png) | Dispersión de libros únicos por género con Spearman y Pearson. | 10. Gráficos → Gráfico 6 | 11 |
| [07_top_autores.png](graficos/07_top_autores.png) | Barras horizontales de los autores con más apariciones (apariciones consolidadas libro-año). | 10. Gráficos → Gráfico 7 | 06 |

## Regeneración

```bash
python3 -m analisis_amazon
```

El paquete vacía `tablas/` y `graficos/` antes de regenerarlos; no elimina este índice ni `reporte.md`.
