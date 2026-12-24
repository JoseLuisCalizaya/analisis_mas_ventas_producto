# Análisis de los libros más vendidos de Amazon (2009–2019)

[![CI](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml/badge.svg)](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml)

Proyecto de análisis exploratorio de datos con **pandas** sobre el dataset clásico de **Amazon Top 50 Bestselling Books 2009–2019** de Kaggle.

El paquete `analisis_amazon` carga el CSV, valida y limpia los datos, calcula métricas por libro, autor, género y año, genera gráficos y produce un informe en Markdown con las tablas principales.

## Dataset

- **Fuente:** [Amazon Top 50 Bestselling Books 2009–2019 — Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019)
- **Archivo local:** `data/amazon_bestsellers.csv`
- **Registros:** 550 filas (50 libros por año × 11 años), 7 columnas, sin valores nulos.
- **Columnas originales:** `Name`, `Author`, `User Rating`, `Reviews`, `Price`, `Year`, `Genre`.

## Estructura

```text
analisis_mas_ventas_producto/
├── .github/
│   └── workflows/
│       └── ci.yml              # CI: ejecuta el análisis y los tests en push/PR
├── analisis_amazon/
│   ├── __init__.py
│   ├── __main__.py             # punto de entrada: python3 -m analisis_amazon
│   ├── config.py               # rutas y constantes del proyecto
│   ├── datos.py                # carga, limpieza y persistencia
│   ├── analisis.py             # diagnóstico y cálculos
│   ├── graficos.py             # visualizaciones
│   └── reporte.py              # generación del informe Markdown
├── data/
│   └── amazon_bestsellers.csv
├── output/                     # artefactos generados por python3 -m analisis_amazon
│   ├── README.md               # índice de tablas y gráficos
│   ├── reporte.md              # informe principal
│   ├── tablas/                 # 12 tablas CSV con los resultados
│   └── graficos/               # 7 gráficos PNG
├── tests/
│   └── test_analisis.py        # pruebas de invariantes
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Salidas generadas (`output/`)

El contenido de `output/` se genera automáticamente a partir de `data/amazon_bestsellers.csv`:

- `output/reporte.md`: informe principal con las tablas y los gráficos embebidos.
- `output/tablas/`: 12 archivos CSV con los resultados del análisis.
- `output/graficos/`: 7 gráficos PNG.
- `output/README.md`: índice estático que describe cada artefacto.

Estos artefactos se versionan deliberadamente para poder consultar el informe y los gráficos directamente desde GitHub. No deben editarse a mano: `reporte.md`, `tablas/` y `graficos/` se sobrescriben al ejecutar `python3 -m analisis_amazon`. Para actualizarlos, modifica el paquete o el CSV de entrada y regenera todo con:

```bash
python3 -m analisis_amazon
```

## Requisitos y ejecución

Requiere Python 3.10 o superior (probado con Python 3.14).

```bash
git clone https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto.git
cd analisis_mas_ventas_producto
python3 -m pip install -r requirements.txt
python3 -m analisis_amazon
```

El comando imprime la ruta del informe y de las carpetas de salida. Para ver el informe puedes abrir `output/reporte.md` o los CSV/PNG generados.

## Qué hace el análisis

1. **Carga y diagnóstico**
   - Renombra columnas a español (`titulo`, `autor`, `valoracion`, `resenas`, `precio`, `anio`, `genero`).
   - Normaliza espacios en títulos y autores y corrige un carácter de control `U+0085` presente en dos autores del CSV original.
   - Comprueba nulos, duplicados exactos, rangos y años.
   - Detecta 3 pares de filas repetidas por título + autor + año con distinto precio; se conservan como ediciones/precios distintos y se documentan en `output/tablas/02_duplicados_titulo_autor_anio.csv`.
2. **Limpieza y preparación**
   - Convierte columnas numéricas a tipos adecuados.
   - Traduce géneros a `Ficción` y `No ficción`.
   - Separa el análisis de libros únicos (título + autor) del de apariciones anuales en el ranking.
3. **Análisis exploratorio**
   - Resumen general: registros, libros únicos, autores, valoración, reseñas y precios.
   - Top libros por reseñas y por valoración (con al menos 10 000 reseñas).
   - Autores con más apariciones y con más reseñas acumuladas.
   - Comparativa por género: apariciones, valoración, reseñas y precio.
   - Evolución anual de precio medio, valoración media y reseñas.
   - Correlaciones entre valoración, reseñas, precio y año.
   - Detección de precios extremos (> 50 USD) y libros con precio 0.
4. **Visualizaciones**
   - Top 10 libros por reseñas.
   - Distribución de precios.
   - Precio por género.
   - Evolución anual de precio y valoración.
   - Comparativa Ficción vs No ficción.
   - Dispersión precio vs valoración.
   - Autores con más apariciones.
5. **Informe**
   - `output/reporte.md` reúne diagnóstico, resumen, hallazgos, tablas y gráficos.

## Principales resultados

- **550 registros**, **351 libros únicos** (título + autor) y **248 autores** en **11 años** (2009–2019).
- **Valoración media:** 4,62 (mediana 4,70). Las valoraciones están muy concentradas entre 4,5 y 4,9.
- **Precio medio:** 13,10 USD (mediana 11,00 USD); sin los 12 libros con precio 0, el precio medio sube a 13,39 USD.
- **Libro con más reseñas:** *Where the Crawdads Sing* (Delia Owens), con 87 841 reseñas y valoración 4,8.
- **Autor con más apariciones:** Jeff Kinney, con 12 apariciones en el top 50.
- **Ficción:** 240 apariciones (43,6 %), valoración media 4,65 y precio medio 10,85 USD.
- **No ficción:** 310 apariciones (56,4 %), valoración media 4,60 y precio medio 14,84 USD.
- **Tendencia temporal:** el precio medio baja de 15,40 USD en 2009 a 10,08 USD en 2019; la valoración media sube de 4,58 a 4,74 en el mismo periodo.
- **Correlaciones débiles:** precio–valoración r = -0,13 y precio–reseñas r = -0,11; no implican causalidad.

## Limitaciones

- Los datos son rankings anuales del top 50, no unidades de venta reales.
- Un mismo libro puede aparecer en varios años; por eso se distingue entre apariciones y libros únicos.
- Los precios son históricos (2009–2019) y pueden reflejar promociones o libros gratuitos.
- Las valoraciones tienen poca variabilidad y están sesgadas al alza.
- La relación entre precio, reseñas y valoración es débil y no permite conclusiones causales.

## Posibles ampliaciones

- Convertir el análisis en un notebook interactivo (Jupyter) con las mismas celdas explicadas.
- Añadir un dashboard web o un informe HTML con los gráficos embebidos.
- Incorporar datos actuales de ventas o precios de otra fuente para comparar tendencias.

## Licencia y fuente de datos

- **Código:** este proyecto se distribuye bajo la licencia [MIT](LICENSE).
- **Dataset:** «Amazon Top 50 Bestselling Books 2009–2019», disponible en [Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019). Los derechos del conjunto de datos pertenecen a sus autores originales; se incluye en `data/amazon_bestsellers.csv` con fines educativos y de análisis, citando la fuente.
