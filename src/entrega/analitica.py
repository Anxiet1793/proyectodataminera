"""Calcula indicadores y genera evidencias gráficas de la entrega."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.ticker import FuncFormatter

from src.entrega.datos import escribir_json

matplotlib.use("Agg")

AZUL = "#17314b"
CIAN = "#127c80"
NARANJA = "#ba502d"


def etiqueta_numero(valor: float, _pos: int) -> str:
    return f"{valor:,.0f}".replace(",", " ")


def graficos(
    nacional: pd.DataFrame,
    holdout: pd.DataFrame,
    futuro: pd.DataFrame,
    descripcion: Path,
    salida_modelos: Path,
) -> None:
    cobre = nacional.loc[nacional.mineral.eq("Cobre")].set_index("periodo").produccion
    f, ax = plt.subplots(figsize=(10, 3.7), layout="constrained")
    cobre.plot(ax=ax, color=CIAN, linewidth=1.7)
    ax.set(
        title="Producción mensual de cobre en el Perú",
        xlabel="",
        ylabel="Toneladas métricas finas",
    )
    ax.yaxis.set_major_formatter(FuncFormatter(etiqueta_numero))
    ax.grid(axis="y", color="#d7dee5", linewidth=0.55)
    f.savefig(descripcion / "Cobre_Comparacion.png", dpi=180, facecolor="white")
    plt.close(f)

    elegido = holdout.loc[holdout.mineral.eq("Cobre") & holdout.horizonte.eq(1)].copy()
    fechas = pd.to_datetime(elegido.periodo)
    previsto = futuro.loc[futuro.mineral.eq("Cobre")].copy()
    fechas_futuras = pd.to_datetime(previsto.periodo)
    f, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    ax.plot(fechas, elegido.real, color=AZUL, linewidth=2, label="Observado")
    ax.plot(fechas, elegido.prediccion, color=CIAN, linewidth=1.7, label="Pronóstico")
    ax.set(title="Evaluación de cobre a un mes", ylabel="tm.f")
    ax.legend(loc="lower right", frameon=False)
    bx.plot(
        fechas_futuras,
        previsto.prediccion,
        color=NARANJA,
        marker="o",
        label="Pronóstico",
    )
    bx.fill_between(
        fechas_futuras,
        previsto.limite_inferior,
        previsto.limite_superior,
        color=NARANJA,
        alpha=0.18,
        label="Banda empírica",
    )
    bx.set(title="Tres meses fuera del corte de la fuente")
    bx.set_xticks(fechas_futuras, fechas_futuras.dt.strftime("%Y-%m").tolist())
    bx.legend(loc="lower right", frameon=False)
    for axis in (ax, bx):
        axis.yaxis.set_major_formatter(FuncFormatter(etiqueta_numero))
        axis.grid(axis="y", color="#d7dee5", linewidth=0.55)
        axis.tick_params(axis="x", labelrotation=20)
    f.savefig(salida_modelos / "Pronostico_Cobre.png", dpi=180, facecolor="white")
    plt.close(f)

    f, ax = plt.subplots(figsize=(9, 3.4), layout="constrained")
    ax.axhline(0, color=AZUL, linewidth=0.8)
    ax.scatter(fechas, elegido.residuo, s=25, color=CIAN)
    ax.set(
        title="Residuos de cobre en evaluación a un mes",
        xlabel="Mes objetivo",
        ylabel="Observado menos pronóstico (tm.f)",
    )
    ax.yaxis.set_major_formatter(FuncFormatter(etiqueta_numero))
    ax.grid(axis="y", color="#d7dee5", linewidth=0.55)
    f.savefig(salida_modelos / "Residuos_Cobre.png", dpi=180, facecolor="white")
    plt.close(f)


def analizar(df: pd.DataFrame, salida: Path, modelos: Path) -> None:
    df = df.assign(periodo=pd.to_datetime(df.periodo)).sort_values(["serie", "periodo"])
    nacional = df.loc[df.nivel.eq("Nacional")].copy()
    nacional["anio"] = nacional.periodo.dt.year
    nacional["mes"] = nacional.periodo.dt.month
    descripcion = nacional.groupby(["serie", "mineral", "unidad"], as_index=False).agg(
        meses=("produccion", "size"),
        promedio=("produccion", "mean"),
        mediana=("produccion", "median"),
        desviacion=("produccion", "std"),
        minimo=("produccion", "min"),
        maximo=("produccion", "max"),
    )
    descripcion.to_csv(salida / "Estadisticas_Nacionales.csv", index=False)
    diagnosticos = []
    ultimos = []
    for (serie, mineral, unidad), grupo in nacional.groupby(
        ["serie", "mineral", "unidad"]
    ):
        y = grupo.set_index("periodo").produccion.asfreq("MS")
        ultimo = y.index[-1]
        actual, previo, interanual = map(float, (y.iloc[-1], y.iloc[-2], y.iloc[-13]))
        ultimos.append(
            {
                "serie": serie,
                "mineral": mineral,
                "unidad": unidad,
                "periodo": ultimo.strftime("%Y-%m"),
                "actual": actual,
                "mes_previo": previo,
                "mismo_mes_anterior": interanual,
                "var_mensual_pct": (100 * (actual / previo - 1)) if previo else None,
                "var_interanual_pct": (100 * (actual / interanual - 1))
                if interanual
                else None,
            }
        )
        diagnosticos.append(
            {
                "serie": serie,
                "mineral": mineral,
                "unidad": unidad,
                "autocorrelacion_1": y.autocorr(lag=1),
                "autocorrelacion_12": y.autocorr(lag=12),
                "pares_lag12": int((y.notna() & y.shift(12).notna()).sum()),
            }
        )
    pd.DataFrame(ultimos).to_csv(salida / "Indicadores_Ultimo_Mes.csv", index=False)
    pd.DataFrame(diagnosticos).to_csv(salida / "Autocorrelaciones.csv", index=False)
    anios = nacional.groupby(["serie", "anio"]).produccion.transform("size").eq(12)
    muestra = nacional.loc[anios].copy()
    media_anual = muestra.groupby(["serie", "anio"]).produccion.transform("mean")
    muestra["ratio_anual"] = muestra.produccion.div(media_anual.replace(0, np.nan))
    (
        muestra.groupby(["mineral", "unidad", "mes"], as_index=False)
        .ratio_anual.agg(indice_medio="mean", n="count")
        .to_csv(salida / "Perfil_Estacional.csv", index=False)
    )
    detalle = df.loc[df.nivel.eq("Departamental")]
    llaves = ["periodo", "mineral", "unidad"]
    totales = detalle.groupby(llaves, as_index=False).agg(
        suma_detalle=("produccion", "sum"), geografias=("geografia", "nunique")
    )
    brechas = nacional[[*llaves, "produccion"]].merge(
        totales, on=llaves, how="left", validate="one_to_one"
    )
    brechas["brecha"] = brechas.produccion - brechas.suma_detalle
    brechas["brecha_pct"] = 100 * brechas.brecha.div(
        brechas.produccion.replace(0, np.nan)
    )
    brechas.to_csv(salida / "Reconciliacion_Geografica.csv", index=False)
    rangos = df.groupby("serie").produccion.quantile([0.25, 0.75]).unstack()
    rangos.columns = ["q1", "q3"]
    marcados = df.join(rangos, on="serie", validate="many_to_one")
    iqr = marcados.q3 - marcados.q1
    anomalia = (iqr > 0) & (
        (marcados.produccion < marcados.q1 - 1.5 * iqr)
        | (marcados.produccion > marcados.q3 + 1.5 * iqr)
    )
    marcados.loc[anomalia].to_csv(salida / "Atipicos_Exploratorios.csv", index=False)
    cobre = next(x for x in ultimos if x["mineral"] == "Cobre")
    corte = brechas.loc[brechas.mineral.eq("Cobre")].iloc[-1]
    escribir_json(
        salida / "Resumen_Analitico.json",
        {
            "indicador_cobre": cobre,
            "cobre_departamentos_ultimo_mes": int(corte.geografias),
            "cobre_suma_detalle_ultimo_mes": float(corte.suma_detalle),
            "atipicos_iqr_exploratorios": int(anomalia.sum()),
            "brechas_absolutas_mas_5_pct": int(brechas.brecha_pct.abs().gt(5).sum()),
            "comparaciones_con_brecha_pct": int(brechas.brecha_pct.notna().sum()),
            "autocorrelacion_cobre_lag12": next(
                float(x["autocorrelacion_12"])
                for x in diagnosticos
                if x["mineral"] == "Cobre"
            ),
        },
    )
    dic_graficos = modelos / "Graficos"
    dic_graficos.mkdir()
    graficos(
        nacional,
        pd.read_csv(modelos / "Holdout_Seleccionado.csv"),
        pd.read_csv(modelos / "Predicciones.csv"),
        salida,
        dic_graficos,
    )
