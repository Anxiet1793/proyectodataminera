import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np
import pandas as pd

from src.entrega.almacen import cargar
from src.entrega.pronostico import caracteristicas, metricas, pronosticar_corte


class EntregaTests(TestCase):
    def test_cambiar_el_futuro_no_afecta_ningun_horizonte(self):
        indice = pd.period_range("2001-01", periods=110, freq="M")
        y = pd.Series(np.arange(110, dtype=float) + 1, index=indice)
        origen = indice[-10]
        alterado = y.copy()
        alterado.loc[origen + 1 :] = 1000000
        for h in (1, 2, 3):
            control = pronosticar_corte(y, caracteristicas(y, h), origen, h)
            cambiado = pronosticar_corte(
                alterado, caracteristicas(alterado, h), origen, h
            )
            self.assertEqual(control[0], cambiado[0])
            self.assertEqual(control[2], origen)
            self.assertEqual(cambiado[2], origen)

    def test_linea_estacional_usa_mes_objetivo_menos_12(self):
        indice = pd.period_range("2001-01", periods=110, freq="M")
        y = pd.Series(np.arange(110, dtype=float), index=indice)
        origen = indice[-1]
        pred, _, _ = pronosticar_corte(y, caracteristicas(y, 3), origen, 3)
        self.assertEqual(pred[0], y.loc[origen])
        self.assertEqual(pred[1], y.loc[origen - 9])

    def test_smape_con_ceros(self):
        met = metricas(
            pd.DataFrame({"real": [0.0, 0.0, 10.0], "prediccion": [0.0, 10.0, 10.0]})
        )
        self.assertAlmostEqual(met["smape_pct"], 200 / 3)
        self.assertAlmostEqual(met["mae"], 10 / 3)

    def test_datos_reconciliados_y_fk_activas_en_carga(self):
        df = pd.DataFrame(
            {
                "periodo": pd.to_datetime(["2025-01-01", "2025-01-01"]),
                "serie": ["RD1", "RD2"],
                "descripcion": ["Total", "Detalle"],
                "mineral": ["Cobre", "Cobre"],
                "geografia": ["Total", "Ica"],
                "nivel": ["Nacional", "Departamental"],
                "unidad": ["tm.f", "tm.f"],
                "produccion": [20.0, 5.0],
            }
        )
        with TemporaryDirectory() as temp:
            salida = Path(temp)
            archivo = salida / "mineria.sqlite"
            self.assertEqual(len(cargar(df, archivo, salida)), 2)
            with closing(sqlite3.connect(archivo)) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                self.assertEqual(
                    conn.execute(
                        "SELECT produccion FROM v_produccion_nacional"
                    ).fetchall(),
                    [(20.0,)],
                )
                with self.assertRaises(sqlite3.IntegrityError):
                    conn.execute(
                        "INSERT INTO hecho_produccion VALUES (?, ?, ?, ?, ?, ?)",
                        ("RD3", 202501, "Cobre", "Ica", "tm.f", 3),
                    )

    def test_duplicado_rechazado_por_almacen(self):
        df = pd.DataFrame(
            {
                "periodo": pd.to_datetime(["2025-01-01"] * 2),
                "serie": ["RD1"] * 2,
                "descripcion": ["Total"] * 2,
                "mineral": ["Cobre"] * 2,
                "geografia": ["Total"] * 2,
                "nivel": ["Nacional"] * 2,
                "unidad": ["tm.f"] * 2,
                "produccion": [20.0, 20.0],
            }
        )
        with TemporaryDirectory() as temp, self.assertRaises(sqlite3.IntegrityError):
            cargar(df, Path(temp) / "mineria.sqlite", Path(temp))
