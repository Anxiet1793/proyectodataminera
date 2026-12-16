# Ficha metodológica

1. Dataset: `C:\Users\Administrador\Desktop\proyectodataminera\Modelo-de-Prediccion-Minera-en-el-Peru\data\raw\DatosProduccionMinera2001-2025.xlsx`.
2. Fuente: metadatos incorporados en el Excel; no se añadió atribución no verificada.
3. Periodo: 2001-01-01 00:00:00–2026-01-01 00:00:00.
4. Registros originales largos: 27692.
5. Registros finales: 27510.
6. Columnas originales: matriz periodo + 92 códigos de serie; descripciones en segunda fila.
7. Columnas usadas: period_date, year, month, value, mineral, departamento, unidad, series_code.
8. Unidad de análisis: serie mineral-departamento-unidad.
9. Población: registros mensuales del archivo disponible.
10. Muestra: censal tras criterios de validez.
11. Inclusión: fecha, valor no negativo y clasificación completa; exclusión registrada.
12. Minerales: Cobre, Estaño, Hierro, Molibdeno, Oro, Plata, Plomo, Tungsteno, Zinc.
13. Departamentos: Ancash, Apurimac, Apurímac, Arequipa, Ayacucho, Cajamarca, Cusco, Huancavelica, Huánuco, Ica, Junín, La Libertad, Lambayeque, Lima, Madre de Dios, Moquegua, Pasco, Puno, Tacna, Total.
14. Unidades: grs.f, kg.f, tm.f.
15. Pipeline: preservación, perfilamiento, calidad inicial, limpieza, validación, transformación, features, calidad final, backtesting, métricas, estadística, gráficos, instrumentos.
16. Reglas: consultar `04_reglas_limpieza_validacion.md`.
17. Validaciones: fecha, número, no negativo, llave, clasificación y unidad.
18. Variables creadas: calendario, índice/tendencia, rezagos, móviles, variaciones y códigos.
19. Modelo: RandomForestRegressor; el proyecto además contiene naive, media móvil, SARIMA y Prophet.
20. Hiperparámetros: 30 árboles, max_depth=8, min_samples_leaf=2, random_state=42.
21. División: temporal expansiva; últimos 9 meses distribuidos en tres ventanas de horizonte 3.
22. Backtesting: rolling-origin, tres ventanas.
23. Calidad: 99.343% → 100.000% registros válidos.
24. Métricas predictivas:

| métrica   |   valor_sin_pipeline |   valor_con_pipeline |   diferencia_absoluta |   diferencia_porcentual |       mejora | interpretación   |
|:----------|---------------------:|---------------------:|----------------------:|------------------------:|-------------:|:-----------------|
| MAE       |           28286.3    |           24781.4    |          -3504.91     |               -12.3909  |  3504.91     | mejora           |
| RMSE      |           31578.3    |           27168.1    |          -4410.24     |               -13.966   |  4410.24     | mejora           |
| MAPE      |              58.6828 |             115.129  |             56.4467   |                96.1895  |   -56.4467   | empeora          |
| sMAPE     |              24.4741 |              23.9233 |             -0.550807 |                -2.25057 |     0.550807 | mejora           |
| R2        |            -120.623  |           -1534.23   |          -1413.6      |             -1171.91    | -1413.6      | empeora          |

25–28. Pruebas, p-valores, efectos y conclusiones:

| indicador   |    p_valor | decisión_H0   | interpretación                     |
|:------------|-----------:|:--------------|:-----------------------------------|
| MAE         | 0.0142161  | rechazar H0   | evidencia de mejora                |
| RMSE        | 0.00548571 | rechazar H0   | evidencia de mejora                |
| MAPE        | 0.0068745  | rechazar H0   | sin evidencia suficiente de mejora |
| sMAPE       | 0.0213926  | rechazar H0   | evidencia de mejora                |
| R2          | 0.00269678 | rechazar H0   | sin evidencia suficiente de mejora |

29. Software: {"python": "3.12.7", "pandas": "2.2.3", "numpy": "1.26.4", "scikit_learn": "1.5.2", "scipy": "1.13.1", "matplotlib": "3.8.4", "openpyxl": "3.1.5"}.
30. Limitaciones: una fuente, unidades heterogéneas, series/cobertura desigual y solo tres ventanas.
31. Compartir: este archivo, config, perfilamiento, calidad, predicciones comparadas, comparación de métricas, pruebas pareadas y tamaños de efecto.
