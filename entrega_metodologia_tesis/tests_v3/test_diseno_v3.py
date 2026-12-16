import json,unittest
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parents[1];R=B/"resultados_v3"
class TestV3(unittest.TestCase):
 @classmethod
 def setUpClass(c):c.a=pd.read_csv(R/"predicciones/predicciones_sin_pipeline.csv");c.b=pd.read_csv(R/"predicciones/predicciones_con_pipeline.csv")
 def test_variables_intencionalmente_diferentes(self):
  with open(B/"config/config_v3.yaml",encoding="utf-8") as f:c=json.load(f)
  self.assertNotEqual(c["variables_sin_pipeline"],c["variables_con_pipeline"]);self.assertIn("rezago_12",c["variables_con_pipeline"]);self.assertNotIn("rezago_12",c["variables_sin_pipeline"])
 def test_pareamiento(self):
  k=["serie","fecha","ventana","horizonte","modelo"];z=self.a.merge(self.b,on=k);self.assertEqual(len(z),len(self.a));self.assertTrue((z.valor_real_x==z.valor_real_y).all())
 def test_no_duplicados(self):self.assertFalse(pd.concat([self.a,self.b]).duplicated(["serie","fecha","ventana","horizonte","modelo","condición"]).any())
 def test_fuga(self):self.assertTrue(pd.read_csv(R/"validaciones/fuga_temporal.csv").estado.eq("PASS").all())
 def test_r2_agregado(self):
  m=pd.read_csv(R/"metricas/metricas_por_serie.csv");self.assertTrue(m.loc[m.R2.notna(),"n_predicciones"].ge(10).all())
 def test_unidades(self):self.assertIn("unidad",pd.read_csv(R/"metricas/metricas_por_unidad.csv").columns)
 def test_mape(self):self.assertTrue(pd.read_csv(R/"metricas/metricas_por_serie.csv").cobertura_MAPE_pct.between(0,100).all())
 def test_checklist(self):self.assertTrue(pd.read_csv(R/"validaciones/checklist_v3.csv").estado.eq("PASS").all())
if __name__=="__main__":unittest.main()
