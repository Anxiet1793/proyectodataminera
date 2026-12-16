import numpy as np, pandas as pd
def crear(df, condicion):
    d=df.sort_values(["series_code","period_date"]).copy(); g=d.groupby("series_code",sort=False)["value"]
    d["indice_temporal"] = d.groupby("series_code").cumcount()
    d["tendencia"] = d["indice_temporal"]
    d["mes_sin"]=np.sin(2*np.pi*d.month/12); d["mes_cos"]=np.cos(2*np.pi*d.month/12)
    d["mineral_codigo"]=pd.factorize(d.mineral,sort=True)[0]; d["departamento_codigo"]=pd.factorize(d.departamento,sort=True)[0]; d["unidad_codigo"]=pd.factorize(d.unidad,sort=True)[0]
    if condicion=="con_pipeline":
        for k in [1,3,6,12]: d[f"rezago_{k}"]=g.shift(k)
        for k in [3,6,12]: d[f"promedio_movil_{k}"]=g.transform(lambda s:s.shift(1).rolling(k).mean())
        d["desviacion_movil_3"]=g.transform(lambda s:s.shift(1).rolling(3).std())
        d["variacion_mensual"]=g.pct_change(fill_method=None).shift(1)
        d["variacion_interanual"]=g.pct_change(12,fill_method=None).shift(1)
    return d.replace([np.inf,-np.inf],np.nan)
