# Análisis de los libros más vendidos de Amazon (2009–2019)

[![CI](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml/badge.svg)](https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto/actions/workflows/ci.yml)

Análisis exploratorio con **pandas** del dataset **Amazon Top 50 Bestselling Books 2009–2019** de Kaggle. El paquete `analisis_amazon` carga y limpia el CSV, calcula métricas por libro, autor, género y año, genera 7 gráficos y produce el informe `output/reporte.md`.

## Dataset

- **Fuente:** [Amazon Top 50 Bestselling Books 2009–2019 — Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019)
- **Archivo:** `data/amazon_bestsellers.csv` — 550 filas, 7 columnas, sin valores nulos (547 apariciones libro-año, 351 libros únicos y 246 autores).
- **Columnas originales:** `Name`, `Author`, `User Rating`, `Reviews`, `Price`, `Year`, `Genre`.

## Requisitos y ejecución

No requiere compilación. Requiere **Python 3.12 o superior** (probado con Python 3.14; dependencias fijadas en `requirements.txt`). Desde la raíz del repositorio:

```bash
git clone https://github.com/JoseLuisCalizaya/analisis_mas_ventas_producto.git
cd analisis_mas_ventas_producto
python3 -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
python3 -m pip install -r requirements.txt
python3 -m analisis_amazon
```

El comando `python3 -m analisis_amazon` regenera todas las salidas en `output/` e imprime las rutas del informe, las tablas y los gráficos. Opcionalmente se pueden indicar otras rutas de entrada y salida:

```bash
python3 -m analisis_amazon --data ruta/libros.csv --output ruta/salidas
```

Para ejecutar las pruebas y las comprobaciones de calidad:

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest --cov=analisis_amazon --cov-report=term-missing
python3 -m ruff check .
python3 -m ruff format --check .
```

## Estructura

```text
analisis_mas_ventas_producto/
├── analisis_amazon/        # paquete: config, datos, formato, análisis, gráficos y reporte
│   └── __main__.py         # punto de entrada: python3 -m analisis_amazon
├── data/                   # CSV de entrada
├── output/                 # salidas generadas (informe, 12 CSV y 7 PNG)
├── tests/                  # pruebas de datos, análisis, formato y salidas
├── .github/workflows/      # CI: ejecuta el análisis y los tests
├── LICENSE                 # licencia MIT
├── pyproject.toml          # configuración de pytest y ruff
├── README.md
├── requirements-dev.txt    # dependencias de desarrollo (ruff, pytest-cov)
└── requirements.txt
```

## Salidas generadas (`output/`)

- `reporte.md`: informe principal con tablas y gráficos embebidos.
- `tablas/`: 12 tablas CSV con los resultados.
- `graficos/`: 7 gráficos PNG.
- `README.md`: índice de todos los artefactos.

Los artefactos se versionan a propósito para consultarlos desde GitHub, pero no se editan a mano: `reporte.md`, `tablas/` y `graficos/` se sobrescriben al ejecutar `python3 -m analisis_amazon`.

## Análisis y resultados

El flujo cubre: carga, validación y diagnóstico → limpieza y consolidación de apariciones → análisis por libro, autor, género y año (incluye valoración ponderada bayesiana y p-valores de correlación) → visualizaciones → informe.

- **550 filas del CSV** que equivalen a **547 apariciones consolidadas (libro-año)**, **351 libros únicos** y **246 autores** (2009–2019).
- Valoración media **4,61** (mediana 4,60); precio medio **12,98 USD** (13,29 sin los 8 libros únicos gratuitos); **3.435.089 reseñas** en la última aparición de cada libro.
- Libro con más reseñas: *Where the Crawdads Sing* (87 841); autor con más apariciones: **Jeff Kinney** (12 libro-año).
- **No ficción:** 56,5 % de apariciones (309) y precio medio 13,71 USD; **Ficción:** 43,5 % (238) y 12,12 USD (precios sobre libros únicos).
- El precio medio anual baja de 15,40 USD (2009) a 10,08 USD (2019); la valoración media anual sube de 4,58 a 4,74.
- Correlaciones débiles sobre libros únicos (con p-valores): precio–valoración Pearson -0,03 (p = 0,63) y Spearman -0,09 (p = 0,10); precio–reseñas Pearson -0,04 (p = 0,41) y Spearman -0,06 (p = 0,24); sin causalidad.

## Limitaciones

Los datos son rankings anuales del top 50 (no ventas reales). Un libro puede repetirse entre años: las apariciones se consolidan por libro-año (promediando el precio de los 3 pares duplicados) y las métricas de libros usan la última aparición. Las reseñas son contadores acumulados y no se suman entre años. Los precios son históricos y las valoraciones tienen poca variabilidad y están sesgadas al alza. **Ampliaciones:** notebook interactivo, dashboard HTML o datos más recientes.

## Licencia y fuente de datos

Código bajo licencia [MIT](LICENSE). Dataset «Amazon Top 50 Bestselling Books 2009–2019» de [Kaggle](https://www.kaggle.com/datasets/sootersaalu/amazon-top-50-bestselling-books-2009-2019); los derechos pertenecen a sus autores originales y se incluye en `data/amazon_bestsellers.csv` con fines educativos citando la fuente.
