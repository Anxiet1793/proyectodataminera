
# Plan de ejecución

| Fase | Alcance | Aceptación comprobable |
|---|---|---|
| 0 y 0.5 | Inspección, pauta, matriz, fuente canónica, arquitectura y gate modular. | PDF de cuatro páginas leído y aprobación modular explícita. |
| 1 | Formular el problema sectorial y asociar objetivos con decisiones. | Objetivos trazados al ETL, BI y pronóstico en el informe. |
| 2 a 4 | Reutilizar limpieza, validación y transformación. Cargar estrella SQLite. | Conteo conciliado, hash de fuente, PK compuesta, FK, prueba de integridad y exportación SQL. |
| 5 a 8 | Dashboard, diagnóstico y pronóstico comparable. | Power BI ejecutado con cifras de control. Resultados históricos reproducibles y cortes sin fuga. |
| 9 a 12 | Investigación, Word, presentación y defensa. | APA, límites de extensión, DOCX y PPTX editables, PDF, guion y banco de preguntas. |
| 13 y 14 | Verificación técnica y revisión final contra pauta. | Pruebas ejecutadas, revisión del render y ZIP por lista de inclusión. |

## Dictamen y plano modular

**APROBADO.** El usuario aprobó conservar Python y extender el proyecto con módulos de ETL, almacén, pronóstico y BI local tras la presentación del gate. El PDF no impone otro stack.

- Datos es el único módulo que abre la copia analítica original y conserva su hash.
- Almacén escribe el SQLite y exporta un contrato de lectura con claves y unidades explícitas.
- Analítica y pronóstico consumen el contrato. El pronóstico restringe sus entradas al nivel nacional y registra el origen de cada predicción.
- BI consume exportaciones. El proyecto Windows de Power BI no interviene en el entrenamiento ni en el ETL.
- El proceso se ejecuta como CLI local. No hay API, sesiones, despliegue, multitenencia ni acceso de escritura desde un cliente.
- El informe, la presentación y la defensa consumen las mismas métricas y evidencias versionadas en la entrega.
