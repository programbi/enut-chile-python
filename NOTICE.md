# Aviso legal y atribución (`NOTICE.md`)

## Carácter no oficial

Este repositorio es una implementación **no oficial** e independiente desarrollada por **ProgramBI** (`https://www.programbi.com`) con fines educativos y de análisis reproducible. No representa ni cuenta con respaldo institucional del Instituto Nacional de Estadísticas (INE) de Chile.

## Origen del código

La lógica de tratamiento de datos, construcción de variables y diseño muestral complejo se deriva del repositorio oficial publicado bajo licencia MIT:

- **Repositorio:** `INE-CHILE-OFICIAL/ENUT`
- **Enlace:** https://github.com/INE-CHILE-OFICIAL/ENUT
- **Commit de referencia:** `16375d1d2582048ceb4c413708d462fa920388a5` (4 de diciembre de 2026)
- **Licencia original:** MIT, Copyright (c) 2026 Instituto Nacional de Estadísticas Chile

### Correspondencia técnica y partes adicionales

- **Partes derivadas (traducidas de R a Python):** reglas de valores perdidos (código `96` → `NaN`), recodificaciones de participación y tiempo, construcción de `t_toed_ds` / `t_toed_fds`, subpoblaciones de carga global de trabajo (`edad >= 15 & cae == 2 & ambos trabajos`) y diseño muestral `svydesign(strata=varstrat, id=varunit, weights=fe_cut)` con `lonely.psu = "certainty"`.
- **Partes adicionales de ProgramBI:** CLI unificado en Python, caché atómica con SHA-256, exportaciones tidy en CSV UTF-8 BOM / Parquet / DuckDB, 5 consultas SQL, gráficos editoriales a 300 DPI, reporte HTML interactivo con Plotly embebido, análisis descriptivo separado, notebook ejecutable en Google Colab, tests unitarios (`pytest`), CI (`ruff` + `pytest`) y plantilla replicable para otras encuestas ENUT de Latinoamérica.

## Licencia de los datos

Los microdatos y tabulados públicos de la **II Encuesta Nacional sobre Uso del Tiempo (II ENUT 2023)** pertenecen al Instituto Nacional de Estadísticas (INE) de Chile y se reutilizan bajo los Términos de Uso y Licencia de Datos Abiertos del INE (**CC BY-SA 4.0**). Este repositorio **no redistribuye microdatos**: cada usuario los descarga directamente desde `ine.gob.cl` al ejecutar el código.
