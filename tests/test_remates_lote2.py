"""Remates del lote 2 con contrato existente: #123, #148 y #279.

Cada clase cubre las cláusulas que faltaban, con un `test_cNNN_*` por cláusula.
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
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class AngelRaziel123(PlantillaCartas):
    def test_c123_reduce_un_oro_si_no_controlas_aliados(self):
        g = montar(1310)
        r = colocar(g, P0, 123, Zone.MANO)
        self.assertEqual(g.coste_efectivo(r), 1)
        self.assertTrue(g.coste_efectivo(r) < g.db.get(r.def_id).coste_oro)

    def test_c123_con_un_aliado_no_hay_descuento(self):
        g = montar(1311)
        r = colocar(g, P0, 123, Zone.MANO)
        colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(r), g.db.get(r.def_id).coste_oro)


class DemoniosDelAbismo148(PlantillaCartas):
    def test_c148_reduce_un_oro_por_aliado_con_minimo_1(self):
        g = montar(1312)
        d = colocar(g, P0, 148, Zone.MANO)
        base = g.db.get(d.def_id).coste_oro
        self.assertEqual(g.coste_efectivo(d), base)
        for _ in range(3):
            colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(d), base - 3)
        for _ in range(10):
            colocar(g, P0, 34, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(d), 1)      # suelo

    def test_c148_con_siete_aliados_gana_imbloqueable(self):
        g = montar(1313)
        d = colocar(g, P0, 148, Zone.LINEA_DEFENSA)
        for _ in range(6):
            colocar(g, P0, 158, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_imbloqueable(d))


class ActivarTenshiZ279(PlantillaCartas):
    def test_c279_desde_el_cementerio_pierde_habilidad_por_el_turno(self):
        g = montar(1314)
        t = colocar(g, P0, 279, Zone.CEMENTERIO)
        victima = colocar(g, P1, 258, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(victima)
        acts = [a for a in g.acciones_legales(P0) if a.uid == t.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertIs(t.zona, Zone.DESTIERRO)         # coste
        self.assertTrue(C.silenciada(g, victima))

    def test_c279_la_activada_exige_estar_en_el_cementerio(self):
        g = montar(1315)
        t = colocar(g, P0, 279, Zone.MANO)
        colocar(g, P1, 258, Zone.LINEA_DEFENSA)
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == t.uid],
                         [])

    def test_c279_entry_del_catalogo(self):
        e = self.assert_entrada(279, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})


if __name__ == "__main__":
    unittest.main()
