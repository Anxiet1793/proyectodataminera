
# Resumen ejecutivo

El punto de partida tenía un ETL Python reproducible, modelos previos y gráficos. La entrega incorpora un almacén SQLite con estrella, un tablero Power BI, una evaluación con origen temporal y materiales de sustentación. La evaluación anterior de tres meses fue auditada. La nueva impide utilizar reales posteriores al origen, separa selección y prueba y compara errores por serie o unidad.

| Componente | Resultado verificable |
|---|---|
| Fuente | 92 series, nueve minerales, 301 meses, entre enero de 2001 y enero de 2026 |
| ETL y almacén | 27.510 hechos. 182 ausencias semánticas, cero duplicados y 3.629 ceros observados |
| BI | Tablero local con páginas de producción y pronóstico, y evidencias de ejecución |
| Cobre, enero de 2026 | 226.255,89 tm.f, +3,01 % interanual y −11,84 % mensual |
| Pronóstico | 621 pruebas por método. Selección por mineral 10,19 % sMAPE macro, último valor 10,33 %, estacional 12,26 %, Random Forest 14,81 % |
| Incertidumbre | Bandas empíricas con cobertura de 78,58 % en el holdout |
| Entrega académica | Word y PDF, diseño de arquitectura, bibliografía, PPT con notas, guion y banco de 51 preguntas |

La diferencia frente al último valor es de 0,15 puntos porcentuales y se interpreta de forma descriptiva. La utilidad demostrada es el acceso a cifras comparables y trazables. El impacto económico requiere medir su aplicación por usuarios.

El [reporte de pruebas](10_VALIDACION/Reporte_Pruebas.md) incluye los comandos de reproducción. El [plan de demostración](09_DEFENSA/Plan_Demostracion.md) prepara la defensa. Las carátulas están completas. Quedan por verificar el conteo nativo de Word, revisar el paquete y confirmar la fecha límite del campus.
