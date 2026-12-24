"""Lanzador de compatibilidad: ejecuta el análisis con ``python3 analisis.py``."""

from __future__ import annotations

from analisis_amazon.__main__ import main
from analisis_amazon.datos import cargar_datos  # reexportado para compatibilidad

if __name__ == "__main__":
    main()
