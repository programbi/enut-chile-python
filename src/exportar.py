"""Exportaciones limpias para Power BI, SQL/DuckDB, Excel y reporte HTML interactivo."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.io as pio


def exportar_resultados(
    tidy: pd.DataFrame,
    output_dir: Path,
    periodo: str = "2023",
) -> dict[str, Path]:
    """Exporta CSV (UTF-8 con BOM), Parquet, DuckDB y muestra en ``output/ejemplo/``."""
    clean_dir = output_dir / "clean"
    clean_dir.mkdir(parents=True, exist_ok=True)
    ejemplo_dir = output_dir / "ejemplo"
    ejemplo_dir.mkdir(parents=True, exist_ok=True)

    csv_path = clean_dir / f"enut_{periodo}_tidy.csv"
    parquet_path = clean_dir / f"enut_{periodo}_tidy.parquet"
    duckdb_path = clean_dir / "enut.duckdb"
    sample_path = ejemplo_dir / f"enut_{periodo}_muestra.csv"

    # CSV UTF-8 con BOM (compatible con Excel y Power BI Desktop)
    tidy.to_csv(csv_path, index=False, encoding="utf-8-sig")
    tidy.to_parquet(parquet_path, index=False)

    # Muestra liviana versionable (sin microdatos)
    sample = tidy[tidy["cuadro"].isin(["cgt_sexo", "ts_sexo"])].head(40)
    sample.to_csv(sample_path, index=False, encoding="utf-8-sig")

    # Base DuckDB con tabla y vistas por cuadro
    if duckdb_path.exists():
        duckdb_path.unlink()
    con = duckdb.connect(str(duckdb_path))
    try:
        con.register("tidy_df", tidy)
        con.execute("CREATE TABLE enut_resultados AS SELECT * FROM tidy_df")
        for cuadro in sorted(tidy["cuadro"].dropna().unique()):
            safe = "".join(ch for ch in str(cuadro) if ch.isalnum() or ch == "_")
            con.execute(
                f"CREATE OR REPLACE VIEW v_{safe} AS "
                f"SELECT * FROM enut_resultados WHERE cuadro = '{safe}'"
            )
    finally:
        con.close()

    return {
        "csv": csv_path,
        "parquet": parquet_path,
        "duckdb": duckdb_path,
        "sample": sample_path,
    }


def generar_reporte_html(
    tidy: pd.DataFrame,
    analisis: dict[str, object],
    output_dir: Path,
) -> Path:
    """Genera ``output/reporte_enut.html`` autocontenido con Plotly embebido (offline)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    html_path = output_dir / "reporte_enut.html"

    cgt = tidy[
        (tidy["cuadro"] == "cgt_sexo")
        & (tidy["periodo_dia"] == "ds")
        & (tidy["categoria"].isin(["Trabajo en la ocupación", "Trabajo no remunerado"]))
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
    ]
    fig1 = px.bar(
        cgt,
        x="sexo",
        y="estimacion",
        color="categoria",
        barmode="stack",
        title="Carga global de trabajo por sexo (día de semana)",
        labels={"estimacion": "Horas promedio", "sexo": "Sexo", "categoria": "Componente"},
        color_discrete_sequence=["#1E293B", "#0B63C5"],
    )
    fig1.update_layout(template="plotly_white", height=420)

    reg = tidy[
        (tidy["cuadro"] == "tnr_region")
        & (tidy["periodo_dia"] == "dt")
        & (tidy["indicador"] == "tiempo_promedio")
        & (tidy["categoria"] != "Total país")
        & (tidy["sexo"].isin(["Mujer", "Hombre"]))
    ]
    piv = reg.pivot_table(index="categoria", columns="sexo", values="estimacion").reset_index()
    if {"Mujer", "Hombre"}.issubset(piv.columns):
        piv["brecha"] = (piv["Mujer"] - piv["Hombre"]).round(2)
        piv = piv.sort_values("brecha", ascending=True)
        fig2 = px.bar(
            piv,
            x="brecha",
            y="categoria",
            orientation="h",
            title="Brecha de género en trabajo no remunerado por región (día tipo)",
            labels={"brecha": "Horas (Mujer − Hombre)", "categoria": "Región"},
            color_discrete_sequence=["#0B63C5"],
        )
        fig2.update_layout(template="plotly_white", height=520)
    else:
        fig2 = None

    part1 = pio.to_html(fig1, full_html=False, include_plotlyjs=True)
    part2 = pio.to_html(fig2, full_html=False, include_plotlyjs=False) if fig2 else ""
    hallazgos = "".join(f"<li>{h}</li>" for h in analisis.get("hallazgos", []))

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Reporte II ENUT 2023 · ProgramBI</title>
  <style>
    body {{
      font-family: system-ui, -apple-system, sans-serif;
      color: #0f172a;
      background: #f8fafc;
      margin: 0;
      padding: 32px 20px;
    }}
    .wrap {{ max-width: 1040px; margin: 0 auto; }}
    .card {{
      background: #fff;
      border: 1px solid #e2e8f0;
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 20px;
    }}
    h1 {{ margin: 0 0 8px; font-size: 26px; }}
    p.sub {{ color: #475569; margin: 0 0 18px; }}
    ul {{ line-height: 1.65; color: #334155; }}
    footer {{ font-size: 12px; color: #64748b; text-align: center; margin-top: 28px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>ENUT Chile 2023 en Python — Reporte interactivo</h1>
    <p class="sub">
      Uso del tiempo y trabajo no remunerado con diseño muestral complejo
      · Fuente: INE Chile (CC BY-SA 4.0)
    </p>
    <div class="card">{part1}</div>
    <div class="card">{part2}</div>
    <div class="card">
      <h2>Análisis descriptivo adicional (ProgramBI)</h2>
      <ul>{hallazgos}</ul>
    </div>
    <footer>Análisis no oficial elaborado por ProgramBI · programbi.com/datos/codigo</footer>
  </div>
</body>
</html>
"""
    html_path.write_text(html, encoding="utf-8")
    return html_path
