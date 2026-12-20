# Diccionario de datos (`docs/DICCIONARIO_DATOS.md`)

## Salidas en `output/clean/`

| Archivo | Formato | Descripción |
|---|---|---|
| `enut_2023_tidy.csv` | CSV UTF-8 con BOM | Tabla larga unificada (`cuadro × periodo_dia × dimension × categoria × sexo × indicador`). |
| `enut_2023_tidy.parquet` | Parquet | Misma tabla optimizada para Python, DuckDB y Power BI. |
| `enut.duckdb` | DuckDB | Base local con la tabla `enut_resultados` y vistas por cuadro. |
| `analisis_adicional.json` | JSON | Hallazgos descriptivos separados de los cuadros oficiales. |
| `reporte_enut.html` | HTML autocontenido | Reporte interactivo con Plotly embebido (offline). |

## Columnas de `enut_2023_tidy`

| Columna | Tipo | Unidad / Valores | Descripción |
|---|---|---|---|
| `cuadro` | `TEXT` | `ts_sexo`, `cgt_sexo`, `tnr_region`, `cgt_edad`, `tnr_cae` | Identificador del cuadro analizado. |
| `periodo_dia` | `TEXT` | `ds` (semana), `fds` (fin de semana), `dt` (día tipo) | Tipo de jornada de referencia. |
| `dimension` | `TEXT` | `actividad`, `componente_cgt`, `region`, `tramo_edad`, `cae` | Dimensión de desagregación. |
| `categoria` | `TEXT` | Texto legible | Categoría dentro de la dimensión (ej. región o tramo etario). |
| `sexo` | `TEXT` | `Hombre`, `Mujer`, `Total` | Desagregación por sexo. |
| `indicador` | `TEXT` | `tiempo_promedio`, `participacion` | Tipo de estimación. |
| `estimacion` | `DOUBLE` | horas decimales o `%` | Estimación puntual ponderada con `fe_cut`. |
| `hhmm` | `TEXT` | `HH:MM` o vacío | Tiempo formateado en horas y minutos. |
| `unidad` | `TEXT` | `horas`, `porcentaje` | Unidad de medida de `estimacion`. |
| `ic_inf` | `DOUBLE` | misma unidad | Límite inferior del intervalo de confianza al 95% (linealización de Taylor). |
| `ic_sup` | `DOUBLE` | misma unidad | Límite superior del intervalo de confianza al 95%. |
| `n_muestral` | `INTEGER` | personas | Número de casos muestrales válidos en el dominio. |
| `n_expandido` | `DOUBLE` | personas | Población estimada expandida con `fe_cut`. |
