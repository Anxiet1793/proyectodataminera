# Validación del modelo dimensional

Se ejecutó [Validacion_Modelo.sql](Validacion_Modelo.sql) sobre [mineria.sqlite](../03_DATOS/mineria.sqlite) con una conexión de solo lectura. El almacén entregado registra SQLite 3.45.3 en la generación. [Resultado automático](../03_DATOS/Integridad_Almacen.json)

| Consulta | Resultado |
|---|---|
| Integridad física | `ok`. |
| Integridad referencial | Cero filas huérfanas. |
| Cardinalidad | 301 meses, 92 series, 9 minerales, 20 ámbitos geográficos, 3 unidades y 27.510 hechos. |
| Grano | Cero repeticiones de `serie × tiempo_id`. |
| Consistencia de series | Cero códigos con mineral, ámbito geográfico o unidad incompatibles. |
| Dominio de la medida | Cero valores negativos. |
| Conciliación por ámbito | 24.801 observaciones departamentales y 2.709 nacionales. |
| Completitud | 182 celdas ausentes en cuatro series. |
| KPI de control | El total nacional 2025 de cobre es 2.769.230,380 toneladas métricas finas y tiene 12 meses observados. |
| Plan de consulta por mineral y periodo | Usa el índice `produccion_mineral_tiempo`. |

## Repetir las consultas

El bloque usa la biblioteca estándar de Python desde `ENTREGA_FINAL`. Imprime el resultado de cada consulta con sus columnas.

```powershell
@'
import sqlite3
from contextlib import closing
from pathlib import Path

archivo = Path("03_DATOS/mineria.sqlite").resolve().as_uri() + "?mode=ro"
consultas = Path("04_ARQUITECTURA/Validacion_Modelo.sql").read_text(encoding="utf-8")
sentencia = ""
with closing(sqlite3.connect(archivo, uri=True)) as conexion:
    for linea in consultas.splitlines(keepends=True):
        sentencia += linea
        if sqlite3.complete_statement(sentencia):
            cursor = conexion.execute(sentencia)
            if cursor.description:
                print([columna[0] for columna in cursor.description], cursor.fetchall())
            sentencia = ""
'@ | py -
```
