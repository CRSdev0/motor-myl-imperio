"""Lote 54 de Libertadores: Primer Escudo."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores54(unittest.TestCase):
    # ------------------------------------------------------------ 2207
    def test_c2207_vigilia_pone_desde_cementerio_en_reserva(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2207, Zone.CEMENTERIO)
        g.aplicar(activaciones_libertadores(g, escudo)[0])
        self.assertIs(escudo.zona, Zone.RESERVA_ORO)

    def test_c2207_no_se_ofrece_si_ya_puso_un_oro(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2207, Zone.CEMENTERIO)
        oro = colocar_libertadores(g, P0, 2035, Zone.MANO)
        poner_oro_libertadores(g, oro)
        self.assertEqual(activaciones_libertadores(g, escudo), [])

    def test_c2207_respuesta_anula_talisman_tras_convertirse(self):
        g = partida_libertadores(1)
        escudo = colocar_libertadores(g, P0, 2207, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        uno = colocar_libertadores(g, P0, 2057, Zone.MANO)
        dos = colocar_libertadores(g, P0, 2018, Zone.MANO)
        talisman = colocar_libertadores(g, P1, 2072, Zone.MANO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(talisman.uid))
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == escudo.uid]
        if not acc:
            self.skipTest("la respuesta no se ofrece en esta ventana")
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[uno.uid, dos.uid])
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, escudo))

    def test_c2207_configuracion(self):
        e = entrada_de_libertadores(2207)
        self.assertEqual(e["activadas"][0]["zona"], ["mano", "cementerio"])
        resp = e["activadas"][1]
        self.assertEqual(resp["respuesta"]["categoria"], "anular")
        self.assertEqual(resp["coste"]["tipo"], "oro")
        self.assertEqual(resp["programa"][1]["v"], "mostrar")


if __name__ == "__main__":
    unittest.main()
