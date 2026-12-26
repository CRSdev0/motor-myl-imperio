"""La edición determina los programas; el problema se detecta al arrancar."""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, Deck, Game, GameError, Zone
from myl.engine import catalogo


class ArranqueEdicion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.onyria = CardDb.load(str(RAIZ / "myl_onyria.sqlite"))
        cls.mazos = [construir_mazo(cls.onyria, seed=i) for i in (41, 42)]

    def test_las_cuatro_ediciones_eligen_su_catalogo_por_defecto(self):
        for archivo, slug, cantidad in (
            ("vigilantes", "ayd_vigilantes", 302), ("dracula", "dracula", 240),
            ("libertadores", "libertadores", 256), ("onyria", "onyria", 384),
        ):
            with self.subTest(edicion=slug):
                db = CardDb.load(str(RAIZ / f"myl_{archivo}.sqlite"))
                mazos = [construir_mazo(db, seed=i) for i in (41, 42)]
                g = Game(mazos, db, seed=1)
                self.assertEqual(db.edicion["slug"], slug)
                self.assertEqual(len(g.habilidades), cantidad)
                self.assertTrue(g.acciones_legales())

    def test_ruta_explicita_de_la_edicion_correcta(self):
        g = Game(self.mazos, self.onyria, seed=1,
                 programas_dir=RAIZ / "datos" / "programas_onyria")
        self.assertEqual(len(g.habilidades), 384)

    def test_otra_edicion_o_ruta_inexistente_rechazadas_antes_de_setup(self):
        for dir_programas, esperado in (
            (RAIZ / "datos" / "programas_dracula", "incorrecta.*onyria.*dracula"),
            (RAIZ / "datos" / "no-existe-prueba", "cargar los programas de onyria"),
            ("", "Ruta de programas vacía"),
        ):
            with self.subTest(dir_programas=dir_programas):
                with self.assertRaisesRegex(GameError, esperado):
                    Game(self.mazos, self.onyria, seed=1, programas_dir=dir_programas)

    def test_misma_edicion_no_disimula_un_catalogo_truncado(self):
        with tempfile.TemporaryDirectory() as t:
            dir_programas = Path(t)
            (dir_programas / "_comun.json").write_text(
                json.dumps({"_edicion": "onyria"}), encoding="utf-8")
            (dir_programas / "parte.json").write_text(
                json.dumps({"cartas": {"3001": {"sin_habilidades": True}}}),
                encoding="utf-8")
            with self.assertRaisesRegex(GameError, "383 fichas sin entrada"):
                Game(self.mazos, self.onyria, seed=1, programas_dir=dir_programas)
            with catalogo._usar_catalogo_fixture(dir_programas):
                self.assertEqual(len(Game(self.mazos, self.onyria, seed=1).habilidades), 1)
            self.assertEqual(len(Game(self.mazos, self.onyria, seed=1).habilidades), 384)

    def test_catalogo_completo_en_fichas_pero_sin_programas_solo_es_fixture(self):
        d = next(d for d in self.onyria.all() if d.es_oro_inicial)
        db = CardDb({d.id: d}, self.onyria.edicion)
        mazos = [Deck([d.id] * 12, db), Deck([d.id] * 12, db)]
        with tempfile.TemporaryDirectory() as t:
            dir_programas = Path(t)
            (dir_programas / "_comun.json").write_text(
                json.dumps({"_edicion": "onyria"}), encoding="utf-8")
            (dir_programas / "vacio.json").write_text(
                json.dumps({"cartas": {d.numero: {"nombre": d.nombre}}}),
                encoding="utf-8")
            with self.assertRaisesRegex(GameError, "no contiene programas utilizables"):
                Game(mazos, db, seed=1, programas_dir=dir_programas)
            with catalogo._usar_catalogo_fixture(dir_programas):
                self.assertEqual(Game(mazos, db, seed=1).habilidades, {})

    def test_sqlite_sin_edicion_no_se_trata_como_fixture(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t) / "sin_edicion.sqlite"
            con = sqlite3.connect(path)
            try:
                con.execute("CREATE TABLE ediciones (id INTEGER, slug TEXT)")
                con.commit()
            finally:
                con.close()
            with self.assertRaisesRegex(ValueError, "no declara una edición"):
                CardDb.load(str(path))
        with self.assertRaisesRegex(ValueError, "edición con id -1"):
            CardDb.load(str(RAIZ / "myl_onyria.sqlite"), edicion_id=-1)

    def test_cartas_sinteticas_no_se_filtran_a_la_siguiente_partida(self):
        from tests.plantilla_dracula import colocar_dracula, partida_dracula
        from tests.plantilla_libertadores import colocar_libertadores, partida_libertadores
        from tests.plantilla_onyria import colocar_onyria, partida_onyria

        for partida, colocar in (
            (partida_dracula, colocar_dracula),
            (partida_libertadores, colocar_libertadores),
            (partida_onyria, colocar_onyria),
        ):
            with self.subTest(partida=partida.__name__):
                anterior = partida(51)
                ejemplo = anterior.db.all()[0]
                anterior.db._defs[999999] = replace(
                    ejemplo, id=999999, numero="999999", edicion_id=None)
                self.assertEqual(colocar(anterior, 0, 999999, Zone.CASTILLO).def_id,
                                 999999)
                siguiente = partida(52)
                self.assertNotIn(999999, siguiente.db)
                self.assertIn(999999, anterior.db)

    def test_fixture_minimo_sin_edicion_se_puede_usar_sin_programas(self):
        oro = next(d for d in self.onyria.all() if d.es_oro_inicial)
        oro = replace(oro, edicion_id=None)
        db = CardDb({oro.id: oro}, {})
        mazos = [Deck([oro.id] * 12, db), Deck([oro.id] * 12, db)]
        self.assertEqual(Game(mazos, db, seed=1).habilidades, {})
        with self.assertRaisesRegex(GameError, "no identifica la edición"):
            Game(mazos, db, seed=1, programas_dir=RAIZ / "datos" / "programas_onyria")


if __name__ == "__main__":
    unittest.main()
