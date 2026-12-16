from __future__ import annotations
import pandas as pd
from .utilidades import ahora

MAP_DEP={"Apurímac":"Apurimac"}
def limpiar(df):
    d=df.copy(); logs=[]; descartes=[]
    def log(row,col,old,new,rule,action,reason): logs.append({"identificador":row.record_id,"valor_original":old,"valor_final":new,"columna_afectada":col,"regla_aplicada":rule,"accion_realizada":action,"motivo":reason,"fecha_hora_ejecucion":ahora()})
    for idx,row in d[d.departamento.isin(MAP_DEP)].iterrows():
        nuevo=MAP_DEP[row.departamento]; log(row,"departamento",row.departamento,nuevo,"CAT-DEP-01","estandarizar","Unificar variante con y sin tilde"); d.at[idx,"departamento"]=nuevo
    dup=d.duplicated(["period_date","series_code"],keep="first")
    invalid=d.period_date.isna()|d.value.isna()|(d.value<0)|d.mineral.isna()|d.departamento.isna()|d.unidad.isna()
    for _,r in d[dup|invalid].iterrows():
        motivos=[]
        if dup.loc[r.name]: motivos.append("llave duplicada")
        if pd.isna(r.period_date): motivos.append("fecha inválida")
        if pd.isna(r.value): motivos.append("producción faltante/no numérica")
        if pd.notna(r.value) and r.value<0: motivos.append("producción negativa")
        if pd.isna(r.mineral) or pd.isna(r.departamento) or pd.isna(r.unidad): motivos.append("clasificación incompleta")
        descartes.append({**r.to_dict(),"motivo_descarte":"; ".join(motivos),"fecha_hora_ejecucion":ahora()})
    out=d[~(dup|invalid)].copy().sort_values(["series_code","period_date"])
    out["period_yyyymm"]=out.period_date.dt.strftime("%Y%m"); out["quarter"]=out.period_date.dt.quarter; out["semester"]=(out.month.sub(1)//6+1)
    return out,pd.DataFrame(descartes),pd.DataFrame(logs)
