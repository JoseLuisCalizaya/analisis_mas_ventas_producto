# Análisis de los libros más vendidos de Amazon (2009–2019)

## 1. Carga y diagnóstico

- **Fuente:** Amazon Top 50 Bestselling Books 2009–2019 (Kaggle).
- **Archivo:** `data/amazon_bestsellers.csv`.
- Se cargaron **550 registros** y **7 columnas** con `pandas.read_csv`.
- Hay **0 valores nulos** y **0 duplicados exactos**.
- Se detectaron **3 pares repetidos (6 filas) por título + autor + año** con distinto precio; se consolidan promediando el precio, lo que deja **547 apariciones libro-año** (documentadas en `output/tablas/02_duplicados_titulo_autor_anio.csv`).
- Se detectaron **1 libro** con reseñas o valoración distintas entre años (*The 7 Habits of Highly Effective People: Powerful Lessons in Personal Change* (Stephen R. Covey)); para las métricas de libros se usa su última aparición.
- Los rankings de libros usan una fila por título + autor con su última aparición (**351 libros únicos**); las métricas de autores, géneros y correlaciones se calculan sobre esas unidades según se indica en cada sección.
- Se normalizaron espacios y Unicode en títulos/autores, se corrigieron los caracteres de control `U+0085` (dos autores) y `U+0092` (un título) y se unificaron alias de autores.
- Hay **12 apariciones con precio 0** (**8 libros únicos gratuitos**); se informa el precio medio general y el de pago, ambos sobre libros únicos.

| metrica | valor |
| --- | --- |
| Filas del CSV | 550 |
| Apariciones consolidadas (libro-año) | 547 |
| Columnas | 7 |
| Años | 11 |
| Rango de años | 2009–2019 |
| Libros únicos (título + autor) | 351 |
| Autores únicos | 246 |
| Géneros | Ficción, No ficción |
| Valores nulos | 0 |
| Duplicados exactos | 0 |
| Pares repetidos (título + autor + año) | 3 |
| Filas repetidas (título + autor + año) | 6 |
| Libros con reseñas o valoración variables entre años | 1 |
| Apariciones con precio 0 | 12 |
| Valoración mínima | 3,30 |
| Valoración máxima | 4,90 |
| Precio mínimo | 0,00 |
| Precio máximo | 105,00 |
| Reseñas mínimas | 37 |
| Reseñas máximas | 87.841 |

## 2. Resumen general

| metrica | valor |
| --- | --- |
| Filas del CSV | 550 |
| Apariciones consolidadas (libro-año) | 547 |
| Años analizados | 2009–2019 |
| Libros únicos (título + autor) | 351 |
| Autores únicos | 246 |
| Valoración media (libros únicos) | 4,61 |
| Valoración mediana (libros únicos) | 4,60 |
| Reseñas totales (última aparición por libro) | 3.435.089 |
| Reseñas promedio (libros únicos) | 9.786,58 |
| Reseñas medianas (libros únicos) | 6.310,00 |
| Precio medio (libros únicos) | 12,98 |
| Precio mediano (libros únicos) | 11,00 |
| Precio medio sin libros gratuitos (libros únicos) | 13,29 |
| Libros gratuitos (precio 0) | 8 |

## 3. Hallazgos principales

- El libro con más reseñas es **Where the Crawdads Sing** de **Delia Owens**, con **87.841 reseñas** y valoración **4,80** (libro único, última aparición).
- El autor con más apariciones anuales es **Jeff Kinney**, con **12 apariciones libro-año** en el top 50.
- **Ficción** concentra **238 apariciones (43,5 %)** y una valoración media de **4,62**; **No ficción** suma **309 apariciones** con valoración media **4,60** (valoración sobre libros únicos).
- Precio medio sobre libros únicos: **No ficción $13,71** y **Ficción $12,12**.
- En la serie anual, el año con mayor precio medio es **2009** ($15,40) y el de menor precio medio **2019** ($10,08).
- La valoración media más alta se registra en **2019** (4,74).
- Las correlaciones sobre libros únicos son débiles: precio–valoración Pearson **r = -0,03** y Spearman **ρ = -0,09**; precio–reseñas Pearson **r = -0,04** y Spearman **ρ = -0,06**; no se puede afirmar causalidad.

## 4. Top libros por reseñas (libros únicos, última aparición)

