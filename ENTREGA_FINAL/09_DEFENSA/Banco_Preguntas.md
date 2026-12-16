# Banco de preguntas para la defensa

El equipo debe poder mostrar una evidencia al responder. Las señales estadísticas orientan la revisión de series y la evaluación predictiva cuantifica el error histórico. El caso de estudio no mide un efecto económico en una empresa.

## Básico

### 1. ¿Qué problema estudia el proyecto?

Cómo seguir la producción minera peruana mes a mes, comparar series que presentan escalas y coberturas distintas y estimar su evolución a corto plazo. El alcance es sectorial y se limita a lo que permiten las series históricas disponibles.

### 2. ¿Quién podría usar la solución?

Un analista sectorial, de planeamiento o de inteligencia de negocio puede identificar qué mineral revisar y en qué periodo ocurrió un cambio. El proyecto modela ese perfil de usuario, sin asociarlo con una empresa cliente.

### 3. ¿Qué decisión concreta mejora la información presentada?

Priorizar la revisión de un cambio en producción, confrontar un total publicado con el detalle disponible o planificar una verificación al publicarse el siguiente dato. El proyecto permite formular esas decisiones y deja su impacto efectivo para una evaluación posterior.

### 4. ¿Cuál es la diferencia entre BI y BA en este trabajo?

BI organiza y presenta lo observado mediante series, filtros y medidas. BA compara comportamientos, evalúa patrones estacionales y mide el desempeño de los pronósticos con datos que eran futuros en cada corte.

### 5. ¿Quién produce y quién difunde los datos?

La hoja `Metadatos` declara al Ministerio de Energía y Minas como fuente. Los códigos se publican en BCRPData, del Banco Central de Reserva del Perú. El análisis usa la copia congelada incluida en `data/raw` para que el resultado se pueda reproducir.

### 6. ¿Cuál es el periodo real?

Enero de 2001 a enero de 2026, con 301 meses de calendario en la hoja `Mensuales`. El contenido de la hoja establece el corte de análisis. El nombre del Excel y las fechas que figuran en `Metadatos` no bastan para deducirlo.

### 7. ¿Cuántas series y minerales hay?

Se identificaron 92 códigos de serie y nueve minerales. Hay 19 rótulos de departamentos en el detalle y un rótulo adicional, Total. La cobertura geográfica depende del mineral.

### 8. ¿Cuál es la unidad de análisis?

Una observación de un código de serie en un mes. El código identifica la combinación registrada de mineral, ámbito geográfico y unidad de medida. La clave natural de la observación es `period_date + series_code`.

### 9. ¿Cuáles son las unidades?

`grs.f`, `kg.f` y `tm.f`, abreviaturas originales de gramos, kilogramos y toneladas métricas finas. Las cifras del tablero deben mostrar su unidad. Las comparaciones de volumen se hacen dentro de una serie o de un conjunto homogéneo con un significado analítico definido.

### 10. ¿Cuántos valores utilizables hay?

La rejilla de 301 meses por 92 códigos contiene 27.692 celdas potenciales. El ETL identificó 182 faltantes semánticos y dejó 27.510 observaciones utilizables, cerca del 99,34 % de la rejilla.

### 11. ¿Qué pasa con un cero?

Un cero numérico presente en el archivo se conserva como observación. Un faltante semántico no se llena con cero. Los dos estados pueden producir interpretaciones y denominadores muy distintos.

### 12. ¿Por qué conservar el dato original?

La copia original permite verificar un resultado, inscribir el hash de procedencia y volver a correr la transformación sin reescribir entradas. El resultado procesado deriva de esa fuente.

### 13. ¿Qué hace el ETL?

Lee la hoja mensual, transforma las series de columnas a filas, interpreta fechas y valores, conserva identificadores y unidades, ejecuta controles de calidad y genera los datos analíticos. La capa de auditoría permite explicar qué pasó con los valores faltantes.

### 14. ¿Qué muestra la validación del ETL?

La ejecución aislada de la fase heredada de validación completó diez reglas en estado PASS. Entre ellas están la unicidad de la clave de serie y periodo, la coherencia de año y mes, la validez de las unidades y los valores numéricos no negativos. La bitácora correspondiente es `phase3_validation_report.json`.

### 15. ¿Por qué no hay dimensión empresa o unidad minera?

