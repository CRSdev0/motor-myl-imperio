"""Lote 22 de Libertadores: Trapelacucha, Ignacio Carrera Pinto, La Estrella
Solitaria e Hijo de la Rebeldía."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, poner_oro_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores22(unittest.TestCase):
    # ------------------------------------------------------------ 2164
    def test_c2164_etb_sube_dos_no_talisman(self):
        g = partida_libertadores(1)
        trapelacucha = colocar_libertadores(g, P0, 2164, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        poner_oro_libertadores(g, trapelacucha)
        responder_libertadores(g, opcion="subir",
                               elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.MANO)

    def test_c2164_etb_roba_una(self):
        g = partida_libertadores(1)
        trapelacucha = colocar_libertadores(g, P0, 2164, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, trapelacucha)
        responder_libertadores(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2164_activa_baraja_y_desterrar_cementerios(self):
        g = partida_libertadores(1)
        trapelacucha = colocar_libertadores(g, P0, 2164, Zone.RESERVA_ORO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2057, Zone.CEMENTERIO)
        g.aplicar(activaciones_libertadores(g, trapelacucha)[0])
        g.aplicar(Action.elegir_cartas((uno.uid,)))
        g.aplicar(Action.elegir_cartas((uno.uid,)))  # confirma el parcial
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        zonas = {uno.zona, otro.zona}
        self.assertEqual(zonas, {Zone.CASTILLO, Zone.DESTIERRO})

    # ------------------------------------------------------------ 2187
    def test_c2187_etb_busca_coste_1_y_lo_juega_gratis(self):
        g = partida_libertadores(1)
        pinto = colocar_libertadores(g, P0, 2187, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        jugar_libertadores(g, pinto)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c2187_jugar_arma_baraja_coste_2(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2187, Zone.LINEA_DEFENSA)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2012, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, arma, objetivo=portador.uid)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2187_salida_busca_coste_1_y_lo_juega_gratis(self):
        g = partida_libertadores(1)
        pinto = colocar_libertadores(g, P0, 2187, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        g.destruir_varias([pinto], razon="destruida")
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 2204
    def test_c2204_paga_oro_y_busca_carta(self):
        g = partida_libertadores(1)
        estrella = colocar_libertadores(g, P0, 2204, Zone.RESERVA_ORO)
        carta = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, estrella)[0])
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)

    def test_c2204_demas_oros_protegidos(self):
        e = entrada_de_libertadores(2204)
        r = next(r for r in e["restricciones"]
                 if r["clave"] == "restr:estrella_solitaria_demas_oros_a_salvo")
        self.assertTrue(r["excluye_fuente"])
        self.assertEqual(r["fuentes_bloqueadas"], "talisman_oponente")

    def test_c2204_aliados_no_pierden_habilidad(self):
        e = entrada_de_libertadores(2204)
        r = next(
            r for r in e["restricciones"]
            if r["clave"] == "restr:estrella_solitaria_aliados_sin_perder_habilidad")
        self.assertEqual(r["prohibe"], "perder_habilidad")

    # ------------------------------------------------------------ 2181
    def test_c2181_desterrado_busca_carta(self):
        g = partida_libertadores(1)
        hijo = colocar_libertadores(g, P0, 2181, Zone.LINEA_DEFENSA)
        carta = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.desterrar_varias([hijo], razon="desterrada")
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.MANO)

    def test_c2181_aliados_deben_atacar(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2181, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        obligados = C.atacantes_obligados(g, P0) \
            if hasattr(C, "atacantes_obligados") else g.atacantes_obligados(P0)
        self.assertIn(aliado, obligados)

    def test_c2181_furia_e_imbloqueable_impresas(self):
        g = partida_libertadores(1)
        hijo = colocar_libertadores(g, P0, 2181, Zone.LINEA_DEFENSA)
        kw = C.keywords_con_auras(g, hijo)
        self.assertTrue(kw & KW_FURIA)
        self.assertTrue(kw & KW_IMBLOQUEABLE)

    def test_c2181_al_ser_anulado_busca(self):
        e = entrada_de_libertadores(2181)
        self.assertEqual(e["al_ser_anulado"][0]["v"], "buscar")


if __name__ == "__main__":
    unittest.main()
