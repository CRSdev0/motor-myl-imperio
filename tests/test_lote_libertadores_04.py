"""Lote 4 de Libertadores: ETB, activadas y continuas de coste bajo.

Cartas: 2039 Hijo de la Tierra, 2058 Sirena Chilota, 2132 Mateo de Toro y
Zambrano, 2149 Luisa Recabarren, 2090 Manuel Bulnes y 2050 Capitán O'Brien.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores04(unittest.TestCase):
    # ------------------------------------------------------------ 2039
    def test_c2039_etb_baraja_todas_las_oponentes_de_coste_3(self):
        g = partida_libertadores(1)
        hijo = colocar_libertadores(g, P0, 2039, Zone.MANO)
        barata = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        media = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)
        cara = colocar_libertadores(g, P1, 2154, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, hijo)
        responder_libertadores(g)
        self.assertIs(barata.zona, Zone.CASTILLO)
        self.assertIs(media.zona, Zone.CASTILLO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c2039_activa_desterrar_mano_y_robar(self):
        g = partida_libertadores(1)
        hijo = colocar_libertadores(g, P0, 2039, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        activar_libertadores(g, hijo)
        responder_libertadores(g)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2039_continuo_sacerdotes_mas2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2039, Zone.LINEA_DEFENSA)
        sacerdote = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(sacerdote), 2 + 2)

    # ------------------------------------------------------------ 2058
    def test_c2058_etb_busca_aliado_y_oro(self):
        g = partida_libertadores(1)
        sirena = colocar_libertadores(g, P0, 2058, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        oro = colocar_libertadores(g, P0, 2036, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, sirena)
        responder_libertadores(g, elegir=[aliado.uid, oro.uid])
        mano = [c.uid for c in g.state.jugadores[P0].zona(Zone.MANO)]
        self.assertIn(aliado.uid, mano)
        self.assertIn(oro.uid, mano)

    def test_c2058_continuo_aliados_oponentes_menos1(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2058, Zone.LINEA_DEFENSA)
        oponente = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(oponente), 5 - 1)

    def test_c2058_momentos_guerra(self):
        e = entrada_de_libertadores(2058)
        self.assertEqual(e["momentos_jugar"], ["guerra"])

    # ------------------------------------------------------------ 2132
    def test_c2132_etb_roba_una(self):
        g = partida_libertadores(1)
        mateo = colocar_libertadores(g, P0, 2132, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, mateo)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2132_activa_juega_arma_del_cementerio(self):
        g = partida_libertadores(1)
        mateo = colocar_libertadores(g, P0, 2132, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2012, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        activar_libertadores(g, mateo, elegir=[arma.uid])
        responder_libertadores(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    # ------------------------------------------------------------ 2149
    def test_c2149_etb_pierde_habilidad_hasta_proximo_turno(self):
        g = partida_libertadores(1)
        luisa = colocar_libertadores(g, P0, 2149, Zone.MANO)
        objetivo = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, luisa)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c2149_activa_robar(self):
        g = partida_libertadores(1)
        luisa = colocar_libertadores(g, P0, 2149, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        self.assertTrue(activaciones_libertadores(g, luisa))
        activar_libertadores(g, luisa, indice=1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2149_activa_desterrar_coste_1(self):
        g = partida_libertadores(1)
        luisa = colocar_libertadores(g, P0, 2149, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2025, Zone.LINEA_DEFENSA)
        activar_libertadores(g, luisa, indice=0, elegir=[objetivo.uid])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2090
    def test_c2090_etb_roba_y_baraja_una_de_la_mano(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2090, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, manuel)
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 0)

    def test_c2090_fuerza_por_cada_arma(self):
        g = partida_libertadores(1)
        manuel = colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        colocar_libertadores(g, P0, 2159, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(manuel), 1 + 2)

    def test_c2090_armados_no_pierden_habilidad(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2090, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        armado = colocar_libertadores(g, P0, 2066, Zone.LINEA_DEFENSA)
        armado.armas.append(arma.uid)
        E.perder_habilidad(g, P1, carta=armado.uid)
        self.assertFalse(C.silenciada(g, armado))

    # ------------------------------------------------------------ 2050
    def test_c2050_etb_convierte_oro_o_coste_2(self):
        g = partida_libertadores(1)
        obrien = colocar_libertadores(g, P0, 2050, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, obrien)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c2050_fase_final_reparte_por_fuerza(self):
        e = entrada_de_libertadores(2050)
        paso = next(p for p in e["programa"]
                    if p["evento"] == "fase_final")
        self.assertEqual(paso["n"], {"tipo": "fuerza_carta",
                                     "carta": "fuente"})
        self.assertEqual([v["v"] for v in paso["verbos"]],
                         ["barajar", "desterrar"])


if __name__ == "__main__":
    unittest.main()
