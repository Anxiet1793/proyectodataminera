# Separación entre preparación base y pipeline

El archivo procesado constituye la base analítica mínima común. Su elaboración fue necesaria debido a que el archivo original no presenta una estructura directamente utilizable por los modelos predictivos. A partir de esta base común se construyeron dos escenarios: un proceso predictivo básico sin ingeniería avanzada y el pipeline predictivo propuesto con etapas adicionales de preparación, ingeniería de características, entrenamiento y evaluación.

| transformación                                         | tipo                | justificación                       | escenario              |
|:-------------------------------------------------------|:--------------------|:------------------------------------|:-----------------------|
| Excel ancho a largo, fechas y numérico                 | preparación base    | indispensable para modelar          | ambos                  |
| exclusión de objetivo ausente                          | preparación base    | imposible calcular pérdida          | ambos                  |
| calendario e índice temporal                           | predictor básico    | proceso tradicional mínimo          | ambos                  |
| rezagos, rolling, variaciones y estacionalidad cíclica | pipeline predictivo | intervención de ingeniería avanzada | solo con pipeline      |
| backtesting, métricas y trazabilidad automática        | pipeline predictivo | automatización reproducible         | evaluación sistemática |
