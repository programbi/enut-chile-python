-- 02: Ranking regional de brecha de género en trabajo no remunerado (día tipo, población 12+)
WITH base AS (
  SELECT
    categoria AS region,
    MAX(CASE WHEN sexo = 'Mujer' THEN estimacion END) AS horas_mujer,
    MAX(CASE WHEN sexo = 'Hombre' THEN estimacion END) AS horas_hombre
  FROM enut_resultados
  WHERE cuadro = 'tnr_region'
    AND periodo_dia = 'dt'
    AND indicador = 'tiempo_promedio'
    AND categoria <> 'Total país'
  GROUP BY categoria
)
SELECT
  ROW_NUMBER() OVER (ORDER BY (horas_mujer - horas_hombre) DESC) AS ranking,
  region,
  ROUND(horas_mujer, 2) AS horas_mujer,
  ROUND(horas_hombre, 2) AS horas_hombre,
  ROUND(horas_mujer - horas_hombre, 2) AS brecha_mujer_hombre
FROM base
ORDER BY brecha_mujer_hombre DESC;
