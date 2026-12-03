"""F4 D.TRIGMOV/D.CANT: #179 Wyrm de la Plaga.

Un test por cláusula:

* Única y Furia (impresas);
* al entrar en juego, si controlas siete o más Oros, tu oponente Bota una carta
  por cada Oro EN JUEGO (de ambos jugadores);
* cuando un Oro entra en juego bajo tu control, tu oponente Bota dos cartas, y
  la habilidad puede usarse más de una vez por turno.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, poner_oro_en_reserva,
    relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
WYRM = 179
ORO = 227


def montar(seed=2400):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def oros(g, n):
    return [colocar(g, P0, ORO, Zone.RESERVA_ORO) for _ in range(n)]


class WyrmDeLaPlaga179(PlantillaCartas):
    def test_c179_entrada_del_catalogo(self):
        e = self.assert_entrada(WYRM, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "entrada"])
        etb = e["programa"][0]
        self.assertEqual(etb["condiciones"],
                         [{"tipo": "controlas_al_menos", "de": "oro", "n": 7}])
        botar = etb["pasos"][0]
        self.assertEqual(botar["v"], "botar")
        self.assertEqual(botar["params"]["n"],
                         {"tipo": "conteo", "filtro": "oro", "a": "ambos"})
        disparada = e["programa"][1]
        self.assertEqual(disparada["cuando"],
                         {"jugador": "propio", "filtro": "oro"})
        self.assertNotIn("veces_por_turno", disparada)
        self.assertIs(disparada["una_vez_por_turno"], False)
        self.assertEqual(disparada["pasos"][0]["params"]["n"], 2)

    def test_c179_es_unica_y_tiene_furia(self):
        self.assertTrue(def_de(WYRM).es_unica)
        g = montar(2401)
        inst = colocar(g, P0, WYRM, Zone.MANO)
        self.assertTrue(keywords_efectivas(inst) & KW_FURIA)

    def test_c179_con_siete_oros_bota_por_cada_oro_en_juego(self):
        g = montar(2402)
        w = colocar(g, P0, WYRM, Zone.MANO)
        # 10 Oros reales: 3 pagan a Wyrm (van a Oro Pagado) y los otros 7
        # siguen en la Reserva. Todos estan EN JUEGO.
        oros(g, 10)
        g.aplicar(Action.jugar(w.uid))
        responder(g)
        self.assertTrue(w.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 12 - 10)

    def test_c179_con_seis_oros_no_bota(self):
        g = montar(2403)
        w = colocar(g, P0, WYRM, Zone.MANO)
        oros(g, 6)
        g.aplicar(Action.jugar(w.uid))
        responder(g)
        self.assertTrue(w.zona.en_juego)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 12)

    def test_c179_un_oro_propio_que_entra_hace_botar_dos(self):
        g = montar(2404)
        w = colocar(g, P0, WYRM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(w)
        oro = colocar(g, P0, ORO, Zone.MANO)
        g.state.oro_puesto_este_turno = False
        poner_oro_en_reserva(g, oro)
        responder(g)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)

    def test_c179_la_disparada_no_tiene_limite_por_turno(self):
        g = montar(2405)
        w = colocar(g, P0, WYRM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(w)
        primero = colocar(g, P0, ORO, Zone.MANO)
        segundo = colocar(g, P0, ORO, Zone.MANO)
        g.state.oro_puesto_este_turno = False
        poner_oro_en_reserva(g, primero)
        responder(g)
        g.state.oro_puesto_este_turno = False
        poner_oro_en_reserva(g, segundo)
        responder(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 8)


if __name__ == "__main__":
    unittest.main()
