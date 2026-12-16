# Modelos predictivos

El proyecto original implementa naive, media móvil, SARIMA y Prophet. Para la comparación controlada se usa el mismo RandomForestRegressor en ambas condiciones: 30 árboles, profundidad máxima 8, mínimo 2 observaciones por hoja, `n_jobs=-1`, semilla 42. Versión scikit-learn 1.5.2. Las variables exactas están en `configuracion_modelos.json`.
