from __future__ import annotations
import time, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor

BASE_FEATURES=["year","month","quarter","semester","indice_temporal","tendencia","mes_sin","mes_cos","mineral_codigo","departamento_codigo","unidad_codigo"]
PIPE_FEATURES=BASE_FEATURES+["rezago_1","rezago_3","rezago_6","rezago_12","promedio_movil_3","promedio_movil_6","promedio_movil_12","desviacion_movil_3","variacion_mensual","variacion_interanual"]
def ejecutar(d,condicion,config):
    e=config["experimento"]; h=e["horizonte"]; nw=e["ventanas_backtesting"]; feats=PIPE_FEATURES if condicion=="con_pipeline" else BASE_FEATURES
    preds=[]; trains=[]
    for sid,g in d.groupby("series_code",sort=False):
        g=g.sort_values("period_date").reset_index(drop=True)
        # Ambas condiciones evalúan exactamente las mismas últimas ventanas.
        for w in range(nw,0,-1):
            test_start=len(g)-w*h; test=g.iloc[test_start:test_start+h]; train=g.iloc[:test_start]
            if len(train)<e["minimo_entrenamiento"] or len(test)!=h: continue
            tr=train.dropna(subset=["value"]); te=test.dropna(subset=["value"])
            if len(tr)<e["minimo_entrenamiento"] or len(te)!=h: continue
            # Imputación exclusivamente con estadísticos del entrenamiento.
            # Mantiene los mismos periodos evaluados en ambas condiciones sin fuga.
            medianas=tr[feats].median(numeric_only=True).fillna(0)
            xtr=tr[feats].fillna(medianas); xte=te[feats].fillna(medianas)
            model=RandomForestRegressor(**e["hiperparametros"]); t=time.perf_counter(); model.fit(xtr,tr.value); dur=time.perf_counter()-t
            yp=np.maximum(0,model.predict(xte))
            trains.append({"condición":condicion,"modelo":e["modelo"],"serie":sid,"ventana":nw-w+1,"fecha_hora":pd.Timestamp.utcnow().isoformat(),"duración_segundos":dur,"observaciones_entrenamiento":len(tr),"periodo_entrenamiento_inicio":tr.period_date.min(),"periodo_entrenamiento_fin":tr.period_date.max(),"periodo_prueba_inicio":te.period_date.min(),"periodo_prueba_fin":te.period_date.max(),"estado":"OK","error":""})
            for paso,(r,y) in enumerate(zip(te.itertuples(),yp),1):
                err=float(r.value-y); pct=(err/r.value*100) if r.value!=0 else np.nan
                preds.append({"fecha":r.period_date,"mineral":r.mineral,"departamento":r.departamento,"unidad_medida":r.unidad,"serie":sid,"valor_real":r.value,"valor_predicho":y,"error":err,"error_absoluto":abs(err),"error_cuadrático":err**2,"error_porcentual":pct,"condición":condicion,"modelo":e["modelo"],"ventana":nw-w+1,"horizonte":paso,"conjunto":"prueba"})
    return pd.DataFrame(preds),pd.DataFrame(trains),feats