| titulo | autor | valoracion | resenas | precio | anio | genero |
| --- | --- | --- | --- | --- | --- | --- |
| Where the Crawdads Sing | Delia Owens | 4,80 | 87.841 | 15,00 | 2019 | Ficción |
| The Girl on the Train | Paula Hawkins | 4,10 | 79.446 | 7,00 | 2016 | Ficción |
| Becoming | Michelle Obama | 4,80 | 61.133 | 11,00 | 2019 | No ficción |
| Gone Girl | Gillian Flynn | 4,00 | 57.271 | 9,00 | 2014 | Ficción |
| The Fault in Our Stars | John Green | 4,70 | 50.482 | 10,00 | 2014 | Ficción |
| The Nightingale: A Novel | Kristin Hannah | 4,80 | 49.288 | 11,00 | 2016 | Ficción |
| Fifty Shades of Grey: Book One of the Fifty Shades Trilogy (Fifty Shades of Grey Series) | E L James | 3,80 | 47.265 | 14,00 | 2013 | Ficción |
| The Martian | Andy Weir | 4,70 | 39.459 | 9,00 | 2015 | Ficción |
| All the Light We Cannot See | Anthony Doerr | 4,60 | 36.348 | 14,00 | 2015 | Ficción |
| The Alchemist | Paulo Coelho | 4,70 | 35.799 | 39,00 | 2014 | Ficción |

## 5. Top libros mejor valorados (libros únicos, mínimo 10 000 reseñas; valoración ponderada bayesiana)

La valoración ponderada combina la valoración del libro con la media global de los libros únicos, usando como peso el mínimo de reseñas exigido. El top se ordena por esa valoración ponderada.

