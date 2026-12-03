"""Remates del lote 2 (segunda tanda): #221 Was y #216 Legión de Honor.

Un test por cláusula nueva. Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ALIADO = 158


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=8):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


class Was221(PlantillaCartas):
    def test_c221_fase_final_desterrar_dos_con_tres_aliados(self):
        g = montar(1410)
        w = colocar(g, P0, 221, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(w)
        colocar(g, P0, ALIADO, Zone.CEMENTERIO)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        colocar(g, P0, ALIADO, Zone.CEMENTERIO)
        for _ in range(3):
            colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.tp = TP.FASE_FINAL_LIBRE
        acts = [a for a in g.acciones_legales(P0) if a.uid == w.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (2, 2))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:2])))
        resolver(g)
        desterradas = (len(g.state.jugadores[P0].destierro)
                       + len(g.state.jugadores[P1].destierro))
        self.assertEqual(desterradas, 2)

    def test_c221_no_se_ofrece_con_menos_de_tres_aliados(self):
        g = montar(1411)
        w = colocar(g, P0, 221, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(w)
        colocar(g, P0, ALIADO, Zone.CEMENTERIO)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        g.state.tp = TP.FASE_FINAL_LIBRE
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == w.uid],
                         [])

    def test_c221_la_habilidad_no_es_cancelable(self):
        # Dictamen 2026-11-06: el ETB conserva barajar_resto (FAQ sept. 2023)
        # y «esta habilidad» es la de la Fase Final, no el ETB.
        e = self.assert_entrada(221, completo_carta=True)
        self.assertTrue(e["programa"][0]["pasos"][0]["params"]["barajar_resto"])
        restriccion = e["restricciones"][0]
        self.assertEqual(restriccion["prohibe"], "ser_cancelado")
        self.assertEqual(restriccion["objetivo"], "habilidades_de_si_misma")
        self.assertEqual(restriccion["habilidad"],
                         "activada:was_fase_final_desterrar_dos")

    def test_c221_sin_was_en_juego_no_protege(self):
        # «Esta habilidad» es una restriccion de la carta en juego: al salir
        # del juego deja de proteger.
        g = montar(1414)
        w = colocar(g, P0, 221, Zone.LINEA_APOYO)
        self.assertTrue(g._inmunidad_continua(
            "ser_cancelado", P0, w.uid,
            clave_habilidad="activada:was_fase_final_desterrar_dos"))
        g.state.mover(w, Zone.CEMENTERIO, razon="test")
        self.assertFalse(g._inmunidad_continua(
            "ser_cancelado", P0, w.uid,
            clave_habilidad="activada:was_fase_final_desterrar_dos"))

    def test_c221_solo_la_fase_final_es_incancelable(self):
        g = montar(1413)
        w = colocar(g, P0, 221, Zone.LINEA_APOYO)
        self.assertTrue(g._inmunidad_continua(
            "ser_cancelado", P0, w.uid,
            clave_habilidad="activada:was_fase_final_desterrar_dos"))
        self.assertFalse(g._inmunidad_continua(
            "ser_cancelado", P0, w.uid,
            clave_habilidad="etb:mostrar_dos_no_talismanes"))


class LegionDeHonor216(PlantillaCartas):
    def test_c216_pagar_para_mover_un_oro_oponente(self):
        g = montar(1412)
        legion = colocar(g, P0, 216, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(legion)
        oro_rival = colocar(g, P1, 212, Zone.RESERVA_ORO)
        g.state.tp = TP.VIGILIA_LIBRE
        acts = [a for a in g.acciones_legales(P0) if a.uid == legion.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(legion.zona, Zone.ORO_PAGADO)      # autocoste
        self.assertIs(oro_rival.zona, Zone.ORO_PAGADO)

    def test_c216_sin_oro_oponente_no_se_ofrece(self):
        g = montar(1413)
        legion = colocar(g, P0, 216, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(legion)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == legion.uid], [])

    def test_c216_entry_del_catalogo(self):
        e = self.assert_entrada(216, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "pagar",
                          "fuente": True})
        self.assertEqual(act["programa"][0]["v"], "poner_en_oro_pagado")


if __name__ == "__main__":
    unittest.main()
