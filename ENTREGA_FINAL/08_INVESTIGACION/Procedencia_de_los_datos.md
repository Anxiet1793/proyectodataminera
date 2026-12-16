# Procedencia de las series de producción minera

Verificación realizada el **10 de diciembre de 2026**. La hoja `Metadatos` atribuye al **Ministerio de Energía y Minas (MINEM)** la fuente primaria de las 92 series. **BCRPData**, servicio de difusión del Banco Central de Reserva del Perú, publica esos códigos y sus series mensuales. Los 92 códigos y su orden en el archivo local coincidieron con el catálogo oficial. El equipo analiza la copia local congelada. El Boletín Estadístico Minero se usa para contexto sectorial. [Catálogo de las 92 series](https://estadisticas.bcrp.gob.pe/estadisticas/series/mensuales/produccion-de-productos-mineros-segun-departamentos) · [Serie de cobre nacional](https://estadisticas.bcrp.gob.pe/estadisticas/series/mensuales/resultados/RD12951DM/html) · [Serie de zinc de Puno](https://estadisticas.bcrp.gob.pe/estadisticas/series/mensuales/resultados/RD13042DM/html) · [Boletín del MINEM](https://www.gob.pe/institucion/minem/informes-publicaciones/7779621-boletin-estadistico-minero-diciembre-2025)

## Identificación y alcance

| Insumo | Comprobación | SHA-256 |
|---|---|---|
| `data/raw/DatosProduccionMinera2001-2025.xlsx` | 277.317 bytes. Hojas `Metadatos` y `Mensuales`. | `faf1ad13af44aa8e11eb4c2e9979d863f946cc0ca5dd5b955592a627e8ae1a99` |
| `data/raw/Mensuales-20260416-212831.csv` | 311.719 bytes. Copia tabular de comprobación en Windows-1252. | `3732e7342b9d76f2e181746cfbe4b98b1d13fe63352d3a1912cec2003edacc8d` |

- **Cobertura física.** 301 meses consecutivos de enero de 2001 a enero de 2026, inclusive. El nombre del libro menciona 2025 y algunas fichas declaran diciembre de 2024 como fecha de fin. Para el alcance del archivo se cuenta el eje temporal de `Mensuales`. Cada serie puede disponer de menos observaciones.
- **Grano.** Mes por código de serie. Los 92 códigos abarcan de `RD12951DM` a `RD13042DM` e identifican combinaciones publicadas de mineral y ámbito nacional o departamental. Se conservan los códigos y las unidades reportadas.
- **Celdas.** Cada formato tiene 303 filas, incluidas dos de encabezados, y 93 columnas, incluido el periodo. Coinciden las etiquetas, códigos, periodos, indicadores textuales y las 27.692 celdas de medidas bajo tolerancia absoluta de 10⁻⁸. La mayor diferencia numérica por formato es de 10⁻⁹. El CSV es un formato alternativo del mismo insumo.
- **Fecha.** El libro registra creación y modificación el 16 de abril de 2026 a las 21:19:29 (UTC−05:00). El nombre del CSV codifica 20260416-212831. Son huellas locales. La bitácora y la URL exacta de la exportación original permanecen sin verificar.
- **Privacidad.** El libro homónimo fuera de `data/raw` contiene registros con documentos y domicilios, ajenos al análisis mensual. Se excluye de la distribución, los cruces y la evidencia del proyecto.

## Contraste con la API oficial

La verificación en línea comparó 19 celdas de cinco series con el CSV local. Los 19 valores coinciden literalmente, incluidos `n.d.`, ceros y valores decimales. Los archivos originales se conservaron. El contraste es muestral. Dado que la API publica una serie viva, los periodos consultados pueden revisarse después de esta verificación.

| Consulta | Series | Periodos | Celdas exactas |
|---|---|---|---:|
| [API BCRPData, control 1](https://estadisticas.bcrp.gob.pe/estadisticas/series/api/RD12951DM-RD13042DM/json/2001-1/2001-3) | `RD12951DM`, `RD13042DM` | Ene–mar 2001 | 6/6 |
| [API BCRPData, control 2](https://estadisticas.bcrp.gob.pe/estadisticas/series/api/RD12952DM-RD12953DM-RD12977DM/json/2010-1/2010-3) | `RD12952DM`, `RD12953DM`, `RD12977DM` | Ene–mar 2010 | 9/9 |
| [API BCRPData, control 3](https://estadisticas.bcrp.gob.pe/estadisticas/series/api/RD12951DM-RD13042DM/json/2025-12/2026-1) | `RD12951DM`, `RD13042DM` | Dic 2025–ene 2026 | 4/4 |

Una muestra se puede repetir ejecutando `Invoke-RestMethod` con cualquiera de los enlaces de la tabla y contrastando `periods.values` con las celdas de los mismos códigos y periodos en el CSV local. La evidencia de las 19 observaciones está en [Contraste_BCRP.csv](Contraste_BCRP.csv).

## Atribución para figuras, tablas y archivos de entrega

> Fuente. Elaboración propia con series mensuales de BCRPData, difundidas por el Banco Central de Reserva del Perú y atribuidas al Ministerio de Energía y Minas en el metadato de las series. Copia local con observaciones hasta enero de 2026.

El BCRP permite reproducir el contenido de su portal si se cita la fuente. [Condiciones de uso de BCRPData](https://estadisticas.bcrp.gob.pe/estadisticas/series/ayuda/condiciones-de-uso)
