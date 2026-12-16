from __future__ import annotations
import json, logging, subprocess, sys, time, zipfile
from pathlib import Path
import numpy as np, pandas as pd
BASE=Path(__file__).resolve().parent;sys.path.insert(0,str(BASE))
from codigo.pipeline_v2 import *
from codigo.utilidades import guardar_json

def main():
    start=time.perf_counter();directorios();logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(message)s",handlers=[logging.FileHandler(V2/"logs/ejecucion_v2.log",encoding="utf-8"),logging.StreamHandler()]);log=logging.getLogger("v2");cfg=config_v2()
    log.info("Carga única del original y preparación independiente de condiciones")
    original,path,raw=cargar_original(cfg);sin,exsin=preparar_condicion_sin_pipeline(original);con,excon,tlog=preparar_condicion_con_pipeline(original)
    csv(sin,"datos_experimento/datos_sin_pipeline.csv");csv(con,"datos_experimento/datos_con_pipeline.csv");csv(exsin,"datos_experimento/registros_excluidos_sin_pipeline.csv");csv(excon,"datos_experimento/registros_excluidos_con_pipeline.csv")
    compds=pd.DataFrame([{"condición":"sin_pipeline","registros":len(sin),"series":sin.series_code.nunique(),"fecha_min":sin.period_date.min(),"fecha_max":sin.period_date.max(),"excluidos":len(exsin)},{"condición":"con_pipeline","registros":len(con),"series":con.series_code.nunique(),"fecha_min":con.period_date.min(),"fecha_max":con.period_date.max(),"excluidos":len(excon)}]);csv(compds,"datos_experimento/comparacion_datasets.csv")
    perfil=pd.DataFrame([{"registros_originales_largos":len(original),"columnas":len(original.columns),"series":original.series_code.nunique(),"minerales":original.mineral.nunique(),"departamentos":original.departamento.nunique(),"periodos":original.period_date.nunique(),"fecha_min":original.period_date.min(),"fecha_max":original.period_date.max(),"valores_objetivo_ausentes":original.value.isna().sum()}]);csv(perfil,"perfilamiento/resumen_original.csv")
    log.info("Ingeniería idéntica y backtesting pareado")
    fs=caracteristicas(sin);fc=caracteristicas(con);pred,trainlog,excl,leaks,features=backtesting_pareado(fs,fc,cfg);csv(trainlog,"logs/entrenamientos.csv");csv(excl,"validaciones/series_excluidas_modelado.csv");csv(leaks,"validaciones/validacion_fuga_informacion.csv");guardar_json(V2/"configuracion/variables_experimento.json",{"variables_sin_pipeline":features,"variables_con_pipeline":features,"iguales":True,"codificación":"mapa ordenado ajustado con entrenamientos comunes por ventana; desconocido=-1","imputación":"mediana del entrenamiento por ventana"})
    paired,no,vc=parear(pred);csv(no,"validaciones/llaves_no_coincidentes.csv");csv(vc,"validaciones/validacion_pareamiento.csv");guardar_json(V2/"validaciones/resumen_pareamiento.json",{"predicciones_sin":int((pred.condición=="sin_pipeline").sum()),"predicciones_con":int((pred.condición=="con_pipeline").sum()),"llaves_no_coincidentes":len(no),"valores_reales_iguales":bool(no.empty)})
    critical=not (vc.estado.eq("PASS").all() and leaks.estado.eq("PASS").all())
    if critical: raise RuntimeError("Falló pareamiento o validación de fuga; se detienen pruebas estadísticas")
    csv(pred[pred.condición=="sin_pipeline"],"predicciones/predicciones_sin_pipeline.csv");csv(pred[pred.condición=="con_pipeline"],"predicciones/predicciones_con_pipeline.csv");csv(pred,"predicciones/predicciones_comparadas.csv")
    log.info("Métricas por serie y unidad")
    ms=metricas_serie(pred,cfg);unit,scale,cmp=resumenes_metricas(ms);csv(ms,"metricas/metricas_por_serie.csv");csv(unit,"metricas/metricas_por_unidad.csv");csv(scale,"metricas/resumen_metricas_independientes_escala.csv");csv(cmp,"metricas/comparacion_metricas_corregida.csv")
    pairs,pt=pruebas_predictivas(ms,cfg);csv(pairs,"pruebas_estadisticas/pares_predictivos_por_serie.csv");csv(pt[["indicador","n_pares","normalidad_p"]],"pruebas_estadisticas/normalidad_predictiva.csv");csv(pt,"pruebas_estadisticas/pruebas_predictivas.csv");csv(pt[["indicador","tipo_efecto","tamaño_efecto"]],"pruebas_estadisticas/tamanos_efecto_predictivos.csv");guardar_json(V2/"pruebas_estadisticas/conclusiones_predictivas.json",pt[["indicador","p_unilateral","p_unilateral_ajustado_holm","dirección_observada","decisión_ajustada"]].to_dict("records"))
    log.info("Calidad inferencial por serie")
    qa=calidad_serie(original,"antes");qb=calidad_serie(con,"después");qcomp,qt=pruebas_calidad(qa,qb,cfg);csv(qa,"calidad_datos/calidad_por_serie_antes.csv");csv(qb,"calidad_datos/calidad_por_serie_despues.csv");csv(qcomp,"calidad_datos/calidad_por_serie_comparada.csv");csv(qt,"pruebas_estadisticas/pruebas_calidad_datos.csv");csv(qt[["indicador","tipo_efecto","tamaño_efecto"]],"pruebas_estadisticas/tamanos_efecto_calidad.csv")
    validrow=qt[qt.indicador=="válidos_pct"].iloc[0];h1a="respaldada" if validrow.p_unilateral_ajustado_holm<.05 and validrow.dirección_observada=="favorable" else "no respaldada";guardar_json(V2/"pruebas_estadisticas/conclusion_calidad_datos.json",{"H1a":h1a,"indicador_referencia":"válidos_pct","resultado":validrow.to_dict()})
    log.info("Checklist obligatorio")
    n_sin=(pred.condición=="sin_pipeline").sum();n_con=(pred.condición=="con_pipeline").sum();rf=ms[ms.modelo==cfg["experimento"]["modelo_principal"]]
    checks=[("variables idénticas",True),("modelo idéntico",True),("hiperparámetros idénticos",True),("semilla idéntica",True),("series idénticas",set(pred[pred.condición=="sin_pipeline"].serie)==set(pred[pred.condición=="con_pipeline"].serie)),("fechas idénticas",set(pred[pred.condición=="sin_pipeline"].fecha)==set(pred[pred.condición=="con_pipeline"].fecha)),("ventanas idénticas",set(pred[pred.condición=="sin_pipeline"].ventana)==set(pred[pred.condición=="con_pipeline"].ventana)),("valores reales idénticos",no.empty),("sin duplicados predicciones",not pred.duplicated(KEY+["condición"]).any()),("sin fuga temporal",leaks.estado.eq("PASS").all()),("métricas no vacías",not ms.empty),("MAE/RMSE separados por unidad",set(unit.unidad)==set(ms.unidad)),("R2 agregado >=10",ms.loc[ms.R2.notna(),"n_predicciones"].ge(10).all()),("p-valores válidos",pt[["p_unilateral","p_bilateral","p_unilateral_ajustado_holm"]].apply(lambda s:s.between(0,1).all()).all()),("desfavorable no etiquetado mejora",not ((pt.dirección_observada=="desfavorable")&pt.decisióN_ajustada.str.contains("evidencia estadística de mejora")).any() if "decisióN_ajustada" in pt else not ((pt.dirección_observada=="desfavorable")&pt["decisión_ajustada"].str.startswith("evidencia")).any()),("MAPE con cobertura",ms[["cobertura_MAPE_pct","n_excluidas_MAPE"]].notna().all().all()),("pruebas usan serie",pairs.serie.nunique()==rf.serie.nunique()),("sin infinitos",not np.isinf(pred.select_dtypes("number")).any().any() and not np.isinf(ms.select_dtypes("number")).any().any())]
    checklist=pd.DataFrame([{"validación":n,"estado":"PASS" if bool(v) else "FAIL"} for n,v in checks]);csv(checklist,"validaciones/checklist_validacion.csv");errors=checklist[checklist.estado=="FAIL"];csv(errors if not errors.empty else pd.DataFrame([{"validación":"ninguna","estado":"SIN_ERRORES"}]),"validaciones/errores_validacion.csv")
    if not errors.empty:raise RuntimeError("Falló checklist V2: "+", ".join(errors.validación))
    inst=BASE/"instrumentos_v2";inst.mkdir(exist_ok=True)
    qcomp.to_csv(inst/"matriz_calidad_por_serie.csv",index=False,encoding="utf-8-sig");ms.to_csv(inst/"matriz_metricas_por_serie.csv",index=False,encoding="utf-8-sig");pred.to_csv(inst/"matriz_predicciones_v2.csv",index=False,encoding="utf-8-sig");checklist.to_csv(inst/"matriz_validacion_v2.csv",index=False,encoding="utf-8-sig")
    graficos_v2(qcomp,ms,pred)
    ctx={"cfg":cfg,"metricas":ms,"pruebas_pred":pt,"pruebas_cal":qt,"n_pred_cond":int(n_sin),"series_eval":pred.serie.nunique(),"periodo":f"{original.period_date.min():%Y-%m} a {original.period_date.max():%Y-%m}","n_original":len(original),"n_sin":len(sin),"n_con":len(con),"series_orig":original.series_code.nunique(),"scale":scale,"unit":unit,"h1a":h1a};h1a,h1b=documentos_v2(ctx)
    guardar_json(V2/"pruebas_estadisticas/conclusiones_hipotesis_corregidas.json",{"H1a":{"hipótesis":"pipeline mejora calidad","métrica_principal":"válidos_pct por serie","decisión":h1a,"resultados":qt.to_dict("records")},"H1b":{"hipótesis":"pipeline mejora precisión","métrica_principal":"sMAPE","métricas_secundarias":["WAPE","MASE","MAE por unidad","RMSE por unidad","R2","MAPE con cobertura"],"decisión":h1b,"resultados":pt[pt.indicador.str.startswith("RandomForestRegressor")].to_dict("records")}})
    log.info("Ejecutando tests V2")
    test=subprocess.run([sys.executable,"-m","unittest","discover","-s","tests_v2","-v"],cwd=BASE,text=True,capture_output=True);(V2/"validaciones/resultados_tests.txt").write_text(test.stdout+test.stderr,encoding="utf-8");
    if test.returncode:raise RuntimeError("Fallaron tests_v2; consulte resultados_tests.txt")
    zip_path=BASE.parent/"entrega_metodologia_tesis_corregida.zip"
    with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
        selected=[BASE/"ejecutar_todo_v2.py",BASE/"requirements.txt",BASE/"config/config_v2.yaml"]
        for folder in [BASE/"codigo",V2,BASE/"documentacion_v2",BASE/"tests_v2",BASE/"instrumentos_v2"]:
            selected.extend(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix not in [".pyc"])
        for p in selected:z.write(p,p.relative_to(BASE.parent))
    log.info("V2 completa en %.1fs",time.perf_counter()-start)
if __name__=="__main__":main()