El conjunto mensual aporta agregados por mineral y territorio. La fuente analizada carece del detalle necesario para vincular cada observación con una empresa o una unidad minera identificada.

### 16. ¿Qué representa la serie Total?

Es un agregado publicado en la fuente para un mineral. Sumarlo al detalle de los departamentos duplicaría ámbitos. La comparación entre ambos niveles se usa para estudiar cobertura y conciliación.

## Intermedio

### 17. ¿Por qué usar un esquema estrella?

El proceso medido es la producción observada por serie y mes. Una tabla de hechos con dimensiones analíticas simplifica filtros y relaciones. Una clave única de serie y periodo evita que una observación aparezca dos veces al consultar.

### 18. ¿Por qué SQLite para la entrega?

El volumen es acotado, el uso es local y la carga puede ejecutarse en un único equipo sin instalar ni configurar un servidor. SQLite permite aplicar restricciones y consultas SQL y trasladar la evidencia en un archivo.

### 19. ¿Cómo se comprueba la integridad referencial?

Se verifica que cada clave de la tabla de hechos encuentra la fila de dimensión que le corresponde, además de cotejar filas y claves con el dato procesado. En SQLite, el control puede inspeccionarse con `PRAGMA foreign_key_check` junto a consultas de validación.

### 20. ¿Qué KPI usarían para revisar un cambio interanual?

La variación interanual de la misma serie y unidad se calcula como `100 × (actual / valor_del_mismo_mes_del_año_anterior − 1)`. Solo se interpreta cuando existe un valor previo comparable y su denominador es positivo.

En cobre nacional (`RD12951DM`), enero de 2026 registró 226.255,889 tm.f y enero de 2025 registró 219.649,528 tm.f. El cálculo con la precisión de origen da +3,01 %.

### 21. ¿Cómo calcularían la variación mensual?

Con `100 × (actual / valor_del_mes_anterior − 1)`, dentro de la misma serie. Se busca el mes calendario anterior. Si falta o vale cero, la variación queda sin valor interpretable.

Con el mismo ejemplo, el mes anterior a enero de 2026 fue diciembre de 2025, con 256.646,827 tm.f. El cálculo da −11,84 %. Es posible observar una caída mensual y una subida interanual simultáneas porque las bases de comparación son distintas.

### 22. ¿Cómo se define la brecha entre total nacional y detalle?

Se compara el total de la fuente con la suma del detalle disponible para el mismo mineral, mes y unidad. La fase heredada usa `100 × (total − suma_detalle) / total` cuando el total es positivo. El signo indica la dirección y el valor absoluto indica la magnitud relativa.

### 23. ¿Qué hallazgo diagnóstico se puede defender?

La exploración heredada encontró en molibdeno la mayor brecha porcentual absoluta media entre el total publicado y el detalle disponible, aproximadamente 4,56 % en los pares con cociente definido. Es una señal para revisar detalle y cobertura. La brecha carece por sí sola de atribución causal.

### 24. ¿Qué significa que haya 398 casos críticos?

El EDA heredado usó hasta 1 % de brecha absoluta como conforme y hasta 5 % como advertencia. Marca como críticos los casos superiores a 5 % y aquellos cuyo cociente no pudo calcularse. Su clasificación no equivale a una auditoría de 398 errores de origen.

### 25. ¿Se retiraron los valores atípicos con IQR?

El EDA usó el rango intercuartílico para señalar observaciones extremas. Fue una bandera de análisis. Un cambio abrupto puede ser una situación real y requiere contexto antes de corregirse o excluirse.

### 26. ¿Cómo estudiarían estacionalidad?

Con evidencia de una misma serie distribuida por mes del año, evitando mezclar volúmenes de minerales diferentes. También se puede comparar la precisión de repetir el mes homólogo del año anterior frente a repetir el último observado.

### 27. ¿Una correlación permite atribuir una causa?

Una correlación mide asociación bajo una muestra y escala determinadas. Dos series pueden moverse juntas por estacionalidad, tendencia compartida o factores fuera de la base. Una explicación causal requiere otro diseño y evidencia externa.

### 28. ¿Cuál es la variable objetivo y el alcance del pronóstico?

El valor mensual de producción. El alcance de la evaluación y emisión final se limita a las nueve series nacionales, con horizontes de uno, dos y tres meses. Los datos de detalle territorial contribuyen al diagnóstico y a la comparación histórica.

