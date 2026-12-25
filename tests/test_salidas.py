"""Pruebas de integración de la generación de artefactos."""

from __future__ import annotations

from analisis_amazon import config
from analisis_amazon.__main__ import main


def test_generacion_de_artefactos(tmp_path, monkeypatch):
    """Ejecuta el flujo completo en un directorio temporal y cuenta las salidas."""
    output = tmp_path / "output"
    tablas = output / "tablas"
    graficos = output / "graficos"
    monkeypatch.setattr(config, "OUTPUT_DIR", output)
    monkeypatch.setattr(config, "TABLES_DIR", tablas)
    monkeypatch.setattr(config, "FIGURES_DIR", graficos)

    main()

    assert (output / "reporte.md").is_file()
    assert len(list(tablas.glob("*.csv"))) == 12
    assert len(list(graficos.glob("*.png"))) == 7
    encabezado = (tablas / "11_correlaciones.csv").read_text(encoding="utf-8").splitlines()[0]
    assert encabezado == "variable_1,variable_2,pearson,spearman,p_pearson,p_spearman"
    reporte = (output / "reporte.md").read_text(encoding="utf-8")
    assert "3.435.089" in reporte
    assert "6.574.305" not in reporte
    assert "## 9. Correlaciones" in reporte
