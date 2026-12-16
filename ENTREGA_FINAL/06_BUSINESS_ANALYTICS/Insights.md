
# Hallazgos y decisiones

| Objetivo | Hallazgo observado o predictivo | Evidencia | Decisión e interpretación |
|---|---|---|---|
| Datos comparables | 182 ausencias entre 27.692 celdas y 3.629 ceros observados. | `03_DATOS/Calidad.json` | Mantener ambos estados en las reglas de cobertura. Imputar ceros alteraría los volúmenes e indicadores. |
| Monitoreo | Cobre nacional en enero de 2026: +3,01 % interanual y −11,84 % mensual. | `Indicadores_Ultimo_Mes.csv` y tablero de producción | Mostrar las dos comparaciones. Cada una utiliza un periodo de referencia distinto. |
| Diagnóstico | 196 de 2.507 brechas geográficas evaluables superan 5 % absoluto. Para cobre en enero de 2026 la suma reportada coincide con el total. | `Reconciliacion_Geografica.csv` | Investigar las series históricas con brecha, empezando por cobertura y revisiones. La brecha sola no identifica la causa. |
| Pronóstico | La selección por mineral logra 10,19 % sMAPE macro frente a 10,33 % del último valor. | `07_MACHINE_LEARNING/Resumen_Modelos.json` | Conservar el último valor como referencia operativa y evaluar cualquier reemplazo sobre nuevas publicaciones. La comparación es descriptiva. |
| Incertidumbre | Cobertura de bandas de 78,58 % en el holdout. | `07_MACHINE_LEARNING/Holdout_Seleccionado.csv` | Comunicar cobertura empírica y considerar recalibración con más orígenes antes de usar umbrales decisionales. |

El valor demostrado es la disponibilidad de un flujo reproducible, cifras rastreables y evaluaciones comparables. Un piloto con usuarios tendría que medir ahorro de tiempo, exactitud de planificación o impacto económico.
