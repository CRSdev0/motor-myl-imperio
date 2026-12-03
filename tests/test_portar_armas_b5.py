"""B.5: prohibición continua, control y salida de Armas sin portador.

Correcciones posteriores a los lotes A/B:

* B1: una prohibición continua de portar invalida un Arma ya anexada.
* B3: el nuevo controlador debe poder portar el Arma.
* B2: la salida por capacidad usa la ruta común de salidas y no es
  destrucción.

Las Armas y capacidades adicionales son declaraciones sintéticas dentro del
test; no se añade ninguna carta al catálogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, TP, Zone, colocar, definicion_libre, partida,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.triggers import Disparador  # noqa: E402

P0, P1 = 0, 1


def _fuente_capacidad(g, n=2):
    """Tótem sintético que concede capacidad para ``n`` Armas."""
    d = definicion_libre(g, CardType.TOTEM)
    fuente = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
    g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
        clave="fixture:b5_capacidad",
        texto=f"Tus Aliados pueden portar {n} Armas.",
        ambito="aliados_propios",
        efectos=[{"tipo": "capacidad_armas", "n": n}],
        condiciones=[],
    )]
    return fuente


def _registrar_salida(g, arma, clave, *, causa=None):
    params = {}
    if causa is not None:
        params["cuando"] = {"causa": causa}
    g.registro.registrar(
        arma.uid, Disparador("salida", clave, [], params=params))


def _salidas(g, arma):
    return [e for e in g.state.log.of_type("salida_dispara")
            if e.datos.get("carta") == arma.uid]


def _claves(g, arma):
    return [c for e in _salidas(g, arma)
            for c in (e.datos.get("habilidades") or [])]


class ProhibicionContinuaB1(unittest.TestCase):
    def _dos_armas(self, seed, *, controlador_arma=P0):
        g = partida(seed)
        fuente = _fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.LINEA_APOYO)
        a2 = colocar(g, P0, 142, Zone.LINEA_APOYO)
        a1.owner = controlador_arma
        portador.armas.extend((a1.uid, a2.uid))
        return g, fuente, portador, a1, a2

    def test_b1_prohibicion_sobrevenida_051_envia_arma_al_dueno(self):
        g = partida(51001)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 187, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sariel)

        self.assertIsNotNone(g._prohibicion_portar_arma(portador))
        g._revalidar_armas(force=True)

        self.assertEqual(portador.armas, [])
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P0].cementerio)
        self.assertFalse(any("destru" in e.tipo for e in g.state.log.events))

    def test_b1_prohibicion_desaparecida_no_reatacha(self):
        g = partida(51002)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 187, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sariel)
        g._revalidar_armas(force=True)
        self.assertIs(arma.zona, Zone.CEMENTERIO)

        g.state.mover(sariel, Zone.CEMENTERIO, razon="fixture_sariel_sale")
        g._revalidar_armas(force=True)

        self.assertEqual(portador.armas, [])
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertNotIn(arma.uid, portador.armas)

    def test_b1_prohibicion_no_alcanza_al_aliado_del_controlador(self):
        g = partida(51003)
        portador = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P1, 187, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sariel)

        self.assertIsNone(g._prohibicion_portar_arma(portador))
        g._revalidar_armas(force=True)
        self.assertEqual(portador.armas, [arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_b1_prohibicion_multiples_armas_y_duenos(self):
        g, _fuente, portador, a1, a2 = self._dos_armas(
            51004, controlador_arma=P1)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sariel)

        g._revalidar_armas(force=True)

        self.assertEqual(portador.armas, [])
        self.assertIs(a1.zona, Zone.CEMENTERIO)
        self.assertIs(a2.zona, Zone.CEMENTERIO)
        self.assertIn(a1, g.state.jugadores[P1].cementerio)
        self.assertIn(a2, g.state.jugadores[P0].cementerio)
        self.assertFalse(any("destru" in e.tipo for e in g.state.log.events))

    def test_b1_sariel_jugada_revalida_tras_la_accion(self):
        g = partida(51006)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 187, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        sariel = colocar(g, P1, 51, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.prioridad = P1
        g.state.tp = TP.VIGILIA_LIBRE

        g.aplicar(Action.jugar(sariel.uid))

        self.assertIs(sariel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(portador.armas, [])
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P0].cementerio)

    def test_b1_prohibicion_activa_antes_de_portar_no_ejecuta(self):
        g = partida(51005)
        sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sariel)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        arma = colocar(g, P0, 187, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)

        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))

        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(portador.armas, [])


class ControlYPortadorB3(unittest.TestCase):
    def _escenario(self, seed, *, con_sariel):
        g = partida(seed)
        aliado = colocar(g, P0, 77, Zone.LINEA_DEFENSA, controlador=P1)
        aliado.owner = P0
        arma = colocar(g, P1, 142, Zone.LINEA_APOYO)
        aliado.armas.append(arma.uid)
        if con_sariel:
            sariel = colocar(g, P1, 51, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(sariel)
        return g, aliado, arma

    def test_b3_control_con_051_envia_arma_al_dueno(self):
        g, aliado, arma = self._escenario(52001, con_sariel=True)
        _registrar_salida(g, arma, "fixture:b5_b3_salida")
        self.assertIsNone(g._prohibicion_portar_arma(aliado))

        self.assertEqual(
            E.ganar_control(g, P0, carta=aliado.uid, nuevo=P0), [aliado.uid])
        self.assertIsNotNone(g._prohibicion_portar_arma(aliado))
        g.despachar_armas_sin_portador()

        self.assertEqual(_claves(g, arma).count("fixture:b5_b3_salida"), 1)
        self.assertEqual(_salidas(g, arma)[0].datos.get("controlador_previo"), P1)
        self.assertEqual(aliado.owner, P0)
        self.assertEqual(aliado.controller, P0)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIsNone(arma.controller)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertEqual(aliado.armas, [])
        self.assertFalse(any("destru" in e.tipo for e in g.state.log.events))

    def test_b3_control_sin_prohibicion_conserva_arma(self):
        g, aliado, arma = self._escenario(52002, con_sariel=False)

        self.assertEqual(
            E.ganar_control(g, P0, carta=aliado.uid, nuevo=P0), [aliado.uid])
        g.despachar_armas_sin_portador()

        self.assertEqual(aliado.controller, P0)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(arma.controller, P0)
        self.assertEqual(arma.owner, P1)
        self.assertIn(arma.uid, aliado.armas)


class SalidaPorCapacidadB2(unittest.TestCase):
    def _con_dos_armas(self, seed):
        g = partida(seed)
        fuente = _fuente_capacidad(g, 2)
        portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a1 = colocar(g, P0, 187, Zone.LINEA_APOYO)
        a2 = colocar(g, P0, 142, Zone.LINEA_APOYO)
        a1.owner = P1
        portador.armas.extend((a1.uid, a2.uid))
        return g, fuente, portador, a1, a2

    def test_b2_capacidad_pierde_arma_y_dispara_salida_una_vez(self):
        g, fuente, portador, a1, a2 = self._con_dos_armas(53001)
        _registrar_salida(g, a1, "fixture:b5_salida")
        _registrar_salida(g, a1, "fixture:b5_destruida", causa="destruida")

        g.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_fuente_sale")
        g._revalidar_armas(force=True)

        self.assertEqual(portador.armas, [a2.uid])
        self.assertIs(a1.zona, Zone.CEMENTERIO)
        self.assertIs(a2.zona, Zone.LINEA_APOYO)
        self.assertIn(a1, g.state.jugadores[P1].cementerio)
        claves = _claves(g, a1)
        self.assertEqual(claves.count("fixture:b5_salida"), 1)
        self.assertNotIn("fixture:b5_destruida", claves)
        eventos = _salidas(g, a1)
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].datos.get("controlador_previo"), P0)
        self.assertFalse(any("destru" in e.tipo for e in g.state.log.events))

    def test_b2_destruida_si_dispara_cuando_se_destruye(self):
        g = partida(53002)
        arma = colocar(g, P0, 187, Zone.LINEA_APOYO)
        _registrar_salida(g, arma, "fixture:b5_destruida",
                          causa="destruida")

        self.assertTrue(g.destruir(arma))

        self.assertIn("fixture:b5_destruida", _claves(g, arma))
        self.assertIs(arma.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
