"""F4 D.COSTE/D.KWTEMP: #240 Pozo Impuro.

Un test por cláusula:

* Exhumar (impresa);
* continua: «Los Aliados pierden Furia e Imbloqueable»;
* activada una vez por turno con DOS formas de pago (barajar una carta de coste
  1 o menos en juego [AMB-055] o desterrar una carta de tu Mano) para Barajar
  una carta de coste 2.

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
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
POZO = 240


def montar(seed=1400):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 10)
    relleno(g, P1, Zone.CASTILLO, 10)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    pozo = colocar(g, P0, POZO, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(pozo)
    return g, pozo


class PozoImpuro240(PlantillaCartas):
    def test_c240_entrada_del_catalogo(self):
        e = self.assert_entrada(POZO, completo_carta=True)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_todos")
        tipos = [(i["tipo"], i.get("keyword")) for i in cont["efectos"]]
        self.assertEqual(tipos, [("quita_keyword", "furia"),
                                 ("quita_keyword", "imbloqueable")])
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        opciones = {o["id"]: o for o in act["opciones"]}
        self.assertEqual(set(opciones), {"barajar_coste_1", "desterrar_de_mano"})
        barajar = opciones["barajar_coste_1"]["coste"]
        self.assertEqual(barajar["accion"], "barajar")
        self.assertTrue(barajar["solo_en_juego"])
        self.assertEqual(barajar["filtro"], "coste_1_o_menos")
        destierro = opciones["desterrar_de_mano"]["coste"]
        self.assertEqual(destierro["accion"], "desterrar")
        self.assertEqual(destierro["zona"], "mano")
        for opcion in opciones.values():
            efecto = opcion["programa"][0]
            self.assertEqual(efecto["v"], "barajar")
            self.assertEqual(efecto["params"]["objetivo"], "en_juego")
            self.assertEqual(efecto["params"]["filtro"], "coste_2")

    def test_c240_tiene_exhumar(self):
        g = partida(1410)
        inst = colocar(g, P0, POZO, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c240_los_aliados_pierden_furia_e_imbloqueable(self):
        g, pozo = montar(1401)
        z = colocar(g, P0, 7, Zone.LINEA_DEFENSA)     # Furia + Imbloqueable
        kws = C.keywords_con_auras(g, z, registrar=False)
        self.assertFalse(kws & KW_FURIA)
        self.assertFalse(kws & KW_IMBLOQUEABLE)
        # Sin el Pozo en juego, las keywords impresas vuelven.
        g.state.mover(pozo, Zone.MANO, razon="test_c240")
        kws = C.keywords_con_auras(g, z, registrar=False)
        self.assertTrue(kws & KW_FURIA)
        self.assertTrue(kws & KW_IMBLOQUEABLE)

    def test_c240_opcion_barajar_coste_1_en_juego(self):
        g, pozo = montar(1402)
        pago = colocar(g, P0, 77, Zone.LINEA_DEFENSA)      # coste 1
        objetivo = colocar(g, P1, 258, Zone.LINEA_DEFENSA)  # coste 2
        acc = [a for a in activaciones(g, pozo) if a.objetivo == 0]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertIs(pago.zona, Zone.CASTILLO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertIn(pago, g.state.jugadores[P0].castillo)
        self.assertIn(objetivo, g.state.jugadores[P1].castillo)

    def test_c240_opcion_desterrar_de_la_mano(self):
        g, pozo = montar(1403)
        pago = colocar(g, P0, 24, Zone.MANO)
        objetivo = colocar(g, P1, 258, Zone.LINEA_DEFENSA)  # coste 2
        acc = [a for a in activaciones(g, pozo) if a.objetivo == 1]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c240_sin_carta_de_coste_2_no_hace_nada_y_cobra(self):
        g, pozo = montar(1404)
        pago = colocar(g, P0, 24, Zone.MANO)
        acc = [a for a in activaciones(g, pozo) if a.objetivo == 1]
        g.aplicar(acc[0])
        # No hay objetivo de coste 2: el coste se paga igual y no hay efecto.
        self.assertIs(pago.zona, Zone.DESTIERRO)
        self.assertFalse(g.elecciones)

    def test_c240_una_vez_por_turno(self):
        g, pozo = montar(1405)
        colocar(g, P0, 24, Zone.MANO)
        colocar(g, P1, 258, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, pozo) if a.objetivo == 1]
        g.aplicar(acc[0])
        self.assertEqual(activaciones(g, pozo), [])


if __name__ == "__main__":
    unittest.main()
