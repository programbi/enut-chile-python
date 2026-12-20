"""Gráficos editoriales a 300 DPI y social_preview.png para ENUT Chile 2023."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.estimacion import horas_a_hhmm

# Paleta editorial accesible (daltonismo y escala de grises)
COLOR_MUJER = "#0B63C5"
COLOR_HOMBRE = "#D97706"
COLOR_TOTAL = "#334155"
COLOR_TO = "#1E293B"
COLOR_TNR = "#0B63C5"
COLOR_BG = "#FFFFFF"
COLOR_GRID = "#E2E8F0"
COLOR_TEXT = "#0F172A"
COLOR_MUTED = "#475569"

FOOTER = "Fuente: INE Chile, II ENUT 2023 · Análisis en Python: programbi.com"


def _setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.8,
            "figure.facecolor": COLOR_BG,
            "axes.facecolor": COLOR_BG,
        }
    )


def _add_footer(fig: plt.Figure, text: str = FOOTER) -> None:
    fig.text(
        0.04,
        0.02,
        text,
        fontsize=8.5,
        color=COLOR_MUTED,
        ha="left",
        va="bottom",
    )


def generar_graficos(tidy: pd.DataFrame, charts_dir: Path) -> list[Path]:
    """Genera 4 gráficos PNG a 300 DPI (1600×900) y ``social_preview.png`` (1280×640)."""
    _setup_style()
    charts_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    # 1. Carga global de trabajo por sexo (TO vs TNR), día de semana
    cgt = tidy[
        (tidy["cuadro"] == "cgt_sexo")
        & (tidy["periodo_dia"] == "ds")
        & (tidy["sexo"].isin(["Mujer", "Hombre", "Total"]))
    ]
    if not cgt.empty:
        fig, ax = plt.subplots(figsize=(10, 5.625), dpi=160)
        cats = ["Mujer", "Hombre", "Total"]
        piv = cgt.pivot_table(index="sexo", columns="categoria", values="estimacion")
        to_vals = [float(piv.loc[c, "Trabajo en la ocupación"]) for c in cats if c in piv.index]
        tnr_vals = [float(piv.loc[c, "Trabajo no remunerado"]) for c in cats if c in piv.index]
        y = np.arange(len(cats))

        ax.barh(y, to_vals, height=0.52, color=COLOR_TO, label="Trabajo en la ocupación")
        ax.barh(
            y,
            tnr_vals,
            left=to_vals,
            height=0.52,
            color=COLOR_TNR,
            label="Trabajo no remunerado",
        )
        for i, (v_to, v_tnr) in enumerate(zip(to_vals, tnr_vals)):
            tot = v_to + v_tnr
            ax.text(
                v_to / 2, i, horas_a_hhmm(v_to),
                va="center", ha="center", color="white", fontsize=9.5, fontweight="bold",
            )
            ax.text(
                v_to + v_tnr / 2, i, horas_a_hhmm(v_tnr),
                va="center", ha="center", color="white", fontsize=9.5, fontweight="bold",
            )
            ax.text(
                tot + 0.18, i, horas_a_hhmm(tot),
                va="center", ha="left", color=COLOR_TEXT, fontsize=10, fontweight="bold",
            )

        ax.set_yticks(y, cats, fontsize=11, fontweight="bold", color=COLOR_TEXT)
        ax.invert_yaxis()
        ax.set_xlim(0, max(a + b for a, b in zip(to_vals, tnr_vals)) + 1.8)
        ax.set_xlabel("Horas promedio diarias", fontsize=10, color=COLOR_MUTED)
        ax.grid(axis="x", color=COLOR_GRID, linestyle="-", linewidth=0.7)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.legend(frameon=False, loc="lower right", ncol=2, fontsize=9.5)
        fig.suptitle(
            "Carga global de trabajo por sexo (día de semana)",
            x=0.04,
            y=0.95,
            ha="left",
            fontsize=14,
            fontweight="bold",
            color=COLOR_TEXT,
        )
        ax.set_title(
            "Personas ocupadas de 15+ años con ambas formas de trabajo · Horas promedio (HH:MM)",
            loc="left",
            fontsize=9.5,
            color=COLOR_MUTED,
            pad=10,
        )
        _add_footer(fig)
        fig.tight_layout(rect=[0.02, 0.05, 0.98, 0.90])
        out = charts_dir / "01_carga_global_sexo.png"
        fig.savefig(out, dpi=300)
        plt.close(fig)
        generated.append(out)

    # 2. Brecha de género en TNR por región (Mujer − Hombre, día tipo)
    reg = tidy[
        (tidy["cuadro"] == "tnr_region")
        & (tidy["periodo_dia"] == "dt")
        & (tidy["indicador"] == "tiempo_promedio")
        & (tidy["categoria"] != "Total país")
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
    ]
    if not reg.empty:
        piv = reg.pivot_table(index="categoria", columns="sexo", values="estimacion")
        piv["brecha"] = piv["Mujer"] - piv["Hombre"]
        piv = piv.sort_values("brecha", ascending=True)

        fig, ax = plt.subplots(figsize=(10, 5.625), dpi=160)
        y = np.arange(len(piv))
        ax.barh(y, piv["brecha"], color=COLOR_MUJER, height=0.66)
        for i, val in enumerate(piv["brecha"]):
            ax.text(
                val + 0.04,
                i,
                horas_a_hhmm(float(val)),
                va="center",
                ha="left",
                fontsize=8.2,
                color=COLOR_TEXT,
            )
        ax.set_yticks(y, piv.index.tolist(), fontsize=8.8, color=COLOR_TEXT)
        ax.set_xlim(0, float(piv["brecha"].max()) + 0.55)
        ax.set_xlabel(
            "Brecha Mujer − Hombre (horas diarias promedio)",
            fontsize=10,
            color=COLOR_MUTED,
        )
        ax.grid(axis="x", color=COLOR_GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        fig.suptitle(
            "Brecha de género en trabajo no remunerado por región (día tipo)",
            x=0.04,
            y=0.95,
            ha="left",
            fontsize=14,
            fontweight="bold",
            color=COLOR_TEXT,
        )
        ax.set_title(
            "Diferencia promedio diaria (Mujer − Hombre) en población de 12+ años · HH:MM",
            loc="left",
            fontsize=9.5,
            color=COLOR_MUTED,
            pad=10,
        )
        _add_footer(fig)
        fig.tight_layout(rect=[0.02, 0.05, 0.98, 0.90])
        out = charts_dir / "02_brecha_tnr_region.png"
        fig.savefig(out, dpi=300)
        plt.close(fig)
        generated.append(out)

    # 3. Distribución del tiempo social por grupo de actividades, total y por sexo
    ts = tidy[(tidy["cuadro"] == "ts_sexo") & (tidy["periodo_dia"] == "ds")]
    if not ts.empty:
        piv_ts = ts.pivot_table(index="categoria", columns="sexo", values="estimacion")
        cats = [
            "Cuidados personales",
            "Ocio, vida social y uso de MCM",
            "Trabajo en la ocupación y educación",
            "Trabajo no remunerado",
        ]
        cats = [c for c in cats if c in piv_ts.index]
        x = np.arange(len(cats))
        w = 0.25

        fig, ax = plt.subplots(figsize=(10, 5.625), dpi=160)
        for offset, sex, color in (
            (-w, "Mujer", COLOR_MUJER),
            (0.0, "Hombre", COLOR_HOMBRE),
            (w, "Total", COLOR_TOTAL),
        ):
            vals = [float(piv_ts.loc[c, sex]) for c in cats]
            bars = ax.bar(x + offset, vals, width=w, color=color, label=sex)
            for b, v in zip(bars, vals):
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    v + 0.14,
                    horas_a_hhmm(v),
                    ha="center",
                    va="bottom",
                    fontsize=7.3,
                    color=COLOR_TEXT,
                )

        short_labels = [c.replace(" y ", "\ny ") for c in cats]
        ax.set_xticks(x, short_labels, fontsize=9.2, color=COLOR_TEXT)
        ax.set_ylabel("Horas promedio diarias", fontsize=10, color=COLOR_MUTED)
        ax.set_ylim(0, float(piv_ts.max().max()) + 1.6)
        ax.grid(axis="y", color=COLOR_GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.legend(frameon=False, loc="upper right", ncol=3, fontsize=9.5)
        fig.suptitle(
            "Tiempo social promedio por grupo de actividades (día de semana)",
            x=0.04,
            y=0.95,
            ha="left",
            fontsize=14,
            fontweight="bold",
            color=COLOR_TEXT,
        )
        ax.set_title(
            "Población de 12+ años · Cuidados personales incluye dormir",
            loc="left",
            fontsize=9.5,
            color=COLOR_MUTED,
            pad=10,
        )
        _add_footer(fig)
        fig.tight_layout(rect=[0.02, 0.05, 0.98, 0.90])
        out = charts_dir / "03_tiempo_social_sexo.png"
        fig.savefig(out, dpi=300)
        plt.close(fig)
        generated.append(out)

    # 4. Carga global de trabajo por sexo y tramo etario (día de semana)
    ed = tidy[
        (tidy["cuadro"] == "cgt_edad")
        & (tidy["periodo_dia"] == "ds")
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
    ]
    if not ed.empty:
        piv_ed = ed.pivot_table(index="categoria", columns="sexo", values="estimacion")
        orden = [k for k in ("12-24", "25-45", "46-65", "66+") if k in piv_ed.index]
        x = np.arange(len(orden))
        w = 0.32

        fig, ax = plt.subplots(figsize=(10, 5.625), dpi=160)
        for offset, sex, color in ((-w / 2, "Mujer", COLOR_MUJER), (w / 2, "Hombre", COLOR_HOMBRE)):
            vals = [float(piv_ed.loc[k, sex]) for k in orden]
            bars = ax.bar(x + offset, vals, width=w, color=color, label=sex)
            for b, v in zip(bars, vals):
                ax.text(
                    b.get_x() + b.get_width() / 2,
                    v + 0.16,
                    horas_a_hhmm(v),
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                    color=COLOR_TEXT,
                )

        ax.set_xticks(x, orden, fontsize=10.5, color=COLOR_TEXT)
        ax.set_xlabel("Tramo etario (años)", fontsize=10, color=COLOR_MUTED)
        ax.set_ylabel("Horas promedio diarias", fontsize=10, color=COLOR_MUTED)
        ax.set_ylim(0, float(piv_ed.max().max()) + 1.8)
        ax.grid(axis="y", color=COLOR_GRID, linewidth=0.7)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.legend(frameon=False, loc="upper right", ncol=2, fontsize=9.5)
        fig.suptitle(
            "Carga global de trabajo por sexo y tramo etario (día de semana)",
            x=0.04,
            y=0.95,
            ha="left",
            fontsize=14,
            fontweight="bold",
            color=COLOR_TEXT,
        )
        ax.set_title(
            "Personas ocupadas de 15+ años con ambas formas de trabajo · HH:MM",
            loc="left",
            fontsize=9.5,
            color=COLOR_MUTED,
            pad=10,
        )
        _add_footer(fig)
        fig.tight_layout(rect=[0.02, 0.05, 0.98, 0.90])
        out = charts_dir / "04_carga_global_edad.png"
        fig.savefig(out, dpi=300)
        plt.close(fig)
        generated.append(out)

    # 5. Social preview (1280×640)
    tnr_nac = tidy[
        (tidy["cuadro"] == "tnr_region")
        & (tidy["periodo_dia"] == "dt")
        & (tidy["categoria"] == "Total país")
        & (tidy["indicador"] == "tiempo_promedio")
    ]
    m_txt, h_txt = "04:57", "02:52"
    if not tnr_nac.empty:
        m_row = tnr_nac[tnr_nac["sexo"] == "Mujer"]
        h_row = tnr_nac[tnr_nac["sexo"] == "Hombre"]
        if not m_row.empty:
            m_txt = str(m_row.iloc[0]["hhmm"])
        if not h_row.empty:
            h_txt = str(h_row.iloc[0]["hhmm"])

    fig = plt.figure(figsize=(12.8, 6.4), dpi=100, facecolor="#0F172A")
    fig.text(
        0.06, 0.78, "PROGRAMBI · CÓDIGO ABIERTO",
        color="#60A5FA", fontsize=14, fontweight="bold",
    )
    fig.text(
        0.06,
        0.58,
        "ENUT Chile 2023\nen Python",
        color="#F8FAFC",
        fontsize=46,
        fontweight="bold",
        linespacing=1.1,
    )
    fig.text(
        0.06,
        0.34,
        "Uso del tiempo y trabajo no remunerado con diseño muestral complejo.\n"
        "Listo para Google Colab, DuckDB, SQL y Power BI.",
        color="#CBD5E1",
        fontsize=17,
        linespacing=1.45,
    )
    fig.text(
        0.06,
        0.16,
        f"Trabajo no remunerado (día tipo)  ·  Mujeres: {m_txt}   |   Hombres: {h_txt}",
        color="#93C5FD",
        fontsize=15,
        fontweight="bold",
    )
    fig.text(
        0.06,
        0.07,
        "Fuente: INE Chile, II ENUT 2023 (CC BY-SA 4.0) · github.com/programbi/enut-chile-python",
        color="#64748B",
        fontsize=12,
    )
    sp_out = charts_dir / "social_preview.png"
    fig.savefig(sp_out, dpi=100, facecolor="#0F172A")
    plt.close(fig)
    generated.append(sp_out)

    return generated
