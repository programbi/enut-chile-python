-- 04: Carga global de trabajo por tramo etario y sexo (día de semana y fin de semana)
SELECT
  periodo_dia,
  categoria AS tramo_edad,
  sexo,
  ROUND(estimacion, 2) AS horas_decimales,
  hhmm,
  n_muestral
FROM enut_resultados
WHERE cuadro = 'cgt_edad'
  AND indicador = 'tiempo_promedio'
ORDER BY periodo_dia, tramo_edad, sexo;
