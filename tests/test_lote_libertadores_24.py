"""Lote 24 de Libertadores: Aku Aku, El Trauco, Abordaje y Orígenes."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, def_de_libertadores,
    eventos_libertadores, jugar_libertadores, neutralizar_libertadores,
    partida_libertadores, relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores24(unittest.TestCase):
    # ------------------------------------------------------------ 2227
    def test_c2227_furia_impresa(self):
        g = partida_libertadores(1)
        aku = colocar_libertadores(g, P0, 2227, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, aku) & KW_FURIA)

    def test_c2227_etb_juega_aliado_del_cementerio_con_descuento(self):
        g = partida_libertadores(1)
        aku = colocar_libertadores(g, P0, 2227, Zone.MANO)
        aliado = relleno_libertadores(
            g, P0, Zone.CEMENTERIO, 1, tipo=CardType.ALIADO)[0]
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, aku)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c2227_dano_combate_destierra_por_fuerza(self):
        g = partida_libertadores(1)
        aku = colocar_libertadores(g, P0, 2227, Zone.LINEA_ATAQUE)
        objetivo = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        g.disparar_evento_lote("dano_combate", (aku,))
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 1)

    # ------------------------------------------------------------ 2175
    def test_c2175_destruye_cartas_oponentes_de_coste_1(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2175, Zone.LINEA_DEFENSA)
        barato1 = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        barato2 = colocar_libertadores(g, P1, 2092, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, trauco)[0])
        self.assertIs(barato1.zona, Zone.CEMENTERIO)
        self.assertIs(barato2.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c2175_destierra_carta_oponente_no_oro(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2175, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, trauco)[1])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2175_busca_aliado_y_genera_oro(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2175, Zone.LINEA_DEFENSA)
        aliado = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        # Antes se indexaba la tercera oferta (lista que cambia segun
        # existan blancos para las otras ramas). Seleccion exacta por raiz.
        indices={i for i,x in enumerate(g._activadas_de(trauco))
                 if x.get("clave")=="activada:trauco_busca_aliado_y_oro"}
        opciones=[a for a in activaciones_libertadores(g, trauco)
                  if (a.objetivo or 0) in indices]
        self.assertEqual(len(opciones),1)
        g.aplicar(opciones[0])
        responder_libertadores(g, opcion="castillo_propio", elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    # ------------------------------------------------------------ 2199
    def test_c2199_convierte_carta_en_aliado_fuerza_0_oponente(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2199, Zone.MANO)
        carta = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[carta.uid])
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.controller, P1)
        self.assertEqual(g.fuerza_efectiva(carta), 0)
        self.assertTrue(
            C.keywords_con_auras(g, carta) & KW_INDESTRUCTIBLE)

    def test_c2199_habilidad_concedida_debilita_aliados(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2199, Zone.MANO)
        carta = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        neutralizar_libertadores(g, def_de_libertadores(2045))
        otro = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        jugar_libertadores(g, talisman)
        responder_libertadores(g, elegir=[carta.uid])
        self.assertEqual(g.fuerza_efectiva(otro), 6 - 2)

    # ------------------------------------------------------------ 2216
    def test_c2216_etb_baraja_cementerios_y_roba_dos(self):
        g = partida_libertadores(1)
        origenes = colocar_libertadores(g, P0, 2216, Zone.LINEA_DEFENSA)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("etb", (origenes,))
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2216_momentos_para_jugarlo(self):
        e = __import__("plantilla_libertadores").entrada_de_libertadores(2216)
        self.assertEqual(e["momentos_jugar"],
                         ["bloqueo", "fase_final_propia"])

    def test_c2216_agrupacion_sube_desde_cementerio(self):
        g = partida_libertadores(1)
        origenes = colocar_libertadores(g, P0, 2216, Zone.CEMENTERIO)
        descarte = colocar_libertadores(g, P0, 2001, Zone.MANO)
        g.state.tp = TP.AGRUPACION
        g.state.ventana_fase = "agrupacion_propia"
        g.aplicar(activaciones_libertadores(g, origenes)[0])
        responder_libertadores(g, elegir=[descarte.uid])
        self.assertIs(origenes.zona, Zone.MANO)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
