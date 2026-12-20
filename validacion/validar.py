"""Valida las estimaciones en Python contra cifras de referencia del INE Chile.

Tolerancia documentada: <= 1 minuto (0.017 h) para tiempos promedio.
Retorna código de salida distinto de 0 si algún indicador supera la tolerancia.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REF_PATH = ROOT / "validacion" / "referencia" / "principales_resultados_ii_enut_2023.csv"
TOLERANCIA_MINUTOS = 1.0


def ejecutar_validacion(tidy_csv: Path) -> int:
    if not tidy_csv.exists():
        print(f"[validacion] ERROR: no existe {tidy_csv}. Ejecuta primero `python -m src.cli run`.")
        return 1
    if not REF_PATH.exists():
        print(f"[validacion] ERROR: no existe tabla de referencia {REF_PATH}.")
        return 1

    tidy = pd.read_csv(tidy_csv)
    ref = pd.read_csv(REF_PATH)

    print("=== Validación ENUT 2023 (Python vs cifras oficiales publicadas INE) ===")
    print(f"Tolerancia: <= {TOLERANCIA_MINUTOS:.1f} minuto(s) en tiempos promedio\n")

    fallas = 0
    for _, row in ref.iterrows():
        sub = tidy[
            (tidy["cuadro"] == row["cuadro"])
            & (tidy["periodo_dia"] == row["periodo_dia"])
            & (tidy["categoria"] == row["categoria"])
            & (tidy["sexo"] == row["sexo"])
            & (tidy["indicador"] == row["indicador"])
        ]
        if sub.empty:
            print(f"[MISS] {row['cuadro']} / {row['categoria']} / {row['sexo']}: sin fila en tidy")
            fallas += 1
            continue

        est = float(sub.iloc[0]["estimacion"])
        hhmm_est = str(sub.iloc[0]["hhmm"])
        ref_val = float(row["valor_ref_horas"])
        diff_min = abs(est - ref_val) * 60.0
        ok = diff_min <= TOLERANCIA_MINUTOS
        estado = "PASS" if ok else "FAIL"
        print(
            f"[{estado}] {row['cuadro']} | {row['categoria']} | {row['sexo']} | "
            f"Python={hhmm_est} ({est:.4f} h) vs INE={row['hhmm_ref']} ({ref_val:.4f} h) | "
            f"diff={diff_min:.2f} min"
        )
        if not ok:
            fallas += 1

    print(f"\nResultado: {len(ref) - fallas}/{len(ref)} indicadores dentro de tolerancia.")
    return 0 if fallas == 0 else 2


if __name__ == "__main__":
    default_csv = ROOT / "output" / "clean" / "enut_2023_tidy.csv"
    csv_arg = Path(sys.argv[1]) if len(sys.argv) > 1 else default_csv
    sys.exit(ejecutar_validacion(csv_arg))
