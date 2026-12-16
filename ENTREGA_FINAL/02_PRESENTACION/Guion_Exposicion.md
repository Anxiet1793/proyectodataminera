# Guion de sustentación

**Duración de ensayo** 15 minutos. La pauta consultada no fija un tiempo de exposición. Usen la versión corta si el comité asigna menos minutos. La [distribución del grupo](../09_DEFENSA/Distribucion_Integrantes.md) permite asignar cada bloque con nombres confirmados.

## Versión de 15 minutos

### 0:00–1:45 · Problema, alcance y objetivo

Buenos días. Nuestro proyecto estudia la producción minera mensual del Perú. Nos propusimos seguir su evolución por mineral y territorio, comprobar la coherencia del dato disponible y evaluar cuánto podemos anticipar a partir del historial. El caso es sectorial. Lo planteamos para una persona que analiza producción o prepara reportes, y necesita saber qué cambió, en qué mes y con qué evidencia puede explicarlo.

Por ejemplo, si observamos que cambia el volumen nacional de un mineral, podemos comprobar si el movimiento es visible en el detalle de los departamentos disponibles y si se repite al comparar el mismo mes del año anterior. Estas operaciones exigen respetar el mes, la unidad y el nivel geográfico de cada dato. El proyecto combina un flujo de datos reproducible, un panel para explorar esas comparaciones y una evaluación de pronóstico a corto plazo.

**Mostrar** la pregunta de negocio y los objetivos de la presentación.

### 1:45–3:45 · Fuente, magnitud y calidad

Usamos la hoja `Mensuales` del Excel archivado en `data/raw`. La hoja `Metadatos` atribuye los datos al Ministerio de Energía y Minas. El BCRP difunde los códigos de estas series a través de BCRPData. Trabajamos con una copia congelada que cubre 301 meses, desde enero de 2001 hasta enero de 2026, y contiene 92 series de nueve minerales.

La fuente tiene un formato ancho. Cada columna identifica una serie y cada fila mensual agrupa los valores. La transformación la vuelve una tabla en la que cada fila corresponde a un código de serie en un mes. De 27.692 celdas potenciales, identificamos 182 faltantes semánticos y obtuvimos 27.510 observaciones utilizables. No se observaron claves duplicadas ni valores numéricos inválidos en este procesamiento. Los ceros registrados se conservaron.

Validamos unicidad de mes y serie, unidades, estructura, tipos y coherencia del calendario, entre otros controles. Lo importante es distinguir entre una medición disponible, una ausencia y un valor que requiere revisión, porque pueden producir decisiones diferentes. La versión original queda disponible para reconciliar el resultado con sus celdas de origen.

**Mostrar** los totales de control en el reporte de calidad y un código en la hoja de metadatos o en su evidencia preparada.

### 3:45–5:30 · Arquitectura y modelo dimensional

La arquitectura parte del Excel conservado, pasa por las reglas ETL y carga un almacén analítico local SQLite. Su diseño dimensional permite que el panel filtre las observaciones por sus atributos y que el proceso predictivo se apoye en un historial con la misma granularidad. La clave de negocio combina mes y serie.

El ámbito Total requiere un tratamiento particular. La fuente tiene una serie nacional y series departamentales por mineral. Para medir la brecha se comparan el total y el detalle con el mismo mineral, mes y unidad, manteniendo las dos cantidades identificables. Las medidas también conservan gramos, kilogramos y toneladas métricas finas según corresponda. El archivo mensual carece de un vínculo con empresas o unidades mineras, por lo que no incluimos esas dimensiones.

**Mostrar** el diagrama de arquitectura y seguir una relación del esquema estrella hasta una observación.

### 5:30–8:00 · Demostración de BI y diagnóstico

Abramos el panel y escojamos cobre nacional, código `RD12951DM`. En enero de 2026 se registraron 226.255,889 toneladas métricas finas. Frente a enero de 2025, con 219.649,528 toneladas métricas finas, la producción aumentó 3,01 %. Frente a diciembre de 2025 cayó 11,84 %. Los dos resultados describen bases de comparación distintas. Si falta un mes comparable o el valor de referencia es cero, el porcentaje requiere un tratamiento explícito.

Ahora revisamos la brecha frente al detalle disponible. En la exploración heredada, el molibdeno registró la mayor brecha porcentual absoluta media, aproximadamente 4,56 % para los pares con cociente definido. Eso nos permite priorizar la revisión de la cobertura departamental y de los meses que más contribuyen a la diferencia. Para explicar la causa haría falta información adicional de las operaciones o de la publicación.

**En pantalla** aplicar los filtros, indicar las dos filas del cálculo manual y mostrar cómo leer la serie y su unidad. Si falla la interfaz, seguir el recorrido con la captura de la misma combinación y las dos filas procesadas.

### 8:00–11:00 · Diseño predictivo y prueba temporal

