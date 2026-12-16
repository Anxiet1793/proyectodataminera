from __future__ import annotations
import re, shutil, unicodedata
import numpy as np, pandas as pd
from .utilidades import BASE, ruta_configurada, sha256

MESES={"ene":1,"feb":2,"mar":3,"abr":4,"may":5,"jun":6,"jul":7,"ago":8,"sep":9,"set":9,"oct":10,"nov":11,"dic":12}
PATRON=re.compile(r"^(.+?) - (.+?) - (.+?) \(([^)]+)\)$")
def limpio(x): return " ".join(str(x).replace("\xa0"," ").split()).strip()
def sin_tilde(x): return "".join(c for c in unicodedata.normalize("NFKD",str(x)) if not unicodedata.combining(c))
def fecha(x):
    m=re.match(r"^([A-Za-zÁÉÍÓÚáéíóú]{3})(\d{2})$",limpio(x))
    if not m:return pd.NaT
    mes=MESES.get(sin_tilde(m.group(1)).lower()); return pd.Timestamp(2000+int(m.group(2)),mes,1) if mes else pd.NaT
def numero(x):
    if pd.isna(x) or sin_tilde(limpio(x)).lower() in {"n.d.","n.d","nd","-","s.d.","s.d",""}: return np.nan
    return pd.to_numeric(limpio(x).replace(",",""),errors="coerce")
def cargar_original(config):
    p=ruta_configurada(config)
    if not p.exists(): raise FileNotFoundError(f"Dataset no encontrado: {p}")
    destino=BASE/"datos/original"/p.name
    if not destino.exists() or sha256(destino)!=sha256(p): shutil.copy2(p,destino)
    raw=pd.read_excel(p,sheet_name=config["dataset"]["hoja"],header=None)
    codes=[limpio(x) for x in raw.iloc[0,1:]]; desc=[limpio(x) for x in raw.iloc[1,1:]]
    wide=raw.iloc[2:].copy(); wide.columns=["period_raw",*codes]
    d=wide.melt(id_vars="period_raw",var_name="series_code",value_name="value_raw")
    mp=dict(zip(codes,desc)); d["series_description"]=d.series_code.map(mp)
    ext=d.series_description.map(lambda x:PATRON.match(limpio(x)))
    d["mineral"]=ext.map(lambda m:limpio(m.group(2)) if m else None)
    d["departamento"]=ext.map(lambda m:limpio(m.group(3)) if m else None)
    d["unidad"]=ext.map(lambda m:limpio(m.group(4)).lower() if m else None)
    d["period_date"]=d.period_raw.map(fecha); d["year"]=d.period_date.dt.year; d["month"]=d.period_date.dt.month
    d["value"]=d.value_raw.map(numero); d["source_dataset"]=p.name
    d["record_id"]=[f"R{i+1:06d}" for i in range(len(d))]
    return d, p, raw
