import json, unittest
from pathlib import Path
import numpy as np, pandas as pd
BASE=Path(__file__).resolve().parents[1];R=BASE/"resultados_v2"
class TestMetodologiaV2(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.a=pd.read_csv(R/"predicciones/predicciones_sin_pipeline.csv");cls.b=pd.read_csv(R/"predicciones/predicciones_con_pipeline.csv");cls.m=pd.read_csv(R/"metricas/metricas_por_serie.csv")
 def test_variables_iguales(self):
  with open(R/"configuracion/variables_experimento.json",encoding="utf-8") as f:j=json.load(f)
  self.assertEqual(j["variables_sin_pipeline"],j["variables_con_pipeline"])
 def test_periodos_iguales(self):self.assertEqual(set(self.a.fecha),set(self.b.fecha))
 def test_reales_iguales(self):
  k=["serie","fecha","ventana","horizonte","modelo"];z=self.a.merge(self.b,on=k);self.assertTrue((z.valor_real_x==z.valor_real_y).all())
 def test_rezagos_sin_fuga(self):
  src=(BASE/"codigo/ingenieria_caracteristicas.py").read_text(encoding="utf-8");v2=(BASE/"codigo/pipeline_v2.py").read_text(encoding="utf-8");self.assertIn("g.shift(k)",v2)
 def test_moviles_sin_fuga(self):self.assertIn("shift(1).rolling",(BASE/"codigo/pipeline_v2.py").read_text(encoding="utf-8"))
 def test_sin_llaves_duplicadas(self):self.assertFalse(pd.concat([self.a,self.b]).duplicated(["serie","fecha","ventana","horizonte","modelo","condición"]).any())
 def test_no_mezcla_unidades(self):self.assertIn("unidad",pd.read_csv(R/"metricas/metricas_por_unidad.csv").columns)
 def test_r2_suficiente(self):self.assertTrue(self.m.loc[self.m.R2.notna(),"n_predicciones"].ge(10).all())
 def test_mape_seguro(self):self.assertTrue(self.m.cobertura_MAPE_pct.between(0,100).all())
 def test_direccion_conclusion(self):
  p=pd.read_csv(R/"pruebas_estadisticas/pruebas_predictivas.csv");self.assertFalse(((p.dirección_observada=="desfavorable")&p.decisióN_ajustada.str.startswith("evidencia")).any() if "decisióN_ajustada" in p else ((p.dirección_observada=="desfavorable")&p["decisión_ajustada"].str.startswith("evidencia")).any())
 def test_reproducibilidad_config(self):
  with open(BASE/"config/config_v2.yaml",encoding="utf-8") as f:c=json.load(f)
  self.assertEqual(c["experimento"]["semilla"],c["experimento"]["hiperparametros"]["random_state"])
if __name__=="__main__":unittest.main()
