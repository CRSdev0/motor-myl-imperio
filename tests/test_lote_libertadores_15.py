"""Lote 15 de Libertadores: Hanuch, Forma Canina, Chupilca, Ahu Tongariki y Veborg."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, jugar_libertadores,
    partida_libertadores, poner_oro_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores15(unittest.TestCase):
    # ------------------------------------------------------------ 2153
    def test_c2153_etb_baraja_tres_y_roba(self):
        g = partida_libertadores(1)
        hanuch = colocar_libertadores(g, P0, 2153, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, hanuch)
        responder_libertadores(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2153_al_buscar_en_castillo_rival_gana_fuerza(self):
        g = partida_libertadores(1)
        hanuch = colocar_libertadores(g, P0, 2153, Zone.LINEA_DEFENSA)
        mandinga = colocar_libertadores(g, P0, 2070, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        ajeno = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, mandinga)[0])
        responder_libertadores(g, elegir=[propio.uid, ajeno.uid])
        self.assertEqual(g.fuerza_efectiva(hanuch), 1 + 1)

    # ------------------------------------------------------------ 2158
    def test_c2158_etb_roba_y_oponente_bota_por_coste_1_o_mas(self):
        g = partida_libertadores(1)
        forma = colocar_libertadores(g, P0, 2158, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, forma)
        self.assertIs(forma.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].zona(Zone.MANO)), 1)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 4)

    def test_c2158_activa_desterrar_dos_para_subir(self):
        g = partida_libertadores(1)
        forma = colocar_libertadores(g, P0, 2158, Zone.CEMENTERIO)
        a = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        b = colocar_libertadores(g, P0, 2045, Zone.CEMENTERIO)
        acciones = [x for x in activaciones_libertadores(g, forma)
                    if forma.uid not in x.uids]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertIs(forma.zona, Zone.MANO)
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIs(b.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2189
    def test_c2189_etb_roba_una(self):
        g = partida_libertadores(1)
        oro = colocar_libertadores(g, P0, 2189, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        poner_oro_libertadores(g, oro)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2189_desterrarlo_dos_aliados_mas2(self):
        g = partida_libertadores(1)
        oro = colocar_libertadores(g, P0, 2189, Zone.RESERVA_ORO)
        a = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        g.aplicar([x for x in activaciones_libertadores(g, oro)
                   if x.objetivo == 0][0])
        responder_libertadores(g, elegir=[a.uid])
        self.assertEqual(g.fuerza_efectiva(a), 5 + 2)
        self.assertIs(oro.zona, Zone.DESTIERRO)

    def test_c2189_un_aliado_gana_furia_o_indestructible(self):
        g = partida_libertadores(1)
        oro = colocar_libertadores(g, P0, 2189, Zone.RESERVA_ORO)
        a = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.aplicar([x for x in activaciones_libertadores(g, oro)
                   if x.objetivo == 1][0])
        responder_libertadores(g, opcion="furia", elegir=[a.uid])
        self.assertTrue(C.keywords_con_auras(g, a) & KW_FURIA)

    # ------------------------------------------------------------ 2222
    def test_c2222_etb_baraja_coste_2_o_menos(self):
        g = partida_libertadores(1)
        tongariki = colocar_libertadores(g, P0, 2222, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, tongariki)
        responder_libertadores(g, opcion="barajar", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c2222_debiles_pierden_furia_y_fuerza(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2222, Zone.LINEA_APOYO)
        debil = colocar_libertadores(g, P1, 2025, Zone.LINEA_DEFENSA)
        self.assertFalse(C.keywords_con_auras(g, debil) & KW_FURIA)
        self.assertEqual(g.fuerza_efectiva(debil), 2 - 1)

    def test_c2222_tus_aliados_indestructibles(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2222, Zone.LINEA_APOYO)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, propio) & KW_INDESTRUCTIBLE)

    def test_c2222_no_puede_ser_anulado(self):
        g = partida_libertadores(1)
        tongariki = colocar_libertadores(g, P0, 2222, Zone.LINEA_APOYO)
        self.assertIn("anular", g.habilidades[tongariki.def_id].get(
            "inmunidades", []))

    # ------------------------------------------------------------ 2239
    def test_c2239_etb_muestra_aliado_y_oro(self):
        g = partida_libertadores(1)
        veborg = colocar_libertadores(g, P0, 2239, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        oro = colocar_libertadores(g, P0, 2036, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, veborg)
        responder_libertadores(g)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(oro.zona, Zone.MANO)

    def test_c2239_respuesta_anula_talisman_barato(self):
        g = partida_libertadores(1)
        veborg = colocar_libertadores(g, P1, 2239, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2117, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, talisman)
        acc = [a for a in g.acciones_legales(P1)
               if a.tipo.name == "ACTIVAR_HABILIDAD"
               and a.uid == veborg.uid]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(veborg.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
