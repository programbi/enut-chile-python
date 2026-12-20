"""Análisis descriptivo adicional de ProgramBI (separado de los cuadros oficiales)."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.estimacion import horas_a_hhmm


def generar_analisis_adicional(tidy: pd.DataFrame, output_clean_dir: Path) -> dict[str, object]:
    """Calcula hallazgos descriptivos verificables sin inferencias causales."""
    hallazgos: list[str] = []
    datos: dict[str, object] = {}

    # 1. Brecha regional de género en trabajo no remunerado (día tipo, población 12+)
    reg = tidy[
        (tidy["cuadro"] == "tnr_region")
        & (tidy["periodo_dia"] == "dt")
        & (tidy["indicador"] == "tiempo_promedio")
        & (tidy["categoria"] != "Total país")
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
    ]
    if not reg.empty:
        piv = reg.pivot_table(index="categoria", columns="sexo", values="estimacion")
        if {"Mujer", "Hombre"}.issubset(piv.columns):
            piv["brecha"] = piv["Mujer"] - piv["Hombre"]
            piv = piv.sort_values("brecha", ascending=False)
            max_reg = str(piv.index[0])
            max_val = float(piv.iloc[0]["brecha"])
            min_reg = str(piv.index[-1])
            min_val = float(piv.iloc[-1]["brecha"])
            datos["brecha_tnr_region_max"] = {
                "region": max_reg,
                "brecha_horas": round(max_val, 3),
                "brecha_hhmm": horas_a_hhmm(max_val),
            }
            datos["brecha_tnr_region_min"] = {
                "region": min_reg,
                "brecha_horas": round(min_val, 3),
                "brecha_hhmm": horas_a_hhmm(min_val),
            }
            hallazgos.append(
                f"La mayor brecha de género en trabajo no remunerado (día tipo) se observa en "
                f"{max_reg} ({horas_a_hhmm(max_val)} más para mujeres que para hombres)."
            )
            hallazgos.append(
                f"La menor brecha regional en trabajo no remunerado (día tipo) corresponde a "
                f"{min_reg} ({horas_a_hhmm(min_val)} más para mujeres que para hombres)."
            )

    # 2. Diferencia de carga global entre día de semana y fin de semana
    cgt = tidy[
        (tidy["cuadro"] == "cgt_sexo")
        & (tidy["categoria"] == "Carga global de trabajo")
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
        & (tidy["periodo_dia"].isin(["ds", "fds"]))
    ]
    if not cgt.empty:
        piv_cgt = cgt.pivot_table(index="sexo", columns="periodo_dia", values="estimacion")
        if {"ds", "fds"}.issubset(piv_cgt.columns):
            for s in ("Mujer", "Hombre"):
                if s in piv_cgt.index:
                    diff = float(piv_cgt.loc[s, "ds"] - piv_cgt.loc[s, "fds"])
                    datos[f"cgt_ds_minus_fds_{s.lower()}"] = {
                        "horas": round(diff, 3),
                        "hhmm": horas_a_hhmm(diff),
                    }
                    etiqueta = "mujeres ocupadas" if s == "Mujer" else "hombres ocupados"
                    hallazgos.append(
                        f"En {etiqueta}, la carga global promedio en día de semana "
                        f"supera en {horas_a_hhmm(diff)} a la de fin de semana."
                    )

    # 3. Tramo etario con mayor carga global (día de semana, mujeres y hombres)
    edad = tidy[
        (tidy["cuadro"] == "cgt_edad")
        & (tidy["periodo_dia"] == "ds")
        & (tidy["sexo"] == "Total")
    ]
    if not edad.empty:
        top = edad.sort_values("estimacion", ascending=False).iloc[0]
        datos["cgt_pico_tramo_etario"] = {
            "tramo": str(top["categoria"]),
            "horas": float(top["estimacion"]),
            "hhmm": str(top["hhmm"]),
        }
        hallazgos.append(
            f"El tramo etario {top['categoria']} registra la mayor carga global promedio "
            f"en día de semana ({top['hhmm']})."
        )

    payload = {
        "nota": "Análisis descriptivo adicional elaborado por ProgramBI (no oficial).",
        "hallazgos": hallazgos,
        "metricas": datos,
    }
    output_clean_dir.mkdir(parents=True, exist_ok=True)
    out_json = output_clean_dir / "analisis_adicional.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload
