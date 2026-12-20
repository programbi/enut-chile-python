-- 03: Actividades de tiempo social ordenadas por mayor diferencia Mujer - Hombre (día de semana)
WITH piv AS (
  SELECT
    categoria AS actividad,
    MAX(CASE WHEN sexo = 'Mujer' THEN estimacion END) AS horas_mujer,
    MAX(CASE WHEN sexo = 'Hombre' THEN estimacion END) AS horas_hombre
  FROM enut_resultados
  WHERE cuadro = 'ts_sexo'
    AND periodo_dia = 'ds'
  GROUP BY categoria
)
SELECT
  actividad,
  ROUND(horas_mujer, 2) AS horas_mujer,
  ROUND(horas_hombre, 2) AS horas_hombre,
  ROUND(horas_mujer - horas_hombre, 2) AS dif_mujer_menos_hombre
FROM piv
ORDER BY ABS(horas_mujer - horas_hombre) DESC;
