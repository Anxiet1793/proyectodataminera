
# Análisis diagnóstico

La validación geográfica compara el total publicado con la suma disponible de departamentos para el mismo mineral, unidad y mes. La brecha porcentual se calcula como `100 × (nacional − detalle) / nacional`. El denominador debe ser distinto de cero y ambas observaciones deben existir. Del total de 2.507 comparaciones evaluables, 196 superaron 5 % absoluto. El 5 % es un umbral de revisión interno. En enero de 2026, los 16 departamentos disponibles para cobre reproducen el total nacional a la precisión reportada.

El caso de molibdeno mostrado en la sustentación se calculó sobre 301 comparaciones evaluables. Su promedio de brecha porcentual absoluta fue 4,5633 %.

La autocorrelación de Pearson a 12 meses del cobre nacional es 0,944 en 289 pares. Es una señal de dependencia temporal que también puede reflejar tendencia. Para estudiar estacionalidad en `Perfil_Estacional.csv`, cada observación se divide por el promedio de su año para el mismo mineral y después se promedia por mes del calendario. Solo entran años completos con denominador válido. La estacionalidad se interpreta junto a las métricas de la línea base estacional.

La exploración IQR dentro de cada serie marcó 684 observaciones con criterio de 1,5 veces el rango intercuartílico para distribuciones con IQR positivo. Son observaciones a revisar. El ETL conserva las 684. Las series de producción agregadas carecen de precio, capacidad, paradas o información operativa con la que atribuir causas.

Evidencias: `Reconciliacion_Geografica.csv`, `Autocorrelaciones.csv`, `Perfil_Estacional.csv` y `Atipicos_Exploratorios.csv`.
