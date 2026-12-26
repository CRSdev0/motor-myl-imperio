"""Fixtures inventados exclusivamente para el contrato de importación."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from myl.engine import CardDb
from tools.importar_titanes import importar


class StagingTitanes(unittest.TestCase):
    def fixture(self, root):
        p = root / "fixture.json"
        p.write_text(json.dumps({"version":1,
            "edicion":{"id":9998,"slug":"kvsm_titanes","titulo":"Solo fixture"},
            "procedencia":"Ficha artificial para prueba de estructura",
            "cartas":[{"id":99981234,"numero":"001","slug":"fixture_unico",
                       "nombre":"Ficha de prueba","tipo":"Oro","habilidad":"",
                       "coste_oro":None,"fuerza":None}]}), encoding="utf-8")
        return p

    def test_stage_y_lectura_real_no_certifica(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=self.fixture(root)
            meta=importar(p,root/"salida",autorizado=True)
            db=CardDb.load(str(root/"salida"/"myl_titanes.sqlite"))
            self.assertEqual(db.edicion["slug"],"kvsm_titanes")
            self.assertEqual(db.get(99981234).nombre,"Ficha de prueba")
            self.assertEqual(meta["cartas_con_programas"],0)
            self.assertFalse(meta["jugable_certificado"])
            with self.assertRaises(FileExistsError):
                importar(p,root/"salida",autorizado=True)
            with self.assertRaises(ValueError):
                importar(p,root/"otra",autorizado=True,
                         comparar=[root/"salida"/"myl_titanes.sqlite"])
            self.assertFalse((root/"otra").exists())

    def test_rechaza_sin_autorizacion_y_programa_no_confiable(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=self.fixture(root)
            with self.assertRaises(ValueError):
                importar(p,root/"salida")
            obj=json.loads(p.read_text(encoding="utf-8"))
            obj["cartas"][0]["programa"]=[]
            p.write_text(json.dumps(obj),encoding="utf-8")
            with self.assertRaises(ValueError):
                importar(p,root/"salida",autorizado=True)
            self.assertFalse((root/"salida").exists())


if __name__ == "__main__":
    unittest.main()
