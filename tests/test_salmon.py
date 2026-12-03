"""F4 D.REST/D.CANT: #213 Salmón del Saber.

Un test por cláusula:

* Oro Inicial (impresa, detectada por texto);
* no puede salir del juego por efectos de Talismanes (pero sí por otras
  fuentes);
* al comienzo del juego, si tienes menos de ocho cartas en tu Mano, Roba una;
* al comienzo de tu Vigilia, Roba hasta tener dos cartas en tu Mano.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
SALMON = 213
TALISMAN = 24
ALIADO = 77
RELLENO = 24


def montar(seed=2500):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class SalmonDelSaber213(PlantillaCartas):
    def test_c213_entrada_del_catalogo(self):
        e = self.assert_entrada(SALMON, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["comienzo_juego", "comienzo_vigilia"])
        inicio = e["programa"][0]
        self.assertEqual(inicio["condiciones"],
                         [{"tipo": "cartas_en_mano", "de": "propio",
                           "cmp": "<", "n": 8}])
        self.assertEqual(inicio["pasos"][0]["params"]["n"], 1)
        vigilia = e["programa"][1]
        self.assertEqual(vigilia["turno"], "propio")
        self.assertEqual(vigilia["pasos"][0]["params"]["n"],
                         {"tipo": "hasta_mano", "n": 2})
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "salir_del_juego")
        self.assertEqual(restr["objetivo"], "propia")
        self.assertEqual(restr["fuentes_bloqueadas"], "talisman")

    def test_c213_es_oro_inicial(self):
        self.assertTrue(def_de(SALMON).es_oro_inicial)
        g = montar(2501)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        # Ya en juego no dispara su propia proteccion al elegirla: sigue en la
        # Reserva y el motor la considera un Oro.
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)
        self.assertTrue(g.state.puede_salir_del_juego(salmon))

    def test_c213_un_talisman_no_puede_desterrarla(self):
        g = montar(2502)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        talisman = colocar(g, P1, TALISMAN, Zone.LINEA_APOYO)
        self.assertEqual(
            E.desterrar(g, P0, carta=salmon.uid, fuente=talisman), [])
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)
        # Un Aliado sí puede.
        aliado = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(
            E.desterrar(g, P0, carta=salmon.uid, fuente=aliado), [salmon.uid])
        self.assertIs(salmon.zona, Zone.DESTIERRO)

    def test_c213_un_talisman_no_puede_destruirla_ni_barajarla(self):
        g = montar(2503)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        talisman = colocar(g, P1, TALISMAN, Zone.LINEA_APOYO)
        self.assertEqual(
            E.destruir(g, P0, carta=salmon.uid, a="propio",
                       fuente=talisman), [])
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)
        self.assertEqual(
            E.barajar(g, P0, carta=salmon.uid, fuente=talisman), [])
        self.assertIs(salmon.zona, Zone.RESERVA_ORO)
        # Sin fuente (p. ej. una regla de estado) no hay proteccion.
        self.assertEqual(
            E.destruir(g, P0, carta=salmon.uid, a="propio"), [salmon.uid])
        self.assertIs(salmon.zona, Zone.CEMENTERIO)

    def test_c213_comienzo_de_juego_roba_si_tiene_menos_de_ocho(self):
        g = montar(2504)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        for _ in range(7):
            colocar(g, P0, RELLENO, Zone.MANO)
        g._disparar_ventana("comienzo_juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), 8)

    def test_c213_comienzo_de_juego_con_ocho_no_roba(self):
        g = montar(2505)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        for _ in range(8):
            colocar(g, P0, RELLENO, Zone.MANO)
        g._disparar_ventana("comienzo_juego")
        self.assertEqual(len(g.state.jugadores[P0].mano), 8)

    def test_c213_vigilia_roba_hasta_tener_dos(self):
        for inicial, esperado in ((0, 2), (1, 2), (2, 2), (5, 5)):
            g = montar(2506 + inicial)
            salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
            g.registrar_habilidades_de(salmon)
            for _ in range(inicial):
                colocar(g, P0, RELLENO, Zone.MANO)
            g.state.tp = TP.INICIO_DE_VIGILIA
            g.auto_avanzar()
            self.assertEqual(len(g.state.jugadores[P0].mano), esperado,
                             f"mano inicial {inicial}")

    def test_c213_la_vigilia_del_rival_no_dispara_la_suya(self):
        g = montar(2510)
        salmon = colocar(g, P0, SALMON, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(salmon)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)


if __name__ == "__main__":
    unittest.main()
