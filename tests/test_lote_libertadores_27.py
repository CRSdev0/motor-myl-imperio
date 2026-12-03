"""Lote 27 de Libertadores: Dragón Dorado, Pintura Sagrada, Empanada y Pebre."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores27(unittest.TestCase):
    # ------------------------------------------------------------ 2246
    def test_c2246_anula_y_baraja_tantas_como_coste(self):
        g = partida_libertadores(1)
        dragon = colocar_libertadores(g, P1, 2246, Zone.MANO)
        mano1 = colocar_libertadores(g, P1, 2001, Zone.MANO)
        mano2 = colocar_libertadores(g, P1, 2057, Zone.MANO)
        talisman = colocar_libertadores(g, P0, 2155, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "JUGAR_CARTA" and a.uid == dragon.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[talisman.uid])
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(dragon.zona, Zone.DESTIERRO)
        self.assertIs(mano1.zona, Zone.CASTILLO)
        self.assertIs(mano2.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 2221
    def test_c2221_etb_busca_carta_al_cementerio(self):
        g = partida_libertadores(1)
        pintura = colocar_libertadores(g, P0, 2221, Zone.MANO)
        carta = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, pintura)
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.CEMENTERIO)

    def test_c2221_fase_final_baraja_del_cementerio(self):
        g = partida_libertadores(1)
        pintura = colocar_libertadores(g, P0, 2221, Zone.RESERVA_ORO)
        carta = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        g.disparar_evento_lote("fase_final", (pintura,))
        responder_libertadores(g, opcion="barajar", elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.CASTILLO)

    def test_c2221_fase_final_destierra_del_cementerio(self):
        g = partida_libertadores(1)
        pintura = colocar_libertadores(g, P0, 2221, Zone.RESERVA_ORO)
        carta = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        g.disparar_evento_lote("fase_final", (pintura,))
        responder_libertadores(g, opcion="desterrar", elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2251
    def test_c2251_etb_busca_pebre(self):
        g = partida_libertadores(1)
        empanada = colocar_libertadores(g, P0, 2251, Zone.MANO)
        pebre = colocar_libertadores(g, P0, 2254, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, empanada)
        responder_libertadores(g, elegir=[pebre.uid])
        self.assertIs(pebre.zona, Zone.MANO)

    def test_c2251_activa_descarta_y_roba(self):
        g = partida_libertadores(1)
        empanada = colocar_libertadores(g, P0, 2251, Zone.RESERVA_ORO)
        descarte = colocar_libertadores(g, P0, 2001, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, empanada)[0])
        responder_libertadores(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2251_con_pebre_aliados_mas1_e_imbloqueables(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2251, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2254, Zone.RESERVA_ORO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 5 + 1)
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_IMBLOQUEABLE)

    # ------------------------------------------------------------ 2254
    def test_c2254_etb_busca_empanada_y_anticucho(self):
        g = partida_libertadores(1)
        pebre = colocar_libertadores(g, P0, 2254, Zone.MANO)
        empanada = colocar_libertadores(g, P0, 2251, Zone.CASTILLO)
        anticucho = colocar_libertadores(g, P0, 2252, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, pebre)
        responder_libertadores(g, elegir=[empanada.uid, anticucho.uid])
        self.assertIs(empanada.zona, Zone.MANO)
        self.assertIs(anticucho.zona, Zone.MANO)

    def test_c2254_destruye_oro_y_juega_anticucho_con_descuento(self):
        g = partida_libertadores(1)
        pebre = colocar_libertadores(g, P0, 2254, Zone.RESERVA_ORO)
        oro = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        anticucho = colocar_libertadores(g, P0, 2252, Zone.MANO)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, pebre)[0])
        responder_libertadores(g, elegir=[anticucho.uid])
        self.assertIn(oro.zona, (Zone.CEMENTERIO, Zone.ORO_PAGADO))
        self.assertIs(anticucho.zona, Zone.LINEA_APOYO)
        self.assertIn(anticucho.uid, portador.armas)


if __name__ == "__main__":
    unittest.main()
