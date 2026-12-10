
# CLI de la entrega

`python -m src.entrega --salida RUTA` ejecuta extracción, almacén, evaluación y gráficos. Reutiliza las fases 2 a 4 originales en un directorio temporal, sin MongoDB. La preparación numérica conserva ceros y excluye ausencias semánticas. La ejecución publica artefactos validados y un manifiesto SHA-256.

La evaluación compara tres métodos en los horizontes 1 a 3. Las etiquetas para cada bosque directo alcanzan como máximo el origen. Dos particiones separan la elección por sMAPE del resultado de holdout.
