"""Estimadores con diseño muestral complejo (linealización de Taylor) para II ENUT 2023.

Implementación equivalente a ``survey::svydesign(strata=~varstrat, id=~varunit, weights=~fe_cut)``
con ``options(survey.lonely.psu = "certainty")``.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.lectura import (
    CAE_LABELS,
    REGION_ORD_LABELS,
    SEXO_LABELS,
    TR_EDAD_LABELS,
)

Z_95 = 1.959963984540054


def horas_a_hhmm(horas: float | None) -> str:
    """Convierte horas decimales a formato ``HH:MM`` redondeando al minuto."""
    if horas is None or not np.isfinite(horas):
        return ""
    sign = "-" if horas < 0 else ""
    total_min = int(round(abs(horas) * 60))
    hh, mm = divmod(total_min, 60)
    return f"{sign}{hh:02d}:{mm:02d}"


def survey_mean(
    df: pd.DataFrame,
    value_col: str,
    domain_mask: pd.Series | None = None,
    weight_col: str = "fe_cut",
    strata_col: str = "varstrat",
    psu_col: str = "varunit",
) -> dict[str, float | int]:
    """Media de dominio con error estándar por linealización de Taylor.

    Respeta ``lonely.psu = "certainty"`` (los estratos con una sola PSU
    aportan varianza cero).
    """
    valid = df[value_col].notna() & df[weight_col].notna() & (df[weight_col] > 0)
    if domain_mask is not None:
        valid = valid & domain_mask.fillna(False)

    n_sample = int(valid.sum())
    if n_sample == 0:
        return {
            "estimate": float("nan"),
            "se": float("nan"),
            "ci_low": float("nan"),
            "ci_upp": float("nan"),
            "n_sample": 0,
            "n_weighted": 0.0,
            "cv": float("nan"),
        }

    w_all = df[weight_col].fillna(0.0).to_numpy(dtype=np.float64)
    in_dom = valid.to_numpy(dtype=bool)
    y_all = df[value_col].fillna(0.0).to_numpy(dtype=np.float64)

    w_dom = np.where(in_dom, w_all, 0.0)
    total_w = float(w_dom.sum())
    est = float((w_dom * y_all).sum() / total_w)

    # Residual linealizado de la razón (ratio estimator) en el universo completo
    u = np.where(in_dom, w_all * (y_all - est) / total_w, 0.0)

    tmp = pd.DataFrame(
        {
            "strata": df[strata_col].to_numpy(),
            "psu": df[psu_col].to_numpy(),
            "u": u,
        }
    )
    psu_totals = tmp.groupby(["strata", "psu"], sort=False, observed=True)["u"].sum()
    psu_df = psu_totals.reset_index()

    var_total = 0.0
    for _, grp in psu_df.groupby("strata", sort=False, observed=True):
        m = len(grp)
        if m <= 1:
            # lonely.psu = "certainty"
            continue
        vals = grp["u"].to_numpy(dtype=np.float64)
        mean_val = float(vals.mean())
        var_total += (m / (m - 1)) * float(((vals - mean_val) ** 2).sum())

    se = float(np.sqrt(max(var_total, 0.0)))
    ci_low = est - Z_95 * se
    ci_upp = est + Z_95 * se
    cv = (se / abs(est) * 100.0) if est != 0 else float("nan")

    return {
        "estimate": est,
        "se": se,
        "ci_low": ci_low,
        "ci_upp": ci_upp,
        "n_sample": n_sample,
        "n_weighted": total_w,
        "cv": cv,
    }


def _row(
    cuadro: str,
    periodo_dia: str,
    dimension: str,
    categoria: str,
    sexo: str,
    indicador: str,
    stats: dict[str, float | int],
    unidad: str,
    scale: float = 1.0,
) -> dict[str, object]:
    est = float(stats["estimate"]) * scale
    low = float(stats["ci_low"]) * scale
    upp = float(stats["ci_upp"]) * scale
    return {
        "cuadro": cuadro,
        "periodo_dia": periodo_dia,
        "dimension": dimension,
        "categoria": categoria,
        "sexo": sexo,
        "indicador": indicador,
        "estimacion": round(est, 4) if np.isfinite(est) else np.nan,
        "hhmm": horas_a_hhmm(est) if unidad == "horas" else "",
        "unidad": unidad,
        "ic_inf": round(low, 4) if np.isfinite(low) else np.nan,
        "ic_sup": round(upp, 4) if np.isfinite(upp) else np.nan,
        "n_muestral": int(stats["n_sample"]),
        "n_expandido": round(float(stats["n_weighted"]), 1),
    }


def estimar_cuadros_principales(
    enut: pd.DataFrame,
    enut_ts: pd.DataFrame,
) -> pd.DataFrame:
    """Calcula los 5 cuadros principales de la II ENUT 2023 en formato largo/tidy."""
    rows: list[dict[str, object]] = []
    sex_items = [(1, SEXO_LABELS[1]), (2, SEXO_LABELS[2]), (None, "Total")]

    # 1. Tiempo social promedio por sexo y grupo de actividades (día de semana)
    vars_ts = [
        ("t_cpaf_ds", "Cuidados personales"),
        ("t_toed_ds", "Trabajo en la ocupación y educación"),
        ("t_tnr_ds", "Trabajo no remunerado"),
        ("t_vsyomcm_ds", "Ocio, vida social y uso de MCM"),
    ]
    for col, label in vars_ts:
        if col not in enut_ts.columns:
            continue
        for sex_code, sex_label in sex_items:
            mask = None if sex_code is None else (enut_ts["sexo"] == sex_code)
            stats = survey_mean(enut_ts, col, mask)
            rows.append(
                _row(
                    "ts_sexo",
                    "ds",
                    "actividad",
                    label,
                    sex_label,
                    "tiempo_promedio",
                    stats,
                    "horas",
                )
            )

    # 2. Carga global de trabajo (CGT) por sexo: ds, fds y dt
    # Subpoblación: personas ocupadas de 15+ con tiempo en ambos trabajos (TO y TNR)
    for dia in ("ds", "fds", "dt"):
        to_col = f"t_to_{dia}"
        tnr_col = f"t_tnr_{dia}"
        cgt_col = f"t_cgt_{dia}"
        if not all(c in enut.columns for c in (to_col, tnr_col, cgt_col)):
            continue
        sub_mask = (
            (enut["edad"] >= 15)
            & (enut["cae"] == 2)
            & enut[to_col].notna()
            & enut[tnr_col].notna()
        )
        for comp_col, comp_label in (
            (cgt_col, "Carga global de trabajo"),
            (to_col, "Trabajo en la ocupación"),
            (tnr_col, "Trabajo no remunerado"),
        ):
            for sex_code, sex_label in sex_items:
                mask = sub_mask if sex_code is None else (sub_mask & (enut["sexo"] == sex_code))
                stats = survey_mean(enut, comp_col, mask)
                rows.append(
                    _row(
                        "cgt_sexo",
                        dia,
                        "componente_cgt",
                        comp_label,
                        sex_label,
                        "tiempo_promedio",
                        stats,
                        "horas",
                    )
                )

    # 3. Trabajo no remunerado (TNR) nacional y por región (población 12+, día tipo)
    for dia in ("dt", "ds"):
        t_col = f"t_tnr_{dia}"
        p_col = f"p_tnr_{dia}"
        if t_col not in enut.columns:
            continue
        # Nacional primero (para validación y análisis)
        for sex_code, sex_label in sex_items:
            mask = None if sex_code is None else (enut["sexo"] == sex_code)
            stats_t = survey_mean(enut, t_col, mask)
            rows.append(
                _row(
                    "tnr_region",
                    dia,
                    "region",
                    "Total país",
                    sex_label,
                    "tiempo_promedio",
                    stats_t,
                    "horas",
                )
            )
            if p_col in enut.columns:
                stats_p = survey_mean(enut, p_col, mask)
                rows.append(
                    _row(
                        "tnr_region",
                        dia,
                        "region",
                        "Total país",
                        sex_label,
                        "participacion",
                        stats_p,
                        "porcentaje",
                        scale=100.0,
                    )
                )
        # Por región (1..16)
        for reg_code, reg_label in REGION_ORD_LABELS.items():
            reg_mask = enut["region_ord"] == reg_code
            for sex_code, sex_label in sex_items:
                mask = reg_mask if sex_code is None else (reg_mask & (enut["sexo"] == sex_code))
                stats_t = survey_mean(enut, t_col, mask)
                rows.append(
                    _row(
                        "tnr_region",
                        dia,
                        "region",
                        reg_label,
                        sex_label,
                        "tiempo_promedio",
                        stats_t,
                        "horas",
                    )
                )
                if p_col in enut.columns:
                    stats_p = survey_mean(enut, p_col, mask)
                    rows.append(
                        _row(
                            "tnr_region",
                            dia,
                            "region",
                            reg_label,
                            sex_label,
                            "participacion",
                            stats_p,
                            "porcentaje",
                            scale=100.0,
                        )
                    )

    # 4. Carga global de trabajo por sexo y tramo etario (ds y fds)
    for dia in ("ds", "fds"):
        to_col = f"t_to_{dia}"
        tnr_col = f"t_tnr_{dia}"
        cgt_col = f"t_cgt_{dia}"
        if not all(c in enut.columns for c in (to_col, tnr_col, cgt_col, "tr_edad")):
            continue
        sub_mask = (
            (enut["edad"] >= 15)
            & (enut["cae"] == 2)
            & enut[to_col].notna()
            & enut[tnr_col].notna()
        )
        for edad_code, edad_label in TR_EDAD_LABELS.items():
            e_mask = sub_mask & (enut["tr_edad"] == edad_code)
            for sex_code, sex_label in sex_items:
                mask = e_mask if sex_code is None else (e_mask & (enut["sexo"] == sex_code))
                stats = survey_mean(enut, cgt_col, mask)
                if stats["n_sample"] == 0:
                    continue
                rows.append(
                    _row(
                        "cgt_edad",
                        dia,
                        "tramo_edad",
                        edad_label,
                        sex_label,
                        "tiempo_promedio",
                        stats,
                        "horas",
                    )
                )

    # 5. Participación y tiempo promedio en TNR por condición de actividad económica (CAE)
    if "t_tnr_ds" in enut.columns and "cae" in enut.columns:
        for cae_code in (2, 3, 4):
            cae_label = CAE_LABELS[cae_code]
            c_mask = enut["cae"] == cae_code
            for sex_code, sex_label in sex_items:
                mask = c_mask if sex_code is None else (c_mask & (enut["sexo"] == sex_code))
                stats_t = survey_mean(enut, "t_tnr_ds", mask)
                rows.append(
                    _row(
                        "tnr_cae",
                        "ds",
                        "cae",
                        cae_label,
                        sex_label,
                        "tiempo_promedio",
                        stats_t,
                        "horas",
                    )
                )
                if "p_tnr_ds" in enut.columns:
                    stats_p = survey_mean(enut, "p_tnr_ds", mask)
                    rows.append(
                        _row(
                            "tnr_cae",
                            "ds",
                            "cae",
                            cae_label,
                            sex_label,
                            "participacion",
                            stats_p,
                            "porcentaje",
                            scale=100.0,
                        )
                    )

    return pd.DataFrame(rows)
