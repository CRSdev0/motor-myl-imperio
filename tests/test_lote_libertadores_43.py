"""Lote 43 de Libertadores: Tesoro de la Marquesa."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores43(unittest.TestCase):
    def test_c2081_destruye_oro_y_busca_oro_a_reserva(self):
        g = partida_libertadores(1)
        tesoro = colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        sacrificio = colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        buscado = colocar_libertadores(g, P0, 2035, Zone.CASTILLO)
        for _ in range(2):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        accion = next(a for a in activaciones_libertadores(g, tesoro)
                      if a.uids == (sacrificio.uid,))
        g.aplicar(accion)
        # El texto dice mostrar hasta el primer Oro, no Buscar/elegir
        # un Oro del Castillo. No se inventa una seleccion sin pendiente.
        g.despachar_cementerio_pendientes()
        responder_libertadores(g, aceptar=False)
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(buscado.zona, Zone.RESERVA_ORO)

    def test_c2081_muestra_primer_oro_no_elegir_segundo(self):
        from myl.engine import TP
        for j in (0,1):
            with self.subTest(j=j):
                g=partida_libertadores(1)
                f=colocar_libertadores(g,j,2081,Zone.RESERVA_ORO)
                coste=colocar_libertadores(g,j,2035,Zone.RESERVA_ORO)
                antes=colocar_libertadores(g,j,2001,Zone.CASTILLO)
                # #2035 tiene ETB que puede tomar otro Oro del Castillo:
                # no aislaría Mostrar del Tesoro. Estos Oros no tienen ETB.
                primero=colocar_libertadores(g,j,2207,Zone.CASTILLO)
                segundo=colocar_libertadores(g,j,2236,Zone.CASTILLO)
                deck=g.state.jugadores[j].castillo
                for c in (segundo,primero,antes):
                    deck.remove(c);deck.appendleft(c)
                g.state.turno_de=g.state.activo=j
                g.state.inactivo=1-j;g.state.tp=TP.VIGILIA_LIBRE
                g.modo_ventana_respuesta="siempre"
                aa=[a for a in activaciones_libertadores(g,f,j) if a.uids==(coste.uid,)]
                self.assertTrue(aa)
                i=len(g.log.events)
                g.aplicar(aa[0])
                # En D el sacrificio ya se pagó; los Oros todavía no se
                # han mostrado/movido. No elegimos un Oro del Castillo.
                self.assertIs(coste.zona,Zone.CEMENTERIO)
                self.assertIs(primero.zona,Zone.CASTILLO)
                self.assertIs(segundo.zona,Zone.CASTILLO)
                responder_libertadores(g,aceptar=False)
                self.assertIs(coste.zona,Zone.CEMENTERIO)
                self.assertIs(primero.zona,Zone.RESERVA_ORO)
                self.assertIs(segundo.zona,Zone.CASTILLO)
                self.assertFalse(any(ev.tipo=="buscar_dispara" for ev in g.log.events[i:]))


    def test_c2081_carta_a_cementerio_se_destierra(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2081, Zone.RESERVA_ORO)
        victima = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        g.destruir_varias([victima], razon="destruida")
        g.despachar_cementerio_pendientes()
        responder_libertadores(g, aceptar=True)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c2081_configuracion(self):
        e = entrada_de_libertadores(2081)
        self.assertEqual(e["activadas"][0]["limite"], "en_tu_turno")
        self.assertEqual(e["programa"][0]["evento"], "carta_a_cementerio")


if __name__ == "__main__":
    unittest.main()
