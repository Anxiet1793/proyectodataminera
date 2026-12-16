
# Registro de decisiones

| ID | Decisión | Evidencia o efecto |
|---|---|---|
| D01 | Mantener el caso sectorial y el pipeline Python existente. | Se reutilizan las fases 2, 3 y 4. El punto de entrada académico es `python -m src.entrega`. |
| D02 | Usar exclusivamente el Excel de `data/raw` como origen. | Tiene catálogo, archivo analítico y hash. CSV usado en contraste de procedencia. |
| D03 | Implementar estrella local en SQLite y entregar vistas y CSV. | Archivo autónomo, integridad declarativa y validación sin servidor externo. |
| D04 | Mantener la granularidad de código de serie por mes y conservar las unidades de origen. | La medida se agrega en conjuntos comparables. El detalle territorial y el total nacional se consultan por separado. |
| D05 | Separar faltante, cero y valor atípico. | Se excluyen ausencias semánticas de los hechos y se preservan ceros y atípicos observados. |
| D06 | Evaluar únicamente series nacionales con corte temporal y tres horizontes directos. | 11 orígenes de validación, 23 orígenes de prueba, selección por mineral previa a la prueba. |
| D07 | Usar sMAPE macro como métrica comparativa y errores absolutos por serie/unidad. | Comparación homogénea. La cobertura empírica se informa como resultado separado. |
| D08 | Usar Power BI Desktop local y entregar material de reconstrucción. | Dos páginas abiertas con datos en la aplicación y ZIP sin credenciales ni servicios. |
| D09 | Entregar Word y presentación editables, con PDF exportado localmente. | Las carátulas usan el logotipo de la pauta y los datos académicos confirmados por el grupo. |
