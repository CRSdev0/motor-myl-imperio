"""Lote 17 de Libertadores: Vicente Benavides, Cueva de Xalpen, Espíritu
Desafiante y Abrazo de Maipú."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores17(unittest.TestCase):
    # ------------------------------------------------------------ 2143
    def test_c2143_etb_sube_arma_y_aliado(self):
        g = partida_libertadores(1)
        vicente = colocar_libertadores(g, P0, 2143, Zone.MANO)
        arma = colocar_libertadores(g, P0, 2012, Zone.CEMENTERIO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, vicente)
        responder_libertadores(g)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c2143_activa_desterrarse_mostrar_y_botar(self):
        g = partida_libertadores(1)
        vicente = colocar_libertadores(g, P0, 2143, Zone.LINEA_DEFENSA)
        mostrado = colocar_libertadores(g, P0, 2001, Zone.MANO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, vicente)[0])
        responder_libertadores(g, elegir=[mostrado.uid])
        self.assertIs(vicente.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 1)

    # ------------------------------------------------------------ 2208
    def test_c2208_busca_arma_o_totem_coste_2(self):
        g = partida_libertadores(1)
        cueva = colocar_libertadores(g, P0, 2208, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2193, Zone.CASTILLO)
        g.aplicar([x for x in activaciones_libertadores(g, cueva)
                   if x.objetivo == 0][0])
        responder_libertadores(g, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)

    def test_c2208_duplica_fuerza(self):
        g = partida_libertadores(1)
        cueva = colocar_libertadores(g, P0, 2208, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.aplicar([x for x in activaciones_libertadores(g, cueva)
                   if x.objetivo == 3][0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 5 * 2)

    def test_c2208_fija_fuerza_0(self):
        g = partida_libertadores(1)
        cueva = colocar_libertadores(g, P0, 2208, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.aplicar([x for x in activaciones_libertadores(g, cueva)
                   if x.objetivo == 2][0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(g.fuerza_efectiva(aliado), 0)

    # ------------------------------------------------------------ 2257
    def test_c2257_etb_busca_talisman(self):
        g = partida_libertadores(1)
        espiritu = colocar_libertadores(g, P0, 2257, Zone.MANO)
        talisman = colocar_libertadores(g, P0, 2117, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, espiritu)
        responder_libertadores(g, elegir=[talisman.uid])
        self.assertIs(talisman.zona, Zone.MANO)

    def test_c2257_respuesta_anula_carta(self):
        g = partida_libertadores(1)
        espiritu = colocar_libertadores(g, P1, 2257, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2117, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == espiritu.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(espiritu.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 2177
    def test_c2257_respuesta_cancela_habilidad(self):
        e = entrada_de_libertadores(2257)
        self.assertEqual(e["activadas"][1]["respuesta"]["categoria"],
                         "cancelar")

    # ------------------------------------------------------------ 2177
    def test_c2177_baraja_cementerio_y_destierro_y_roba_tres(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2177, Zone.MANO)
        cementerio = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        destierro = colocar_libertadores(g, P0, 2045, Zone.DESTIERRO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        g.aplicar(Action.elegir_cartas((cementerio.uid,)))
        g.aplicar(Action.elegir_cartas((destierro.uid,)))
        self.assertIs(cementerio.zona, Zone.CASTILLO)
        self.assertIs(destierro.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)
        self.assertIs(talisman.zona, Zone.DESTIERRO)

    def test_c2177_al_ser_anulado_genera_oro(self):
        e = entrada_de_libertadores(2177)
        self.assertEqual(e["al_ser_anulado"][0]["v"], "generar_oro")


if __name__ == "__main__":
    unittest.main()
