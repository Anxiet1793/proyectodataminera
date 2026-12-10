"""Compara pronósticos de origen móvil sin acceso al futuro de cada corte."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from src.entrega.datos import escribir_json

HORIZONTE = 3
CORTE_VALIDACION = pd.Period("2023-12", freq="M")
DESDE_VALIDACION = pd.Period("2021-01", freq="M")
MODELOS = ("Ingenuo último", "Ingenuo estacional", "Random Forest directo")
REGISTROS_MINIMOS = 60
PARAMETROS_RF = {
    "n_estimators": 48,
    "max_depth": 8,
    "min_samples_leaf": 3,
    "random_state": 42,
    "n_jobs": 1,
}


def caracteristicas(y: pd.Series, horizonte: int) -> pd.DataFrame:
    mes_objetivo = (y.index + horizonte).month
    angulo = 2 * np.pi * (mes_objetivo - 1) / 12
    x = {f"rezago_{i}": y.shift(i) for i in (0, 1, 2, 5, 11, 12, 23)}
    x["promedio_3"] = y.rolling(3).mean()
    x["promedio_12"] = y.rolling(12).mean()
    x["desviacion_12"] = y.rolling(12).std()
    x["mes_seno"] = pd.Series(np.sin(angulo), index=y.index)
    x["mes_coseno"] = pd.Series(np.cos(angulo), index=y.index)
    return pd.DataFrame(x, index=y.index)


def pronosticar_corte(
    y: pd.Series,
    x: pd.DataFrame,
    origen: pd.Period,
    horizonte: int,
) -> tuple[tuple[float, ...], np.ndarray, pd.Period]:
    fecha_objetivo = origen + horizonte
    y_train = y.shift(-horizonte).loc[: origen - horizonte]
    x_train = x.loc[y_train.index]
    usable = x_train.notna().all(axis=1) & y_train.notna()
    if int(usable.sum()) < REGISTROS_MINIMOS or x.loc[origen].isna().any():
        raise ValueError(f"Historial insuficiente para el origen {origen}")
    ultima_etiqueta = y_train.index[usable][-1] + horizonte
    if ultima_etiqueta > origen:
        raise ValueError("Entrenamiento posterior al origen")
    modelo = RandomForestRegressor(**PARAMETROS_RF)
    modelo.fit(x_train.loc[usable], y_train.loc[usable])
    pred_rf = float(modelo.predict(x.loc[[origen]])[0])
    predicciones = (float(y.loc[origen]), float(y.loc[fecha_objetivo - 12]), pred_rf)
    return predicciones, modelo.feature_importances_, ultima_etiqueta


def metricas(grupo: pd.DataFrame) -> dict[str, float | int]:
    reales = grupo.real.to_numpy()
    pred = grupo.prediccion.to_numpy()
    error = np.abs(reales - pred)
    denominador = np.abs(reales) + np.abs(pred)
    smape = np.divide(
        200 * error,
        denominador,
        out=np.zeros_like(error),
        where=denominador != 0,
    )
    total = np.abs(reales).sum()
    return {
        "n": len(grupo),
        "smape_pct": float(smape.mean()),
        "mae": float(error.mean()),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "wape_pct": float(100 * error.sum() / total) if total else float("nan"),
        "sesgo_pred_menos_real": float((pred - reales).mean()),
    }


def evaluar(df: pd.DataFrame, salida: Path) -> None:
    nacionales = df.loc[df.nivel.eq("Nacional")].copy()
    nacionales["periodo"] = pd.PeriodIndex(nacionales.periodo, freq="M")
    ultimo = nacionales.periodo.max()
    if ultimo < CORTE_VALIDACION + 12:
        raise ValueError("Datos insuficientes para el bloque de evaluación")
    origenes = {
        "validacion": pd.period_range(
            DESDE_VALIDACION, CORTE_VALIDACION - HORIZONTE, freq="M"
        )[::3],
        "holdout": pd.period_range(CORTE_VALIDACION, ultimo - HORIZONTE, freq="M"),
        "fuera_de_corte": (ultimo,),
    }
    detalles: dict[str, list[dict]] = {fase: [] for fase in origenes}
    importancia: list[dict] = []
    for serie, registros in nacionales.groupby("serie", sort=True):
        y = registros.set_index("periodo").produccion.sort_index()
        continuidad = pd.period_range(y.index[0], ultimo, freq="M")
        if not y.index.equals(continuidad):
            raise ValueError(
                f"La serie nacional {serie} tiene huecos o cobertura desigual"
            )
        etiqueta = {
            "serie": serie,
            "mineral": registros.mineral.iloc[0],
            "unidad": registros.unidad.iloc[0],
        }
        for h in range(1, HORIZONTE + 1):
            x = caracteristicas(y, h)
            for fase, fechas in origenes.items():
                for origen in fechas:
                    pred, pesos, ultima = pronosticar_corte(y, x, origen, h)
                    periodo = origen + h
                    real = float(y.loc[periodo]) if fase != "fuera_de_corte" else None
                    for modelo, valor in zip(MODELOS, pred, strict=True):
                        detalles[fase].append(
                            {
                                **etiqueta,
                                "origen": str(origen),
                                "periodo": periodo.start_time.strftime("%Y-%m-%d"),
                                "ultima_etiqueta_rf": str(ultima),
                                "horizonte": h,
                                "modelo": modelo,
                                "real": real,
                                "prediccion": valor,
                                "residuo": None if real is None else real - valor,
                            }
                        )
                    if fase == "fuera_de_corte":
                        importancia.extend(
                            {
                                **etiqueta,
                                "horizonte": h,
                                "variable": nombre,
                                "importancia_impureza": float(peso),
                            }
                            for nombre, peso in zip(x.columns, pesos, strict=True)
                        )
    frames = {fase: pd.DataFrame(filas) for fase, filas in detalles.items()}
    keys = ["serie", "mineral", "unidad", "modelo"]
    comparables = ["serie", "origen", "periodo", "horizonte"]
    resumen = []
    seleccion = []
    validacion = frames["validacion"]
    for serie, datos in validacion.groupby("serie"):
        error_validacion = {
            modelo: metricas(z)["smape_pct"] for modelo, z in datos.groupby("modelo")
        }
        elegido = min(MODELOS, key=error_validacion.__getitem__)
        calibracion = datos.loc[datos.modelo.eq(elegido)]
        for h, grupo in calibracion.groupby("horizonte"):
            seleccion.append(
                {
                    "serie": serie,
                    "horizonte": h,
                    "modelo": elegido,
                    "smape_validacion_pct": error_validacion[elegido],
                    "radio_empirico": float(
                        np.quantile(grupo.residuo.abs(), 0.9, method="higher")
                    ),
                    "n_calibracion": len(grupo),
                }
            )
    reglas = pd.DataFrame(seleccion)
    for fase in ("validacion", "holdout"):
        data = frames[fase]
        if not data.groupby(comparables).modelo.nunique().eq(len(MODELOS)).all():
            raise ValueError("Los modelos no comparten exactamente la misma evaluación")
        data = data.merge(
            reglas[["serie", "horizonte", "modelo"]], how="left", indicator=True
        )
        data["seleccionado"] = data.pop("_merge").eq("both")
        data.to_csv(salida / f"Predicciones_{fase.capitalize()}.csv", index=False)
        for clave, grupo in data.groupby(keys):
            resumen.append(
                dict(zip(keys, clave, strict=True)) | {"fase": fase} | metricas(grupo)
            )
    resultados = pd.DataFrame(resumen)
    resultados.to_csv(salida / "Metricas_por_serie.csv", index=False)
    holdout = frames["holdout"]
    holdout_elegido = holdout.merge(
        reglas, on=["serie", "horizonte", "modelo"], validate="many_to_one"
    )
    holdout_elegido["cubierto"] = holdout_elegido.residuo.abs().le(
        holdout_elegido.radio_empirico
    )
    holdout_elegido.to_csv(salida / "Holdout_Seleccionado.csv", index=False)
    holdout_horizonte = []
    for (modelo, h), grupo in holdout.groupby(["modelo", "horizonte"]):
        holdout_horizonte.append(
            {
                "modelo": modelo,
                "horizonte": h,
                "n": len(grupo),
                "smape_pct": metricas(grupo)["smape_pct"],
            }
        )
    pd.DataFrame(holdout_horizonte).to_csv(
        salida / "Metricas_por_horizonte.csv", index=False
    )
    reglas.to_csv(salida / "Seleccion_y_Calibracion.csv", index=False)
    fut = frames["fuera_de_corte"].merge(
        reglas, on=["serie", "horizonte", "modelo"], validate="one_to_one"
    )
    fut["limite_inferior"] = (fut.prediccion - fut.radio_empirico).clip(lower=0)
    fut["limite_superior"] = fut.prediccion + fut.radio_empirico
    fut[
        [
            "periodo",
            "serie",
            "mineral",
            "unidad",
            "horizonte",
            "modelo",
            "prediccion",
            "limite_inferior",
            "limite_superior",
        ]
    ].to_csv(salida / "Predicciones.csv", index=False)
    pd.DataFrame(importancia).to_csv(salida / "Importancia_RF.csv", index=False)
    globales = {
        modelo: float(grupo.smape_pct.mean())
        for modelo, grupo in resultados.loc[resultados.fase.eq("holdout")].groupby(
            "modelo"
        )
    }
    globales["Selección por serie"] = float(
        np.mean([metricas(z)["smape_pct"] for _, z in holdout_elegido.groupby("serie")])
    )
    escribir_json(
        salida / "Resumen_Modelos.json",
        {
            "origenes_validacion": [str(x) for x in origenes["validacion"]],
            "origenes_holdout": [str(x) for x in origenes["holdout"]],
            "objetivos_holdout": [holdout.periodo.min(), holdout.periodo.max()],
            "corte_datos": str(ultimo),
            "horizontes_meses": list(range(1, HORIZONTE + 1)),
            "n_holdout_por_modelo": int(len(holdout) / len(MODELOS)),
            "smape_holdout_macro_pct": globales,
            "cobertura_holdout_pct": float(100 * holdout_elegido.cubierto.mean()),
            "modelos_por_mineral": dict(zip(fut.mineral, fut.modelo, strict=True)),
            "parametros_random_forest": PARAMETROS_RF,
        },
    )
