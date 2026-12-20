# Guía para publicar en GitHub (`PUBLICAR.md`)

1. Crea el repositorio público vacío **`enut-chile-python`** en la organización **`https://github.com/programbi`** (sin inicializar README, LICENSE ni `.gitignore`).
2. Ejecuta desde `C:\dev\programbi-enut-chile-python`:

```bash
git remote add origin https://github.com/programbi/enut-chile-python.git
git push -u origin main
```

3. Completa los metadatos del repositorio (**About**):
   - **Description:** `Análisis reproducible en Python de la Encuesta Nacional sobre Uso del Tiempo (II ENUT 2023) del INE Chile, listo para Google Colab, DuckDB, SQL y Power BI.`
   - **Website:** `https://www.programbi.com/datos/codigo`
   - **Topics:** `enut`, `uso-del-tiempo`, `ine-chile`, `chile`, `python`, `pandas`, `duckdb`, `power-bi`, `datos-abiertos`
4. En **Settings → Social preview**, sube `docs/charts/social_preview.png` (`1280×640`).
5. Verifica que GitHub Actions quede en verde y luego cambia `estado` a `"publicado"` para `enut-chile-python` en `lib/datos/repositorios-github.ts` del sitio web.
