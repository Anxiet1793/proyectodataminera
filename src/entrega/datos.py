"""Ejecuta las fases de datos heredadas con salidas aisladas."""

import hashlib
import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

from src.cleaning.pipeline import run_cleaning
from src.transforms.pipeline import run_transforms
from src.validation.pipeline import run_validation

COLUMNAS = ["periodo", "serie", "mineral", "geografia", "unidad", "nivel", "produccion"]


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def escribir_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


@contextmanager
def registro_etl(nombre: str) -> Iterator[None]:
    logger = logging.getLogger(nombre)
    try:
        yield
    finally:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def extraer(source: Path, work: Path, output: Path) -> pd.DataFrame:
    hash_original = sha256(source)
    reportes = work / "reports"
    logs = work / "logs"
    with registro_etl("phase2_cleaning"):
        run_cleaning(
            source, work / "interim", reportes / "limpieza.json", logs / "limpieza.log"
        )
    base_path = work / "interim" / "mineria_mensual_long_clean_base.csv"
    validacion_path = output / "Validacion_ETL.json"
    with registro_etl("phase3_validation"):
        if run_validation(
            base_path,
            validacion_path,
            output / "Validacion_Fallas.csv",
            logs / "validacion.log",
        ):
            raise ValueError("El ETL encontró datos fuera de esquema")
    validacion = json.loads(validacion_path.read_text(encoding="utf-8"))
    validacion["input_dataset"] = base_path.name
    validacion["failures_output"] = "Validacion_Fallas.csv"
    escribir_json(validacion_path, validacion)
    with registro_etl("phase4_transforms"):
        run_transforms(
            base_path,
            work / "processed",
            reportes / "transformacion.json",
            output / "Clasificacion_Variables.csv",
            logs / "transformacion.log",
        )
    df = pd.read_csv(
        work / "processed" / "mineria_mensual_tidy.csv",
        parse_dates=["period_date"],
    )
    metadata = [
        "series_code",
        "series_description",
        "mineral",
        "departamento",
        "unidad",
    ]
    if df[metadata].isna().any().any() or not np.isfinite(df.value).all():
        raise ValueError("Dimensión incompleta o medida no finita")
    if df[metadata].drop_duplicates()["series_code"].duplicated().any():
        raise ValueError("Un código de serie tiene etiquetas incompatibles")
    if (
        df.loc[df.is_total_departamento, ["period_date", "mineral", "unidad"]]
        .duplicated()
        .any()
    ):
        raise ValueError(
            "Un mineral tiene más de un total para el mismo periodo y unidad"
        )
    if sha256(source) != hash_original:
        raise ValueError("El archivo de origen cambió durante la extracción")
    log = json.loads((reportes / "limpieza.json").read_text(encoding="utf-8"))
    if log["duplicates_removed"]:
        raise ValueError("Fuente ambigua: se detectaron claves serie–mes repetidas")
    payload = {
        "fuente": source.name,
        "hoja": "Mensuales",
        "sha256": hash_original,
        "celdas_potenciales": log["rows_raw_long"],
        "ausentes_semanticos": log["rows_missing_semantic"],
        "invalidas": log["rows_invalid_numeric"],
        "duplicados": log["duplicates_removed"],
        "observaciones": len(df),
        "ceros_observados": int(df.value.eq(0).sum()),
        "primer_mes": df.period_date.min().strftime("%Y-%m"),
        "ultimo_mes": df.period_date.max().strftime("%Y-%m"),
        "meses": int(df.period_date.nunique()),
        "series": int(df.series_code.nunique()),
        "series_nacionales": int(
            df.loc[df.is_total_departamento, "series_code"].nunique()
        ),
        "geografias_departamentales": int(
            df.loc[~df.is_total_departamento, "departamento"].nunique()
        ),
        "unidades": sorted(df.unidad.unique()),
        "minerales": sorted(df.mineral.unique()),
    }
    if payload["celdas_potenciales"] != len(df) + payload["ausentes_semanticos"]:
        raise ValueError("La reconciliación de celdas de origen falló")
    escribir_json(output / "Calidad.json", payload)
    df.rename(
        columns={
            "series_code": "serie",
            "series_description": "descripcion",
            "departamento": "geografia",
            "period_date": "periodo",
            "value": "produccion",
            "area_geografica": "nivel",
        },
        inplace=True,
    )
    return df[[*COLUMNAS, "descripcion"]]
