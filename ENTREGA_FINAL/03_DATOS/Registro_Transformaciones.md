# Registro de transformaciones

| Paso | Entrada y transformación | Motivo | Control en la entrega |
|---|---|---|---|
| Extracción | Leer el Excel analítico desde `data/raw`. Usar las dos cabeceras y la hoja `Mensuales`. | Separar insumo congelado y datos procesados. | La huella SHA-256 se calcula antes y después de la extracción. |
| Texto | Recortar espacios y corregir patrones de codificación conocidos. Derivar mineral, geografía y unidad de la descripción de la serie. | Mantener etiquetas comparables sin crear atributos externos. | Se exige un solo conjunto de etiquetas por código y atributos dimensionales completos. |
| Mes | Interpretar los nombres abreviados de meses y el año de dos dígitos del archivo. Guardar el primer día de cada mes. | Establecer orden temporal reproducible. | Se comprueba el mes válido y su correspondencia con año y fecha. |
| Formato largo | Despivotar las columnas de series a filas `serie × mes`. | Tener un grano único para carga, comparación y análisis. | Se reconcilian 301 × 92 celdas potenciales. |
| Medida y ausencias | Interpretar como ausencias celdas vacías y marcadores como `n.d.`. Convertir los demás valores a número y conservar los ceros observados. | Manejar la diferencia entre falta de dato y producción cero. | Resultaron 182 ausencias semánticas y cero valores numéricos inválidos. Los 3.629 ceros válidos se conservaron. |
| Duplicidad | Validar que cada código y mes sea único. La limpieza heredada registra duplicados y el flujo de entrega rechaza un origen que contenga claves repetidas. | Evitar que una elección de fila altere los resultados. | El archivo ejecutado tiene cero duplicados. |
| Ámbito geográfico | Clasificar `Total` como `Nacional` y los demás como `Departamental`. Validar un único total por mineral, mes y unidad. | Evitar sumar una cifra oficial con sus desgloses. | Se obtuvieron nueve series nacionales y 83 departamentales. |
| Magnitudes | Conservar el valor en su unidad de origen, incluidos picos legítimos como observaciones para revisar. | Evitar modificar el comportamiento estadístico o mezclar escalas físicas. | El campo técnico redondeado que genera el módulo heredado queda fuera del contrato final. Los valores cargados se reconciliaron con la salida de la transformación. |
| Carga | Asignar `tiempo_id=anio×100+mes`, formar los catálogos y cargar el hecho con restricciones. | Hacer exigibles la granularidad y la integridad referencial. | SQLite informa cero referencias huérfanas y devuelve `ok` en la prueba de integridad. |
| Publicación | Exportar la vista mensual a CSV y registrar huellas de las salidas. | Usar un contrato verificable para análisis, tablero y reproducción. | Se reconciliaron 27.510 registros y se creó el manifiesto. |

El [reporte de calidad](Reporte_Calidad_Datos.md) incluye resultados antes y después. El [diagrama ETL](../04_ARQUITECTURA/Diagrama_ETL.mmd) presenta el flujo editable.
