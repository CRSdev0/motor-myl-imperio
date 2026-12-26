"""Lote 45 de Libertadores: Pincoy y Laftrache."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _barajada_real(test,n,coste):
    """Entrada real de Manuel Bulnes: Roba y Baraja una carta de su Mano.
    No atribuir una llamada directa a barajar a una habilidad de Mocha Dick
    que no puede barajar una carta de la Mano. Ambas posiciones y copia exacta.
    """
    from myl.engine import Action
    from myl.engine.marcos import MarcoJugada
    for j in (P0,P1):
        with test.subTest(asiento=j):
            r=1-j
            g=partida_libertadores(1)
            # Inspect the target's exact MarcoJugado before E even if no
            # opposing card has a response. Same as the API cross controls.
            g.modo_ventana_respuesta="siempre"
            x=colocar_libertadores(g,j,n,Zone.MANO)
            dup=colocar_libertadores(g,j,n,Zone.CASTILLO)
            fuente=colocar_libertadores(g,j,2090,Zone.MANO)
            blanco=colocar_libertadores(g,r,2048,Zone.LINEA_DEFENSA)
            filler=colocar_libertadores(g,j,2018,Zone.MANO)
            for _ in range(8):
                colocar_libertadores(g,j,2001,Zone.CASTILLO)
                colocar_libertadores(g,r,2001,Zone.CASTILLO)
            # Preserve the distinct Castle copy from Manuel's initial draw.
            col=g.state.jugadores[j].zona(Zone.CASTILLO)
            col.remove(dup);col.append(dup)
            for _ in range(coste):
                g.state.oro_de_prueba(j)
            jugar_libertadores(g,fuente)
            for _ in range(100):
                if not g.elecciones:break
                e=g.elecciones[0]
                if e.tipo.value=="respuesta":
                    m=g._marco_por_id(e.marco)
                    if isinstance(m,MarcoJugada) and m.uid==x.uid:
                        test.assertEqual(m.coste_pagado,coste)
                        break
                    g.aplicar(Action.no_responder())
                elif e.tipo.value=="opcion":
                    g.aplicar(Action.elegir_opcion(e.opciones[0]))
                elif e.tipo.value=="orden":
                    g.aplicar(Action.elegir_orden(next(u for u in e.candidatos if u not in e.eleccion_uids)))
                elif e.parametro in ("declaracion_disparadores","declaracion_salida"):
                    g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
                else:
                    pref=[x.uid] if x.uid in e.candidatos else list(e.candidatos[:e.minimo])
                    g.aplicar(Action.elegir_cartas(tuple(pref)))
            test.assertTrue(g.elecciones and g.elecciones[0].tipo.value=="respuesta")
            m=g._marco_por_id(g.elecciones[0].marco)
            test.assertIsInstance(m,MarcoJugada)
            test.assertEqual(m.uid,x.uid);test.assertEqual(m.coste_pagado,coste)
            # The exact duplicate is still in Castle when the chosen Ally
            # has its MarcoJugada. Pincoy later draws a card independently:
            # after the shuffle that lawful draw may be the duplicate.
            test.assertIs(dup.zona,Zone.CASTILLO)
            marca=len(g.log.events)
            responder_libertadores(g,elegir=[blanco.uid,filler.uid])
            test.assertIs(x.zona,Zone.LINEA_DEFENSA)
            if n==2057 and dup.zona is Zone.MANO:
                test.assertTrue(any(e.tipo=="robar" and e.jugador==j
                    and dup.uid in e.datos.get("cartas",()) for e in g.log.events[marca:]))
                test.assertFalse(dup.zona.en_juego)
            else:
                test.assertIs(dup.zona,Zone.CASTILLO)
            test.assertEqual(len(g.state.jugadores[j].zona(Zone.RESERVA_ORO)),0)

class LoteLibertadores45(unittest.TestCase):
    # ------------------------------------------------------------ 2057
    def test_c2057_barajado_desde_mano_lo_juega_pagando(self):
        _barajada_real(self,2057,1)

    def test_c2057_etb_baraja_coste_2_cementerios_y_roba(self):
        g = partida_libertadores(1)
        pincoy = colocar_libertadores(g, P0, 2057, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        cementerio = []
        for _ in range(3):
            cementerio.append(
                colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO))
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        jugar_libertadores(g, pincoy)
        from myl.engine import Action
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        g.aplicar(Action.elegir_cartas(tuple(c.uid for c in cementerio)))
        responder_libertadores(g)
        self.assertIs(victima.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 0)
        self.assertGreaterEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2057_configuracion(self):
        e = entrada_de_libertadores(2057)
        self.assertEqual(e["programa"][0]["evento"], "movida")
        self.assertTrue(e["programa"][0]["cuando"]["propia"])
        paso=e["programa"][0]["pasos"][0]
        self.assertEqual(paso["v"],"jugar")
        self.assertEqual(paso["params"]["carta"],"fuente")
        self.assertNotIn("sin_pagar_coste_impreso",paso["params"])
        self.assertFalse(paso["params"].get("sin_coste",False))

    # ------------------------------------------------------------ 2101
    def test_c2101_barajado_desde_mano_lo_juega_reduciendo_uno(self):
        _barajada_real(self,2101,2)

    def test_c2101_etb_baraja_menores_y_oponentes_menos1(self):
        g = partida_libertadores(1)
        laftrache = colocar_libertadores(g, P0, 2101, Zone.MANO)
        debil = colocar_libertadores(g, P1, 2059, Zone.LINEA_DEFENSA)
        fuerte = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, laftrache)
        responder_libertadores(g)
        self.assertIs(debil.zona, Zone.CASTILLO)
        self.assertIs(fuerte.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(fuerte), 5 - 1)
        self.assertEqual(g.fuerza_efectiva(propio), 5)

    def test_c2101_configuracion(self):
        e = entrada_de_libertadores(2101)
        self.assertEqual(e["programa"][1]["params"]["filtro"],
                         "aliado_fuerza_menor_que_fuente")
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")


if __name__ == "__main__":
    unittest.main()
