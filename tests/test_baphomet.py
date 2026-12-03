"""F4 D.CANT/D.COSTE: #068 Baphomet.

Un test por cláusula:

* Exhumar (impresa);
* puede Descartar una carta de la Mano para reducir su coste en 1 Oro;
* al entrar, el oponente Bota tantas cartas como Aliados controles O como
  Fuerza tenga un Aliado de coste 3 o menos (elección del controlador).

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine.cards import tiene_exhumar  # noqa: E402

P0, P1 = 0, 1
BAPHOMET = 68


def montar(seed=1800):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_baphomet(g, *, descartar=None, modo=None, objetivo=None):
    b = colocar(g, P0, BAPHOMET, Zone.MANO)
    for _ in range(2):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(b.uid))
    if g.elecciones and g.elecciones[0].clave.startswith("jugar_descarte"):
        g.aplicar(Action.elegir_cartas(
            () if descartar is None else (descartar.uid,)))
    if g.elecciones and g.elecciones[0].parametro == "modo":
        g.aplicar(Action.elegir_opcion(modo))
    if g.elecciones and g.elecciones[0].parametro == "objetivo":
        g.aplicar(Action.elegir_cartas(
            () if objetivo is None else (objetivo.uid,)))
    responder(g)
    return b


class Baphomet068(PlantillaCartas):
    def test_c068_entrada_del_catalogo(self):
        e = self.assert_entrada(BAPHOMET, completo_carta=True)
        self.assertEqual(e["reduccion_por_descarte"]["n"], 1)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        modos = {m["id"]: m for m in etb["modos_declaracion"]}
        self.assertEqual(set(modos), {"por_aliados", "por_fuerza"})
        contar = modos["por_aliados"]["pasos"][0]
        self.assertEqual(contar["v"], "botar")
        self.assertEqual(contar["params"]["a"], "rival")
        self.assertEqual(contar["params"]["n"]["tipo"], "conteo")
        fuerza = modos["por_fuerza"]
        self.assertEqual(fuerza["objetivos_declaracion"][0]["filtro"],
                         "aliado_coste_3_o_menos")
        self.assertEqual(fuerza["pasos"][0]["params"]["n"]["tipo"],
                         "fuerza_carta")

    def test_c068_tiene_exhumar(self):
        g = montar(1801)
        inst = colocar(g, P0, BAPHOMET, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c068_descartar_reduce_el_coste(self):
        g = montar(1802)
        spare = colocar(g, P0, 24, Zone.MANO)
        b = jugar_baphomet(g, descartar=spare, modo="por_aliados")
        self.assertIs(spare.zona, Zone.CEMENTERIO)
        self.assertTrue(b.zona.en_juego)
        # Se dieron 2 Oros: con el descuento queda 1.
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 1)

    def test_c068_sin_descartar_paga_el_impreso(self):
        g = montar(1803)
        spare = colocar(g, P0, 24, Zone.MANO)
        b = jugar_baphomet(g, modo="por_aliados")
        self.assertIs(spare.zona, Zone.MANO)
        self.assertTrue(b.zona.en_juego)
        # Se dieron 2 Oros y se pago el coste impreso.
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c068_bota_por_aliados_controlados(self):
        g = montar(1804)
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)          # otro Aliado
        rival = len(g.state.jugadores[P1].castillo)
        jugar_baphomet(g, modo="por_aliados")
        # Baphomet + el otro Aliado = 2 Aliados controlados.
        self.assertEqual(len(g.state.jugadores[P1].castillo), rival - 2)

    def test_c068_bota_por_la_fuerza_de_un_aliado_barato(self):
        g = montar(1805)
        aliado = colocar(g, P0, 33, Zone.LINEA_DEFENSA)  # coste 3, Fuerza 5
        rival = len(g.state.jugadores[P1].castillo)
        jugar_baphomet(g, modo="por_fuerza", objetivo=aliado)
        self.assertEqual(len(g.state.jugadores[P1].castillo), rival - 5)

    def test_c068_por_fuerza_sin_objetivo_no_bota(self):
        g = montar(1806)
        rival = len(g.state.jugadores[P1].castillo)
        jugar_baphomet(g, modo="por_fuerza")
        self.assertEqual(len(g.state.jugadores[P1].castillo), rival)


if __name__ == "__main__":
    unittest.main()
