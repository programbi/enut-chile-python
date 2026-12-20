# Checklist para replicar este repositorio en otro país (`plantilla/CHECKLIST.md`)

Candidatos sugeridos para evaluar (sin afirmar disponibilidad hasta verificarla):
- **México:** INEGI, Encuesta Nacional sobre Uso del Tiempo (ENUT México).
- **Colombia:** DANE, Encuesta Nacional de Uso del Tiempo (ENUT Colombia).

## Pasos

1. **Elegir encuesta oficial y periodo:** confirmar edición más reciente publicada por `[FUENTE]` en `[PAIS]`.
2. **Verificar licencia y términos de uso:** documentar atribución obligatoria y prohibición de redistribuir microdatos si aplica.
3. **Confirmar URL de descarga estable:** completar `[URL_DESCARGA]` en `src/cli.py` y `README.md`.
4. **Revisar diseño muestral:** identificar factor de expansión, estratos, conglomerados y códigos de no respuesta (valores perdidos).
5. **Validar contra cifras oficiales:** transcribir cifras de principales resultados en `validacion/referencia/` con fuente y fecha, y ejecutar `validacion/validar.py`.
6. **Generar salidas limpias:** CSV UTF-8 con BOM, Parquet, DuckDB y 5 consultas SQL.
7. **Generar gráficos editoriales:** 3–4 PNG a 300 DPI + `social_preview.png` (`1280×640`).
8. **Documentación y CI:** completar `LICENSE`, `NOTICE.md`, `CITATION.cff`, `PUBLICAR.md` y verificar GitHub Actions (`ruff` + `pytest`).
9. **Publicación:** crear repositorio público en `github.com/programbi`, subir con `PUBLICAR.md` y sumar al catálogo de `/datos/codigo`.
