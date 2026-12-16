# Arquitectura analítica

El caso sectorial sigue la producción minera mensual del Perú con series difundidas por BCRPData cuya fuente primaria declarada es el MINEM. La arquitectura local relaciona cada registro del tablero y del análisis predictivo con el código oficial y el mes de observación. [Verificación de procedencia](../08_INVESTIGACION/Procedencia_de_los_datos.md)

![Flujo de arquitectura analítica](Arquitectura_Analitica.png)

## Capas y responsabilidades

| Capa | Implementación | Contrato |
|---|---|---|
| Fuente | Excel local de `data/raw`, hojas `Mensuales` y `Metadatos` | El ETL lee `Mensuales`. La verificación de procedencia consulta `Metadatos` y la API oficial. |
| Procesamiento | Módulos heredados de limpieza, validación y transformaciones coordinados por `src/entrega/datos.py` | Genera una fila válida por código y mes. Las unidades se mantienen en la escala publicada. |
| Almacenamiento | `src/entrega/schema.sql` y `src/entrega/almacen.py` | SQLite con cinco dimensiones, un hecho, claves foráneas directas y vistas de lectura. |
| Inteligencia de negocios | `produccion_mensual.csv` desde `v_produccion_mensual` y fuentes del pronóstico | El contrato incluye mineral, código, fecha, unidad y alcance para segmentar las medidas. |
| Analítica predictiva | `src/entrega/pronostico.py` | Recibe registros reconciliados y selecciona las series nacionales. Publica predicciones, métricas y evidencia temporal. |
| Consumo | Analistas sectoriales y comité académico | Seguimiento, comparación con referencias históricas y revisión humana de desviaciones. |

Los módulos de calidad y almacén comparten el contrato tabular. La analítica recibe el resultado reconciliado en memoria y los materiales de BI consumen los archivos publicados. El tamaño observado y la reproducción local justifican SQLite. Sus restricciones permiten comprobar integridad con la aplicación disponible y el CSV mantiene una interfaz simple para los consumidores. El almacén y el tablero no necesitan autenticación, acceso público ni una base remota para esta entrega local.

## Modelo y reglas de agregación

El único proceso de negocio representado es el registro de producción mensual por serie oficial. La PK de `hecho_produccion` es `(serie, tiempo_id)`. Cada hecho tiene una FK directa a cada una de las cinco dimensiones descritas en el [diccionario](../03_DATOS/Diccionario_Datos.md). El esquema estrella documenta un grano consistente y permite filtros directos por dimensiones sin incorporar datos empresariales ni de unidades mineras. [Guía del esquema estrella de Microsoft](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema)

Se pueden agregar meses de una misma serie y unidad si el indicador declara la cobertura del periodo. Las cifras oficiales nacionales y el detalle departamental deben consultarse por separado. Los minerales y las unidades se conservan como filtros obligatorios para interpretar sumas o variaciones de producción. El almacén usa índices por tiempo y por cada dimensión de consulta combinada con tiempo. La consulta de control de cobre usa el índice `produccion_mineral_tiempo`.

![Modelo dimensional implementado](Modelo_Dimensional.png)

## Carga y publicación

La carga se realiza en un archivo SQLite de trabajo recién creado. Activa `foreign_keys`, inserta las dimensiones antes de los hechos en una transacción y verifica `integrity_check` y `foreign_key_check`. Compara los códigos, periodos, atributos y medidas devueltos por la vista con la salida del ETL. El comando prepara los archivos en un directorio temporal. Tras evaluar el pronóstico, reemplaza individualmente las salidas y escribe sus huellas en `Manifiesto_Ejecucion.json`. La escritura consecutiva de archivos puede validarse contra ese manifiesto si se interrumpe una publicación.

![Proceso ETL](Diagrama_ETL.png)

## Reproducción local

Ejecutar desde `Modelo-de-Prediccion-Minera-en-el-Peru`. El segundo comando usa una carpeta nueva para comprobar las salidas.

```powershell
py -m pip install -r requirements-entrega.txt
py -m src.entrega --origen data/raw/DatosProduccionMinera2001-2025.xlsx --salida ../ENTREGA_REPRO
```

Los diagramas tienen fuentes editables en [arquitectura](Arquitectura_Analitica.mmd), [modelo](Modelo_Dimensional.mmd) y [ETL](Diagrama_ETL.mmd). La [consulta de validación](Validacion_Modelo.sql) se ejecuta sobre el SQLite generado. El archivo [reporte de calidad](../03_DATOS/Reporte_Calidad_Datos.md) registra el resultado del lote entregado.
