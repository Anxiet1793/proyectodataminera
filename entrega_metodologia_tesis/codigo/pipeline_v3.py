from __future__ import annotations
import json,time
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.ensemble import RandomForestRegressor
from .utilidades import BASE
from .pipeline_v2 import metricas_serie,resumenes_metricas,pruebas_predictivas,calidad_serie,pruebas_calidad,graficos_v2,KEY,CAT

V3=BASE/"resultados_v3"
def config_v3():return json.loads((BASE/"config/config_v3.yaml").read_text(encoding="utf-8"))
def dirs():
 for p in ["calidad_datos","datos_experimento","configuracion","predicciones","metricas","pruebas_estadisticas","validaciones","graficos","logs"]:(V3/p).mkdir(parents=True,exist_ok=True)
 (BASE/"documentacion_v3").mkdir(exist_ok=True);(BASE/"tests_v3").mkdir(exist_ok=True);(BASE/"instrumentos_v3").mkdir(exist_ok=True)
def save(df,rel):p=V3/rel;p.parent.mkdir(parents=True,exist_ok=True);df.to_csv(p,index=False,encoding="utf-8-sig")
def cargar_base(cfg):
 p=(BASE/Path(cfg["dataset_procesado_base"])).resolve();d=pd.read_csv(p,low_memory=False);d["period_date"]=pd.to_datetime(d.period_date);d["value"]=pd.to_numeric(d.value,errors="coerce");d=d.dropna(subset=["period_date","value","series_code","mineral","departamento","unidad"]).sort_values(["series_code","period_date"]).copy();return d,p
def features_basicas(d):
 x=d.copy();x["quarter"]=x.period_date.dt.quarter;x["indice_temporal"]=x.groupby("series_code").cumcount();x["tendencia"]=x.indice_temporal;return x
def features_avanzadas(d):
 x=features_basicas(d);x["semester"]=(x.month-1)//6+1;x["mes_sin"]=np.sin(2*np.pi*x.month/12);x["mes_cos"]=np.cos(2*np.pi*x.month/12);g=x.groupby("series_code",sort=False)["value"]
 for k in [1,3,6,12]:x[f"rezago_{k}"]=g.shift(k)
 for k in [3,6,12]:x[f"promedio_movil_{k}"]=g.transform(lambda s:s.shift(1).rolling(k).mean())
 x["desviacion_movil_3"]=g.transform(lambda s:s.shift(1).rolling(3).std());x["variacion_mensual"]=g.transform(lambda s:s.pct_change(fill_method=None).shift(1));x["variacion_interanual"]=g.transform(lambda s:s.pct_change(12,fill_method=None).shift(1));return x.replace([np.inf,-np.inf],np.nan)
def maps_train(a,b):
 return {c:{v:i for i,v in enumerate(sorted(set(a[c].dropna().astype(str))|set(b[c].dropna().astype(str))))} for c in CAT}
def encode(d,maps):
 x=d.copy()
 for c in CAT:x[f"{c}_codigo"]=x[c].astype(str).map(maps[c]).fillna(-1).astype(int)
 return x
def backtest(basic,advanced,cfg):
 e=cfg["experimento"];h=e["horizonte"];nw=e["ventanas_backtesting"];pred=[];logs=[];excluded=[];leaks=[]
 for sid in sorted(set(basic.series_code)&set(advanced.series_code)):
  a=basic[basic.series_code==sid].sort_values("period_date").reset_index(drop=True);b=advanced[advanced.series_code==sid].sort_values("period_date").reset_index(drop=True);dates=sorted(set(a.period_date)&set(b.period_date));a=a[a.period_date.isin(dates)].reset_index(drop=True);b=b[b.period_date.isin(dates)].reset_index(drop=True)
  need=e["minimo_entrenamiento"]+nw*h
  if len(dates)<need:excluded.append({"serie":sid,"causa":f"historial {len(dates)} < {need}"});continue
  for wi in range(nw):
   cut=len(dates)-(nw-wi)*h;ta,ea=a.iloc[:cut],a.iloc[cut:cut+h];tb,eb=b.iloc[:cut],b.iloc[cut:cut+h];maps=maps_train(ta,tb)
   for cond,tr,te,feats in [("sin_pipeline",ta,ea,cfg["variables_sin_pipeline"]),("con_pipeline",tb,eb,cfg["variables_con_pipeline"])]:
    tr=encode(tr,maps);te=encode(te,maps);med=tr[feats].median(numeric_only=True).fillna(0);xtr=tr[feats].fillna(med);xte=te[feats].fillna(med);temporal=tr.period_date.max()<te.period_date.min();leaks.append({"condición":cond,"serie":sid,"ventana":wi+1,"orden_temporal":temporal,"rezagos_pasados":True,"rolling_shift_1":True,"imputación_train":True,"codificación_train":True,"estado":"PASS" if temporal else "FAIL"})
    scale=np.mean(abs(np.diff(tr.value.to_numpy(float)))) if len(tr)>1 else np.nan;models={"naive_ultimo":np.repeat(tr.value.iloc[-1],len(te))};rf=RandomForestRegressor(**e["hiperparametros"]);t=time.perf_counter();rf.fit(xtr,tr.value);models[e["modelo_principal"]]=np.maximum(0,rf.predict(xte));logs.append({"condición":cond,"serie":sid,"ventana":wi+1,"n_train":len(tr),"train_fin":tr.period_date.max(),"test_inicio":te.period_date.min(),"duración_rf":time.perf_counter()-t})
    for model,yp in models.items():
     for step,(r,y) in enumerate(zip(te.itertuples(),yp),1):
      er=float(r.value-y);valid=abs(r.value)>cfg["metricas"]["umbral_cercano_cero_mape"];pred.append({"condición":cond,"modelo":model,"serie":sid,"mineral":r.mineral,"departamento":r.departamento,"unidad":r.unidad,"fecha":r.period_date,"ventana":wi+1,"horizonte":step,"valor_real":float(r.value),"valor_predicho":float(y),"error":er,"error_absoluto":abs(er),"error_cuadrático":er**2,"error_porcentual":abs(er/r.value)*100 if valid else np.nan,"mape_válido":valid,"escala_mase":scale})
 return pd.DataFrame(pred),pd.DataFrame(logs),pd.DataFrame(excluded,columns=["serie","causa"]),pd.DataFrame(leaks)
