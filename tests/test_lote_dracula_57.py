"""Lote 56 de la edicion Dracula: #1128 NOCTURLABIO DE LLULL."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
NOCTURLABIO = 1128
ORO = 1129
ALIADO = 1152
TOTEM = 1048


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    noct = colocar_dracula(g, P0, NOCTURLABIO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(noct)
    oro = poner(g, P0, ORO, Zone.CASTILLO)
    aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
    totem = poner(g, P0, TOTEM, Zone.CASTILLO)
    relleno_dracula(g, P0, Zone.CASTILLO, 5)
    g._registrar_y_disparar_etb(noct)
    return g, noct, oro, aliado, totem


class Nocturlabio1128(PlantillaDracula):
    def test_c1128_entrada_del_catalogo(self):
        e = self.assert_entrada(NOCTURLABIO, completo_carta=True)
        (etb,) = e["programa"]
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["oro", "aliado", "totem", "todas"])
        self.assertNotIn("coste", modos[0])
        self.assertEqual(modos[3]["coste"],
                         {"tipo": "accion", "accion": "pagar",
                          "fuente": True})

    def test_c1128_elige_oro_a_la_mano(self):
        g, noct, oro, aliado, totem = montar(1128001)
        responder_dracula(g, opcion="oro")
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(noct.zona, Zone.RESERVA_ORO)

    def test_c1128_elige_aliado_a_la_mano(self):
        g, noct, oro, aliado, totem = montar(1128002)
        responder_dracula(g, opcion="aliado")
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)

    def test_c1128_elige_totem_a_la_mano(self):
        g, noct, oro, aliado, totem = montar(1128003)
        responder_dracula(g, opcion="totem")
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.CASTILLO)
        self.assertIs(aliado.zona, Zone.CASTILLO)

    def test_c1128_paga_para_llevarse_las_tres(self):
        g, noct, oro, aliado, totem = montar(1128004)
        responder_dracula(g, opcion="todas")
        self.assertIs(noct.zona, Zone.ORO_PAGADO)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.MANO)

    def test_c1128_baraja_el_resto(self):
        g, *_ = montar(1128005)
        responder_dracula(g, opcion="oro")
        self.assertTrue(eventos_dracula(g, "barajar_castillo"))


if __name__ == "__main__":
    unittest.main()
