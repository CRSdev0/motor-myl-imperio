"""Lote 87 de Libertadores: Pincoya."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores87(unittest.TestCase):
    def test_c2022_baraja_para_robar_dos(self):
        g = partida_libertadores(1)
        pincoya = colocar_libertadores(g, P0, 2022, Zone.LINEA_DEFENSA)
        pago = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [x for x in g.acciones_legales(P0)
               if x.tipo.name == "ACTIVAR_HABILIDAD"
               and x.uid == pincoya.uid][0]
        g.aplicar(acc)
        responder_libertadores(g)
        self.assertTrue(any(e.tipo == "coste_accion"
                            and e.datos.get("accion") == "barajar"
                            for e in g.state.log.events))
        self.assertTrue(any(e.tipo == "robar" and e.datos.get("n") == 2
                            for e in g.state.log.events))

    def test_c2022_oponentes_pierden_2_y_furia(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2022, Zone.LINEA_DEFENSA)
        enemigo = colocar_libertadores(g, P1, 2006, Zone.LINEA_DEFENSA)
        base = 5
        self.assertEqual(g.fuerza_efectiva(enemigo), base - 2)
        self.assertFalse(C.keywords_con_auras(g, enemigo) & KW_FURIA)

    def test_c2022_jugable_al_comienzo_de_cualquier_fase(self):
        e = entrada_de_libertadores(2022)
        self.assertIn("cualquier_fase", e["momentos_jugar"])

    def test_c2022_configuracion_anular(self):
        e = entrada_de_libertadores(2022)
        self.assertTrue(e["completo_carta"])
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["anular", "robar"])
        self.assertEqual(opciones[0]["respuesta"]["categoria"], "anular")
        self.assertEqual(opciones[0]["coste"]["filtro"],
                         "aliado_o_talisman")


if __name__ == "__main__":
    unittest.main()