### 29. ¿Qué es un modelo ingenuo?

Es una línea base fácil de interpretar. La persistencia repite el último dato conocido. La referencia estacional toma el valor del mismo mes del año previo, siempre usando datos disponibles al corte.

### 30. ¿Por qué comparar Random Forest con líneas base?

Un modelo flexible puede capturar patrones no lineales de sus propios rezagos, pero sus mejoras se juzgan fuera de muestra. Las dos referencias muestran cuánto error habría con reglas simples, transparentes y de bajo costo.

### 31. ¿Qué es el backtesting temporal?

Repetir el ejercicio en cortes sucesivos del pasado. Cada entrenamiento usa únicamente información disponible a su corte y las predicciones se contrastan con valores que llegaron después. Los modelos deben evaluarse en los mismos orígenes y fechas objetivo.

### 32. ¿Qué significa evaluar con origen fijo?

En un mismo corte se emiten todos los horizontes solicitados. Para ese ejercicio, el modelo desconoce el valor real del mes uno cuando estima el mes dos, aun si ambos reales están en el archivo de evaluación.

### 33. ¿Qué indican MAE y RMSE?

MAE es la media de los errores absolutos. RMSE es la raíz del error cuadrático medio y penaliza más los errores grandes. Ambos se interpretan en la unidad de la serie. No se deben promediar indiscriminadamente entre escalas.

### 34. ¿Por qué acompañar las métricas con sMAPE y conteos?

sMAPE expresa el error en una escala relativa a la magnitud del real y del pronóstico. Puede variar mucho con valores pequeños, por lo que se debe comunicar su convención para la pareja cero–cero, el conjunto de evaluación y los resultados por horizonte y serie.

### 35. ¿Qué información aportan los residuos?

Los residuos muestran si el modelo tiende a quedar por encima o debajo de lo observado, si falla en ciertos periodos y si el error aumenta con el horizonte. Conviene fijar el signo al presentar el gráfico y mostrar sus unidades.

### 36. ¿Por qué una métrica global puede ocultar casos importantes?

Puede agrupar series con distinto nivel de dificultad o combinar horizontes con desempeño desigual. La comparación global debe leerse junto a los errores por mineral y horizonte, con el mismo conjunto de observaciones para los modelos.

## Avanzado y preguntas críticas

### 37. ¿Dónde se detectó fuga en el experimento heredado V3? — Crítica

El código construye los rezagos y las medias móviles avanzadas sobre la serie completa y luego hace un corte de tres filas. En el horizonte dos o tres, algunas variables de entrada incluyen valores reales posteriores al origen. Un simple `shift(1)` respecto de la fecha objetivo no garantiza disponibilidad al origen. La evidencia está en `features_avanzadas` y `backtest` de `entrega_metodologia_tesis/codigo/pipeline_v3.py`.

### 38. ¿Por qué el checklist V3 mostraba PASS a pesar de esa fuga? — Crítica

El criterio de orden comprueba que la última fila de entrenamiento antecede a la primera de prueba. Las marcas `rezagos_pasados` y `rolling_shift_1` se guardan como verdaderas por construcción. La comprobación que faltaba era verificar que cada predictor usado al emitir el horizonte está disponible en ese origen.

### 39. ¿Cómo se evita el problema con un modelo directo por horizonte? — Crítica

Se aprende una función para cada horizonte. Cada fila de entrenamiento representa un origen con predictores disponibles hasta ese mes y tiene como objetivo el valor de uno, dos o tres meses posteriores, según el modelo. Al construir el entrenamiento en un corte solo entran pares con objetivo ya observado al corte.

### 40. ¿Cómo se evita elegir el modelo con los datos que servirán para evaluarlo? — Crítica

Se selecciona el modelo mediante orígenes de validación anteriores al bloque final. Para medir el resultado del procedimiento se conserva el bloque final como prueba. En la prueba puede actualizarse el entrenamiento en cada nuevo origen con lo que ya se observó, manteniendo la regla de selección congelada.

Se usaron 11 orígenes de validación, de enero de 2021 a julio de 2023, y 23 orígenes mensuales de prueba que generaron objetivos entre enero de 2024 y enero de 2026. El bloque de prueba contiene 621 pronósticos comparables por método.

