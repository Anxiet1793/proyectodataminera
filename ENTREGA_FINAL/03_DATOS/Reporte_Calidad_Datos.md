# Reporte de calidad de datos

El lote analítico cubre enero de 2001 a enero de 2026. Conserva 27.510 observaciones de 27.692 celdas potenciales. Las 182 celdas restantes contienen ausencias semánticas. La cobertura de la cuadrícula de series y meses es 99,34 %.

| Control | En el origen | En los hechos publicados |
|---|---:|---:|
| Meses representados | 301 | 301 |
| Códigos oficiales | 92 | 92 |
| Celdas potenciales o medidas publicadas | 27.692 | 27.510 |
| Ausencias semánticas | 182 | 0 |
| Conversiones numéricas inválidas | 0 | 0 |
| Claves serie–mes duplicadas | 0 | 0 |
| Ceros observados | 3.629 | 3.629 |

La validación del ETL aprobó 10 de 10 reglas, incluidas estructura, fechas, dominios, nulidad, numeración y unicidad. SQLite reconcilió 27.510 medidas con sus claves y etiquetas de la transformación, verificó la integridad del archivo y contabilizó cero referencias huérfanas. [Calidad del lote](Calidad.json) · [Reglas del ETL](Validacion_ETL.json) · [Integridad del almacén](Integridad_Almacen.json)

## Cobertura y distribución

| Ámbito | Series | Observaciones con medida | Ceros registrados |
|---|---:|---:|---:|
| Nacional | 9 | 2.709 | 202 |
| Departamental | 83 | 24.801 | 3.427 |
| Total de registros | 92 | 27.510 | 3.629 |

En conjunto, 13,19 % de las observaciones válidas valen cero. La cobertura por serie es desigual. `RD12953DM` concentra 179 de las 182 ausencias y tiene 122 meses observados. `RD12962DM`, `RD13022DM` y `RD13039DM` tienen un mes ausente cada una. La proporción de ausencias de todo el conjunto es 0,66 %. Su concentración justifica revisar cobertura por serie antes de comparar periodos o estimar pronósticos.

El archivo contiene 5.418 observaciones en `grs.f`, 5.117 en `kg.f` y 16.975 en `tm.f`. El conteo de filas puede sumar unidades. Un total de producción requiere mantener constante la unidad y el mineral.

## Revisión de valores extremos

Un control exploratorio por serie marcó observaciones por debajo de `Q1 − 1,5 × IQR` o por encima de `Q3 + 1,5 × IQR`, con cuartiles de toda la serie observada e `IQR = Q3 − Q1`. El tamiz identificó 684 observaciones en 50 series. Se omitieron del tamiz tres series con IQR igual a cero. Las 27.510 observaciones se conservaron, incluidas las señaladas. La regla estadística identifica casos de revisión. La interpretación de un cambio operativo requiere contraste sectorial. Este tamiz descriptivo se calculó después del ETL y quedó fuera del pronóstico.

Para reproducir el control con pandas desde `ENTREGA_FINAL`:

```python
import pandas as pd

datos = pd.read_csv("03_DATOS/produccion_mensual.csv")
por_serie = datos.groupby("serie")["produccion"]
q1 = por_serie.transform("quantile", 0.25)
q3 = por_serie.transform("quantile", 0.75)
iqr = q3 - q1
fuera = (datos.produccion < q1 - 1.5 * iqr) | (datos.produccion > q3 + 1.5 * iqr)
alertas = (iqr > 0) & fuera
print(int(alertas.sum()), datos.loc[alertas, "serie"].nunique())
```

## Límites de verificación

El archivo representa las series y periodos de la copia local. Las 92 claves se cotejaron con el catálogo del BCRP y los 19 valores de control con la API. La coincidencia de la muestra acredita procedencia y no reemplaza una revisión externa de cada periodo ni de las posteriores revisiones sectoriales. [Verificación de procedencia](../08_INVESTIGACION/Procedencia_de_los_datos.md) · [Consultas del modelo](../04_ARQUITECTURA/Validacion_Modelo.sql)
