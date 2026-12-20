# ENUT Chile en Python: uso del tiempo y trabajo no remunerado (II ENUT 2023)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/programbi/enut-chile-python/blob/main/notebooks/enut_chile.ipynb)
[![CI](https://github.com/programbi/enut-chile-python/actions/workflows/ci.yml/badge.svg)](https://github.com/programbi/enut-chile-python/actions/workflows/ci.yml)
![Licencia MIT](https://img.shields.io/badge/código-MIT-blue)
![Datos CC BY-SA 4.0](https://img.shields.io/badge/datos-CC%20BY--SA%204.0-green)

> **Aviso:** esta es una **versión no oficial** elaborada por ProgramBI, basada en [`INE-CHILE-OFICIAL/ENUT`](https://github.com/INE-CHILE-OFICIAL/ENUT) (commit `16375d1`). No representa ni está respaldada por el Instituto Nacional de Estadísticas (INE) de Chile. Todo análisis adicional está separado de los resultados oficiales.

![Carga global de trabajo por sexo (día de semana)](docs/charts/01_carga_global_sexo.png)

![Brecha de género en trabajo no remunerado por región (día tipo)](docs/charts/02_brecha_tnr_region.png)

![Tiempo social promedio por grupo de actividades (día de semana)](docs/charts/03_tiempo_social_sexo.png)

![Carga global de trabajo por sexo y tramo etario (día de semana)](docs/charts/04_carga_global_edad.png)

---

## Qué trae el repo oficial del INE (R) vs esta versión de ProgramBI (Python)

| Aspecto | Repo oficial INE (R) | Esta versión ProgramBI (Python) |
|---|---|---|
| Lenguaje | R (`survey`, `srvyr`, `renv`) | Python 3.10+ (`pandas`, `numpy`, `pyreadr`) |
| Instalación | R + `renv::restore()` | `pip install -r requirements.txt` (sin R) |
| Google Colab | No | Sí, notebook ejecutable en un clic |
| Diseño muestral complejo | Sí (`varstrat`, `varunit`, `fe_cut`) | Sí, linealización de Taylor (`lonely.psu="certainty"`) |
| Gráficos editoriales (300 DPI + social) | No incluidos | 4 PNG a 300 DPI + `social_preview.png` |
| Salidas para Power BI, SQL y Excel | `cuadros.xlsx` / HTML opcional | CSV UTF-8 BOM, Parquet, DuckDB y 5 consultas SQL |
| Reporte interactivo | Quarto (opcional) | HTML autocontenido con Plotly embebido (offline) |
| Caché de descarga | No | Sí, descarga atómica con manifiesto SHA-256 |
| Tests automáticos y CI | No incluidos | `pytest` + `ruff` en GitHub Actions |
| Licencia | MIT / CC BY-SA 4.0 (datos) | MIT (aviso INE preservado) / CC BY-SA 4.0 |

---

## Inicio rápido

### Google Colab (sin instalar nada)

Haz clic en el badge **Open In Colab** al inicio de este README. La primera celda instala dependencias, clona el repositorio y descarga la base pública de la II ENUT 2023 desde `ine.gob.cl`.

### Local (Python 3.10+)

```bash
pip install -r requirements.txt

# Flujo completo: descarga + estimación + salidas + gráficos + reporte HTML
python -m src.cli run --periodo 2023

# Comandos individuales
python -m src.cli download --periodo 2023          # caché local
python -m src.cli download --periodo 2023 --force  # fuerza re-descarga
python -m src.cli estimar --periodo 2023           # genera CSV, Parquet y DuckDB
python -m src.cli charts --periodo 2023            # regenera PNGs en docs/charts/
python -m src.cli validate --periodo 2023          # valida contra cifras INE
```

---

## Metodología breve

- **Base pública:** II ENUT 2023 (`250403-ii-enut-bdd-r-v2.RDS`, 48.020 personas en total; población con cuestionario de uso del tiempo `tiempo == 1`).
- **Valores perdidos:** código `96` convertido a `NaN` en variables de tiempo, participación y `nivel_educ`.
- **Diseño muestral:** factor de expansión `fe_cut`, estratos `varstrat` y conglomerados `varunit` con varianzas por linealización de Taylor (`lonely.psu = "certainty"`).
- **Nota metodológica:** las comparaciones 2015 vs 2023 deben tratarse solo como referenciales debido a los cambios metodológicos documentados por el INE.

---

## Resultados principales (II ENUT 2023)

| Indicador | Periodo | Mujer | Hombre | Brecha (M − H) |
|---|---|---:|---:|---:|
| Trabajo no remunerado (población 12+) | Día tipo | 04:57 | 02:52 | +02:05 |
| Carga global de trabajo (ocupados 15+) | Día tipo | 10:58 | 09:49 | +01:09 |
| Carga global de trabajo (ocupados 15+) | Día de semana | 12:57 | 11:46 | +01:11 |

### Validación contra cifras oficiales publicadas del INE

| Cuadro | Categoría | Sexo | Python | INE | Diferencia | Estado |
|---|---|---|---:|---:|---:|---|
| `tnr_region` | Total país | Mujer | 04:57 | 04:57 | 0,35 min | PASS |
| `tnr_region` | Total país | Hombre | 02:52 | 02:52 | 0,11 min | PASS |
| `cgt_sexo` | Carga global | Mujer | 10:58 | 10:58 | 0,15 min | PASS |
| `cgt_sexo` | Carga global | Hombre | 09:49 | 09:49 | 0,08 min | PASS |

Tolerancia documentada: `<= 1,0 min` (equivalente al redondeo `HH:MM` publicado).

---

## Análisis adicional de ProgramBI (no oficial)

Hallazgos descriptivos calculados desde las mismas salidas (sin inferencias causales):

- La mayor brecha regional de género en trabajo no remunerado (día tipo) se observa en **O'Higgins** (**02:30** más para mujeres que para hombres).
- La menor brecha regional corresponde a **Tarapacá** (**01:13** más para mujeres que para hombres).
- En mujeres ocupadas, la carga global promedio en día de semana supera en **01:21** a la de fin de semana; en hombres ocupados, en **01:17**.
- El tramo etario **25-45** registra la mayor carga global promedio en día de semana (**12:41**).

---

## Salidas y estructura

- `output/clean/enut_2023_tidy.csv` (UTF-8 con BOM), `.parquet` y `enut.duckdb`.
- `output/reporte_enut.html` (reporte interactivo autocontenido con Plotly embebido).
- `sql/`: 5 consultas comentadas en español ejecutables en DuckDB.
- `docs/POWER_BI.md` y `docs/DICCIONARIO_DATOS.md`.
- `plantilla/`: estructura reutilizable para adaptar el flujo a otras encuestas de uso del tiempo (por ejemplo INEGI México o DANE Colombia).

## Licencias

- **Código:** MIT (conserva `Copyright (c) 2026 Instituto Nacional de Estadísticas Chile` y agrega `Copyright (c) 2026 ProgramBI`).
- **Datos:** Instituto Nacional de Estadísticas (INE) de Chile, bajo licencia **CC BY-SA 4.0**. Este repositorio no versiona microdatos.

## Recursos de ProgramBI

- https://www.programbi.com/datos
- https://www.programbi.com/datos/codigo
- https://www.programbi.com/cursos/python
- https://www.programbi.com/cursos/power-bi
- https://www.programbi.com/cursos/sql-server
