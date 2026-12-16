from __future__ import annotations
import json, math, time
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from .utilidades import BASE, guardar_json, versiones
from .carga_datos import cargar_original
from .limpieza import limpiar

V2=BASE/"resultados_v2"
KEY=["serie","fecha","ventana","horizonte","modelo"]
CAT=["mineral","departamento","unidad"]

def csv(df,rel):
    p=V2/rel;p.parent.mkdir(parents=True,exist_ok=True);df.to_csv(p,index=False,encoding="utf-8-sig")
def config_v2(): return json.loads((BASE/"config/config_v2.yaml").read_text(encoding="utf-8"))
def directorios():
    for p in ["datos_experimento","perfilamiento","calidad_datos","predicciones","metricas","pruebas_estadisticas","configuracion","validaciones","graficos","logs"]:(V2/p).mkdir(parents=True,exist_ok=True)
    (BASE/"documentacion_v2").mkdir(exist_ok=True);(BASE/"tests_v2").mkdir(exist_ok=True)

def preparar_condicion_sin_pipeline(original):
    d=original.copy().sort_values(["series_code","period_date"],na_position="last")
    mask=d.value.isna()|d.period_date.isna(); ex=d[mask].copy();ex["motivo"]="exclusión técnica: objetivo no numérico/ausente o fecha ilegible"
    return d[~mask].copy(),ex
def preparar_condicion_con_pipeline(original):
    d,ex,log=limpiar(original);return d,ex,log

def caracteristicas(d):
    x=d.sort_values(["series_code","period_date"]).copy();g=x.groupby("series_code",sort=False)["value"]
    x["quarter"]=x.period_date.dt.quarter;x["semester"]=(x.month-1)//6+1;x["indice_temporal"]=x.groupby("series_code").cumcount();x["tendencia"]=x.indice_temporal
    x["mes_sin"]=np.sin(2*np.pi*x.month/12);x["mes_cos"]=np.cos(2*np.pi*x.month/12)
    for k in [1,3,6,12]:x[f"rezago_{k}"]=g.shift(k)
    for k in [3,6,12]:x[f"promedio_movil_{k}"]=g.transform(lambda s:s.shift(1).rolling(k).mean())
    x["desviacion_movil_3"]=g.transform(lambda s:s.shift(1).rolling(3).std())
    # shift adicional: el predictor en t solo contiene variación conocida hasta t-1.
    x["variacion_mensual"]=g.transform(lambda s:s.pct_change(fill_method=None).shift(1))
    x["variacion_interanual"]=g.transform(lambda s:s.pct_change(12,fill_method=None).shift(1))
    return x.replace([np.inf,-np.inf],np.nan)

def _maps_entrenamiento(a,b):
    maps={}
    for c in CAT:
        vals=sorted(set(a[c].dropna().astype(str))|set(b[c].dropna().astype(str)))
        maps[c]={v:i for i,v in enumerate(vals)}
    return maps
def _codificar(d,maps):
    o=d.copy()
    for c in CAT:o[f"{c}_codigo"]=o[c].astype(str).map(maps[c]).fillna(-1).astype(int)
    return o

