-- 05: Participación (%) y tiempo promedio en trabajo no remunerado por condición de actividad (CAE)
SELECT
  categoria AS condicion_actividad,
  sexo,
  MAX(CASE WHEN indicador = 'participacion' THEN ROUND(estimacion, 1) END) AS participacion_pct,
  MAX(CASE WHEN indicador = 'tiempo_promedio' THEN ROUND(estimacion, 2) END) AS tiempo_horas,
  MAX(CASE WHEN indicador = 'tiempo_promedio' THEN hhmm END) AS tiempo_hhmm
FROM enut_resultados
WHERE cuadro = 'tnr_cae'
  AND periodo_dia = 'ds'
GROUP BY categoria, sexo
ORDER BY condicion_actividad, sexo;
