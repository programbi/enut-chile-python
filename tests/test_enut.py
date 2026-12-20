"""Tests unitarios con fixtures sintéticos (sin descargar datos del INE)."""

from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.descarga import descargar_enut
from src.estimacion import horas_a_hhmm, survey_mean
from src.exportar import exportar_resultados
from src.tratamiento import reemplazar_codigo_96, tratar_enut_2023


def test_reemplazar_codigo_96():
    df = pd.DataFrame(
        {
            "t_tnr_ds": [2.0, 96.0, 4.0],
            "p_tnr_ds": [1.0, 96.0, 0.0],
            "nivel_educ": [3.0, 96.0, 2.0],
            "otra_col": [96.0, 1.0, 2.0],
        }
    )
    out = reemplazar_codigo_96(df)
    assert np.isnan(out.loc[1, "t_tnr_ds"])
    assert np.isnan(out.loc[1, "p_tnr_ds"])
    assert np.isnan(out.loc[1, "nivel_educ"])
    assert out.loc[0, "otra_col"] == 96.0


def test_tratar_enut_filtra_tiempo_y_imputa_ts():
    df = pd.DataFrame(
        {
            "tiempo": [1, 0, 1],
            "t_tnr_ds": [2.0, 5.0, 96.0],
            "t_cpaf_ds": [8.0, 8.0, np.nan],
            "to1_t_ds": [4.0, 0.0, 6.0],
        }
    )
    enut, enut_ts = tratar_enut_2023(df)
    assert len(enut) == 2
    assert np.isnan(enut["t_tnr_ds"].iloc[1])
    assert enut_ts["t_tnr_ds"].iloc[1] == 0.0
    assert enut_ts["t_cpaf_ds"].iloc[1] == 0.0
    assert enut["t_toed_ds"].tolist() == [4.0, 6.0]


def test_survey_mean_ponderada_y_lonely_psu():
    df = pd.DataFrame(
        {
            "varstrat": [1, 1, 1, 1, 2],
            "varunit": ["a", "a", "b", "b", "c"],
            "fe_cut": [10.0, 10.0, 20.0, 20.0, 10.0],
            "y": [2.0, 4.0, 6.0, 8.0, 5.0],
        }
    )
    stats = survey_mean(df, "y")
    expected = (20 + 40 + 120 + 160 + 50) / 70.0
    assert abs(float(stats["estimate"]) - expected) < 1e-9
    assert stats["n_sample"] == 5
    assert float(stats["se"]) >= 0.0
    assert float(stats["ci_low"]) <= float(stats["estimate"]) <= float(stats["ci_upp"])


def test_horas_a_hhmm():
    assert horas_a_hhmm(4.9582) == "04:57"
    assert horas_a_hhmm(2.8698) == "02:52"
    assert horas_a_hhmm(0.0) == "00:00"
    assert horas_a_hhmm(None) == ""


def test_exportar_csv_bom_parquet_y_duckdb(tmp_path: Path):
    tidy = pd.DataFrame(
        [
            {
                "cuadro": "cgt_sexo",
                "periodo_dia": "ds",
                "dimension": "componente_cgt",
                "categoria": "Carga global de trabajo",
                "sexo": "Mujer",
                "indicador": "tiempo_promedio",
                "estimacion": 10.5,
                "hhmm": "10:30",
                "unidad": "horas",
                "ic_inf": 10.2,
                "ic_sup": 10.8,
                "n_muestral": 100,
                "n_expandido": 1000.0,
            }
        ]
    )
    out = exportar_resultados(tidy, tmp_path, periodo="2023")
    raw_bytes = out["csv"].read_bytes()
    assert raw_bytes.startswith(b"\xef\xbb\xbf")
    assert out["parquet"].exists()
    assert out["duckdb"].exists()
    con = duckdb.connect(str(out["duckdb"]))
    try:
        n = con.execute("SELECT COUNT(*) FROM enut_resultados").fetchone()[0]
        assert n == 1
    finally:
        con.close()


def test_descarga_usa_cache_local(tmp_path: Path):
    p_dir = tmp_path / "2023" / "raw"
    p_dir.mkdir(parents=True)
    fake_file = p_dir / "fake.csv"
    fake_file.write_text("a,b\n1,2\n", encoding="utf-8")
    (tmp_path / "2023" / "manifest.json").write_text("{}", encoding="utf-8")

    found = descargar_enut(periodo="2023", forzar=False, input_dir=tmp_path)
    assert found == fake_file