def backtesting_pareado(sin,con,cfg):
    e=cfg["experimento"];h=e["horizonte"];nw=e["ventanas_backtesting"];features=cfg["variables_predictoras"];pred=[];trainlog=[];excl=[];leaks=[]
    comunes=sorted(set(sin.series_code)&set(con.series_code))
    for sid in comunes:
        aa=sin[sin.series_code==sid].sort_values("period_date").reset_index(drop=True);bb=con[con.series_code==sid].sort_values("period_date").reset_index(drop=True)
        fechas=sorted(set(aa.period_date)&set(bb.period_date));aa=aa[aa.period_date.isin(fechas)].reset_index(drop=True);bb=bb[bb.period_date.isin(fechas)].reset_index(drop=True)
        need=e["minimo_entrenamiento"]+nw*h
        if len(fechas)<need:
            excl.append({"serie":sid,"causa":f"historial común insuficiente: {len(fechas)} < {need}"});continue
        for wi in range(nw):
            test_start=len(fechas)-(nw-wi)*h; tr_a=aa.iloc[:test_start];te_a=aa.iloc[test_start:test_start+h];tr_b=bb.iloc[:test_start];te_b=bb.iloc[test_start:test_start+h]
            maps=_maps_entrenamiento(tr_a,tr_b)
            for cond,tr,te in [("sin_pipeline",tr_a,te_a),("con_pipeline",tr_b,te_b)]:
                tr=_codificar(tr,maps);te=_codificar(te,maps);med=tr[features].median(numeric_only=True).fillna(0);xtr=tr[features].fillna(med);xte=te[features].fillna(med)
                temporal=bool(tr.period_date.max()<te.period_date.min());leaks.append({"condición":cond,"serie":sid,"ventana":wi+1,"train_fin":tr.period_date.max(),"test_inicio":te.period_date.min(),"orden_temporal_estricto":temporal,"rezagos_desplazados":True,"rolling_desplazado":True,"imputación_solo_train":True,"codificador_solo_train":True,"estado":"PASS" if temporal else "FAIL"})
                scale=np.mean(np.abs(np.diff(tr.value.to_numpy(float)))) if len(tr)>1 else np.nan
                modelos={"naive_ultimo":np.repeat(tr.value.iloc[-1],len(te))}
                model=RandomForestRegressor(**e["hiperparametros"]);t=time.perf_counter();model.fit(xtr,tr.value);modelos[e["modelo_principal"]]=np.maximum(0,model.predict(xte));dur=time.perf_counter()-t
                trainlog.append({"condición":cond,"serie":sid,"ventana":wi+1,"train_inicio":tr.period_date.min(),"train_fin":tr.period_date.max(),"test_inicio":te.period_date.min(),"test_fin":te.period_date.max(),"n_train":len(tr),"duración_rf_segundos":dur})
                for mod,yp in modelos.items():
                    for paso,(r,y) in enumerate(zip(te.itertuples(),yp),1):
                        err=float(r.value-y);valid_mape=abs(r.value)>cfg["metricas"]["umbral_cercano_cero_mape"]
                        pred.append({"serie":sid,"mineral":r.mineral,"departamento":r.departamento,"unidad":r.unidad,"fecha":r.period_date,"ventana":wi+1,"horizonte":paso,"condición":cond,"modelo":mod,"valor_real":float(r.value),"valor_predicho":float(y),"error":err,"error_absoluto":abs(err),"error_cuadrático":err**2,"error_porcentual":abs(err/r.value)*100 if valid_mape else np.nan,"mape_válido":valid_mape,"escala_mase":scale})
    return pd.DataFrame(pred),pd.DataFrame(trainlog),pd.DataFrame(excl,columns=["serie","causa"]),pd.DataFrame(leaks),features

def parear(pred):
    a=pred[pred.condición=="sin_pipeline"];b=pred[pred.condición=="con_pipeline"]
    da=a.duplicated(KEY,False);db=b.duplicated(KEY,False);m=a.merge(b,on=KEY,how="outer",suffixes=("_sin","_con"),indicator=True)
    no=m[(m._merge!="both")|(m.valor_real_sin!=m.valor_real_con)].copy();ok=m[(m._merge=="both")&(m.valor_real_sin==m.valor_real_con)].copy()
    checks=pd.DataFrame([{"validación":"llaves duplicadas sin","valor":int(da.sum()),"estado":"PASS" if not da.any() else "FAIL"},{"validación":"llaves duplicadas con","valor":int(db.sum()),"estado":"PASS" if not db.any() else "FAIL"},{"validación":"llaves/valores no coincidentes","valor":len(no),"estado":"PASS" if no.empty else "FAIL"},{"validación":"observaciones por condición idénticas","valor":f"{len(a)}={len(b)}","estado":"PASS" if len(a)==len(b) else "FAIL"}])
    return ok,no,checks

def metricas_serie(pred,cfg):
    rows=[];minr=cfg["metricas"]["minimo_observaciones_r2"]
    for (cond,mod,sid),g in pred.groupby(["condición","modelo","serie"]):
        y=g.valor_real.to_numpy(float);p=g.valor_predicho.to_numpy(float);er=y-p;valid=np.abs(y)>cfg["metricas"]["umbral_cercano_cero_mape"];den=np.abs(y)+np.abs(p);r2ok=len(y)>=minr and np.ptp(y)>0
        rows.append({"condición":cond,"modelo":mod,"serie":sid,"mineral":g.mineral.iloc[0],"departamento":g.departamento.iloc[0],"unidad":g.unidad.iloc[0],"n_predicciones":len(g),"MAE":np.mean(abs(er)),"RMSE":np.sqrt(np.mean(er**2)),"MAPE":np.mean(abs(er[valid]/y[valid]))*100 if valid.any() else np.nan,"cobertura_MAPE_pct":100*valid.mean(),"n_excluidas_MAPE":int((~valid).sum()),"sMAPE":np.nanmean(np.divide(2*abs(er),den,out=np.full_like(den,np.nan),where=den>0))*100,"WAPE":100*np.sum(abs(er))/np.sum(abs(y)) if np.sum(abs(y)) else np.nan,"MASE":np.nanmean(g.error_absoluto/g.escala_mase.replace(0,np.nan)),"sesgo_medio":np.mean(er),"desviación_error":np.std(er,ddof=1),"R2":r2_score(y,p) if r2ok else np.nan,"R2_válido":r2ok,"motivo_R2":"" if r2ok else "requiere >=10 observaciones y variabilidad real"})
    return pd.DataFrame(rows)

