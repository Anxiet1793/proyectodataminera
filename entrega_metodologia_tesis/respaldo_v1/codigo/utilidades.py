from __future__ import annotations
import hashlib, json, platform, sys
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAIZ = BASE.parent

def cargar_config():
    return json.loads((BASE / "config/config.yaml").read_text(encoding="utf-8"))

def ruta_configurada(config):
    p = Path(config["dataset"]["ruta"])
    return (BASE / p).resolve() if not p.is_absolute() else p

def asegurar_directorios():
    for p in ["datos/original", "datos/procesado", "datos/descartados", "datos/muestras", "resultados/perfilamiento", "resultados/calidad_datos", "resultados/predicciones", "resultados/metricas", "resultados/pruebas_estadisticas", "resultados/graficos", "resultados/logs", "instrumentos", "documentacion"]:
        (BASE / p).mkdir(parents=True, exist_ok=True)

def guardar_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()

def ahora(): return datetime.now(timezone.utc).isoformat()

def versiones():
    import numpy, sklearn, scipy, matplotlib, openpyxl
    return {"python":platform.python_version(),"pandas":pd.__version__,"numpy":numpy.__version__,"scikit_learn":sklearn.__version__,"scipy":scipy.__version__,"matplotlib":matplotlib.__version__,"openpyxl":openpyxl.__version__}