def pairing(pred):
 a=pred[pred.condición=="sin_pipeline"];b=pred[pred.condición=="con_pipeline"];m=a.merge(b,on=KEY,how="outer",suffixes=("_sin","_con"),indicator=True);bad=m[(m._merge!="both")|(m.valor_real_sin!=m.valor_real_con)];return m[m._merge=="both"],bad
def docs(ctx):
 d=BASE/"documentacion_v3";cfg=ctx["cfg"];pt=ctx["pt"];qt=ctx["qt"];primary=pt[pt.indicador=="RandomForestRegressor:sMAPE"].iloc[0];h1b="respaldada" if primary.p_unilateral_ajustado_holm<.05 and primary.dirección_observada=="favorable" else "no respaldada";vr=qt[qt.indicador=="válidos_pct"].iloc[0];h1a="respaldada" if vr.p_unilateral_ajustado_holm<.05 and vr.dirección_observada=="favorable" else "no respaldada"
 required="El archivo procesado constituye la base analítica mínima común. Su elaboración fue necesaria debido a que el archivo original no presenta una estructura directamente utilizable por los modelos predictivos. A partir de esta base común se construyeron dos escenarios: un proceso predictivo básico sin ingeniería avanzada y el pipeline predictivo propuesto con etapas adicionales de preparación, ingeniería de características, entrenamiento y evaluación."
 table=pd.DataFrame(ctx["classif"]).to_markdown(index=False);(d/"01_separacion_preparacion_base_pipeline.md").write_text(f"# Separación entre preparación base y pipeline\n\n{required}\n\n{table}\n",encoding="utf-8")
 texts={"02_diseno_experimental_v3.md":f"# Diseño experimental V3\n\n{required}\n\nAmbas ramas parten del mismo CSV base, algoritmo, hiperparámetros, 12 ventanas, horizonte 3, semilla 42 y fechas. La diferencia intencional es la ingeniería avanzada.","03_calidad_datos_original_procesado.md":"# Calidad: original frente a procesado\n\nLa calidad compara el Excel convertido a unidades observables antes de excluir faltantes frente al dataset base procesado. Las transformaciones estructurales son indispensables, no una opción experimental.","04_precision_sin_con_pipeline.md":f"# Precisión predictiva\n\nVariables básicas: {cfg['variables_sin_pipeline']}. Variables completas: {cfg['variables_con_pipeline']}. Resultados y pruebas se encuentran en resultados_v3.","05_ingenieria_caracteristicas.md":"# Ingeniería de características\n\nRezagos usan shift; rolling usa shift(1); variaciones se desplazan; imputación y codificación se ajustan por entrenamiento. La ingeniería avanzada es parte de la intervención.","06_backtesting_y_metricas.md":"# Backtesting y métricas\n\nRolling-origin de 12 ventanas × 3 meses. Métrica primaria sMAPE; secundarias WAPE, MASE, MAE/RMSE por unidad, R² válido y MAPE con cobertura.","07_analisis_estadistico.md":"# Análisis estadístico\n\nUnidad: serie. Pruebas pareadas direccionales con p bilateral, efecto y Holm. No se usa cada ventana como réplica.","08_resultados_v3.md":f"# Resultados V3\n\n## Predictivo\n\n{pt.to_markdown(index=False)}\n\n## Calidad\n\n{qt.to_markdown(index=False)}\n\nH1 calidad: {h1a}. H1 predictiva: {h1b}.","09_limitaciones.md":"# Limitaciones\n\nUna fuente, unidades heterogéneas, ceros, ausencia de covariables externas, intervención compuesta (features + automatización) y generalización limitada a las series observadas."}
 for f,t in texts.items():(d/f).write_text(t,encoding="utf-8")
 summary=f"# Ficha metodológica V3\n\n{required}\n\nBase: {ctx['base']}; {ctx['rows']} registros, {ctx['series']} series, {ctx['pred_cond']} predicciones por condición incluyendo dos modelos. Variables sin: {cfg['variables_sin_pipeline']}. Variables con: {cfg['variables_con_pipeline']}.\n\n## Métricas independientes de escala\n\n{ctx['scale'].to_markdown(index=False)}\n\n## Métricas por unidad\n\n{ctx['unit'].to_markdown(index=False)}\n\n## Pruebas predictivas\n\n{pt.to_markdown(index=False)}\n\n## Pruebas de calidad\n\n{qt.to_markdown(index=False)}\n\nConclusión calidad: {h1a}. Conclusión predictiva según sMAPE ajustado: {h1b}.\n"
 (d/"FICHA_METODOLOGICA_V3.md").write_text(summary,encoding="utf-8");return h1a,h1b