La parte predictiva usa las nueve series nacionales. Evaluamos horizontes de uno, dos y tres meses desde un origen fijo. En cada corte, la pregunta es qué se podía estimar con los datos que ya estaban disponibles en ese momento.

Comparamos dos referencias, repetir el último valor y tomar el mismo mes del año anterior, con un Random Forest autorregresivo directo por horizonte. Para el modelo directo construimos el predictor con la información disponible en el origen y aprendemos un objetivo distinto para cada horizonte. Conservamos idénticos orígenes y objetivos para comparar los métodos.

La auditoría del experimento anterior V3 detectó que algunos rezagos para predecir los meses dos y tres incorporaban observaciones reales posteriores al origen. La evaluación final separa los cortes de selección de un bloque posterior reservado, de enero de 2024 a enero de 2026, y congela la selección antes de estudiar el error final. Las observaciones previas a un nuevo corte se pueden incorporar al entrenamiento. Así se reproduce una actualización temporal sin cambiar la regla de selección a partir de los errores de prueba.

**Mostrar** una línea temporal con origen, fechas objetivo y bloques de selección y prueba. Señalar qué dato no está disponible al emitir el horizonte dos.

### 11:00–13:00 · Resultados y uso potencial

En los 23 orígenes de prueba hubo 621 pronósticos comparables por método. Usando el mismo peso para cada una de las nueve series, el sMAPE fue 10,19 % para la selección por serie, 10,33 % para el último valor, 12,26 % para la referencia estacional y 14,81 % para Random Forest directo. La selección por serie quedó 0,15 puntos porcentuales por debajo de repetir el último valor. Esa diferencia es descriptiva y la evaluación carece de una prueba de significancia. El MAE o el RMSE se interpretan dentro de la unidad de cada serie.

El último mes observado es enero de 2026. Para cobre, el método seleccionado fue repetir el último valor. Los pronósticos de febrero, marzo y abril de 2026 son de 226.255,889 toneladas métricas finas por mes. Las bandas de las nueve series cubrieron 78,58 % de los valores reales en la prueba reservada, frente al nivel de calibración cercano al 90 %. Aunque las fechas pronosticadas ya hayan pasado al momento de exponer, la pregunta sigue siendo qué se podía pronosticar a partir de la copia disponible al corte.

Estos resultados ayudan a planificar revisiones y a decidir cuándo conviene usar una referencia simple. La aplicación del modelo fuera del ensayo requiere una fuente actualizada y monitorear el error de cada serie a medida que se conozcan nuevos reales.

**Mostrar** la comparación validada, los residuos o la evolución por horizonte y una serie real frente al pronóstico.

### 13:00–15:00 · Conclusiones y preparación para preguntas

Con el primer objetivo dejamos trazable la transformación desde la serie publicada hasta la base depurada. Con el segundo facilitamos seguir la evolución y comparar agregados con detalle desde una misma estructura. Con el tercero cuantificamos el error de corto plazo con cortes cronológicos y modelos de referencia.

La cobertura incompleta del detalle, la falta de variables externas y la disponibilidad de una sola versión del historial limitan las interpretaciones. Antes de usar la solución como proceso periódico definiríamos el responsable de la actualización, revisaríamos las revisiones retroactivas de la fuente y mediríamos el desempeño con nuevos periodos.

Gracias. Tenemos disponibles la fuente autorizada, los controles de calidad, la evidencia de la consulta, la tabla de errores y el protocolo de reproducción.

## Versión de 6 minutos

| Tramo | Contenido mínimo | Evidencia |
|---|---|---|
| 0:00–0:45 | Pregunta sectorial, objetivo y decisión que facilita. | Portada y objetivo. |
| 0:45–1:40 | BCRPData y fuente MINEM. Cobertura, granularidad, 27.510 observaciones y 182 faltantes. | Fuente y tabla de calidad. |
| 1:40–2:30 | Flujo ETL y estrella. Comparar agregado nacional y detalle por mineral, mes y unidad. | Un diagrama y un ejemplo de dato. |
| 2:30–3:30 | Seleccionar un mineral, explicar la variación interanual y mostrar una brecha. | Panel o captura comprobada y dos filas de control. |
| 3:30–4:50 | Definir origen fijo, referencias y diferencia entre selección y evaluación. Leer una métrica verificada. | Línea temporal y tabla de prueba. |
| 4:50–6:00 | Indicar fechas del pronóstico, limitaciones y una decisión concreta. | Figura de pronóstico y conclusiones. |

## Antes de cerrar el ensayo

- Todas las personas del equipo intervienen y pueden explicar la evidencia de su bloque.
- Los nombres y demás datos de carátula se verifican con la lista oficial.
- La cifra que se diga en el tramo de resultados se coteja con la tabla definitiva y su cohorte. Las métricas de la V3 heredada no se usan para defender la prueba final.
- El equipo conoce el [plan de demostración](../09_DEFENSA/Plan_Demostracion.md) y ensaya al menos dos [preguntas críticas](../09_DEFENSA/Banco_Preguntas.md).
