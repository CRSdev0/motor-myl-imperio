"""Lote 29 de Libertadores: Carcosa."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, eventos_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores29(unittest.TestCase):
    # ------------------------------------------------------------ 2245
    def test_c2245_etb_destierra_no_oro_y_roba(self):
        g = partida_libertadores(1)
        carcosa = colocar_libertadores(g, P0, 2245, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (carcosa,))
        responder_libertadores(g, opcion="desterrar_no_oro", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2245_etb_destierra_talisman_de_la_mano(self):
        g = partida_libertadores(1)
        carcosa = colocar_libertadores(g, P0, 2245, Zone.LINEA_APOYO)
        talisman = colocar_libertadores(g, P1, 2117, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (carcosa,))
        responder_libertadores(g, opcion="mano", elegir=[talisman.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)

    def test_c2245_salida_oponente_bota_cuatro(self):
        g = partida_libertadores(1)
        carcosa = colocar_libertadores(g, P0, 2245, Zone.LINEA_APOYO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.destruir_varias([carcosa], razon="destruida")
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c2245_comienzo_turno_propio_y_oponente_conectados(self):
        e = entrada_de_libertadores(2245)
        eventos = [(p.get("evento"), p.get("turno")) for p in e["programa"]]
        self.assertIn(("comienzo_turno", "propio"), eventos)
        self.assertIn(("comienzo_turno", "oponente"), eventos)

    def test_c2245_roba_en_los_dos_disparos_de_destierro(self):
        e = entrada_de_libertadores(2245)
        destierros = [p for p in e["programa"]
                      if p.get("evento") in ("etb", "comienzo_turno")
                      and p.get("turno") in (None, "oponente")]
        self.assertEqual(len(destierros), 2)
        for paso in destierros:
            self.assertEqual(paso["pasos"][-1]["v"], "robar")

    # ------------------------------------------------------------ 2248
    def test_c2248_portador_mas2_e_indesterrable(self):
        from myl.engine import continuas as C
        from myl.engine.keywords import KW_INDESTERRABLE
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2248, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador) & KW_INDESTERRABLE)

    def test_c2248_prohibe_jugar_carta_oponente_y_roba(self):
        from myl.engine import continuas as C
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2248, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2057, Zone.MANO)
        colocar_libertadores(g, P1, 2035, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        from plantilla_libertadores import activaciones_libertadores
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertFalse(g.puede_jugar_carta(P1, objetivo)[0])
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 1])

    def test_c2248_entrada_del_catalogo(self):
        e = entrada_de_libertadores(2248)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")


if __name__ == "__main__":
    unittest.main()
