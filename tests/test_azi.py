"""F4 D.DANO/D.CONVERTIR: #152 Azi del Abismo.

Un test por clausula:

* tus demas Aliados ganan 1 de Fuerza (aura que excluye la fuente);
* una vez por turno, Descarta una carta de tu mano para convertirse hasta tu
  proximo turno en un Oro;
* el Oro convertido reduce el dano recibido por tu Castillo en 1 por cada Oro
  Azi que controles;
* la reduccion y la conversion caducan al empezar tu proximo turno.

Interpretacion de IA (EDE), no ruling oficial. AMB-111.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.efectos import aplicar_programa  # noqa: E402

P0, P1 = 0, 1
AZI = 152


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    relleno(g, P0, Zone.CASTILLO, 14, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 14, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def con_azi(g, seed=0):
    azi = colocar(g, P0, AZI, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(azi)
    return azi


def resolver(g, limite=12):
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
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


def activar(g, azi):
    return [a for a in g.acciones_legales(P0)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == azi.uid]


class Azi152(PlantillaCartas):
    def test_c152_entrada_del_catalogo(self):
        e = self.assert_entrada(AZI, completo_carta=True)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"]["accion"], "descartar")
        self.assertEqual(act["programa"][0]["v"], "convertir")
        self.assertEqual(act["programa"][0]["params"]["duracion"],
                         "proximo_turno")
        self.assertEqual(act["programa"][0]["params"]["habilidad"],
                         "azi_reduccion")
        self.assertIn("azi_reduccion", e["concedidas"])
        self.assertEqual(e["continuas"][0]["efectos"][0]["tipo"], "fuerza")

    def test_c152_los_demas_aliados_ganan_1(self):
        g = montar(315201)
        azi = con_azi(g)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        impresa = g.db.get(otro.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(otro), impresa + 1)
        # el propio Azi no se da el +1 ("tus DEMAS Aliados")
        self.assertEqual(g.fuerza_efectiva(azi), 3)

    def test_c152_activada_descarta_y_convierte_en_oro(self):
        g = montar(315202)
        azi = con_azi(g)
        descartada = relleno(g, P0, Zone.MANO, 1)[0]
        acts = activar(g, azi)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)
        self.assertIs(azi.zona, Zone.RESERVA_ORO)

    def test_c152_no_se_ofrece_sin_carta_en_la_mano(self):
        g = montar(315203)
        azi = con_azi(g)
        g.state.jugadores[P0].mano.clear()
        self.assertEqual(activar(g, azi), [])

    def test_c152_la_activada_solo_en_tu_turno(self):
        g = montar(315204)
        azi = con_azi(g)
        relleno(g, P0, Zone.MANO, 2)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        self.assertEqual(activar(g, azi), [])

    def test_c152_el_oro_azi_reduce_el_dano_del_castillo(self):
        g = montar(315205)
        azi = con_azi(g)
        relleno(g, P0, Zone.MANO, 1)
        g.aplicar(activar(g, azi)[0])
        resolver(g)
        self.assertEqual(g.dano_recibido(P0, 3, via="directo"), 2)
        antes = len(g.state.jugadores[P0].castillo)
        aplicar_programa(g, [{"v": "botar", "params": {"n": 3, "a": "rival"}}],
                         P1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_c152_sin_conversion_no_reduce(self):
        g = montar(315206)
        con_azi(g)
        self.assertEqual(g.dano_recibido(P0, 3, via="directo"), 3)
        antes = len(g.state.jugadores[P0].castillo)
        aplicar_programa(g, [{"v": "botar", "params": {"n": 3, "a": "rival"}}],
                         P1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 3)

    def test_c152_la_conversion_y_la_reduccion_caducan(self):
        g = montar(315207)
        azi = con_azi(g)
        relleno(g, P0, Zone.MANO, 1)
        g.aplicar(activar(g, azi)[0])
        resolver(g)
        self.assertEqual(g.dano_recibido(P0, 3, via="directo"), 2)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ALIADO)
        self.assertEqual(g.dano_recibido(P0, 3, via="directo"), 3)


if __name__ == "__main__":
    unittest.main()
