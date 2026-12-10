
# Almacén de producción

SQLite se carga localmente en `src/entrega/almacen.py` con `schema.sql`. Una observación tiene clave compuesta serie y mes. Las dimensiones de tiempo, serie, mineral, geografía y unidad son directamente referenciadas por los hechos. La vista de producción nacional filtra el agregado de origen.

Se activan FK y carga transaccional. Los índices permiten consultar por tiempo y filtrar por mineral, geografía o unidad. El almacén reconcilia claves, etiquetas y valores contra la entrada y valida `integrity_check` y `foreign_key_check`.
