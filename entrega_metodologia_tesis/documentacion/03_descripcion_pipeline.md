# Descripción de la pipeline

Carga y preservación → perfilamiento → calidad inicial → limpieza trazable → validación → transformación temporal → características → backtesting rolling-origin → métricas → pruebas pareadas → gráficos e instrumentos. Las características con pipeline usan solo rezagos y ventanas desplazadas un periodo para evitar fuga. Se crean año, mes, trimestre, semestre, índice, tendencia, rezagos 1/3/6/12, medias 3/6/12, desviación móvil, variaciones mensual/interanual y códigos categóricos.
