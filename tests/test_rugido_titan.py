"""F4 #167 Rugido de Titán — prevención pendiente (dictamen 2026-11-07).

Un test por cláusula:
* entrada del catálogo: resolución con `prevenir_pendiente`, sin restricciones
  continuas desde el Cementerio;
* al jugarlo elige UNA carta Titán y registra una prevención pendiente;
* previene el PRIMER evento (afectar) y se consume;
* no protege a otro Titán;
* persiste en un turno posterior;
* no se traslada si la carta cambia de zona;
* sin jugarlo (en el Cementerio) no protege;
* reducción de coste por Titán controlado.

Interpretación de IA (CP), sin verificación oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, TP, Zone, colocar, partida,
)

P0, P1 = 0, 1
RUGIDO = 167
TITAN = 164          # Titán Abismal (Aliado)
OTRO_TITAN = 163     # Nephilim Titánico (Aliado)


def montar(seed: int):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def oros(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def jugar_rugido(g, titan):
    oros(g, P0, 3)
    r = colocar(g, P0, RUGIDO, Zone.MANO)
    g.aplicar(Action.jugar(r.uid))
    pendiente = next((e for e in g.elecciones if e.tipo.value == "cartas"), None)
    if pendiente is not None:
        g.aplicar(Action.elegir_cartas((titan.uid,)))
    return r


class RugidoDeTitan167(PlantillaCartas):
    def test_c167_entrada_del_catalogo(self):
        e = self.assert_entrada(RUGIDO, completo_carta=True)
        self.assertNotIn("restricciones", e)
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual(programa[0]["v"], "prevenir_pendiente")
        self.assertEqual(programa[0]["params"]["eventos"],
                         ["anular", "cancelar", "afectar"])
        ranura = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "nombre_titan")

    def test_c167_al_jugarlo_registra_una_prevencion_pendiente(self):
        g = montar(1701)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        jugar_rugido(g, titan)
        self.assertEqual(len(g.prevenciones_pendientes), 1)
        pv = g.prevenciones_pendientes[0]
        self.assertEqual(pv["objeto_uid"], titan.uid)
        self.assertFalse(pv["usada"])
        self.assertIs(titan.zona, Zone.LINEA_DEFENSA)

    def test_c167_previene_el_primer_efecto_y_se_consume(self):
        g = montar(1702)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        jugar_rugido(g, titan)
        self.assertFalse(g.puede_ser_afectado(titan, rival)[0])
        self.assertTrue(g.prevenciones_pendientes[0]["usada"])
        self.assertTrue(g.puede_ser_afectado(titan, rival)[0])

    def test_c167_no_protege_a_otro_titan(self):
        g = montar(1703)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, OTRO_TITAN, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        jugar_rugido(g, titan)
        self.assertTrue(g.puede_ser_afectado(otro, rival)[0])

    def test_c167_persiste_en_un_turno_posterior(self):
        g = montar(1704)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        jugar_rugido(g, titan)
        g.state.turno += 2
        self.assertFalse(g.puede_ser_afectado(titan, rival)[0])

    def test_c167_no_se_traslada_si_cambia_de_zona(self):
        g = montar(1705)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        jugar_rugido(g, titan)
        g.state.mover(titan, Zone.CEMENTERIO, razon="test")
        copia = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        self.assertTrue(g.puede_ser_afectado(copia, rival)[0])

    def test_c167_en_el_cementerio_no_protege(self):
        g = montar(1706)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, 158, Zone.LINEA_DEFENSA)
        colocar(g, P0, RUGIDO, Zone.CEMENTERIO)
        self.assertEqual(g.prevenciones_pendientes, [])
        self.assertTrue(g.puede_ser_afectado(titan, rival)[0])

    def test_c167_reduce_el_coste_por_titan_controlado(self):
        g = montar(1707)
        r = colocar(g, P0, RUGIDO, Zone.MANO)
        self.assertEqual(g.coste_efectivo(r), 3)
        colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(r), 2)


if __name__ == "__main__":
    unittest.main()
