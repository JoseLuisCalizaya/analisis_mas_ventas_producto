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

# Parámetros del análisis
TOP_N = 10
MIN_RESENAS_TOP_VALORACION = 10_000
PRECIO_EXTREMO = 50
