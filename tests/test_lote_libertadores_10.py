"""Lote 10 de Libertadores: 2066 Huenchur (compleja).

Coste alternativo (destierra un Aliado Sacerdote de la Mano) y respuesta que
convierte a Huenchur en un Aliado sin habilidad para Anular una carta que no
sea Aliado de coste 2 o menos.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class Huenchur2066(unittest.TestCase):
    def test_c2066_desterrar_sacerdote_de_la_mano_reduce_coste(self):
        g = partida_libertadores(1)
        huenchur = colocar_libertadores(g, P0, 2066, Zone.MANO)
        sacerdote = colocar_libertadores(g, P0, 2066, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)  # coste 2 reducido a 1
        g.aplicar(Action.jugar(huenchur.uid))
        g.aplicar(Action.elegir_cartas((sacerdote.uid,)))
        self.assertIs(sacerdote.zona, Zone.DESTIERRO)
        self.assertIs(huenchur.zona, Zone.LINEA_DEFENSA)

    def test_c2066_se_convierte_para_anular_carta_no_aliado(self):
        g = partida_libertadores(1)
        huenchur = colocar_libertadores(g, P1, 2066, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2117, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == huenchur.uid]
        self.assertTrue(acc, "no se ofrecio la respuesta de Huenchur")
        g.aplicar(acc[0])
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, huenchur))
        self.assertTrue(
            [e for e in g.state.log.events if e.tipo == "jugada_anulada"])


if __name__ == "__main__":
    unittest.main()
