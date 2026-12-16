# Inspección del proyecto

Dataset canónico: `C:\Users\Administrador\Desktop\proyectodataminera\Modelo-de-Prediccion-Minera-en-el-Peru\data\raw\DatosProduccionMinera2001-2025.xlsx`, hoja `Mensuales`, matriz 303×93; al convertirla a formato largo produce 27692 observaciones. Periodo 2001-01-01 00:00:00 a 2026-01-01 00:00:00, 301 periodos, 9 minerales y 20 categorías departamentales incluyendo Total.

Columnas analíticas identificadas: `period_date`, `year`, `month`, `value`, `mineral`, `departamento`, `unidad`, `series_code`. Fuente documentada en la hoja Metadatos del libro; este paquete no añade una atribución externa no comprobada.

El repositorio ya contiene limpieza, validación, transformación, EDA, features, naive, media móvil, SARIMA, Prophet y cargas MongoDB. Esta entrega reutiliza su interpretación del Excel y añade el experimento pareado reproducible. Dependencias: {"python": "3.12.7", "pandas": "2.2.3", "numpy": "1.26.4", "scikit_learn": "1.5.2", "scipy": "1.13.1", "matplotlib": "3.8.4", "openpyxl": "3.1.5"}.
