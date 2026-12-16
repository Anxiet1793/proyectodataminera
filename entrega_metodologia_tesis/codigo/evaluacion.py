import numpy as np, pandas as pd
from sklearn.metrics import r2_score
def metricas(pred):
    rows=[]
    for keys,g in pred.groupby(["condición","modelo","serie","ventana"]):
        y=g.valor_real.to_numpy(); p=g.valor_predicho.to_numpy(); err=y-p; den=np.abs(y)+np.abs(p)
        rows.append({"condición":keys[0],"modelo":keys[1],"serie":keys[2],"ventana":keys[3],"MAE":np.mean(np.abs(err)),"RMSE":np.sqrt(np.mean(err**2)),"MAPE":np.mean(np.abs(err[y!=0]/y[y!=0]))*100 if np.any(y!=0) else np.nan,"sMAPE":np.mean(np.where(den>0,2*np.abs(err)/den,np.nan))*100,"R2":r2_score(y,p) if len(y)>1 else np.nan,"error_promedio":np.mean(err),"desviación_error":np.std(err,ddof=1) if len(err)>1 else 0,"sesgo_medio":np.mean(err),"n_observaciones":len(g)})
    return pd.DataFrame(rows)
def comparar(ms,mc):
    z=ms.merge(mc,on=["modelo","serie","ventana"],suffixes=("_sin","_con"))
    out=[]
    for met in ["MAE","RMSE","MAPE","sMAPE","R2"]:
        a=z[f"{met}_sin"].mean(); b=z[f"{met}_con"].mean(); dif=b-a; mejora=(a-b) if met!="R2" else (b-a)
        out.append({"métrica":met,"valor_sin_pipeline":a,"valor_con_pipeline":b,"diferencia_absoluta":dif,"diferencia_porcentual":dif/abs(a)*100 if a else np.nan,"mejora":mejora,"interpretación":("mejora" if mejora>0 else "empeora" if mejora<0 else "sin cambio")})
    return pd.DataFrame(out),z
