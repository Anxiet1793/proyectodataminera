import pandas as pd, numpy as np
DIM={"registros_completos_pct":"Completitud","valores_faltantes":"Completitud","duplicados_llave":"Unicidad","errores_formato":"Validez","fechas_invalidas":"Validez","producciones_invalidas":"Validez","valores_negativos":"Validez","categorias_inconsistentes":"Estandarización","unidades_inconsistentes":"Consistencia","registros_validos_pct":"Validez","clasificacion_mineral_pct":"Estructuración analítica","clasificacion_departamento_pct":"Estructuración analítica","clasificacion_unidad_pct":"Estructuración analítica","series_completas":"Consistencia","series_periodos_faltantes":"Consistencia","tasa_general_error_pct":"Validez"}
def medir(d):
    n=len(d); c=["period_date","mineral","departamento","unidad","value"]
    falt=int(d[c].isna().sum().sum()); dup=int(d.duplicated(["period_date","series_code"]).sum())
    fi=int(d.period_date.isna().sum()); pi=int(pd.to_numeric(d.value,errors="coerce").isna().sum()); neg=int((pd.to_numeric(d.value,errors="coerce")<0).sum())
    cat=int(d.departamento.isin(["Apurímac"]).sum()); uni=int((~d.unidad.isin(["tm.f","kg.f","grs.f"])&d.unidad.notna()).sum())
    valid=~(d[c].isna().any(axis=1)|d.duplicated(["period_date","series_code"])|(pd.to_numeric(d.value,errors="coerce")<0))
    gaps=0; completas=0
    for _,g in d[d.period_date.notna()].groupby("series_code"):
        esperado=len(pd.date_range(g.period_date.min(),g.period_date.max(),freq="MS")); falta=max(0,esperado-g.period_date.nunique()); gaps+=int(falta>0); completas+=int(falta==0)
    err=int((~valid).sum())
    return {"total_registros":n,"registros_completos_pct":100*d[c].notna().all(axis=1).mean(),"valores_faltantes":falt,"valores_faltantes_pct":100*falt/(n*len(c)) if n else 0,"duplicados_llave":dup,"duplicados_pct":100*dup/n if n else 0,"errores_formato":fi+pi,"fechas_invalidas":fi,"producciones_invalidas":pi,"valores_negativos":neg,"categorias_inconsistentes":cat,"unidades_inconsistentes":uni,"registros_validos":int(valid.sum()),"registros_validos_pct":100*valid.mean(),"clasificacion_mineral_pct":100*d.mineral.notna().mean(),"clasificacion_departamento_pct":100*d.departamento.notna().mean(),"clasificacion_unidad_pct":100*d.unidad.notna().mean(),"series_completas":completas,"series_periodos_faltantes":gaps,"tasa_general_error_pct":100*err/n if n else 0}
def comparar(a,b):
    rows=[]
    for k in a:
        if k not in b: continue
        av,bv=float(a[k]),float(b[k]); dif=bv-av; pct=(dif/abs(av)*100) if av else np.nan
        rows.append({"indicador":k,"dimensión":DIM.get(k,"General"),"valor_antes":av,"valor_después":bv,"diferencia_absoluta":dif,"diferencia_porcentual":pct,"interpretación":"mejora" if (("error" in k or "falt" in k or "duplic" in k or "invalid" in k or "negativ" in k or "inconsisten" in k) and dif<0) or ("pct" in k and "error" not in k and dif>0) else ("sin cambio" if dif==0 else "revisar según indicador"),"regla_utilizada":"Reglas documentadas en config/config.yaml","evidencia":"calidad_antes.csv; calidad_despues.csv"})
    return pd.DataFrame(rows)
