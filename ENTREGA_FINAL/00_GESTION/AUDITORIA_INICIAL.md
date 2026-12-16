
# Auditoría inicial

## Alcance y elementos inspeccionados

Se leyeron las cuatro páginas de la pauta oficial y el encargo complementario. El PDF se titula «Pautas de evaluación parcial» y describe el informe y la sustentación final en el cuerpo. SHA-256 del PDF: `0c4e126eb3a419e2988d2297799e7afe7f944e820cf207abbcec0094cbc3d1a2`.

El directorio exterior tiene un Git sin historial y un ZIP de respaldo. El Git del proyecto Python reside en `Modelo-de-Prediccion-Minera-en-el-Peru/`, con base `87ee25b` y cambios preexistentes en la configuración de ejemplo. Se inspeccionaron fuentes, scripts, configuración de ejecución, paquetes de metodología V1 a V3, resultados heredados y archivos originales. Los notebooks y tests de la raíz del proyecto solo contenían marcadores. Las versiones de tesis sí incluían artefactos y pruebas propias. Los archivos ZIP contienen copias heredadas y un entorno virtual. Se excluyeron del paquete final. No se hallaron revisión del docente, rúbrica separada, informe Word académico final ni reporte Power BI previo en el material entregado.

## Estado técnico inicial

| Área | Resultado de la auditoría |
|---|---|
| Problema | Seguimiento y pronóstico de series mensuales de producción de minerales en el Perú. Caso sectorial con datos agregados. |
| Fuentes | La copia canónica está en `data/raw`. El Excel homónimo de la raíz no es el dataset analítico y contiene datos personales ajenos al alcance. Se mantuvo fuera de la entrega. |
| ETL | Fases de limpieza, validación y transformación reproducidas en copia temporal. El nombre predeterminado de `main.py` es distinto del nombre del Excel disponible. |
| Flujo legado | Ejecución local completa con `--mongo-mode never --raw-file-name DatosProduccionMinera2001-2025.xlsx --skip-phase0-check`. MongoDB quedaba fuera del modo de entrega local. |
| Almacenamiento | Había esquema documental MongoDB y scripts de carga. Faltaba un almacén dimensional local verificable con claves y relaciones. |
| Visualización | Había gráficos de EDA y pronóstico. Faltaba un tablero de BI integrado con indicadores y filtros. |
| Predicción | Había modelos y comparaciones. La V3 calcula rezagos y ventanas sobre la trayectoria observada antes de predecir un bloque de tres meses, por lo que los horizontes 2 y 3 pueden usar reales posteriores a su origen. El ranking del flujo base agregaba errores absolutos de unidades diferentes y el mismo bloque intervenía en la selección. |
| Entrega académica | Había material metodológico con resultados históricos. Faltaban el informe y la sustentación ajustados al curso, la matriz oficial y un paquete autocontenido. |

El PDF no fija duración, archivo nativo de BI, fecha límite ni rúbrica separada. Sí establece la entrega de Word por el líder en el campus y la participación de todos en la sustentación.
