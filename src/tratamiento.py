"""Tratamiento de variables fiel a 02_trat.R y vars.R de INE-CHILE-OFICIAL/ENUT."""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

PATRON_VALORES_PERDIDOS = re.compile(r"(_(p|t)_|_m_|_v_|^t_|^p_)")
PATRON_VS_REC = re.compile(r"^vs(2|6|7|8|9|10)_p_(ds|fds)$")
PATRON_TOED_DS = re.compile(r"^(to|ed)\d+.*t_ds$")
PATRON_TOED_FDS = re.compile(r"^(to|ed)\d+.*t_fds$")


def reemplazar_codigo_96(df: pd.DataFrame) -> pd.DataFrame:
    """Reemplaza el código 96 (Valor Perdido) por NaN en variables de tiempo y participación."""
    out = df.copy()
    cols = [
        c for c in out.columns if PATRON_VALORES_PERDIDOS.search(c) or c == "nivel_educ"
    ]
    for col in cols:
        if pd.api.types.is_numeric_dtype(out[col]):
            mask = out[col] == 96
            if mask.any():
                out.loc[mask, col] = np.nan
    return out


def recodificar_participacion_vs(df: pd.DataFrame) -> pd.DataFrame:
    """Recodifica preguntas vs*_p_* de (1=Sí, 2=No, 96=Perdido) a (1, 0, NaN)."""
    out = df.copy()
    for col in out.columns:
        if PATRON_VS_REC.match(col) and pd.api.types.is_numeric_dtype(out[col]):
            out[col] = out[col].map({1: 1.0, 2: 0.0}).astype("float64")
    return out


def construir_variables_tiempo_social(df: pd.DataFrame) -> pd.DataFrame:
    """Construye t_toed_ds y t_toed_fds equivalentes a vars.R."""
    out = df.copy()
    cols_ds = [c for c in out.columns if PATRON_TOED_DS.match(c)]
    cols_fds = [c for c in out.columns if PATRON_TOED_FDS.match(c)]
    if cols_ds:
        out["t_toed_ds"] = out[cols_ds].sum(axis=1, skipna=True)
    if cols_fds:
        out["t_toed_fds"] = out[cols_fds].sum(axis=1, skipna=True)
    return out


def tratar_enut_2023(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ejecuta el tratamiento completo de la II ENUT 2023.

    Retorna ``(enut, enut_ts)``:
    - ``enut``: personas con cuestionario de uso del tiempo (``tiempo == 1``).
    - ``enut_ts``: vista para Tiempo Social donde los nulos de TNR y CPAF se imputan a 0.
    """
    out = reemplazar_codigo_96(df)
    out = recodificar_participacion_vs(out)
    out = construir_variables_tiempo_social(out)

    if "tiempo" in out.columns:
        out = out.loc[out["tiempo"] == 1].copy()

    enut_ts = out.copy()
    for col in ("t_tnr_ds", "t_tnr_dt", "t_cpaf_ds", "t_cpaf_dt"):
        if col in enut_ts.columns:
            enut_ts[col] = enut_ts[col].fillna(0.0)

    return out, enut_ts