| titulo | autor | valoracion | valoracion_ponderada | resenas | precio | anio | genero |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Oh, the Places You'll Go! | Dr. Seuss | 4,90 | 4,809 | 21.834 | 8,00 | 2019 | Ficción |
| Harry Potter and the Chamber of Secrets: The Illustrated Edition (Harry Potter, Book 2) | J.K. Rowling | 4,90 | 4,802 | 19.622 | 30,00 | 2016 | Ficción |
| Jesus Calling: Enjoying Peace in His Presence (with Scripture References) | Sarah Young | 4,90 | 4,802 | 19.576 | 8,00 | 2016 | No ficción |
| The Very Hungry Caterpillar | Eric Carle | 4,90 | 4,802 | 19.546 | 5,00 | 2019 | Ficción |
| Brown Bear, Brown Bear, What Do You See? | Bill Martin Jr. | 4,90 | 4,781 | 14.344 | 5,00 | 2019 | Ficción |
| Where the Crawdads Sing | Delia Owens | 4,80 | 4,780 | 87.841 | 15,00 | 2019 | Ficción |
| Becoming | Michelle Obama | 4,80 | 4,773 | 61.133 | 11,00 | 2019 | No ficción |
| Dog Man: Fetch-22: From the Creator of Captain Underpants (Dog Man #8) | Dav Pilkey | 4,90 | 4,771 | 12.619 | 8,00 | 2019 | Ficción |
| The Nightingale: A Novel | Kristin Hannah | 4,80 | 4,768 | 49.288 | 11,00 | 2016 | Ficción |
| Last Week Tonight with John Oliver Presents A Day in the Life of Marlon Bundo (Better Bundo Book, LGBT Children’s Book) | Jill Twiss | 4,90 | 4,767 | 11.881 | 13,00 | 2018 | Ficción |

## 6. Autores destacados

### Por apariciones en el ranking (apariciones consolidadas libro-año)

| autor | apariciones |
| --- | --- |
| Jeff Kinney | 12 |
| Gary Chapman | 11 |
| Rick Riordan | 11 |
| Suzanne Collins | 11 |
| American Psychological Association | 10 |
| Dr. Seuss | 9 |
| Gallup | 9 |
| J.K. Rowling | 8 |
| Rob Elliott | 8 |
| Bill O'Reilly | 7 |

### Por reseñas acumuladas (libros únicos, última aparición)

`apariciones` cuenta libro-año; `libros_unicos`, títulos distintos del autor; `resenas_totales`, la suma de las reseñas de la última aparición de cada libro; `valoracion_media`, la media sobre libros únicos.

| autor | apariciones | libros_unicos | resenas_totales | valoracion_media |
| --- | --- | --- | --- | --- |
| E L James | 6 | 5 | 130.746 | 4,32 |
| Suzanne Collins | 11 | 5 | 130.548 | 4,68 |
| J.K. Rowling | 8 | 8 | 91.764 | 4,55 |
| Delia Owens | 1 | 1 | 87.841 | 4,80 |
| Paula Hawkins | 2 | 1 | 79.446 | 4,10 |
| Jeff Kinney | 12 | 12 | 67.482 | 4,80 |
| Michelle Obama | 2 | 1 | 61.133 | 4,80 |
| John Grisham | 5 | 5 | 60.961 | 4,40 |
| John Green | 4 | 2 | 58.973 | 4,60 |
| Dan Brown | 3 | 3 | 57.302 | 4,20 |

## 7. Comparativa por género

Las apariciones y su porcentaje se calculan sobre apariciones consolidadas (libro-año); valoración, reseñas y precios, sobre libros únicos (última aparición).

| genero | porcentaje | apariciones | libros_unicos | valoracion_media | valoracion_mediana | resenas_promedio | resenas_totales | precio_medio | precio_mediano |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No ficción | 56,5 | 309 | 191 | 4,60 | 4,60 | 7.001,66 | 1.337.318 | 13,71 | 12,00 |
| Ficción | 43,5 | 238 | 160 | 4,62 | 4,70 | 13.111,07 | 2.097.771 | 12,12 | 10,00 |

## 8. Evolución por año

Cada fila corresponde a las apariciones consolidadas (libro-año) de ese año; las reseñas son el valor registrado en ese año (no acumulado entre años).

| anio | apariciones | valoracion_media | resenas_promedio_anio | resenas_totales_anio | precio_medio | precio_mediano |
| --- | --- | --- | --- | --- | --- | --- |
| 2009 | 50 | 4,58 | 4.710,12 | 235.506 | 15,40 | 12,00 |
| 2010 | 50 | 4,56 | 5.479,62 | 273.981 | 13,48 | 12,50 |
| 2011 | 49 | 4,55 | 7.983,06 | 391.170 | 15,26 | 13,00 |
| 2012 | 50 | 4,53 | 13.090,92 | 654.546 | 15,30 | 13,00 |
| 2013 | 50 | 4,55 | 13.098,14 | 654.907 | 14,60 | 12,50 |
| 2014 | 48 | 4,62 | 14.850,88 | 712.842 | 14,74 | 10,00 |
| 2015 | 50 | 4,65 | 14.233,38 | 711.669 | 10,42 | 9,00 |
| 2016 | 50 | 4,68 | 14.196,00 | 709.800 | 13,18 | 9,00 |
| 2017 | 50 | 4,66 | 12.888,40 | 644.420 | 11,38 | 9,00 |
| 2018 | 50 | 4,67 | 13.930,42 | 696.521 | 10,52 | 8,00 |
| 2019 | 50 | 4,74 | 15.898,34 | 794.917 | 10,08 | 10,00 |

## 9. Correlaciones

Correlaciones de Pearson y Spearman calculadas sobre libros únicos (n = 351, última aparición), con p-valores bilaterales.

| variable_1 | variable_2 | pearson | spearman | p_pearson | p_spearman |
| --- | --- | --- | --- | --- | --- |
| valoracion | resenas | -0,06 | 0,11 | 0,2945 | 0,0449 |
| valoracion | precio | -0,03 | -0,09 | 0,6327 | 0,1018 |
| valoracion | anio | 0,24 | 0,28 | <0,0001 | <0,0001 |
| resenas | precio | -0,04 | -0,06 | 0,4111 | 0,2445 |
| resenas | anio | 0,32 | 0,48 | <0,0001 | <0,0001 |
| precio | anio | -0,13 | -0,18 | 0,0157 | 0,0006 |

## 10. Gráficos

### Gráfico 1: Top 10 libros por reseñas

![01_top_libros_resenas](graficos/01_top_libros_resenas.png)

### Gráfico 2: Distribución de precios (libros únicos)

![02_distribucion_precios](graficos/02_distribucion_precios.png)

### Gráfico 3: Precio por género (libros únicos)

![03_precio_por_genero](graficos/03_precio_por_genero.png)

### Gráfico 4: Evolución anual de precio y valoración

![04_evolucion_anual](graficos/04_evolucion_anual.png)

### Gráfico 5: Comparativa Ficción vs No ficción

![05_comparativa_generos](graficos/05_comparativa_generos.png)

### Gráfico 6: Precio vs valoración (libros únicos; Spearman y Pearson)

![06_precio_vs_valoracion](graficos/06_precio_vs_valoracion.png)

### Gráfico 7: Autores con más apariciones

![07_top_autores](graficos/07_top_autores.png)

## 11. Limitaciones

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
