"""Lote 26 de Libertadores: Millalobo (2005/2171) y San Martín."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE, KW_INDESTERRABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, def_de_libertadores,
    entrada_de_libertadores, jugar_libertadores, neutralizar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores26(unittest.TestCase):
    # ------------------------------------------------------------ 2005
    def test_c2005_etb_genera_oro_y_destierra(self):
        g = partida_libertadores(1)
        millalobo = colocar_libertadores(g, P0, 2005, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, millalobo)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2005_aliados_oponentes_menos2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2005, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        aliado = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 6 - 2)

    def test_c2005_indesterrable_y_sin_perder_habilidad(self):
        g = partida_libertadores(1)
        millalobo = colocar_libertadores(g, P0, 2005, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, millalobo) & KW_INDESTERRABLE)
        e = entrada_de_libertadores(2005)
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "perder_habilidad")

    def test_c2005_comienzo_vigilia_oponente(self):
        e = entrada_de_libertadores(2005)
        eventos = {(p.get("evento"), p.get("turno")) for p in e["programa"]}
        self.assertIn(("comienzo_vigilia", "oponente"), eventos)

    # ------------------------------------------------------------ 2171
    def test_c2171_etb_genera_oro_y_destierra(self):
        g = partida_libertadores(1)
        millalobo = colocar_libertadores(g, P0, 2171, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, millalobo)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2171_aliados_oponentes_menos2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2171, Zone.LINEA_DEFENSA)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        aliado = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 6 - 2)

    def test_c2171_indesterrable_y_sin_perder_habilidad(self):
        g = partida_libertadores(1)
        millalobo = colocar_libertadores(g, P0, 2171, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, millalobo) & KW_INDESTERRABLE)
        e = entrada_de_libertadores(2171)
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "perder_habilidad")

    def test_c2171_comienzo_vigilia_oponente(self):
        e = entrada_de_libertadores(2171)
        eventos = {(p.get("evento"), p.get("turno")) for p in e["programa"]}
        self.assertIn(("comienzo_vigilia", "oponente"), eventos)

    # ------------------------------------------------------------ 2019
    def test_c2019_imbloqueable(self):
        g = partida_libertadores(1)
        san_martin = colocar_libertadores(g, P0, 2019, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, san_martin) & KW_IMBLOQUEABLE)

    def test_c2019_etb_muestra_dos_armas(self):
        g = partida_libertadores(1)
        san_martin = colocar_libertadores(g, P0, 2019, Zone.MANO)
        arma1 = colocar_libertadores(g, P0, 2012, Zone.CASTILLO)
        arma2 = colocar_libertadores(g, P0, 2178, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, san_martin)
        self.assertIs(arma1.zona, Zone.MANO)
        self.assertIs(arma2.zona, Zone.MANO)

    def test_c2019_respuesta_anula_talisman_barato(self):
        g = partida_libertadores(1)
        san_martin = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2117, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == san_martin.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(san_martin.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
