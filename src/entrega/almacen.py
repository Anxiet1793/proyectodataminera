"""Carga transaccional, integridad dimensional y exportación del contrato BI."""

import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

from src.entrega.datos import COLUMNAS, escribir_json


def cargar(df: pd.DataFrame, database: Path, output: Path) -> pd.DataFrame:
    time = df["periodo"].dt
    observations = df.assign(
        tiempo_id=time.year * 100 + time.month,
        periodo=time.strftime("%Y-%m-%d"),
        anio=time.year,
        trimestre=time.quarter,
        mes=time.month,
    )
    tables = {
        "dim_tiempo": ["tiempo_id", "periodo", "anio", "trimestre", "mes"],
        "dim_serie": ["serie", "descripcion"],
        "dim_mineral": ["mineral"],
        "dim_geografia": ["geografia", "nivel"],
        "dim_unidad": ["unidad"],
        "hecho_produccion": [
            "serie",
            "tiempo_id",
            "mineral",
            "geografia",
            "unidad",
            "produccion",
        ],
    }
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(
            Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        )
        with conn:
            for table, columns in tables.items():
                values = observations[columns]
                if table != "hecho_produccion":
                    values = values.drop_duplicates()
                placeholders = ", ".join("?" for _ in columns)
                conn.executemany(
                    f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})",
                    values.itertuples(index=False, name=None),
                )
            conn.execute("ANALYZE")
            counts = {
                table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                for table in tables
            }
        if conn.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("El almacén contiene referencias huérfanas")
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise ValueError(f"SQLite devolvió error de integridad: {integrity}")
        result = pd.read_sql_query(
            "SELECT periodo, serie, mineral, geografia, unidad, nivel, produccion "
            "FROM v_produccion_mensual ORDER BY serie, periodo",
            conn,
        )
        plan = conn.execute(
            "EXPLAIN QUERY PLAN SELECT produccion FROM hecho_produccion "
            "WHERE mineral = ? AND tiempo_id BETWEEN ? AND ?",
            ("Cobre", 202501, 202512),
        ).fetchall()
    source = observations[COLUMNAS].sort_values(["serie", "periodo"], ignore_index=True)
    if not source[COLUMNAS[:-1]].equals(result[COLUMNAS[:-1]]):
        raise ValueError("La carga alteró claves o etiquetas")
    np.testing.assert_array_equal(
        source.produccion.to_numpy(), result.produccion.to_numpy()
    )
    result.to_csv(output / "produccion_mensual.csv", index=False, encoding="utf-8")
    escribir_json(
        output / "Integridad_Almacen.json",
        {
            "tablas": counts,
            "integridad_sqlite": integrity,
            "referencias_huerfanas": 0,
            "observaciones_reconciliadas": len(result),
            "plan_consulta_mineral_periodo": [row[-1] for row in plan],
            "version_sqlite": sqlite3.sqlite_version,
        },
    )
    return result
