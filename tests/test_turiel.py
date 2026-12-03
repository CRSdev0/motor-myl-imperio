"""F4 D.FUERZA/D.KWTEMP: #125 Turiel.

Un test por cláusula:

* jugable al comienzo de CUALQUIER Fase (`momentos_jugar`);
* al entrar, opcionalmente un Aliado OPONENTE queda con Fuerza 0 y no puede
  salir del juego este turno;
* en tu Fase Final, puedes Barajar una carta de UN Cementerio.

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
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
TURIEL = 125


def montar(seed=2000):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class Turiel125(PlantillaCartas):
    def test_c125_entrada_del_catalogo(self):
        e = self.assert_entrada(TURIEL, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["cualquier_fase"])
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "fase_final"])
        etb = e["programa"][0]
        ranura = etb["objetivos_declaracion"][0]
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["minimo"], 1)
        fijar = etb["pasos"][0]
        self.assertEqual(fijar["v"], "modificar_fuerza")
        self.assertEqual(fijar["params"]["signo"], "fijar")
        self.assertEqual(fijar["params"]["n"], 0)
        estado = etb["pasos"][1]
        self.assertEqual(estado["params"]["estado"], "no_sale")
        final = e["programa"][1]
        self.assertEqual(final["turno"], "propio")
        barajar = final["pasos"][0]
        self.assertEqual(barajar["params"]["de"], "elegir")

    def test_c125_jugable_al_comienzo_de_cualquier_fase(self):
        g = montar(2001)
        t = colocar(g, P0, TURIEL, Zone.MANO)
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.state.tp = TP.INICIO_BLOQUEO
        g.auto_avanzar()
        self.assertIsNotNone(g.state.ventana_fase)
        ofrecidas = [a.uid for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertIn(t.uid, ofrecidas)

    def test_c125_etb_fuerza_0_y_no_puede_salir(self):
        g = montar(2002)
        t = colocar(g, P0, TURIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(t)
        rival = colocar(g, P1, 33, Zone.LINEA_DEFENSA)
        fuerza = g.fuerza_efectiva(rival)
        self.assertGreater(fuerza, 0)
        g._registrar_y_disparar_etb(t)
        responder(g, elegir=[rival.uid])
        self.assertEqual(g.fuerza_efectiva(rival), 0)
        self.assertFalse(g.state.puede_salir_del_juego(rival))
        self.assertEqual(E.desterrar(g, P0, carta=rival.uid), [])
        # Al terminar el turno se recupera.
        g._concluir_efectos_de_turno()
        self.assertEqual(g.fuerza_efectiva(rival), fuerza)
        self.assertTrue(g.state.puede_salir_del_juego(rival))

    def test_c125_etb_sin_aliado_rival_no_hace_nada(self):
        g = montar(2003)
        t = colocar(g, P0, TURIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(t)
        propio = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        fuerza = g.fuerza_efectiva(propio)
        g._registrar_y_disparar_etb(t)
        responder(g)
        self.assertEqual(g.fuerza_efectiva(propio), fuerza)
        self.assertTrue(g.state.puede_salir_del_juego(propio))

    def test_c125_fase_final_baraja_una_carta_de_un_cementerio(self):
        g = montar(2004)
        t = colocar(g, P0, TURIEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(t)
        propio = colocar(g, P0, 33, Zone.CEMENTERIO)
        ajeno = colocar(g, P1, 158, Zone.CEMENTERIO)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        responder(g, elegir=[propio.uid])
        self.assertIs(propio.zona, Zone.CASTILLO)
        self.assertIn(propio, g.state.jugadores[P0].castillo)
        self.assertIs(ajeno.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
