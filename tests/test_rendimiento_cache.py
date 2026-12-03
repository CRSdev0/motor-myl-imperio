"""Rendimiento: la memorizacion de consultas puras no deja nada obsoleto.

``Game.acciones_legales`` memoriza el silencio y las auras SOLO mientras dura la
llamada de nivel superior (``_memo_consulta``). Estas pruebas comprueban que:

* el memo no sobrevive a la llamada (ni tras una excepcion);
* tras mover, silenciar y expirar al fin de turno, el resultado coincide con el
  calculo sin memo (``_acciones_legales_impl`` directa) y con ``silenciada``;
* Exhumar sigue dependiendo del silencio y del Exhumar propio.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import Zone, partida  # noqa: E402
from test_continuas_ampliadas import aliado, declarar_aura  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import EXP_FIN_TURNO  # noqa: E402


def _sin_memo(g):
    return g._acciones_legales_impl()


class CacheNoObsoleta(unittest.TestCase):
    def _comparar(self, g):
        con = g.acciones_legales()
        self.assertNotIn("_memo_consulta", g.__dict__)
        self.assertEqual(con, _sin_memo(g))

    def test_el_memo_no_sobrevive_a_la_llamada(self):
        g = partida(901)
        g.acciones_legales()
        self.assertNotIn("_memo_consulta", g.__dict__)

    def test_el_memo_se_limpia_tras_una_excepcion(self):
        g = partida(902)
        original = g._acciones_legales_impl

        def falla(*a, **k):
            self.assertIn("_memo_consulta", g.__dict__)
            raise RuntimeError("x")

        g._acciones_legales_impl = falla
        with self.assertRaises(RuntimeError):
            g.acciones_legales()
        self.assertNotIn("_memo_consulta", g.__dict__)
        g._acciones_legales_impl = original

    def test_mover_silenciar_y_fin_de_turno(self):
        g = partida(903)
        fuente = aliado(g, 0, fuerza=3)
        otro = aliado(g, 0, fuerza=4)
        declarar_aura(g, fuente, [{"tipo": "fuerza", "valor": 2}],
                      excluye_fuente=True)
        base = g.db.get(otro.def_id).fuerza
        self._comparar(g)
        self.assertEqual(g.fuerza_efectiva(otro), base + 2)
        # silenciar: el aura desaparece y la consulta siguiente lo ve
        g.state.silenciar(fuente, expiracion=EXP_FIN_TURNO)
        self._comparar(g)
        self.assertTrue(C.silenciada(g, fuente))
        self.assertEqual(g.fuerza_efectiva(otro), base)
        # fin de turno: expira y vuelve
        g.state.expirar_efectos_fin_turno()
        self._comparar(g)
        self.assertFalse(C.silenciada(g, fuente))
        self.assertEqual(g.fuerza_efectiva(otro), base + 2)
        # mover: la fuente sale del juego y el aura se va
        g.state.mover(fuente, Zone.MANO, razon="test")
        self._comparar(g)
        self.assertEqual(g.fuerza_efectiva(otro), base)
        g.state.mover(fuente, Zone.LINEA_DEFENSA, razon="test")
        self._comparar(g)
        self.assertEqual(g.fuerza_efectiva(otro), base + 2)

    def test_exhumar_respeta_silencio_y_exhumar_propio(self):
        g = partida(904)
        a = aliado(g, 0)
        g.state.mover(a, Zone.CEMENTERIO, razon="test")
        tiene = bool(g._tiene_exhumar(a))
        g.state.silenciar(a, expiracion=EXP_FIN_TURNO)
        self.assertFalse(g._tiene_exhumar(a))
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(bool(g._tiene_exhumar(a)), tiene)


if __name__ == "__main__":
    unittest.main()
