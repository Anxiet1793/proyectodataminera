
# Reporte de pruebas

Ejecución en Windows con Python 3.12.7 y requisitos instalados en un entorno virtual nuevo. La evaluación y las exportaciones se ejecutaron sin escribir en MongoDB. El tablero se abrió en Power BI Desktop 2.160.

| Prueba | Resultado ejecutado |
|---|---|
| Lint, formato y tipos | Ruff pasó y confirmó formato en siete archivos. Mypy pasó en seis módulos. |
| Suite unitaria e integración | Cinco pruebas pasaron. Incluyen perturbación de reales posteriores al origen en los tres horizontes, chequeo de línea estacional, sMAPE con ceros y controles SQLite de duplicados y FK. |
| Pipeline completo | Ejecuciones en entorno limpio, con 10 reglas ETL en PASS. Una segunda ejecución aislada reprodujo el manifiesto de 26 hashes exactamente. |
| Datos y origen | SHA-256 del Excel reconciliado. Coincidencia del catálogo de 92 códigos y de 19 puntos de control contra la API oficial de BCRPData. |
| SQLite | `integrity_check=ok`, cero FK huérfanas, 27.510 hechos y valores conciliados uno a uno. Uso del índice de mineral y periodo comprobado con `EXPLAIN QUERY PLAN`. |
| Indicadores | Control independiente de cobre nacional enero de 2026, 226.255,888694 tm.f, +3,007682 % interanual y −11,841541 % mensual. Enero de 2026 tuvo 16 departamentos comparables para ese mineral. |
| Revisión de desempeño | Recalculación independiente de sMAPE macro, 621 casos por método, cohorte idéntica entre candidatos, disyunción de fechas de validación y holdout, cobertura de banda y 27 predicciones de corte comprobadas. |
| Power BI | Validación del formato PBIR. Reapertura del PBIX final con datos importados sin refresco. Producción y ranking renderizados. Se probaron dos filtros combinados y el cambio de horizonte y mineral. |
| Documentación | Inspección visual de 12 páginas y 15 diapositivas exportadas. Confirmación de fuentes Calibri en el PDF y propiedades de formato en OOXML. Se verificaron las carátulas actualizadas y el conteo provisional. El render de las demás páginas y diapositivas coincide con la versión anterior. |
| Paquete | Lista de inclusión y chequeo de integridad ZIP, exclusión del archivo homónimo no analítico, ausencia de archivos de credenciales y escaneo de patrones comunes en fuentes de texto. Desde una extracción se ejecutaron las cinco pruebas y el pipeline, reproduciendo los 26 hashes. |

La primera ejecución del CLI publicó los conjuntos válidos y falló al cerrar un directorio temporal de Windows porque los manejadores heredados mantenían los logs abiertos. El ejecutor cierra sus manejadores al terminar cada etapa. Se observó limpieza correcta en los siguientes recorridos.

Se excluyeron de esta validación el servicio MongoDB, la actualización con un nuevo archivo del proveedor, la medición de impacto organizacional y el envío al campus. El informe registra como provisional el total de palabras por no disponer del contador nativo de Microsoft Word.

## Reproducción local

Después de extraer el ZIP, ejecutar desde la carpeta `CODIGO` con Python 3.12 en Windows.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-entrega.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -B -m src.entrega --salida ..\REPRODUCCION
```

Comparar `REPRODUCCION/Manifiesto_Ejecucion.json` con `ENTREGA_FINAL/Manifiesto_Ejecucion.json`. La salida de prueba se guarda en una carpeta independiente.
