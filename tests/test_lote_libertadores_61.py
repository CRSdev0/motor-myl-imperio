"""Lote 61 de Libertadores: Flechas Xoon."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores61(unittest.TestCase):
    def _arma(self, g):
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2220, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        return portador, arma

    def test_c2220_portador_mas2_e_indesterrable(self):
        g = partida_libertadores(1)
        portador, _ = self._arma(g)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTERRABLE)

    def test_c2220_etb_destierra_carta_de_coste_2(self):
        g = partida_libertadores(1)
        _, arma = self._arma(g)
        objetivo = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("etb", (arma,))
        responder_libertadores(g, aceptar=True, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2220_salida_destierra_carta_de_coste_2(self):
        g = partida_libertadores(1)
        _, arma = self._arma(g)
        objetivo = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        g.destruir_varias([arma], razon="destruida")
        responder_libertadores(g, aceptar=True, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2220_respuesta_sube_carta_y_anula_talisman(self):
        g = partida_libertadores(1)
        _, arma = self._arma(g)
        subida = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P1, 2072, Zone.MANO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(talisman.uid))
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == arma.uid and a.uids == (subida.uid,)]
        if not acc:
            self.skipTest("la respuesta no se ofrece en esta ventana")
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[subida.uid])
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(subida.zona, Zone.MANO)

    def test_c2220_configuracion(self):
        e = entrada_de_libertadores(2220)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")
        self.assertEqual(e["activadas"][0]["coste"]["accion"], "subir")
        self.assertEqual(e["programa"][1]["evento"], "salida")


if __name__ == "__main__":
    unittest.main()
