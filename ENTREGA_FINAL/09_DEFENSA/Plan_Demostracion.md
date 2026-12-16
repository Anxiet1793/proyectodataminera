# Plan de demostración y contingencias

## Antes de exponer

- Abrir el PPTX y su copia PDF, el [panel local](../05_BUSINESS_INTELLIGENCE/PowerBI/Mineria.pbix), la copia procesada y la tabla de evaluación. El [reporte de pruebas](../10_VALIDACION/Reporte_Pruebas.md) indica cómo reproducir el proyecto.
- Preparar el ejemplo de cobre nacional, código `RD12951DM`, para enero de 2026. Registrar la unidad, el volumen nacional, el periodo de comparación y la variación. Repetir la comprobación si cambia la versión de los datos.
- Preparar una captura real de esa misma combinación y una vista estática del diseño dimensional. La captura debe conservar el contexto de filtros y las unidades.
- Si el equipo va a ejecutar el pipeline, instalar las dependencias y ensayar de principio a fin en ese equipo antes de la sustentación. Dejar la evidencia ya generada disponible en local.

## Recorrido en vivo

| Tiempo | Acción | Confirmación audible |
|---|---|---|
| 0:00–0:30 | Abrir cobertura y mostrar el rango del snapshot. | “La observación se identifica por mes y código. El rango llega a enero de 2026”. |
| 0:30–1:00 | Abrir el reporte de calidad. | “De 27.692 celdas potenciales obtuvimos 27.510 observaciones. Las 182 faltantes se identificaron como ausentes”. |
| 1:00–1:45 | Mostrar la estrella y seguir el camino desde un filtro de mineral hasta el hecho mensual. | “La clave de serie y mes evita duplicar una observación y la unidad se mantiene en la consulta”. |
| 1:45–2:45 | Filtrar un mineral y seleccionar el mismo mes que se comprobó antes. Mostrar la evolución y contrastar el KPI con dos valores fuente. | “Comparo la misma serie y unidad. El porcentaje se puede obtener de estas dos filas”. |
| 2:45–3:30 | Abrir la figura de evaluación y señalar el origen, el horizonte y el bloque reservado. Mostrar pronóstico desde el corte. | “Estos son errores frente a reales posteriores a cada origen. El pronóstico final se emitió desde el último mes del snapshot”. |

Mostrar el resultado de la regeneración con la bitácora y las pruebas. La demo puede seguir con las salidas locales si la instalación o el entrenamiento toman más tiempo que el asignado.

## Valores de control para la demo

| Cobre nacional, código `RD12951DM` | Volumen en tm.f |
|---|---:|
| Enero de 2025 | 219.649,528 |
| Diciembre de 2025 | 256.646,827 |
| Enero de 2026 | 226.255,889 |

La variación interanual de enero de 2026 es +3,01 % y la mensual, −11,84 %. La suma del detalle disponible de 16 departamentos en enero de 2026 coincide con el total publicado dentro de la precisión del cálculo. Estos valores proceden de la ejecución local de la fase de transformación y se muestran redondeados.

## Contingencias

| Incidente | Acción inmediata | Evidencia alternativa |
|---|---|---|
| Falla Internet | Seguir con los archivos locales de la entrega. | PDF y capturas de ejecución real. |
| Power BI o el navegador no abre | Usar la captura preparada y repetir el cálculo manual con el CSV. | Captura con filtros visibles, tabla del mismo mineral y mes. |
| El pipeline falla o tarda más de lo previsto | Mostrar el error brevemente y pasar a los artefactos de una ejecución registrada. | Reporte de validación, datos ya procesados y evidencias de evaluación. |
| La letra o una figura se ve pequeña en el proyector | Usar el PDF, ampliar la figura y señalar dos valores. | Lámina dedicada al indicador o tabla legible. |
| Preguntan por la evaluación V3 | Mostrar el caso de horizonte dos y diferenciarlo del backtest final. | Código de `features_avanzadas` y `backtest`, seguido del protocolo de corte de la evaluación usada. |
| Falta uno de los responsables del panel | El suplente toma el punto desde una copia local. | Guion abierto y ruta de respaldo ya ensayada. |

Si una visualización estática sustituye la demo, describirla como evidencia de una ejecución previa y mencionar qué se comprobó en esa ejecución.
