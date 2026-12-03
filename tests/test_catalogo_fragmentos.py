"""F4-0: catalogo en fragmentos (datos/programas/), reimpresiones y metrica."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.engine import catalogo  # noqa: E402
from myl.engine.catalogo import ErrorCatalogo, cargar_catalogo  # noqa: E402


def _escribir(directorio, nombre, obj):
    with open(os.path.join(directorio, nombre), "w", encoding="utf-8") as fh:
        json.dump(obj, fh)


def _dir_temporal(**fragmentos):
    d = tempfile.mkdtemp()
    _escribir(d, "_comun.json", {"_nota": "x", "_verbos": {}, "_constructores": {}})
    for nombre, cartas in fragmentos.items():
        _escribir(d, nombre + ".json", {"cartas": cartas})
    return d


class Fusion(unittest.TestCase):
    def test_fusiona_en_orden_base_primero_y_el_resto_por_nombre(self):
        d = _dir_temporal(zeta={"0002": {"nombre": "Z"}}, base={"0001": {"nombre": "B"}},
                          alfa={"0003": {"nombre": "A"}})
        self.assertEqual(catalogo.listar_fragmentos(d),
                         ["base.json", "alfa.json", "zeta.json"])
        m = cargar_catalogo(d)
        self.assertEqual(list(m["cartas"]), ["0001", "0003", "0002"])
        self.assertEqual(list(m), ["_nota", "_verbos", "_constructores", "cartas"])

    def test_rechaza_numero_en_dos_fragmentos_con_mensaje_claro(self):
        d = _dir_temporal(base={"0150": {"nombre": "A"}}, lote0={"150": {"nombre": "B"}})
        with self.assertRaises(ErrorCatalogo) as cm:
            cargar_catalogo(d)
        msg = str(cm.exception)
        self.assertIn("#150", msg)
        self.assertIn("base.json", msg)
        self.assertIn("lote0.json", msg)

    def test_fragmento_sin_cartas_o_roto_falla(self):
        d = _dir_temporal(base={})
        _escribir(d, "malo.json", {"otra": 1})
        with self.assertRaises(ErrorCatalogo):
            cargar_catalogo(d)
        d2 = _dir_temporal(base={})
        with open(os.path.join(d2, "roto.json"), "w") as fh:
            fh.write("{")
        with self.assertRaises(ErrorCatalogo):
            cargar_catalogo(d2)


class CatalogoReal(unittest.TestCase):
    def test_no_hay_duplicados_y_es_determinista(self):
        a, b = cargar_catalogo(), cargar_catalogo()
        self.assertEqual(json.dumps(a), json.dumps(b))
        nums = [k.lstrip("0") for k in a["cartas"]]
        self.assertEqual(len(nums), len(set(nums)))

    def test_el_json_monolitico_ya_no_existe(self):
        self.assertFalse(os.path.exists(
            os.path.join(RAIZ, "datos", "programas_6b.json")))

    def test_el_motor_carga_todas_las_entradas(self):
        from myl.bot.deckbuilder import construir_mazo
        from myl.engine import CardDb, Game
        db = CardDb.load()
        g = Game([construir_mazo(db, seed=1, nombre="A"),
                  construir_mazo(db, seed=2, nombre="B")], db, seed=3,
                 nombres=("A", "B"))
        self.assertEqual(len(g.habilidades), len(cargar_catalogo()["cartas"]))


class Reimpresiones(unittest.TestCase):
    def _herramienta(self, *args):
        return subprocess.run(
            [sys.executable, os.path.join(RAIZ, "tools", "generar_reimpresiones.py"),
             *args], capture_output=True, text=True, cwd=RAIZ)

    def test_generador_en_modo_check_esta_al_dia(self):
        r = self._herramienta("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_el_mapa_tiene_28_disenos_y_29_reimpresiones(self):
        with open(os.path.join(RAIZ, "datos", "reimpresiones.json"),
                  encoding="utf-8") as fh:
            mapa = json.load(fh)["disenos"]
        self.assertEqual(len(mapa), 28)
        self.assertEqual(sum(len(v) for v in mapa.values()), 29)

    def test_reimpresion_generada_copia_el_diseno(self):
        cartas = cargar_catalogo()["cartas"]
        self.assertEqual(cartas["0066"], cartas["0026"])
        self.assertEqual(cartas["0012"], cartas["0069"])


class Metrica(unittest.TestCase):
    def test_cada_completa_de_lote_tiene_un_test_por_clausula(self):
        r = subprocess.run(
            [sys.executable, os.path.join(RAIZ, "tools", "metricas_catalogo.py"),
             "--estricto"], capture_output=True, text=True, cwd=RAIZ)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
