import numpy as np, pandas as pd
from scipy import stats
def analizar(pares,alpha=.05):
    norm=[]; pruebas=[]; efectos=[]; conclusiones={}
    for met in ["MAE","RMSE","MAPE","sMAPE","R2"]:
        x=pares[f"{met}_sin"].to_numpy(float); y=pares[f"{met}_con"].to_numpy(float); ok=np.isfinite(x)&np.isfinite(y); x=x[ok];y=y[ok]; d=x-y if met!="R2" else y-x; n=len(d)
        if 3<=n<=5000: sw,pn=stats.shapiro(d)
        else: sw,pn=np.nan,np.nan
        normal=bool(pn>=alpha) if np.isfinite(pn) else False; norm.append({"indicador":met,"n":n,"estadístico_shapiro":sw,"p_valor":pn,"normalidad":normal})
        if normal and np.std(d,ddof=1)>0:
            est,p=stats.ttest_rel(x,y); prueba="t pareada"; efecto=np.mean(d)/np.std(d,ddof=1); tipo="Cohen dz"
            ci=stats.t.interval(.95,n-1,loc=np.mean(d),scale=stats.sem(d))
        elif n and np.any(d!=0):
            est,p=stats.wilcoxon(d); prueba="Wilcoxon"; ranks=stats.rankdata(abs(d)); wpos=ranks[d>0].sum(); wneg=ranks[d<0].sum(); efecto=(wpos-wneg)/(n*(n+1)/2); tipo="biserial por rangos"; ci=(np.nan,np.nan)
        else: est,p,prueba,efecto,tipo,ci=0.0,1.0,"sin variación",0.0,"no aplica",(np.nan,np.nan)
        dec="rechazar H0" if p<alpha else "no rechazar H0"
        pruebas.append({"indicador":met,"n":n,"media_diferencia_favorable":np.mean(d) if n else np.nan,"mediana_diferencia_favorable":np.median(d) if n else np.nan,"desviación_estándar":np.std(d,ddof=1) if n>1 else np.nan,"prueba":prueba,"estadístico":est,"p_valor":p,"IC95_inferior":ci[0],"IC95_superior":ci[1],"decisión_H0":dec,"interpretación":"evidencia de mejora" if p<alpha and np.mean(d)>0 else "sin evidencia suficiente de mejora"})
        efectos.append({"indicador":met,"tipo_tamaño_efecto":tipo,"valor":efecto})
        conclusiones[met]={"p_valor":float(p),"decision":dec,"conclusion":pruebas[-1]["interpretación"]}
    return pd.DataFrame(norm),pd.DataFrame(pruebas),pd.DataFrame(efectos),conclusiones
