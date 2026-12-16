# Indicadores del tablero minero

La selección inicial muestra cobre, ámbito nacional y el período más reciente con producción registrada. `Total` es la serie nacional publicada. Las series departamentales se muestran en la unidad original del mineral.

| Indicador | Cálculo y fuente | Unidad | Decisión que apoya |
| --- | --- | --- | --- |
| Producción último mes | Valor de la serie en el mes observado más reciente dentro de los filtros. Archivo `03_DATOS/produccion_mensual.csv`. | `tm.f`, `kg.f` o `grs.f` | Ver el dato con el que inicia el seguimiento y comunicarlo con un corte explícito. |
| Variación interanual | (Producción del último mes / producción de la misma serie 12 meses antes) − 1. Usa el dato histórico aunque el año previo quede fuera de la selección visible. Vacío cuando falta el denominador o vale cero. | % | Priorizar la revisión de cambios frente a meses comparables. |
| Mes del indicador | Fecha del último mes con valor observado bajo los filtros vigentes. Cero es un valor observable. | Mes y año | Distinguir una observación reciente de la última disponible en una serie con brechas. |
| Producción departamental | Producción observada por departamento en el mes de referencia nacional del mineral, dentro del filtro de año. Excluye la fila `Total`. | Unidad original del mineral | Identificar los territorios que concentran la producción observada del mes. |
| Pronóstico | Predicción puntual de la serie nacional en un mes objetivo de los horizontes 1 a 3 desde enero de 2026. Fuente `07_MACHINE_LEARNING/Predicciones.csv`. El tooltip muestra los límites calibrados empíricamente. | Unidad original del mineral | Preparar un escenario de corto plazo con un rango de referencia. |
| MAE holdout | Media de los valores absolutos de `residuo` del modelo seleccionado para el mineral y horizonte. Por defecto: horizonte 1. Fuente `07_MACHINE_LEARNING/Predicciones_Holdout.csv`. | Unidad original del mineral | Dimensionar el error típico del modelo al usar sus proyecciones. |

## Controles de referencia

| Contexto | Mes del indicador | Producción | Unidad | Variación interanual |
| --- | --- | ---: | --- | ---: |
| Cobre · Nacional, vista inicial | ene 2026 | 226 255,888694 | tm.f | +3,007682 % |
| Cobre · Arequipa | ene 2026 | 32 825,312702 | tm.f | −5,284725 % |
| Cobre · Nacional, año 2025 | dic 2025 | 256 646,827021 | tm.f | −2,211962 % |
| Cobre · Arequipa, año 2025 | dic 2025 | 34 520,219246 | tm.f | −12,073265 % |
| Oro · Nacional | ene 2026 | 8 811 985,444531 | grs.f | +6,175327 % |

En la vista inicial de pronóstico, el modelo de cobre es **Ingenuo último**. El MAE de horizonte 1 es 14 543,527576 tm.f sobre 23 predicciones independientes del entrenamiento de cada origen. Para horizonte 2 es 15 464,670687 tm.f. Los controles provienen del cálculo directo sobre los CSV y se muestran redondeados en Power BI.

## Abrir y actualizar el tablero

Abrir [Mineria.pbix](PowerBI/Mineria.pbix) en Power BI Desktop para consultar los datos importados. Para editar o actualizar desde los CSV en otra computadora, conservar la estructura de carpetas extraída. Con Power BI cerrado, ejecutar `py -3.12 generar_informe_powerbi.py --solo-ruta` desde esta carpeta. Luego abrir [Mineria.pbip](PowerBI/Mineria.pbip) y seleccionar **Inicio → Actualizar**. El comando ajusta el parámetro local `DataDirectory` del modelo.
