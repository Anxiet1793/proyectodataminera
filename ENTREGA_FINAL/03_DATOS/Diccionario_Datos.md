# Diccionario de datos

El origen es la hoja `Mensuales` del Excel analítico. La primera fila identifica los códigos, la segunda describe las series y el resto contiene el token de mes y sus medidas. La descripción identifica mineral, ámbito geográfico y unidad en el encabezado publicado. El archivo de trabajo queda en formato largo. [Procedencia y cobertura](../08_INVESTIGACION/Procedencia_de_los_datos.md)

## Dataset mensual y vista principal

`produccion_mensual.csv` reproduce las columnas de `v_produccion_mensual`. El par `(serie, periodo)` identifica una observación. El CSV se guarda en UTF-8 y usa punto decimal.

| Campo | Tipo CSV / SQLite | Regla e interpretación | Ejemplo |
|---|---|---|---|
| `periodo` | Fecha ISO como texto | Primer día del mes de observación, usado como etiqueta temporal mensual. | `2025-12-01` |
| `serie` | Texto | Código oficial estable de BCRPData. Permite comparar una misma serie en el tiempo. | `RD12951DM` |
| `mineral` | Texto | Nombre normalizado de uno de los nueve minerales publicados. | `Cobre` |
| `geografia` | Texto | Departamento declarado en el encabezado, o `Total` para la serie nacional. | `Total` |
| `unidad` | Texto | `grs.f` gramos finos, `kg.f` kilogramos finos, `tm.f` toneladas métricas finas. | `tm.f` |
| `nivel` | Texto | `Nacional` si corresponde a la geografía `Total`, o `Departamental` en los demás casos. | `Nacional` |
| `produccion` | Decimal representado como `REAL` | Medida original en su unidad, finita y no negativa. Cero es una medida válida. Una celda ausente queda fuera de los hechos. | `256646.827021` |

## Tablas del almacén

| Tabla | Campos y tipos | Reglas |
|---|---|---|
| `dim_tiempo` | `tiempo_id INTEGER`, `periodo TEXT`, `anio INTEGER`, `trimestre INTEGER`, `mes INTEGER` | PK `tiempo_id` como entero `AAAAMM`. Fecha única. Trimestre 1–4 y mes 1–12. Jerarquía año → trimestre → mes. |
| `dim_serie` | `serie TEXT`, `descripcion TEXT` | PK `serie`. Descripción del encabezado estadístico normalizada. |
| `dim_mineral` | `mineral TEXT` | PK de catálogo. |
| `dim_geografia` | `geografia TEXT`, `nivel TEXT` | PK `geografia`. El ámbito nacional corresponde a `Total`. |
| `dim_unidad` | `unidad TEXT` | PK de catálogo. Conserva la unidad del insumo. |
| `hecho_produccion` | `serie TEXT`, `tiempo_id INTEGER`, `mineral TEXT`, `geografia TEXT`, `unidad TEXT`, `produccion REAL` | PK compuesta `(serie, tiempo_id)`. Las cinco referencias son obligatorias y apuntan directamente a sus dimensiones. Medida con restricción `produccion >= 0`. |

`v_produccion_nacional` expone fecha, código, mineral, unidad y producción únicamente para el total nacional publicado de cada mineral. La clasificación de las variables de las fases de preparación mantiene el nombre intermedio, su función y su descripción. [Clasificación de variables](Clasificacion_Variables.csv) · [Modelo dimensional](../04_ARQUITECTURA/Modelo_Dimensional.mmd)
