"""Rutas y constantes de configuración del proyecto."""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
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

COLUMNAS_ESPERADAS = ["titulo", "autor", "valoracion", "resenas", "precio", "anio", "genero"]

ALIAS_AUTORES = {
    "J. K. Rowling": "J.K. Rowling",
    "George R.R. Martin": "George R. R. Martin",
}

# Caracteres de control del CSV original y su reemplazo
REEMPLAZOS_TEXTO = {
    "\x85": "…",  # dos autores
    "\x92": "’",  # un título
}

# Reglas de validación de datos
VALORACION_MIN = 1
VALORACION_MAX = 5
PRECIO_MIN = 0
RESENAS_MIN = 1
ANIO_MIN = 2009
ANIO_MAX = 2019

# Parámetros del análisis
TOP_N = 10
MIN_RESENAS_TOP_VALORACION = 10_000
PRECIO_EXTREMO = 50

# Estilo de los gráficos
COLORES = {
    "principal": "#0369a1",
    "secundario": "#0891b2",
    "acento": "#d97706",
    "etiqueta": "#334155",
    "genero": {"Ficción": "#0369a1", "No ficción": "#d97706"},
}
DPI_GRAFICOS = 150
BINS_PRECIO = 24
YLIM_VALORACION = (4.45, 4.8)
ACORTAR_TITULO_MAX = 42