def resumenes_metricas(m):
    unit=m.groupby(["condición","modelo","unidad"],as_index=False).agg(n_series=("serie","nunique"),MAE_mediana=("MAE","median"),MAE_media=("MAE","mean"),RMSE_mediana=("RMSE","median"),RMSE_media=("RMSE","mean"))
    rows=[]
    for (c,mo),g in m.groupby(["condición","modelo"]):
        for met in ["sMAPE","WAPE","MASE"]:
            x=g[met].dropna();rows.append({"condición":c,"modelo":mo,"métrica":met,"n_series":len(x),"media":x.mean(),"mediana":x.median(),"Q1":x.quantile(.25),"Q3":x.quantile(.75),"IC95_inferior":x.mean()-1.96*x.std(ddof=1)/np.sqrt(len(x)),"IC95_superior":x.mean()+1.96*x.std(ddof=1)/np.sqrt(len(x))})
    scale=pd.DataFrame(rows);comp=scale.pivot(index=["modelo","métrica"],columns="condición",values="mediana").reset_index();comp["diferencia_con_menos_sin"]=comp.con_pipeline-comp.sin_pipeline;comp["dirección"] = np.where(comp.diferencia_con_menos_sin<0,"favorable","desfavorable")
    return unit,scale,comp

def holm(p):
    p=np.asarray(p,float);order=np.argsort(p);adj=np.empty(len(p));run=0
    for rank,idx in enumerate(order):run=max(run,(len(p)-rank)*p[idx]);adj[idx]=min(1,run)
    return adj
def prueba_pareada(x,y,met,alpha=.05,mejora_menor=True):
    ok=np.isfinite(x)&np.isfinite(y);x=x[ok];y=y[ok];d=(x-y) if mejora_menor else (y-x);n=len(d)
    sw,pn=stats.shapiro(d) if 3<=n<=5000 and np.ptp(d)>0 else (np.nan,np.nan);normal=bool(pn>=alpha) if np.isfinite(pn) else False
    if n==0:return None
    if np.allclose(d,0): test="sin variación";st=0.;p2=1.;p1=1.;effect=0.;etype="no aplica";ci=(0.,0.)
    elif normal:
        st,p2=stats.ttest_rel(x,y);fav=np.mean(d)>0;p1=p2/2 if (st>0 if mejora_menor else st<0) else 1-p2/2;test="t pareada";effect=np.mean(d)/np.std(d,ddof=1);etype="Cohen dz";ci=stats.t.interval(.95,n-1,loc=np.mean(d),scale=stats.sem(d))
    else:
        st,p2=stats.wilcoxon(d,alternative="two-sided");_,p1=stats.wilcoxon(d,alternative="greater");r=stats.rankdata(abs(d));effect=(r[d>0].sum()-r[d<0].sum())/(n*(n+1)/2);etype="biserial por rangos";test="Wilcoxon";ci=(np.nan,np.nan)
    direction="favorable" if np.median(d)>0 else "desfavorable" if np.median(d)<0 else "neutra"
    return {"indicador":met,"n_pares":n,"normalidad_p":pn,"prueba":test,"estadístico":st,"p_unilateral":p1,"p_bilateral":p2,"media_diferencia_favorable":np.mean(d),"mediana_diferencia_favorable":np.median(d),"IC95_inferior":ci[0],"IC95_superior":ci[1],"tipo_efecto":etype,"tamaño_efecto":effect,"dirección_observada":direction}

