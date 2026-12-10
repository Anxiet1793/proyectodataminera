
# Contratos de la entrega

- **Serie.** Código de BCRPData con mineral, geografía y unidad de origen.
- **Observación.** Medición de una serie en un mes. Fecha normalizada al día 1.
- **Total nacional.** Serie agregada publicada con geografía `Total`. Se compara explícitamente con el detalle.
- **Origen.** Último mes conocido para emitir uno o más pronósticos.
- **Horizonte.** Diferencia en meses calendario entre objetivo y origen.
- **Holdout.** Bloque para medir el desempeño de la regla de selección ya decidida en validación.
- **Banda empírica.** Rango calculado con errores de validación. Se informa su cobertura observada.

El CSV de hechos contiene `periodo,serie,mineral,geografia,unidad,nivel,produccion`. El CSV de pronóstico de corte contiene `periodo,serie,mineral,unidad,horizonte,modelo,prediccion,limite_inferior,limite_superior`. UTF-8, coma como separador de campo y punto decimal, fechas ISO. BI depende de esas exportaciones.
