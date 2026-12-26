"""Lote 48 de Libertadores: La Fiura y Duelo a Siete Pasos."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores48(unittest.TestCase):
    # ------------------------------------------------------------ 2112
    def test_c2112_baraja_mano_y_busca_mismo_tipo_al_destierro(self):
        g = partida_libertadores(1)
        fiura = colocar_libertadores(g, P0, 2112, Zone.LINEA_DEFENSA)
        en_mano = colocar_libertadores(g, P0, 2018, Zone.MANO)
        buscada = colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, fiura)[0])
        responder_libertadores(g, opcion="propio_destierro",
                               elegir=[buscada.uid])
        self.assertIs(buscada.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.CASTILLO)
        self.assertIs(fiura.zona, Zone.LINEA_DEFENSA)

    def test_c2112_si_busca_el_trauco_roba_una(self):
        g = partida_libertadores(1)
        fiura = colocar_libertadores(g, P0, 2112, Zone.LINEA_DEFENSA)
        en_mano = colocar_libertadores(g, P0, 2018, Zone.MANO)
        trauco = colocar_libertadores(g, P0, 2175, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.aplicar(next(a for a in activaciones_libertadores(g, fiura)
                      if a.objetivo == 1))
        responder_libertadores(g, elegir=[trauco.uid])
        self.assertIs(trauco.zona, Zone.CEMENTERIO)
        # Baraja 1 de la Mano y luego Roba 1 por El Trauco.
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes)

    def test_c2112_configuracion(self):
        e = entrada_de_libertadores(2112)
        act = e["activadas"][0]
        self.assertTrue(act["coste"]["deja_referencia"])
        self.assertEqual(len(act["opciones"]), 4)

    # ------------------------------------------------------------ 2115
    def test_c2115_destruye_propia_y_rival_de_igual_o_menor_coste(self):
        g = partida_libertadores(1)
        duelo = colocar_libertadores(g, P0, 2115, Zone.MANO)
        propia = colocar_libertadores(g, P0, 2141, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2101, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, duelo)
        responder_libertadores(g, elegir=[propia.uid, rival.uid])
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(duelo.zona, Zone.CEMENTERIO)

    def test_c2115_rival_mas_caro_no_es_candidato(self):
        g = partida_libertadores(1)
        duelo = colocar_libertadores(g, P0, 2115, Zone.MANO)
        propia = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        legal = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2101, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, duelo)
        elegidos = [e.candidatos for e in g.elecciones
                    if e.parametro == "objetivo"]
        if elegidos:
            self.assertNotIn(caro.uid, elegidos[0])
        responder_libertadores(g, elegir=[propia.uid, legal.uid])
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        self.assertIs(legal.zona, Zone.CEMENTERIO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c2115_configuracion(self):
        # Conserva la relacion de coste; prueba coste B en vez de exigir
        # que la destruccion propia sea un verbo E.
        from myl.engine import Action
        e = entrada_de_libertadores(2115)
        ranuras = e["resolucion_talisman"]["objetivos_declaracion"]
        self.assertEqual(ranuras[1]["coste_no_mayor_que"], "propia")
        g = partida_libertadores(1)
        g.modo_ventana_respuesta = "siempre"
        t=colocar_libertadores(g,P0,2115,Zone.MANO)
        propia=colocar_libertadores(g,P0,2141,Zone.LINEA_DEFENSA)
        legal=colocar_libertadores(g,P1,2059,Zone.LINEA_DEFENSA)
        caro=colocar_libertadores(g,P1,2101,Zone.LINEA_DEFENSA)
        g.state.generar_oro_virtual(P0,1)
        g.aplicar(Action.jugar(t.uid))
        for _ in range(10):
            if not g.elecciones or g.elecciones[0].tipo.value == "respuesta":break
            p = g.elecciones[0]
            self.assertEqual(p.tipo.value,"cartas")
            self.assertNotIn(caro.uid,p.candidatos)
            objetivo = propia if propia.uid in p.candidatos else legal
            self.assertIn(objetivo.uid,p.candidatos)
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        m=g._marco_por_id(g.elecciones[0].marco)
        self.assertEqual(m.uid,t.uid)
        self.assertEqual(m.coste_pagado,1)
        self.assertEqual(g.state.jugadores[P0].oro_virtual,0)
        self.assertIs(propia.zona,Zone.CEMENTERIO)
        self.assertIs(legal.zona,Zone.LINEA_DEFENSA)
        self.assertIn(legal.uid,[c["uid"] for c in m.objetivos])
        responder_libertadores(g)
        self.assertIs(legal.zona,Zone.CEMENTERIO)
        self.assertIs(caro.zona,Zone.LINEA_DEFENSA)
        self.assertIs(propia.zona,Zone.CEMENTERIO)



if __name__ == "__main__":
    unittest.main()
