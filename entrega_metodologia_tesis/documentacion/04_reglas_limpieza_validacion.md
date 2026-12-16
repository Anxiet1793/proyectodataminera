# Reglas de limpieza y validación

- Fechas: tokens mensuales españoles se convierten al primer día del mes.
- Producción: conversión numérica; faltantes/no numéricos se descartan del conjunto modelable y se auditan.
- Duplicados: llave `period_date + series_code`, conservar primero.
- Negativos: inválidos y descartados.
- Categorías: `Apurímac` se unifica a `Apurimac`, registrando el cambio.
- Unidades válidas: tm.f, kg.f, grs.f.
- Atípicos: detección IQR, sin eliminación automática.
- Ningún descarte es silencioso: consultar `datos/descartados` y `resultados/logs`.
