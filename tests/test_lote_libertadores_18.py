"""Lote 18 de Libertadores: Aurora de Chile, Voladora, Calfucurá y Calchona."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores18(unittest.TestCase):
    # ------------------------------------------------------------ 2036
    def test_c2036_etb_roba_una(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.MANO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        poner_oro_libertadores(g, aurora)
        robos = [e for e in eventos_libertadores(g, "robar")
                 if e.datos.get("n") == 1]
        self.assertTrue(robos)

    def test_c2036_salida_busca_dos_oros_uno_pagado_uno_mano(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.RESERVA_ORO)
        oro1 = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        oro2 = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        g.destruir_varias([aurora], razon="destruida")
        responder_libertadores(g, elegir=[oro1.uid])
        responder_libertadores(g, elegir=[oro2.uid])
        self.assertIs(oro1.zona, Zone.ORO_PAGADO)
        self.assertIs(oro2.zona, Zone.MANO)

    def test_c2036_no_busca_otra_aurora(self):
        g = partida_libertadores(1)
        aurora = colocar_libertadores(g, P0, 2036, Zone.RESERVA_ORO)
        otra = colocar_libertadores(g, P0, 2036, Zone.CASTILLO)
        g.destruir_varias([aurora], razon="destruida")
        self.assertIs(otra.zona, Zone.CASTILLO)

    def test_c2036_restriccion_talismanes_oponentes_en_tu_turno(self):
        e = entrada_de_libertadores(2036)
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_afectado")
        self.assertEqual(r["fuentes_bloqueadas"], "talisman_oponente")
        self.assertEqual(r["condiciones"][0]["tipo"], "turno_propio")

    # ------------------------------------------------------------ 2027
    def test_c2027_no_puede_ser_anulado(self):
        self.assertEqual(entrada_de_libertadores(2027)["inmunidades"],
                         ["anular"])

    def test_c2027_busca_no_talisman_y_genera_oro(self):
        g = partida_libertadores(1)
        voladora = colocar_libertadores(g, P0, 2027, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2038, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(voladora.uid))
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c2027_cementerio_paga_oro_y_busca_dos_tipos(self):
        g = partida_libertadores(1)
        voladora = colocar_libertadores(g, P0, 2027, Zone.CEMENTERIO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        totem = colocar_libertadores(g, P0, 2013, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, voladora)[0])
        responder_libertadores(g, elegir=[aliado.uid, totem.uid])
        self.assertIs(voladora.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.MANO)

    # ------------------------------------------------------------ 2062
    def test_c2062_furia_impresa(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, calfucura) & KW_FURIA)

    def test_c2062_etb_busca_dos_aliados_de_distinto_coste(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        caro = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        jugar_libertadores(g, calfucura)
        responder_libertadores(g, elegir=[barato.uid, caro.uid])
        self.assertIs(barato.zona, Zone.MANO)
        self.assertIs(caro.zona, Zone.MANO)

    def test_c2062_no_admite_dos_del_mismo_coste(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        otro = colocar_libertadores(g, P0, 2022, Zone.CEMENTERIO)
        jugar_libertadores(g, calfucura)
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)

    def test_c2062_genera_oro_para_aliados_o_armas(self):
        g = partida_libertadores(1)
        calfucura = colocar_libertadores(g, P0, 2062, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, calfucura)[0])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    # ------------------------------------------------------------ 2069
    def test_c2069_etb_destruye_hasta_dos_cuyos_costes_sumen_tres(self):
        g = partida_libertadores(1)
        calchona = colocar_libertadores(g, P0, 2069, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2057, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, calchona)
        responder_libertadores(g, elegir=[barato.uid, caro.uid])
        self.assertIs(barato.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.CEMENTERIO)

    def test_c2069_buscar_en_castillo_oponente_destierra_dos(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2069, Zone.LINEA_DEFENSA)
        voladora = colocar_libertadores(g, P0, 2027, Zone.CEMENTERIO)
        buscada = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        coste = colocar_libertadores(g, P0, 2057, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, voladora)[0])
        responder_libertadores(g, elegir=[buscada.uid, coste.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 1)


if __name__ == "__main__":
    unittest.main()
