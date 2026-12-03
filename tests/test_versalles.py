"""F4 D.REST/D.COSTE: #197 Marcha sobre Versalles.

Un test por cláusula:

* se puede jugar al comienzo de la Fase Final OPONENTE;
* si el oponente puso 2+ Oros en juego este turno, Destierra un Oro oponente;
* si no, Destierra una carta oponente de coste 2 o menos y Roba una.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, poner_oro_en_reserva,
    relleno,
)
from test_paso_b_fase_final import CERRAR  # noqa: E402

from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
VERSALLES = 197
ORO = 227
BARATO = 158
CARO = 33


def montar(seed=3900, turno_de=0):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    relleno(g, P0, Zone.CASTILLO, 14, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 14, permitir_conectadas=True)
    return g


def a_fase_final_oponente(g):
    """Abre la Fase Final de P0 y da prioridad a P1."""
    g.state.tp = TP.INICIO_FASE_FINAL
    g._resolver_no_decision(TP.INICIO_FASE_FINAL)
    g.aplicar(Action(CERRAR))
    g.auto_avanzar()


def jugar(g, t):
    g.aplicar(Action.jugar(t.uid))


class MarchaSobreVersalles197(PlantillaCartas):
    def test_c197_entrada_del_catalogo(self):
        e = self.assert_entrada(VERSALLES, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["momentos"], ["fase_final_oponente"])
        paso = res["programa"][0]
        self.assertEqual(paso["op"], "si")
        cond = paso["condicion"]
        self.assertEqual(cond["evento"], "entrada")
        self.assertEqual(cond["tipo_carta"], "oro")
        self.assertEqual(cond["jugador"], "rival")
        self.assertEqual(cond["min"], 2)
        self.assertEqual(paso["entonces"][0]["v"], "desterrar")
        self.assertEqual(paso["entonces"][0]["params"]["filtro"], "oro")
        self.assertEqual([p["v"] for p in paso["si_no"]],
                         ["desterrar", "robar"])

    def test_c197_solo_se_ofrece_en_la_fase_final_oponente(self):
        g = montar(3901, turno_de=1)
        t = colocar(g, P1, VERSALLES, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.state.tp = TP.VIGILIA_LIBRE
        ofrecidas = [a.uid for a in g.acciones_legales(P1)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertNotIn(t.uid, ofrecidas)

        g2 = montar(3902, turno_de=0)
        t2 = colocar(g2, P1, VERSALLES, Zone.MANO)
        g2.state.oro_de_prueba(P1)
        a_fase_final_oponente(g2)
        ofrecidas = [a.uid for a in g2.acciones_legales(P1)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertIn(t2.uid, ofrecidas)

    def test_c197_con_dos_oros_del_oponente_destierra_un_oro(self):
        g = montar(3902)
        t = colocar(g, P1, VERSALLES, Zone.MANO)
        g.state.oro_de_prueba(P1)
        o1 = colocar(g, P0, ORO, Zone.MANO)
        o2 = colocar(g, P0, ORO, Zone.MANO)
        poner_oro_en_reserva(g, o1)
        poner_oro_en_reserva(g, o2)
        a_fase_final_oponente(g)
        jugar(g, t)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((o1.uid,)))
        self.assertIs(o1.zona, Zone.DESTIERRO)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_c197_sin_dos_oros_destierra_coste_2_o_menos_y_roba(self):
        g = montar(3903)
        t = colocar(g, P1, VERSALLES, Zone.MANO)
        g.state.oro_de_prueba(P1)
        barato = colocar(g, P0, BARATO, Zone.LINEA_DEFENSA)
        caro = colocar(g, P0, CARO, Zone.LINEA_DEFENSA)
        a_fase_final_oponente(g)
        jugar(g, t)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((barato.uid,)))
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        robos = [e for e in g.state.log.events
                 if e.tipo == "robar" and e.datos.get("n") == 1]
        self.assertTrue(robos)

    def test_c197_no_toca_las_cartas_propias(self):
        g = montar(3904)
        t = colocar(g, P1, VERSALLES, Zone.MANO)
        g.state.oro_de_prueba(P1)
        propio = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        a_fase_final_oponente(g)
        jugar(g, t)
        if g.elecciones:
            self.assertNotIn(propio.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas(()))
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
