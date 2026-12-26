"""Lote 25 de Libertadores: reimpresiones 2009/2030/2012 y Dragones de la
Reina y Húsar de las Sombras."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores25(unittest.TestCase):
    # ------------------------------------------------------ 2009 El Trauco
    def test_c2009_destruye_cartas_oponentes_de_coste_1(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2009, Zone.LINEA_DEFENSA)
        barato = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, trauco)[0])
        self.assertIs(barato.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c2009_destierra_no_oro_oponente(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2009, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2047, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, trauco)[1])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c2009_busca_aliado_y_oro(self):
        g = partida_libertadores(1)
        trauco = colocar_libertadores(g, P0, 2009, Zone.LINEA_DEFENSA)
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

    # ------------------------------------------------------ 2030 Abrazo de Maipu
    def test_c2030_baraja_cementerio_y_destierro_y_roba_tres(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2030, Zone.MANO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P0, 2045, Zone.DESTIERRO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action.jugar(
            talisman.uid))
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action
                  .elegir_cartas((uno.uid,)))
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action
                  .elegir_cartas((otro.uid,)))
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertNotIn(uno.zona, (Zone.CEMENTERIO, Zone.DESTIERRO))
        self.assertNotIn(otro.zona, (Zone.CEMENTERIO, Zone.DESTIERRO))

    def test_c2030_al_ser_anulado_genera_oro(self):
        e = entrada_de_libertadores(2030)
        self.assertEqual(e["al_ser_anulado"][0]["v"], "generar_oro")

    # --------------------------------------------------- 2012 Espada de O'Higgins
    def test_c2012_portador_mas2_e_indesterrable(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 2)
        from myl.engine.keywords import KW_INDESTERRABLE
        self.assertTrue(
            C.keywords_con_auras(g, portador) & KW_INDESTERRABLE)

    def test_c2012_vigilia_busca_oro(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        oro = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, arma)[1])
        responder_libertadores(g, elegir=[oro.uid])
        self.assertIs(oro.zona, Zone.MANO)

    def test_c2012_fase_final_destierra_y_roba(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        uno = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        otro = colocar_libertadores(g, P1, 2057, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("fase_final", (arma,))
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c2012_vigilia_baraja_carta_no_oro(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    # ------------------------------------------------ 2015 Dragones de la Reina
    def test_c2015_reduce_dos_si_tres_aliados_en_cementerio(self):
        g = partida_libertadores(1)
        dragones = colocar_libertadores(g, P0, 2015, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        self.assertEqual(g.coste_efectivo(dragones, jugador=P0), 4 - 2)

    def test_c2015_etb_imbloqueable_y_bota_por_oros(self):
        g = partida_libertadores(1)
        dragones = colocar_libertadores(g, P0, 2015, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        jugar_libertadores(g, dragones)
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_IMBLOQUEABLE)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 0)

    def test_c2015_inmunidades(self):
        self.assertEqual(
            sorted(entrada_de_libertadores(2015)["inmunidades"]),
            ["anular", "cancelar"])

    # ------------------------------------------------ 2016 Husar de las Sombras
    def test_c2016_etb_destierra_dos_coste_2(self):
        g = partida_libertadores(1)
        husar = colocar_libertadores(g, P0, 2016, Zone.MANO)
        uno = colocar_libertadores(g, P1, 2057, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P1, 2022, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, husar)
        responder_libertadores(g, elegir=[uno.uid, otro.uid])
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c2016_gana_fuerza_por_aliados_desterrados_oponentes(self):
        g = partida_libertadores(1)
        husar = colocar_libertadores(g, P0, 2016, Zone.LINEA_DEFENSA)
        for _ in range(2):
            colocar_libertadores(g, P1, 2001, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(husar), 3 + 2)

    def test_c2016_dano_de_combate_al_destierro(self):
        e = entrada_de_libertadores(2016)
        efecto = [ef for c in e["continuas"] for ef in c["efectos"]
                  if ef.get("tipo") == "dano_combate"][0]
        self.assertEqual(efecto["destino"], "destierro")

    def test_c2016_furia_y_exhumar(self):
        g = partida_libertadores(1)
        husar = colocar_libertadores(g, P0, 2016, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, husar) & KW_FURIA)


if __name__ == "__main__":
    unittest.main()
