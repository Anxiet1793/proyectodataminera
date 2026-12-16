# Entrega metodológica de tesis

Paquete reproducible para caracterizar el dataset minero y comparar las condiciones `sin_pipeline` y `con_pipeline` mediante backtesting temporal pareado.

## Ejecución

```powershell
pip install -r requirements.txt
python ejecutar_todo.py
```

En Windows también puede usarse `EJECUTAR_TODO.bat`. La configuración está en `config/config.yaml`; el original esperado es `../data/raw/DatosProduccionMinera2001-2025.xlsx`. Se copia sin alterarlo a `datos/original`.

MAE/RMSE/sMAPE menores indican menor error; R² mayor indica mejor ajuste. MAPE excluye reales cero. Los contrastes usan α=0.05 y pares serie-ventana comparables.

Errores frecuentes: corrija la ruta si falta el dataset; instale dependencias si falta un módulo; el Excel debe contener la hoja `Mensuales`. Limitaciones: una fuente, unidades heterogéneas, cobertura desigual, tres ventanas y ausencia de variables externas. La atribución/licencia oficial debe verificarse antes de publicar.
