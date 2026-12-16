
# Evaluación de modelos

## Pregunta y diseño

La variable objetivo es la producción mensual de cada una de las nueve series nacionales. Se comparan tres métodos con información disponible hasta cada origen.

- **Ingenuo último.** Repite la última observación disponible en los tres horizontes.
- **Ingenuo estacional.** Usa el valor de doce meses antes del objetivo. Siempre cae antes del origen o en el historial disponible.
- **Random Forest directo.** Un estimador por serie y horizonte, con 48 árboles, profundidad 8, tamaño mínimo de hoja 3 y semilla 42. Sus entradas son siete rezagos relativos al origen, ventanas de longitud 3 y 12, desviación de 12 periodos y calendario cíclico del mes objetivo. Las etiquetas de entrenamiento siempre terminan en el origen o antes.

| Partición | Orígenes | Uso |
|---|---:|---|
| Validación | 11, espaciamiento trimestral de enero de 2021 a julio de 2023 | Elegir por sMAPE un método por mineral y calibrar el radio empírico por horizonte. |
| Holdout de selección | 23, diciembre de 2023 a octubre de 2025 | Evaluar con etiquetas de enero de 2024 a enero de 2026. Se puede reentrenar en el origen con datos hasta ese mes. La regla de selección permanece fija. |
| Fuera del corte | 1, enero de 2026 | Estimar febrero, marzo y abril de 2026 para el snapshot entregado. |

El holdout tiene 621 predicciones por método, nueve series por 23 orígenes por tres horizontes. sMAPE es el promedio de `200 × |real − predicción| / (|real| + |predicción|)`, con 0 si ambos términos son cero. Para el resultado macro se da el mismo peso a cada serie. MAE y RMSE están en la unidad original, y WAPE solo se define cuando la suma de absolutos reales es positiva. El sesgo en la tabla es predicción menos real. El residuo registrado es real menos predicción.

| Método | sMAPE macro de holdout |
|---|---:|
| Selección por mineral practicada en validación | 10,19 % |
| Ingenuo último | 10,33 % |
| Ingenuo estacional | 12,26 % |
| Random Forest directo para todas las series | 14,81 % |

Se eligió ingenuo último en seis series y Random Forest en Molibdeno, Plata y Zinc. La diferencia macro frente al ingenuo último es de 0,15 puntos porcentuales, sin inferencia de significancia. Los orígenes solapados y las posibles revisiones históricas limitan la generalización.

Las bandas de predicción usan el cuantil 90 empírico de `|residuo|` por serie y horizonte, con 11 residuos de validación por celda. El límite inferior se restringe a producción no negativa. La cobertura empírica de holdout fue 78,58 %. Los gráficos comprueban el caso del cobre. La importancia por impureza del Random Forest documenta qué entradas usa el modelo y no mide efectos causales. En `Predicciones_Holdout.csv` la columna `ultima_etiqueta_rf` permite comprobar cada origen, y el test de perturbación de reales posteriores verifica los tres horizontes.

Los pronósticos de febrero a abril de 2026 fueron generados desde el corte congelado de enero de 2026. Para comprobarlos con nuevas publicaciones corresponde hacer una evaluación posterior sobre una versión de datos fechada.

## Reproducción

Desde la raíz técnica, ejecutar `python -m src.entrega --salida RUTA` con los requisitos de `requirements-entrega.txt`. El código y salidas definen el conjunto de métricas y evidencia de forma reproducible.
