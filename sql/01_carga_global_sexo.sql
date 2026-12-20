-- 01: Carga global de trabajo promedio por sexo (día de semana, fin de semana y día tipo)
-- Subpoblación: personas ocupadas de 15 años o más con tiempo en ambos trabajos.
SELECT
  periodo_dia,
  categoria,
  sexo,
  ROUND(estimacion, 2) AS horas_decimales,
  hhmm,
  ROUND(ic_inf, 2) AS ic_inf,
  ROUND(ic_sup, 2) AS ic_sup,
  n_muestral
FROM enut_resultados
WHERE cuadro = 'cgt_sexo'
  AND indicador = 'tiempo_promedio'
ORDER BY periodo_dia, categoria, sexo;
