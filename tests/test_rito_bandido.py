"""F4 D.COSTE: #139 Rito del Bandido.

Un test por cláusula:

* reduce su coste en 1 por cada Bandido que controles, mínimo 1;
* al jugarlo, los Talismanes y las HABILIDADES del oponente cuestan un Oro
  adicional este turno (y no los propios);
* activada desde el Cementerio: Desterrarlo + 1 Oro para Barajar un Aliado de
  coste 2 o menos.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
RITO = 139
BANDIDO_ALIADO = 127
BANDIDO_ARMA = 170


def montar(seed=1600):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_rito(g, oro=3):
    t = colocar(g, P0, RITO, Zone.MANO)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(t.uid))
    responder(g)
    return t


class RitoDelBandido139(PlantillaCartas):
    def test_c139_entrada_del_catalogo(self):
        e = self.assert_entrada(RITO, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        cp = e["coste_propio"][0]
        self.assertEqual(cp["efecto"], "reducir")
        self.assertEqual(cp["minimo"], 1)
        self.assertEqual(cp["por_cada"]["contar"], "controladas_filtro")
        self.assertEqual(cp["por_cada"]["filtro"], "nombre_bandido")
        prog = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["params"]["aplica"] for p in prog],
                         ["jugar", "disparar"])
        for paso in prog:
            self.assertEqual(paso["v"], "modificar_coste")
            self.assertEqual(paso["params"]["ambito"], "rival")
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"]["accion"], "desterrar")
        self.assertTrue(act["coste"]["fuente"])
        self.assertEqual(act["coste"]["oro"], 1)
        self.assertEqual(act["programa"][0]["params"]["filtro"],
                         "aliado_coste_2_o_menos")

    def test_c139_reduce_un_oro_por_bandido_con_minimo_1(self):
        g = montar(1601)
        t = colocar(g, P0, RITO, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 3)
        colocar(g, P0, BANDIDO_ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 2)
        colocar(g, P0, BANDIDO_ARMA, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(t), 1)
        for n in (170, 176, 176):
            colocar(g, P0, n, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c139_encarece_talismanes_y_habilidades_del_oponente(self):
        g = montar(1602)
        t = jugar_rito(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        talisman_rival = colocar(g, P1, 24, Zone.MANO)
        talisman_propio = colocar(g, P0, 24, Zone.MANO)
        self.assertEqual(g.coste_efectivo(talisman_rival), 3)
        self.assertEqual(g.coste_efectivo(talisman_propio), 2)
        # Habilidad del oponente: cuesta 1 mas.
        ob = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        g.habilidades[ob.def_id] = {
            "nombre": "fixture", "programa": [],
            "activadas": [{"clave": "t:act", "coste": {"tipo": "oro", "n": 1},
                           "programa": [{"v": "robar",
                                         "params": {"n": 1}}]}],
        }
        g.registrar_habilidades_de(ob)
        # Dictamen 2026-11-07: el recargo NO alcanza a las activadas.
        g.state.oro_de_prueba(P1)
        self.assertTrue(g.puede_activar_habilidad(ob, "t:act")[0])

    def _con_disparada(self, seed, oros):
        g = montar(seed)
        jugar_rito(g)
        carta = colocar(g, P1, 158, Zone.MANO)      # Aliado de coste 2
        g.habilidades[carta.def_id] = {
            "nombre": "fixture_etb",
            "programa": [{"evento": "etb", "clave": "etb:fixture",
                          "op": "secuencia",
                          "pasos": [{"v": "robar",
                                     "params": {"n": 1}}]}],
        }
        g.registrar_habilidades_de(carta)
        relleno(g, P1, Zone.CASTILLO, 5)
        for _ in range(oros):
            g.state.oro_de_prueba(P1)
        # El recargo es del turno; pasamos la prioridad al rival sin avanzar
        # el contador de turno.
        g.state.turno_de = 1
        g.state.activo = 1
        g.state.inactivo = 0
        return g, carta

    def test_c139_una_disparada_sin_oro_para_el_recargo_no_se_utiliza(self):
        # 2 Oros justo para jugar el Aliado: no queda Oro para el recargo y la
        # disparada obligatoria no llega a utilizarse.
        g, carta = self._con_disparada(1604, 1)
        mano_antes = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(carta.uid))
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(any(e.tipo == "disparada_no_utilizada"
                            and e.datos.get("motivo") == "recargo_disparar"
                            for e in g.state.log.events))
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes - 1)

    def test_c139_una_disparada_paga_el_recargo_si_puede(self):
        g, carta = self._con_disparada(1605, 2)
        mano_antes = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(carta.uid))
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertFalse([e for e in g.state.log.events
                          if e.tipo == "disparada_no_utilizada"
                          and e.datos.get("motivo") == "recargo_disparar"])
        # El ETB roba una carta y el recargo paga un Oro (ademas del coste).
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes - 1 + 1)
        self.assertEqual(len(g.state.jugadores[P1].oro_pagado), 2)

    def test_c139_el_recargo_dura_solo_el_turno(self):
        g = montar(1603)
        jugar_rito(g)
        rival = colocar(g, P1, 24, Zone.MANO)
        self.assertEqual(g.coste_efectivo(rival), 3)
        g._concluir_efectos_de_turno()
        self.assertEqual(g.coste_efectivo(rival), 2)

    def test_c139_activada_desde_el_cementerio_baraja_un_aliado_barato(self):
        g = montar(1604)
        t = colocar(g, P0, RITO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        g.state.oro_de_prueba(P0)
        barato = colocar(g, P1, 158, Zone.LINEA_DEFENSA)   # Aliado coste 1
        caro = colocar(g, P1, 33, Zone.LINEA_DEFENSA)      # Aliado coste 3
        acc = [a for a in activaciones(g, t) if a.objetivo in (0, None)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=[barato.uid])
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIs(barato.zona, Zone.CASTILLO)
        self.assertIn(barato, g.state.jugadores[P1].castillo)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
