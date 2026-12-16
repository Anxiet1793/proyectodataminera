-- Ejecutar en modo de solo lectura sobre 03_DATOS/mineria.sqlite.
PRAGMA query_only = ON;

-- Resultado esperado: ok.
PRAGMA integrity_check;

-- Resultado esperado: cero filas huérfanas.
PRAGMA foreign_key_check;

-- Cardinalidad de las tablas del esquema estrella.
SELECT 'dim_tiempo' AS tabla, COUNT(*) AS filas FROM dim_tiempo
UNION ALL SELECT 'dim_serie', COUNT(*) FROM dim_serie
UNION ALL SELECT 'dim_mineral', COUNT(*) FROM dim_mineral
UNION ALL SELECT 'dim_geografia', COUNT(*) FROM dim_geografia
UNION ALL SELECT 'dim_unidad', COUNT(*) FROM dim_unidad
UNION ALL SELECT 'hecho_produccion', COUNT(*) FROM hecho_produccion;

-- Resultado esperado: cero claves que rompan el grano.
SELECT serie, tiempo_id, COUNT(*) AS repeticiones
FROM hecho_produccion
GROUP BY serie, tiempo_id
HAVING COUNT(*) > 1;

-- Resultado esperado: cero series con dimensiones incompatibles.
SELECT serie
FROM hecho_produccion
GROUP BY serie
HAVING COUNT(DISTINCT mineral) > 1
    OR COUNT(DISTINCT geografia) > 1
    OR COUNT(DISTINCT unidad) > 1;

-- Resultado esperado: cero valores negativos.
SELECT COUNT(*) AS negativos FROM hecho_produccion WHERE produccion < 0;

-- Reconciliación entre granularidades y por alcance.
SELECT nivel, MIN(periodo) AS desde, MAX(periodo) AS hasta,
       COUNT(DISTINCT serie) AS series, COUNT(*) AS observaciones,
       SUM(CASE WHEN produccion = 0 THEN 1 ELSE 0 END) AS ceros
FROM v_produccion_mensual
GROUP BY nivel
ORDER BY nivel;

-- Localizar faltantes por serie sin convertirlos en cero.
SELECT s.serie, COUNT(*) AS meses_potenciales, COUNT(h.tiempo_id) AS meses_observados,
       COUNT(*) - COUNT(h.tiempo_id) AS meses_ausentes
FROM dim_serie AS s
CROSS JOIN dim_tiempo AS t
LEFT JOIN hecho_produccion AS h ON h.serie = s.serie AND h.tiempo_id = t.tiempo_id
GROUP BY s.serie
HAVING COUNT(*) > COUNT(h.tiempo_id)
ORDER BY meses_ausentes DESC, s.serie;

-- Control de volumen oficial sin mezclar escalas ni ámbitos.
SELECT mineral, unidad, COUNT(*) AS meses, ROUND(SUM(produccion), 3) AS total_anual
FROM v_produccion_nacional
WHERE mineral = 'Cobre' AND periodo BETWEEN '2025-01-01' AND '2025-12-01'
GROUP BY mineral, unidad
HAVING COUNT(*) = 12;

-- Confirmar el índice de mineral y periodo.
EXPLAIN QUERY PLAN
SELECT produccion FROM hecho_produccion
WHERE mineral = 'Cobre' AND tiempo_id BETWEEN 202501 AND 202512;