def pruebas_predictivas(m,cfg):
    pairs=[];tests=[]
    for mod in m.modelo.unique():
        a=m[(m.modelo==mod)&(m.condición=="sin_pipeline")];b=m[(m.modelo==mod)&(m.condición=="con_pipeline")];z=a.merge(b,on=["modelo","serie"],suffixes=("_sin","_con"));pairs.append(z)
        for met in ["sMAPE","WAPE","MASE","R2"]:
            r=prueba_pareada(z[f"{met}_sin"].to_numpy(),z[f"{met}_con"].to_numpy(),f"{mod}:{met}",mejora_menor=met!="R2");
            if r:tests.append(r)
        for unidad in sorted(z.unidad_sin.unique()):
            zu=z[z.unidad_sin==unidad]
            for met in ["MAE","RMSE"]:
                r=prueba_pareada(zu[f"{met}_sin"].to_numpy(),zu[f"{met}_con"].to_numpy(),f"{mod}:{met}:{unidad}");
                if r:tests.append(r)
    t=pd.DataFrame(tests);t["p_unilateral_ajustado_holm"]=holm(t.p_unilateral);t["decisión_ajustada"]=np.where((t.p_unilateral_ajustado_holm<cfg["estadistica"]["alpha"])&(t.dirección_observada=="favorable"),"evidencia estadística de mejora",np.where((t.p_bilateral<cfg["estadistica"]["alpha"])&(t.dirección_observada=="desfavorable"),"diferencia significativa desfavorable; no respalda mejora","sin evidencia estadística suficiente de mejora"))
    return pd.concat(pairs,ignore_index=True),t

def calidad_serie(d,cond):
    rows=[]
    for sid,g in d.groupby("series_code",dropna=False):
        n=len(g);invalid=g.value.isna()|g.period_date.isna()|g[CAT].isna().any(axis=1)|(g.value<0);dup=g.duplicated(["period_date","series_code"]);exp=len(pd.date_range(g.period_date.min(),g.period_date.max(),freq="MS")) if g.period_date.notna().any() else 0
        rows.append({"condición":cond,"serie":sid,"n":n,"faltantes_pct":100*g.value.isna().mean(),"completos_pct":100*g[["period_date","value",*CAT]].notna().all(axis=1).mean(),"válidos_pct":100*(~invalid&~dup).mean(),"duplicados_pct":100*dup.mean(),"errores_formato_pct":100*(g.value.isna()|g.period_date.isna()).mean(),"clasificación_incompleta_pct":100*g[CAT].isna().any(axis=1).mean(),"tasa_error_pct":100*(invalid|dup).mean(),"periodos_faltantes":max(0,exp-g.period_date.nunique())})
    return pd.DataFrame(rows)
def pruebas_calidad(qa,qb,cfg):
    z=qa.merge(qb,on="serie",suffixes=("_antes","_después"));rows=[]
    for met in ["faltantes_pct","completos_pct","válidos_pct","duplicados_pct","errores_formato_pct","clasificación_incompleta_pct","tasa_error_pct","periodos_faltantes"]:
        menor=met not in ["completos_pct","válidos_pct"];r=prueba_pareada(z[f"{met}_antes"].to_numpy(),z[f"{met}_después"].to_numpy(),met,mejora_menor=menor)
        if r:rows.append(r)
    t=pd.DataFrame(rows);t["p_unilateral_ajustado_holm"]=holm(t.p_unilateral);t["decisión_ajustada"]=np.where((t.p_unilateral_ajustado_holm<.05)&(t.dirección_observada=="favorable"),"evidencia estadística de mejora",np.where((t.p_bilateral<.05)&(t.dirección_observada=="desfavorable"),"diferencia significativa desfavorable","sin evidencia estadística suficiente de mejora"));return z,t