### 41. ¿Qué fechas corresponden a un pronóstico futuro en esta entrega? — Crítica

El último dato del snapshot corresponde a enero de 2026. Un pronóstico emitido después de ese dato cubre febrero, marzo y abril de 2026. Las fechas pueden ser anteriores al día de la defensa. En ese caso se presenta como un pronóstico desde el corte del conjunto de datos, sin llamarlo una predicción a partir de la fecha de sustentación.

### 42. ¿Y si el modelo complejo no mejora la referencia? — Crítica

Se conserva el método que resulte de la regla de selección establecida y se informa su desempeño real en el bloque de prueba. Un empate o un deterioro también orienta decisiones. Para sostener una preferencia por complejidad se necesita evidencia adicional frente a una referencia simple.

En la prueba, el sMAPE macro fue 10,19 % para la selección previa por serie, 10,33 % para persistencia, 12,26 % para el ingenuo estacional y 14,81 % para Random Forest directo. La ventaja descriptiva de 0,15 puntos porcentuales frente a persistencia carece de una prueba de significancia en esta evaluación.

### 43. ¿La serie nacional permite representar todos los departamentos? — Crítica

Es el agregado publicado para el mineral. El detalle del archivo cubre las series disponibles y contiene brechas y faltantes. La igualdad entre agregado y suma del detalle debe comprobarse para cada mes y nunca asumirse.

### 44. ¿Cuál es la principal limitación del pronóstico? — Crítica

Se basa en patrones históricos dentro de una copia congelada. Cambios fuertes de operación, precios, clima o regulación pueden modificar los volúmenes sin señal previa. Esas variables no forman parte del conjunto predictivo descrito.

### 45. ¿Qué harían ante una revisión retroactiva de BCRPData?

Conservar ambas versiones con fecha de adquisición y hash, identificar series y periodos cambiados y reejecutar el flujo en la nueva copia. La evaluación anterior sigue siendo evidencia de su propio snapshot. La disponibilidad histórica exacta de vintages es una limitación de un backtest calculado con una copia única.

### 46. ¿Por qué hay dos Excel con el mismo nombre? — Crítica

Son archivos distintos. La fuente analítica está identificada por la ruta `data/raw`, la presencia de `Mensuales` y `Metadatos` y el hash documentado. El homónimo en la raíz es ajeno al análisis y debe quedar fuera del material que se comparte. Para verificar la decisión basta mostrar ruta, hash y nombres de hojas del insumo permitido.

### 47. ¿Cómo prueban que no editaron datos para mejorar el modelo?

Se puede cotejar el hash del origen, ejecutar el proceso con la misma copia, revisar las reglas de exclusión y cotejar las predicciones con los valores de control. La calidad de un argumento predictivo depende de la separación temporal, las ecuaciones y las evidencias, además del hash.

### 48. ¿Qué faltaría para pasar de un caso académico a uso periódico?

Acordar un responsable de revisión, registrar versiones de la fuente, validar actualizaciones, monitorear el desempeño por serie, definir umbrales de alerta y preparar recuperación ante fallos. La necesidad de capacidad adicional debe justificarse con cargas y consultas observadas.

### 49. ¿Cómo se demostraría un beneficio económico real?

Habría que registrar decisiones tomadas con el sistema, acordar una comparación y medir indicadores posteriores durante un periodo suficiente. Esta entrega acredita datos utilizables, capacidad de seguimiento y error predictivo. Un ahorro o retorno necesita evidencia propia.

### 50. ¿Cómo repetiría el comité una comprobación sin acceso a Internet?

Con el Excel autorizado, el conjunto procesado, las evidencias de panel y las salidas de evaluación incluidas. Puede cotejar una fila por mes y código y recalcular una medida con el CSV. El [reporte de pruebas](../10_VALIDACION/Reporte_Pruebas.md) indica el intérprete, las dependencias y los comandos para volver a ejecutar el pipeline.

### 51. ¿Qué significan las bandas del pronóstico? — Crítica

Son bandas empíricas formadas con la distribución de errores absolutos de validación de cada serie y horizonte, a partir de un radio calibrado cerca del percentil 90. En la prueba reservada cubrieron 78,58 % de los valores reales. La cobertura observada permite explicar el riesgo de uso de las bandas y aporta una medida distinta al error de la predicción puntual.
