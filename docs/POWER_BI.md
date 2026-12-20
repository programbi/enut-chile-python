# Conexión con Power BI y medidas DAX (`docs/POWER_BI.md`)

## Archivos recomendados

Al ejecutar `python -m src.cli run`, el proyecto genera:

- `output/clean/enut_2023_tidy.csv` (codificación **UTF-8 con BOM**, ideal para Excel y Power BI Desktop).
- `output/clean/enut_2023_tidy.parquet` (más rápido y liviano para modelos grandes).
- `output/clean/enut.duckdb` (base analítica local para consultas SQL).

## Pasos de conexión en Power BI Desktop

1. Selecciona **Obtener datos → Texto/CSV** (o **Parquet**) y carga `output/clean/enut_2023_tidy.csv`.
2. Confirma que el origen del archivo sea `65001: Unicode (UTF-8)` y que los tipos coincidan con `docs/DICCIONARIO_DATOS.md`.
3. Opcionalmente, crea una tabla de dimensión `DimSexo` (`Hombre`, `Mujer`, `Total`) y `DimRegion` con el orden geográfico de norte a sur.

## 3 medidas DAX de ejemplo

```dax
Tiempo promedio (horas) :=
AVERAGE(enut_2023_tidy[estimacion])
```

```dax
Brecha TNR Mujer - Hombre (horas) :=
VAR Mujeres =
    CALCULATE(
        AVERAGE(enut_2023_tidy[estimacion]),
        enut_2023_tidy[sexo] = "Mujer",
        enut_2023_tidy[indicador] = "tiempo_promedio"
    )
VAR Hombres =
    CALCULATE(
        AVERAGE(enut_2023_tidy[estimacion]),
        enut_2023_tidy[sexo] = "Hombre",
        enut_2023_tidy[indicador] = "tiempo_promedio"
    )
RETURN
    Mujeres - Hombres
```

```dax
Participacion promedio (%) :=
CALCULATE(
    AVERAGE(enut_2023_tidy[estimacion]),
    enut_2023_tidy[unidad] = "porcentaje"
)
```
