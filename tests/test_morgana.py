"""F4 D.COND/D.CANT: #185 Morgana.

Un test por cláusula:

* Exhumar (impresa);
* al entrar en juego, si SÓLO controlas Sombras, Roba dos cartas y Descarta una
  de tu Mano;
* en tu Vigilia, si SÓLO controlas Sombras, puedes hacer que tu oponente
  Destierre las dos primeras cartas de su Castillo.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

from myl.engine.cards import tiene_exhumar  # noqa: E402

P0, P1 = 0, 1
MORGANA = 185
NO_SOMBRA = 77     # Aliado Eterno


def montar(seed=2300):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_morgana(g):
    m = colocar(g, P0, MORGANA, Zone.MANO)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(m.uid))
    return m


class Morgana185(PlantillaCartas):
    def test_c185_entrada_del_catalogo(self):
        e = self.assert_entrada(MORGANA, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["condiciones"],
                         [{"tipo": "solo_controlas_aliados",
                           "raza": "sombra"}])
        self.assertEqual([p["v"] for p in etb["pasos"]], ["robar", "descartar"])
        self.assertEqual(etb["pasos"][0]["params"]["n"], 2)
        act = e["activadas"][0]
        self.assertEqual(act["momentos"], ["vigilia_propia"])
        self.assertEqual(act["condiciones"],
                         [{"tipo": "solo_controlas_aliados",
                           "raza": "sombra"}])
        desterrar = act["programa"][0]
        self.assertEqual(desterrar["v"], "desterrar")
        self.assertEqual(desterrar["params"]["n"], 2)
        self.assertEqual(desterrar["params"]["zonas"], ["tope_castillo"])
        self.assertEqual(desterrar["params"]["a"], "rival")

    def test_c185_tiene_exhumar(self):
        g = montar(2301)
        inst = colocar(g, P0, MORGANA, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c185_etb_solo_sombras_roba_dos_y_descarta_una(self):
        g = montar(2302)
        colocar(g, P0, 24, Zone.MANO)       # una carta extra en Mano
        m = jugar_morgana(g)
        self.assertTrue(m.zona.en_juego)
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].clave.startswith("descartar"), True)
        mano_antes_de_descartar = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.elegir_cartas(
            (g.elecciones[0].candidatos[0],)))
        # Jugada Morgana quedaba 1 en Mano; Roba 2 (3) y Descarta 1 (2).
        self.assertEqual(mano_antes_de_descartar, 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c185_etb_con_otro_aliado_no_sombra_no_hace_nada(self):
        g = montar(2303)
        colocar(g, P0, NO_SOMBRA, Zone.LINEA_DEFENSA)
        m = jugar_morgana(g)
        self.assertTrue(m.zona.en_juego)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c185_vigilia_destierra_dos_del_tope_del_castillo_rival(self):
        g = montar(2304)
        m = colocar(g, P0, MORGANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        castillo = len(g.state.jugadores[P1].castillo)
        acc = activaciones(g, m)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 2)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)

    def test_c185_vigilia_no_se_ofrece_sin_solo_sombras(self):
        g = montar(2305)
        m = colocar(g, P0, MORGANA, Zone.LINEA_DEFENSA)
        colocar(g, P0, NO_SOMBRA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        self.assertEqual(activaciones(g, m), [])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 12)


if __name__ == "__main__":
    unittest.main()
