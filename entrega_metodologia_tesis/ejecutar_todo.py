from __future__ import annotations
import logging, sys, time
from pathlib import Path
import pandas as pd
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE))
from codigo.utilidades import asegurar_directorios,cargar_config,guardar_json,ahora,versiones
from codigo.carga_datos import cargar_original
from codigo.perfilamiento import perfilar,tabla_perfil
from codigo.calidad_datos import medir,comparar
from codigo.limpieza import limpiar
from codigo.ingenieria_caracteristicas import crear
from codigo.backtesting import ejecutar
from codigo.evaluacion import metricas,comparar as comparar_metricas
from codigo.analisis_estadistico import analizar
from codigo.generacion_reportes import graficos,documentos
def guardar_csv(df,ruta): df.to_csv(BASE/ruta,index=False,encoding="utf-8-sig")
def main():
    inicio=time.perf_counter(); asegurar_directorios(); logging.basicConfig(level=logging.INFO,format="%(asctime)s | %(levelname)s | %(message)s",handlers=[logging.FileHandler(BASE/"resultados/logs/ejecucion.log",encoding="utf-8"),logging.StreamHandler()]); log=logging.getLogger("tesis")
    cfg=cargar_config(); log.info("1/9 Carga y preservación")
    original,path,raw=cargar_original(cfg); perfil=perfilar(original,path,raw); guardar_json(BASE/"resultados/perfilamiento/perfilamiento_original.json",perfil); guardar_csv(tabla_perfil(perfil),"resultados/perfilamiento/perfilamiento_original.csv"); guardar_csv(original.head(100),"datos/muestras/muestra_original_larga.csv")
    log.info("2/9 Calidad, limpieza y trazabilidad")
    qa=medir(original); procesado,descartes,transformaciones=limpiar(original); qb=medir(procesado); cc=comparar(qa,qb)
    guardar_csv(pd.DataFrame([qa]),"resultados/calidad_datos/calidad_antes.csv");guardar_csv(pd.DataFrame([qb]),"resultados/calidad_datos/calidad_despues.csv");guardar_csv(cc,"resultados/calidad_datos/comparacion_antes_despues.csv");guardar_json(BASE/"resultados/calidad_datos/resumen_calidad.json",{"antes":qa,"después":qb})
    guardar_csv(procesado,"datos/procesado/produccion_minera_procesada.csv");guardar_csv(descartes,"datos/descartados/registros_descartados.csv");guardar_csv(transformaciones,"resultados/logs/transformaciones.csv")
    valid=pd.DataFrame([{"regla":"fecha válida","incumplimientos":int(procesado.period_date.isna().sum())},{"regla":"producción numérica no negativa","incumplimientos":int((procesado.value.isna()|(procesado.value<0)).sum())},{"regla":"llave única","incumplimientos":int(procesado.duplicated(["period_date","series_code"]).sum())},{"regla":"clasificación completa","incumplimientos":int(procesado[["mineral","departamento","unidad"]].isna().any(axis=1).sum())},{"regla":"unidad permitida","incumplimientos":int((~procesado.unidad.isin(["tm.f","kg.f","grs.f"])).sum())}]);valid["estado"]=valid.incumplimientos.map(lambda x:"PASS" if x==0 else "FAIL");guardar_csv(valid,"resultados/logs/validaciones.csv")
    log.info("3/9 Características y backtesting")
    sin=crear(procesado,"sin_pipeline"); con=crear(procesado,"con_pipeline"); vars_rows=[{"variable":c,"fórmula":"ver ingenieria_caracteristicas.py","propósito":"predictor histórico/calendario","usa_datos_futuros":"no"} for c in con.columns if c not in procesado.columns];guardar_csv(pd.DataFrame(vars_rows),"resultados/perfilamiento/variables_generadas.csv")
    ps,ts,fs=ejecutar(sin,"sin_pipeline",cfg); pc,tc,fc=ejecutar(con,"con_pipeline",cfg)
    if ps.empty or pc.empty: raise RuntimeError("El backtesting no generó predicciones")
    guardar_csv(ps,"resultados/predicciones/predicciones_sin_pipeline.csv");guardar_csv(pc,"resultados/predicciones/predicciones_con_pipeline.csv");pred=pd.concat([ps,pc],ignore_index=True);guardar_csv(pred,"resultados/predicciones/predicciones_comparadas.csv");guardar_csv(pd.concat([ts,tc]),"resultados/logs/entrenamientos.csv")
    log.info("4/9 Métricas y estadística")
    ms=metricas(ps);mc=metricas(pc);cm,pares=comparar_metricas(ms,mc);guardar_csv(ms,"resultados/metricas/metricas_sin_pipeline.csv");guardar_csv(mc,"resultados/metricas/metricas_con_pipeline.csv");guardar_csv(cm,"resultados/metricas/comparacion_metricas.csv");guardar_json(BASE/"resultados/metricas/configuracion_modelos.json",{"modelo":cfg["experimento"]["modelo"],"versión_librería":versiones()["scikit_learn"],"hiperparámetros":cfg["experimento"]["hiperparametros"],"variables_sin_pipeline":fs,"variables_con_pipeline":fc,"horizonte":cfg["experimento"]["horizonte"],"ventanas":cfg["experimento"]["ventanas_backtesting"],"semilla":42})
    norm,pruebas,efectos,conc=analizar(pares,.05);guardar_csv(norm,"resultados/pruebas_estadisticas/normalidad.csv");guardar_csv(pruebas,"resultados/pruebas_estadisticas/pruebas_pareadas.csv");guardar_csv(efectos,"resultados/pruebas_estadisticas/tamanos_efecto.csv");guardar_json(BASE/"resultados/pruebas_estadisticas/conclusiones_hipotesis.json",conc)
    log.info("5/9 Instrumentos")
    ficha=pd.DataFrame([{"archivo":path.name,"formato":"xlsx","tamaño_bytes":path.stat().st_size,"registros_largos":len(original),"registros_finales":len(procesado),"periodo_inicio":perfil["fecha_minima"],"periodo_fin":perfil["fecha_maxima"],"minerales":perfil["cantidad_minerales"],"departamentos":perfil["cantidad_departamentos"],"series":original.series_code.nunique()}]);guardar_csv(ficha,"instrumentos/ficha_caracterizacion_dataset.csv");guardar_csv(cc,"instrumentos/ficha_calidad_datos.csv");guardar_csv(valid,"instrumentos/matriz_validacion.csv");guardar_csv(pred,"instrumentos/matriz_predicciones.csv")
    desc={"period_date":"Fecha mensual","year":"Año","month":"Mes","value":"Producción minera","mineral":"Mineral","departamento":"Departamento o Total","unidad":"Unidad de medida","series_code":"Código de serie"}; dic=[]
    for c in procesado.columns: dic.append({"columna":c,"descripción":desc.get(c,"Variable de trazabilidad o transformación"),"tipo_original":str(original[c].dtype) if c in original else "no existe","tipo_final":str(procesado[c].dtype),"ejemplo":str(procesado[c].dropna().iloc[0]) if procesado[c].notna().any() else "","valores_permitidos":"dominio observado/documentado","porcentaje_nulos":100*procesado[c].isna().mean(),"regla_validación":"según matriz_validacion","transformación_aplicada":"normalización/conversión o derivación"})
    guardar_csv(pd.DataFrame(dic),"instrumentos/diccionario_datos.csv")
    log.info("6/9 Gráficos y documentos");graficos(cc,cm,pred,pares);documentos({"perfil":perfil,"calidad_antes":qa,"calidad_despues":qb,"comparacion_metricas":cm,"pruebas":pruebas,"filas_finales":len(procesado)})
    dur=time.perf_counter()-inicio; registro=pd.DataFrame([{"ejecución":ahora(),"duración_segundos":dur,"registros_entrada":len(original),"registros_salida":len(procesado),"valores_faltantes_tratados":qa["valores_faltantes"]-qb["valores_faltantes"],"duplicados_detectados":qa["duplicados_llave"],"duplicados_eliminados":qa["duplicados_llave"]-qb["duplicados_llave"],"errores_corregidos":len(transformaciones),"registros_descartados":len(descartes),"variables_transformadas":len(procesado.columns),"variables_temporales_creadas":len(vars_rows),"modelos_entrenados":len(ts)+len(tc),"métricas_generadas":len(ms)+len(mc),"estado_ejecución":"OK","observaciones":"Consultar logs"}]);guardar_csv(registro,"instrumentos/ficha_registro_pipeline.csv");log.info("Finalizado %.2fs",dur);print("\nENTREGA COMPLETA\n",cm.to_string(index=False))
if __name__=="__main__": main()
