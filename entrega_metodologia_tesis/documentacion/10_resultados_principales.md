# Resultados principales

Calidad antes: 99.343% válidos; después: 100.000%.

| métrica   |   valor_sin_pipeline |   valor_con_pipeline |   diferencia_absoluta |   diferencia_porcentual |       mejora | interpretación   |
|:----------|---------------------:|---------------------:|----------------------:|------------------------:|-------------:|:-----------------|
| MAE       |           28286.3    |           24781.4    |          -3504.91     |               -12.3909  |  3504.91     | mejora           |
| RMSE      |           31578.3    |           27168.1    |          -4410.24     |               -13.966   |  4410.24     | mejora           |
| MAPE      |              58.6828 |             115.129  |             56.4467   |                96.1895  |   -56.4467   | empeora          |
| sMAPE     |              24.4741 |              23.9233 |             -0.550807 |                -2.25057 |     0.550807 | mejora           |
| R2        |            -120.623  |           -1534.23   |          -1413.6      |             -1171.91    | -1413.6      | empeora          |

## Inferencia

| indicador   |    p_valor | decisión_H0   | interpretación                     |
|:------------|-----------:|:--------------|:-----------------------------------|
| MAE         | 0.0142161  | rechazar H0   | evidencia de mejora                |
| RMSE        | 0.00548571 | rechazar H0   | evidencia de mejora                |
| MAPE        | 0.0068745  | rechazar H0   | sin evidencia suficiente de mejora |
| sMAPE       | 0.0213926  | rechazar H0   | evidencia de mejora                |
| R2          | 0.00269678 | rechazar H0   | sin evidencia suficiente de mejora |
