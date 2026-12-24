# Análisis de los libros más vendidos de Amazon (2009–2019)

[![CI](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml/badge.svg)](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml)

Análisis exploratorio con **pandas** del dataset **Amazon Top 50 Bestselling Books 2009–2019** de Kaggle. El paquete `analisis_amazon` carga y limpia el CSV, calcula métricas por libro, autor, género y año, genera 7 gráficos y produce el informe `output/reporte.md`.

## Dataset

- **Fuente:** [Amazon Top 50 Bestselling Books 2009–2019 — Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019)
- **Archivo:** `data/amazon_bestsellers.csv` — 550 filas, 7 columnas, sin valores nulos (351 libros únicos y 248 autores).
- **Columnas originales:** `Name`, `Author`, `User Rating`, `Reviews`, `Price`, `Year`, `Genre`.

## Requisitos y ejecución

No requiere compilación. Requiere **Python 3.10 o superior** (probado con Python 3.14). Desde la raíz del repositorio:

```bash
git clone https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto.git
cd analisis_mas_ventas_producto
python3 -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
python3 -m pip install -r requirements.txt
python3 -m analisis_amazon
```

El comando `python3 -m analisis_amazon` regenera todas las salidas en `output/` e imprime las rutas del informe, las tablas y los gráficos. Para ejecutar las pruebas:

```bash
python3 -m pytest
```

## Estructura

```text
analisis_mas_ventas_producto/
├── analisis_amazon/        # paquete: config, datos, análisis, gráficos y reporte
│   └── __main__.py         # punto de entrada: python3 -m analisis_amazon
├── data/                   # CSV de entrada
├── output/                 # salidas generadas (informe, 12 CSV y 7 PNG)
├── tests/                  # pruebas de invariantes
├── .github/workflows/      # CI: ejecuta el análisis y los tests
├── LICENSE                 # licencia MIT
├── README.md
└── requirements.txt
```

## Salidas generadas (`output/`)

- `reporte.md`: informe principal con tablas y gráficos embebidos.
- `tablas/`: 12 tablas CSV con los resultados.
- `graficos/`: 7 gráficos PNG.
- `README.md`: índice de todos los artefactos.

Los artefactos se versionan a propósito para consultarlos desde GitHub, pero no se editan a mano: `reporte.md`, `tablas/` y `graficos/` se sobrescriben al ejecutar `python3 -m analisis_amazon`.

## Análisis y resultados

El flujo cubre: carga y diagnóstico → limpieza → análisis por libro, autor, género y año → visualizaciones → informe.

- **550 registros**, **351 libros únicos** y **248 autores** (2009–2019).
- Valoración media **4,62**; precio medio **13,10 USD** (13,39 sin los 12 libros gratuitos).
- Libro con más reseñas: *Where the Crawdads Sing* (87 841); autor con más apariciones: **Jeff Kinney** (12).
- **No ficción:** 56,4 % de apariciones y precio medio 14,84 USD; **Ficción:** 43,6 % y 10,85 USD.
- El precio medio baja de 15,40 USD (2009) a 10,08 USD (2019); la valoración media sube de 4,58 a 4,74.
- Correlaciones débiles (precio–valoración r = -0,13; precio–reseñas r = -0,11), sin causalidad.

## Limitaciones

Los datos son rankings anuales del top 50 (no ventas reales); un libro puede repetirse entre años y hay 3 pares duplicados por título + autor + año; los precios son históricos y las valoraciones tienen poca variabilidad y están sesgadas al alza. **Ampliaciones:** notebook interactivo, dashboard HTML o datos más recientes.

## Licencia y fuente de datos

Código bajo licencia [MIT](LICENSE). Dataset «Amazon Top 50 Bestselling Books 2009–2019» de [Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019); los derechos pertenecen a sus autores originales y se incluye en `data/amazon_bestsellers.csv` con fines educativos citando la fuente.
