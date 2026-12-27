"""D.MOMENTOS M2: ventana de jugar al comienzo de la Vigilia (#282).

Un test por cláusula de la pieza M2:

* el vocabulario acepta `vigilia_inicio` y una carta sin ese momento no se
  ofrece en la ventana;
* la ventana se abre solo si hay ofertas (sin cartas, el turno no cambia);
* jugar la carta resuelve su ETB y cierra la ventana;
* cerrar la ventana devuelve las acciones normales de la Vigilia;
* AMB-028: jugar en la ventana no consume la puesta de Oro del turno.

Interpretación de IA (EDE), no ruling oficial. Ver
`Documentacion/jugabilidad/F4_oleada3_momentos.md` y `AMBIGUEDADES_Y_DEFAULTS.md`.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine.actions import Action, ActionType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
GUERRILLERO = 282
ORO = 224          # Abu Simbel: Oro real para la ventana de Oro
ALIADO_SIN_VENTANA = 77


def montar(seed=910, *, con_guerrillero=True, con_oro=True):
    """Partida con Castillo lleno en ambos lados y las cartas pedidas en Mano."""
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    g.state.jugadores[P0].oro_virtual = 0
    g.state.tp = TP.INICIO_DE_VIGILIA
    cartas = {}
    if con_guerrillero:
        cartas["guerrillero"] = colocar(g, P0, GUERRILLERO, Zone.MANO)
    if con_oro:
        cartas["oro"] = colocar(g, P0, ORO, Zone.MANO)
    g.auto_avanzar()
    return g, cartas


def jugar(g, uid):
    acc = [a for a in g.acciones_legales()
           if a.tipo is ActionType.JUGAR_CARTA and a.uid == uid]
    assert acc, [(a.tipo.name, a.uid) for a in g.acciones_legales()]
    g.aplicar(acc[0])


class VentanaVigilia(PlantillaCartas):
    def test_c282_entrada_declara_la_ventana_y_el_etb(self):
        e = self.assert_entrada(GUERRILLERO, completo_carta=True)
        self.assertEqual(e["momentos_jugar"],
                         ["vigilia_inicio", "vigilia_oponente"])
        self.assertEqual(e["programa"][0]["clave"], "etb:roba1")

    def test_la_ventana_se_abre_al_comienzo_de_la_vigilia(self):
        g, cartas = montar()
        self.assertIs(g.state.tp, TP.PONER_ORO)
        self.assertEqual(g.state.ventana_fase, "vigilia_inicio")
        acciones = [(a.tipo.name, a.uid) for a in g.acciones_legales()]
        self.assertIn(("JUGAR_CARTA", cartas["guerrillero"].uid), acciones)
        self.assertIn(("CERRAR_VENTANA_FASE", None), acciones)

    def test_sin_cartas_con_el_momento_la_ventana_no_se_abre(self):
        g, _ = montar(seed=911, con_guerrillero=False)
        self.assertIsNone(g.state.ventana_fase)
        self.assertIs(g.state.tp, TP.PONER_ORO)
        self.assertNotIn("ventana_fase_abierta",
                         [e.tipo for e in g.state.log.events])

    def test_la_ventana_solo_ofrece_cartas_con_ese_momento(self):
        g, cartas = montar(seed=912)
        otro = colocar(g, P0, ALIADO_SIN_VENTANA, Zone.MANO)
        ofrecidas = {a.uid for a in g.acciones_legales()
                     if a.tipo is ActionType.JUGAR_CARTA}
        self.assertEqual(ofrecidas, {cartas["guerrillero"].uid})
        self.assertNotIn(otro.uid, ofrecidas)

    def test_no_se_puede_jugar_aliado_ordinario_por_api_en_ventana(self):
        from myl.engine.game import GameError

        g, cartas = montar(seed=9122)
        otro = colocar(g, P0, ALIADO_SIN_VENTANA, Zone.MANO)
        oferta = g.acciones_legales(P0)
        self.assertNotIn(Action.jugar(otro.uid), oferta)
        p = g.state.jugadores[P0]
        antes = (g.state.tp, g.state.ventana_fase, len(g.log.events),
                 len(p.oro_pagado), g._criterio_secuencia_accion, g.rng.getstate())
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(otro.uid))
        self.assertEqual(antes, (g.state.tp, g.state.ventana_fase, len(g.log.events),
                                 len(p.oro_pagado), g._criterio_secuencia_accion, g.rng.getstate()))
        self.assertEqual(oferta, g.acciones_legales(P0))
        self.assertIs(otro.zona, Zone.MANO)
        jugar(g, cartas["guerrillero"].uid)
        self.assertIs(cartas["guerrillero"].zona, Zone.LINEA_DEFENSA)

    def test_jugar_la_carta_resuelve_el_etb_y_cierra_la_ventana(self):
        g, cartas = montar(seed=913)
        mano_antes = len(g.state.jugadores[P0].mano)
        robar_antes = len([e for e in g.state.log.events
                           if e.tipo == "robar"])
        jugar(g, cartas["guerrillero"].uid)
        self.assertIsNone(g.state.ventana_fase)
        self.assertIs(cartas["guerrillero"].zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "robar"]), robar_antes + 1)

    def test_cerrar_la_ventana_devuelve_las_acciones_normales(self):
        g, _ = montar(seed=914)
        cerrar = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.CERRAR_VENTANA_FASE]
        g.aplicar(cerrar[0])
        self.assertIsNone(g.state.ventana_fase)
        tipos = [a.tipo.name for a in g.acciones_legales()]
        self.assertIn("PONER_ORO", tipos)
        self.assertIn("CERRAR_VENTANA_ORO", tipos)
        self.assertNotIn("JUGAR_CARTA", tipos)

    def test_amb028_poner_oro_sigue_disponible_tras_jugar(self):
        g, cartas = montar(seed=915)
        jugar(g, cartas["guerrillero"].uid)
        self.assertFalse(g.state.jugadores[P0].ha_hecho_accion_en_vigilia)
        acciones = [(a.tipo.name, a.uid) for a in g.acciones_legales()]
        self.assertIn(("PONER_ORO", cartas["oro"].uid), acciones)

    def test_la_ventana_no_es_para_el_rival(self):
        g, _ = montar(seed=916)
        self.assertEqual(g.acciones_legales(P1), [])

    def test_cerrar_la_ventana_no_cambia_la_fase(self):
        g, _ = montar(seed=917)
        accion = [a for a in g.acciones_legales()
                  if a.tipo is ActionType.CERRAR_VENTANA_FASE][0]
        g.aplicar(accion)
        self.assertIs(g.state.tp, TP.PONER_ORO)
        self.assertEqual(g.state.log.events[-1].tipo, "ventana_fase_cerrada")


class VentanasDeFase(PlantillaCartas):
    """M3-M5: ventanas de Agrupación, Bloqueo y «cualquier Fase»."""

    def _montar(self, seed, momentos, tp, numero=158):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        relleno(g, P1, Zone.CASTILLO, 12)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        c = colocar(g, P0, numero, Zone.MANO)
        g.habilidades[c.def_id] = {
            "nombre": "fixture", "programa": [],
            "momentos_jugar": list(momentos),
        }
        g.state.tp = tp
        g.auto_avanzar()
        return g, c

    def test_agrupacion_agrupa_y_luego_abre_la_ventana(self):
        g, c = self._montar(920, ["agrupacion_propia"], TP.AGRUPACION)
        self.assertEqual(g.state.ventana_fase, "agrupacion_propia")
        # DAR 5.A.1-3: agrupar, disparar/resolver, y solo entonces jugar.
        tipos = [e.tipo for e in g.state.log.events]
        self.assertEqual(tipos.count("agrupar"), 1)
        self.assertEqual(tipos.count("inicio_turno"), 1)
        self.assertLess(tipos.index("agrupar"), tipos.index("inicio_turno"))
        self.assertLess(tipos.index("inicio_turno"),
                        tipos.index("ventana_fase_abierta"))
        jugar(g, c.uid)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertIsNone(g.state.ventana_fase)
        g.auto_avanzar()
        tipos = [e.tipo for e in g.state.log.events]
        self.assertEqual(tipos.count("inicio_turno"), 1)
        self.assertEqual(tipos.count("agrupar"), 1)
        self.assertIsNot(g.state.tp, TP.AGRUPACION)

    def test_agrupacion_no_ofrece_cartas_de_la_vigilia(self):
        g, _ = self._montar(921, ["vigilia_inicio"], TP.AGRUPACION)
        # La Agrupación se resuelve sin ventana y es la Vigilia la que la abre.
        self.assertNotIn("agrupacion_propia:AGRUPACION",
                         g.state.ventanas_fase_hechas)
        self.assertEqual(g.state.ventana_fase, "vigilia_inicio")

    def test_bloqueo_abre_la_ventana_antes_de_declarar(self):
        g, c = self._montar(922, ["bloqueo"], TP.INICIO_BLOQUEO)
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        jugar(g, c.uid)
        self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)

    def test_cualquier_fase_vale_en_la_vigilia_y_en_la_batalla(self):
        for seed, tp in ((923, TP.INICIO_DE_VIGILIA),
                         (924, TP.INICIO_BATALLA)):
            g, _ = self._montar(seed, ["cualquier_fase"], tp)
            self.assertIsNotNone(g.state.ventana_fase, tp)

    def test_cualquier_fase_no_vale_para_una_carta_de_vigilia(self):
        g, _ = self._montar(925, ["vigilia_inicio"], TP.INICIO_BATALLA)
        self.assertIsNone(g.state.ventana_fase)


if __name__ == "__main__":
    unittest.main()
