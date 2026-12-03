"""Lote 14 de la edicion Dracula: #1198 La Catrina.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1

ALIADO = 1152
ALIADO3 = 1149
ORO = 1129
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class LaCatrina1198(PlantillaDracula):
    def test_c1198_entrada_del_catalogo(self):
        e = self.assert_entrada(1198, completo_carta=True)
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["filtro"],
                         "no_oro")
        self.assertTrue(e["programa"][0]["pasos"][0]["params"]["todas"])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "cartas_oponentes")
        self.assertEqual(cont["zonas"], ["cementerio", "destierro"])
        self.assertEqual(cont["efectos"], [{"tipo": "silencia"}])

    def test_c1198_etb_baraja_no_oro_y_destierra_por_oro(self):
        g = partida_dracula(119801)
        con_castillo(g, P1, 5)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P1, ORO, Zone.RESERVA_ORO)
        poner(g, P1, ORO, Zone.RESERVA_ORO)
        catrina = colocar_dracula(g, P0, 1198, Zone.MANO)
        jugar_dracula(g, catrina)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CASTILLO)
        # 5 del Castillo + 1 Aliado barajado - 2 desterradas por los dos Oros.
        self.assertEqual(len(g.state.jugadores[1].castillo), 4)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)

    def test_c1198_sin_oros_no_destierra(self):
        g = partida_dracula(119802)
        con_castillo(g, P1, 4)
        poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        catrina = colocar_dracula(g, P0, 1198, Zone.MANO)
        jugar_dracula(g, catrina)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 0)

    def test_c1198_silencia_cementerio_y_destierro_oponente(self):
        g = partida_dracula(119803)
        colocar_dracula(g, P0, 1198, Zone.LINEA_DEFENSA)
        en_cementerio = poner(g, P1, ALIADO, Zone.CEMENTERIO)
        en_destierro = poner(g, P1, ALIADO3, Zone.DESTIERRO)
        from myl.engine import continuas as C
        self.assertTrue(C.silenciada(g, en_cementerio))
        self.assertTrue(C.silenciada(g, en_destierro))


if __name__ == "__main__":
    unittest.main()
