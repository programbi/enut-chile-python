"""Interfaz de línea de comandos para el análisis de la II ENUT 2023 en Python."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.analisis import generar_analisis_adicional
from src.descarga import descargar_enut
from src.estimacion import estimar_cuadros_principales
from src.exportar import exportar_resultados, generar_reporte_html
from src.graficos import generar_graficos
from src.lectura import leer_enut
from src.tratamiento import tratar_enut_2023

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output"
CHARTS_DIR = ROOT / "docs" / "charts"


def _pipeline_estimacion(periodo: str, forzar: bool = False):
    data_path = descargar_enut(periodo=periodo, forzar=forzar)
    raw = leer_enut(data_path)
    enut, enut_ts = tratar_enut_2023(raw)
    tidy = estimar_cuadros_principales(enut, enut_ts)
    exports = exportar_resultados(tidy, OUTPUT_DIR, periodo=periodo)
    analisis = generar_analisis_adicional(tidy, OUTPUT_DIR / "clean")
    return tidy, exports, analisis


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m src.cli",
        description="Flujo reproducible en Python para la II ENUT 2023 del INE Chile.",
    )
    sub = parser.add_subparsers(dest="comando", required=True)

    for nombre, ayuda in (
        ("run", "Ejecuta descarga, estimación, exportaciones, gráficos y reporte HTML."),
        ("download", "Descarga la base pública de la ENUT usando caché local."),
        ("estimar", "Ejecuta tratamiento, estimación y exportación limpia."),
        ("charts", "Genera los gráficos editoriales a 300 DPI y social_preview.png."),
        ("validate", "Valida las estimaciones en Python contra las cifras de referencia."),
    ):
        sp = sub.add_parser(nombre, help=ayuda)
        sp.add_argument(
            "--periodo",
            default="2023",
            choices=["2023"],
            help="Año de la encuesta (por defecto: 2023).",
        )
        if nombre in ("run", "download"):
            sp.add_argument(
                "--force",
                action="store_true",
                help="Vuelve a descargar la base aunque exista en caché local.",
            )

    args = parser.parse_args(argv)

    if args.comando == "download":
        descargar_enut(periodo=args.periodo, forzar=args.force)
        return 0

    if args.comando == "estimar":
        tidy, exports, _ = _pipeline_estimacion(args.periodo)
        print(f"[estimar] {len(tidy)} filas exportadas a {exports['csv']}")
        return 0

    if args.comando == "charts":
        import pandas as pd

        csv_path = OUTPUT_DIR / "clean" / f"enut_{args.periodo}_tidy.csv"
        if csv_path.exists():
            tidy = pd.read_csv(csv_path)
        else:
            tidy, _, _ = _pipeline_estimacion(args.periodo)
        paths = generar_graficos(tidy, CHARTS_DIR)
        print(f"[charts] {len(paths)} imágenes generadas en {CHARTS_DIR}")
        return 0

    if args.comando == "run":
        tidy, exports, analisis = _pipeline_estimacion(args.periodo, forzar=args.force)
        charts = generar_graficos(tidy, CHARTS_DIR)
        reporte = generar_reporte_html(tidy, analisis, OUTPUT_DIR)
        print(f"[run] Filas tidy: {len(tidy)}")
        print(f"[run] CSV: {exports['csv']}")
        print(f"[run] Parquet: {exports['parquet']}")
        print(f"[run] DuckDB: {exports['duckdb']}")
        print(f"[run] Gráficos: {len(charts)} en {CHARTS_DIR}")
        print(f"[run] Reporte HTML: {reporte}")
        return 0

    if args.comando == "validate":
        from validacion.validar import ejecutar_validacion

        return ejecutar_validacion(OUTPUT_DIR / "clean" / f"enut_{args.periodo}_tidy.csv")

    return 1


if __name__ == "__main__":
    sys.exit(main())
