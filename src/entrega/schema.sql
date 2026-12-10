
CREATE TABLE dim_tiempo (
    tiempo_id INTEGER PRIMARY KEY,
    periodo TEXT NOT NULL UNIQUE,
    anio INTEGER NOT NULL,
    trimestre INTEGER NOT NULL CHECK (trimestre BETWEEN 1 AND 4),
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12)
) STRICT;

CREATE TABLE dim_serie (
    serie TEXT PRIMARY KEY,
    descripcion TEXT NOT NULL
) STRICT;

CREATE TABLE dim_mineral (
    mineral TEXT PRIMARY KEY
) STRICT;

CREATE TABLE dim_geografia (
    geografia TEXT PRIMARY KEY,
    nivel TEXT NOT NULL CHECK (nivel IN ('Nacional', 'Departamental')),
    CHECK ((geografia = 'Total') = (nivel = 'Nacional'))
) STRICT;

CREATE TABLE dim_unidad (
    unidad TEXT PRIMARY KEY
) STRICT;

CREATE TABLE hecho_produccion (
    serie TEXT NOT NULL REFERENCES dim_serie (serie),
    tiempo_id INTEGER NOT NULL REFERENCES dim_tiempo (tiempo_id),
    mineral TEXT NOT NULL REFERENCES dim_mineral (mineral),
    geografia TEXT NOT NULL REFERENCES dim_geografia (geografia),
    unidad TEXT NOT NULL REFERENCES dim_unidad (unidad),
    produccion REAL NOT NULL CHECK (produccion >= 0),
    PRIMARY KEY (serie, tiempo_id)
) STRICT, WITHOUT ROWID;

CREATE INDEX produccion_tiempo ON hecho_produccion (tiempo_id);
CREATE INDEX produccion_mineral_tiempo ON hecho_produccion (mineral, tiempo_id);
CREATE INDEX produccion_geografia_tiempo ON hecho_produccion (geografia, tiempo_id);
CREATE INDEX produccion_unidad_tiempo ON hecho_produccion (unidad, tiempo_id);

CREATE VIEW v_produccion_mensual AS
SELECT t.periodo, s.serie, m.mineral, g.geografia, u.unidad, g.nivel, h.produccion
FROM hecho_produccion AS h
JOIN dim_tiempo AS t ON t.tiempo_id = h.tiempo_id
JOIN dim_serie AS s ON s.serie = h.serie
JOIN dim_mineral AS m ON m.mineral = h.mineral
JOIN dim_geografia AS g ON g.geografia = h.geografia
JOIN dim_unidad AS u ON u.unidad = h.unidad;

CREATE VIEW v_produccion_nacional AS
SELECT periodo, serie, mineral, unidad, produccion
FROM v_produccion_mensual
WHERE nivel = 'Nacional';