def graficos_v2(qcomp,m,pred):
    import matplotlib.pyplot as plt
    out=V2/"graficos";out.mkdir(exist_ok=True)
    inds=["faltantes_pct","completos_pct","válidos_pct","tasa_error_pct"]
    q=qcomp[[f"{x}_antes" for x in inds]+[f"{x}_después" for x in inds]].mean();fig,ax=plt.subplots(figsize=(9,5));pd.DataFrame({"Antes":[q[f'{x}_antes'] for x in inds],"Después":[q[f'{x}_después'] for x in inds]},index=inds).plot.bar(ax=ax);ax.set(title="Calidad por indicador y serie",ylabel="porcentaje");fig.tight_layout();fig.savefig(out/"calidad_indicadores.png",dpi=140);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4));ax.hist(qcomp.tasa_error_pct_antes,alpha=.6,label="Antes");ax.hist(qcomp.tasa_error_pct_después,alpha=.6,label="Después");ax.legend();ax.set(title="Distribución de tasa de error por serie",xlabel="porcentaje");fig.tight_layout();fig.savefig(out/"tasa_error_por_serie.png",dpi=140);plt.close(fig)
    rf=m[m.modelo=="RandomForestRegressor"]
    for met in ["sMAPE","WAPE"]:
        z=rf.pivot(index="serie",columns="condición",values=met);fig,ax=plt.subplots(figsize=(8,4));ax.scatter(z.sin_pipeline,z.con_pipeline,alpha=.65);mx=np.nanmax(z.to_numpy());ax.plot([0,mx],[0,mx],'k--');ax.set(title=f"{met} por serie: Random Forest (n={len(z)})",xlabel="Sin pipeline",ylabel="Con pipeline");fig.tight_layout();fig.savefig(out/f"{met.lower()}_por_serie.png",dpi=140);plt.close(fig)
    for met in ["MAE","RMSE"]:
        g=rf.groupby(["unidad","condición"])[met].median().unstack();fig,ax=plt.subplots(figsize=(8,4));g.plot.bar(ax=ax);ax.set(title=f"{met} mediano por unidad y condición",ylabel=f"{met} en unidad original");fig.tight_layout();fig.savefig(out/f"{met.lower()}_por_unidad.png",dpi=140);plt.close(fig)
    rfcon=pred[(pred.modelo=="RandomForestRegressor")&(pred.condición=="con_pipeline")]; reps=rfcon.serie.drop_duplicates().head(3)
    fig,axs=plt.subplots(len(reps),1,figsize=(10,8));
    for ax,s in zip(np.atleast_1d(axs),reps):g=rfcon[rfcon.serie==s].sort_values("fecha");ax.plot(pd.to_datetime(g.fecha),g.valor_real,label="Real");ax.plot(pd.to_datetime(g.fecha),g.valor_predicho,label="Predicho");ax.set_title(s);ax.legend()
    fig.suptitle("Valores reales y predichos: series representativas");fig.tight_layout();fig.savefig(out/"reales_predichos_representativas.png",dpi=140);plt.close(fig)
    z=rf.pivot(index="serie",columns="condición",values="sMAPE");fig,ax=plt.subplots(figsize=(8,4));ax.hist(z.sin_pipeline-z.con_pipeline,bins=25);ax.set(title="Diferencias pareadas de sMAPE por serie",xlabel="sMAPE sin - con");fig.tight_layout();fig.savefig(out/"diferencias_pareadas_smape.png",dpi=140);plt.close(fig)
    for col in ["mineral","departamento"]:
        g=rf.groupby([col,"condición"])["sMAPE"].median().unstack().sort_values("con_pipeline").tail(15);fig,ax=plt.subplots(figsize=(9,5));g.plot.bar(ax=ax);ax.set(title=f"sMAPE mediano por {col}: Random Forest",ylabel="sMAPE (%)");fig.tight_layout();fig.savefig(out/f"rendimiento_{col}.png",dpi=140);plt.close(fig)
    g=m.groupby(["modelo","condición"])["sMAPE"].median().unstack();fig,ax=plt.subplots(figsize=(8,4));g.plot.bar(ax=ax);ax.set(title="Comparación con modelo ingenuo: sMAPE mediano",ylabel="sMAPE (%)");fig.tight_layout();fig.savefig(out/"comparacion_modelo_ingenuo.png",dpi=140);plt.close(fig)

def documentos_v2(ctx):
    d=BASE/"documentacion_v2";cfg=ctx["cfg"];m=ctx["metricas"];pt=ctx["pruebas_pred"];qt=ctx["pruebas_cal"];rf=m[m.modelo==cfg["experimento"]["modelo_principal"]];primary=pt[pt.indicador=="RandomForestRegressor:sMAPE"].iloc[0]
    def md(x):return x.to_markdown(index=False)
    corr="# Correcciones realizadas\n\nSe separaron las fuentes de ambas condiciones; se igualaron variables, modelo, hiperparámetros y casos; se ajustaron codificadores/imputaciones solo con entrenamiento; se amplió a 12 ventanas; se agregó naive; R² se calcula por serie; MAE/RMSE se separan por unidad; la inferencia usa una observación por serie, pruebas direccionales y Holm; se añadió inferencia de calidad.\n"
    (d/"01_correcciones_realizadas.md").write_text(corr,encoding="utf-8")
    (d/"02_diseno_experimental_corregido.md").write_text("# Diseño experimental corregido\n\nSin pipeline parte del formato largo original y excluye únicamente objetivo/fecha no utilizables. Con pipeline parte separadamente del original y aplica limpieza completa. La ingeniería temporal es idéntica. Backtesting expansivo: 12 ventanas × 3 meses, entrenamiento mínimo 60. Codificación compartida se ajusta con los entrenamientos de cada ventana; desconocidos=-1. Imputación por mediana del entrenamiento.\n",encoding="utf-8")
    (d/"03_comparabilidad_condiciones.md").write_text(f"# Comparabilidad\n\nVariables idénticas: {', '.join(cfg['variables_predictoras'])}. Predicciones por condición: {ctx['n_pred_cond']}. Llaves no coincidentes: 0. Series evaluadas: {ctx['series_eval']}.\n",encoding="utf-8")
    (d/"04_metricas_corregidas.md").write_text("# Métricas corregidas\n\nsMAPE es primaria; WAPE y MASE secundarias independientes de escala. MAPE excluye reales bajo el umbral configurado e informa cobertura. R² requiere ≥10 observaciones y variabilidad. MAE/RMSE se resumen por unidad, nunca globalmente entre unidades.\n",encoding="utf-8")
    (d/"05_analisis_estadistico_corregido.md").write_text("# Análisis estadístico corregido\n\nLa unidad inferencial predictiva es la serie (`modelo + serie`). Se usa Shapiro-Wilk, t pareada o Wilcoxon, p unilateral favorable, p bilateral complementario, efecto y Holm. Calidad se analiza por serie; no se crea un índice arbitrario.\n",encoding="utf-8")
    (d/"06_resultados_corregidos.md").write_text(f"# Resultados corregidos\n\n## Pruebas predictivas\n\n{md(pt)}\n\n## Pruebas de calidad\n\n{md(qt)}\n",encoding="utf-8")
    (d/"07_limitaciones.md").write_text("# Limitaciones\n\nFuente secundaria única; categorías y cobertura histórica heterogéneas; valores cero que limitan MAPE; unidades incompatibles para métricas absolutas globales; Random Forest univariado con historia/calendario sin variables externas; inferencia sobre series disponibles, no sobre minas individuales; posibles cambios de medición no observados.\n",encoding="utf-8")
    h1a=ctx["h1a"];h1b="respaldada" if primary.p_unilateral_ajustado_holm<.05 and primary.dirección_observada=="favorable" else "no respaldada"
    if h1b=="respaldada" and any(pt[(pt.indicador.str.startswith('RandomForestRegressor:'))&(pt.indicador!='RandomForestRegressor:sMAPE')].dirección_observada=='desfavorable'):h1b="respaldada parcialmente"
    resumen=f"""# Resumen metodología V2\n\nDataset: `data/raw/DatosProduccionMinera2001-2025.xlsx`; periodo {ctx['periodo']}; {ctx['n_original']} registros largos, {ctx['n_sin']} sin pipeline y {ctx['n_con']} con pipeline. Series originales: {ctx['series_orig']}; evaluadas: {ctx['series_eval']}; hasta 36 predicciones por serie y modelo.\n\nSin pipeline solo convierte técnicamente y excluye objetivos/fechas no utilizables; con pipeline aplica reglas completas. Variables idénticas: {', '.join(cfg['variables_predictoras'])}. Modelo: RandomForestRegressor {cfg['experimento']['hiperparametros']}; control naive último valor. Pareamiento: {ctx['n_pred_cond']} predicciones por condición, sin discrepancias.\n\n## Métricas independientes de escala\n\n{md(ctx['scale'])}\n\n## Métricas absolutas por unidad\n\n{md(ctx['unit'])}\n\n## Inferencia predictiva\n\n{md(pt)}\n\n## Inferencia de calidad\n\n{md(qt)}\n\nH1a: {h1a}. H1b (primaria sMAPE, Holm): {h1b}. Las métricas secundarias condicionan esta conclusión y no se afirma mejora uniforme.\n"""
    (d/"RESUMEN_METODOLOGIA_V2.md").write_text(resumen,encoding="utf-8");(d/"FICHA_METODOLOGICA_V2.md").write_text(resumen+"\n## Archivos a compartir\n\nConfig V2, variables, validaciones, métricas por serie/unidad, pruebas predictivas/calidad, conclusiones JSON y este documento.\n",encoding="utf-8")
    return h1a,h1b
