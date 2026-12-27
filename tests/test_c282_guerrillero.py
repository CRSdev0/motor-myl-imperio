"""F4 lote O: #282 Guerrillero Rodriguez (Aliado).

Texto impreso (DB): «Indestructible. / Puedes jugarlo al comienzo de la Vigilia.
/ Cuando entra en juego, Roba una carta. / Las cartas sólo pueden ser puestas
en juego desde la mano de su dueño. / No puede ser afectado por Oros
oponentes.»

Decisiones conservadoras (AMB-194): la restricción de origen es GLOBAL
(sin sujeto, Glosario: cada jugador) y se declara `jugar_desde_zona` sin zonas,
que veta cualquier origen fuera de la Mano; la mitad «de su dueño» se comprueba
sobre la carta concreta en `puede_jugar_carta`. «Oros oponentes» se acota al
Oro cuyo jugador de juego no es el controlador del Guerrillero.

Un test por cláusula (``test_c282_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (
    TP,
    Action,
    CardType,
    PlantillaCartas,
    Zone,
    colocar,
    def_de,
    partida,
    relleno,
)
from test_talismanes_objetivos import def_limpia

from myl.engine import efectos as E
from myl.engine.keywords import KW_INDESTRUCTIBLE

P0, P1 = 0, 1
GUERRILLERO = 282


def montar(seed, *, turno_de=P0):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    relleno(g, P0, Zone.CASTILLO, 8)
    relleno(g, P1, Zone.CASTILLO, 8)
    return g


class Guerrillero282(PlantillaCartas):
    def test_c282_entrada_completa(self):
        e = self.assert_entrada(GUERRILLERO, completo_carta=True)
        self.assertEqual(e["texto"], def_de(GUERRILLERO).habilidad)
        self.assertEqual(e["momentos_jugar"], ["vigilia_inicio", "vigilia_oponente"])
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["jugar_desde_zona", "ser_afectado"])
        self.assertTrue(def_de(GUERRILLERO).texto_flags & KW_INDESTRUCTIBLE)

    def test_c282_etb_roba_una(self):
        g = montar(28201)
        antes = len(g.state.jugadores[P0].mano)
        g.state.generar_oro_virtual(P0, def_de(GUERRILLERO).coste_oro or 0)
        c = colocar(g, P0, GUERRILLERO, Zone.MANO)
        g.aplicar(Action.jugar(c.uid))
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_c282_solo_se_pone_en_juego_desde_la_mano(self):
        g = montar(28202)
        g.registrar_habilidades_de(
            colocar(g, P0, GUERRILLERO, Zone.LINEA_DEFENSA))
        self.assertIsNotNone(
            g.prohibicion_jugar_desde_zona(P0, Zone.CEMENTERIO))
        # Alcance global: también el rival.
        self.assertIsNotNone(
            g.prohibicion_jugar_desde_zona(P1, Zone.CASTILLO))

    def test_c282_no_se_juega_desde_origen_distinto_de_la_mano(self):
        g = montar(28203)
        guerr = colocar(g, P0, GUERRILLERO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(guerr)
        d = def_limpia(g, CardType.ALIADO, excluir=[guerr.def_id])
        cedido = colocar(g, P0, d.numero, Zone.CEMENTERIO)
        g.habilidades[d.id] = {"jugable_desde": ["cementerio"]}
        ok, motivo = g.puede_jugar_por_efecto(P0, cedido)
        self.assertFalse(ok)
        self.assertIn("jugar desde Cementerio", motivo)
        # Retirado el Guerrillero, el veto de origen desaparece (el coste es
        # otra cosa: se juega sin pagar para aislar la regla).
        g.state.mover(guerr, Zone.CEMENTERIO, razon="prueba")
        self.assertIsNone(g.prohibicion_jugar_desde_zona(P0, Zone.CEMENTERIO))
        self.assertTrue(g.puede_jugar_por_efecto(
            P0, cedido, sin_pagar_coste_impreso=True)[0])

    def test_c282_no_poner_en_juego_desde_la_mano_de_otro_dueno(self):
        g = montar(28204)
        guerr = colocar(g, P0, GUERRILLERO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(guerr)
        ajena = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                        Zone.MANO)
        ajena.owner = P1
        self.assertFalse(g.puede_jugar_carta(P0, ajena)[0])
        propia = colocar(g, P0, def_limpia(
            g, CardType.ALIADO, excluir=[guerr.def_id]).numero, Zone.MANO)
        self.assertTrue(g.puede_jugar_carta(P0, propia)[0])

    def test_c282_no_puede_ser_afectado_por_oros_oponentes(self):
        g = montar(28205)
        guerr = colocar(g, P0, GUERRILLERO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(guerr)
        oro_rival = colocar(g, P1, def_limpia(g, CardType.ORO).numero,
                            Zone.RESERVA_ORO)
        g.registrar_habilidades_de(oro_rival)
        self.assertEqual(E.desterrar(g, P1, 1, zonas=("en juego",),
                                     carta=guerr.uid, a="todos",
                                     fuente=oro_rival), [])
        self.assertIs(guerr.zona, Zone.LINEA_DEFENSA)
        # Un Oro del propio controlador sí puede afectarlo.
        oro_propio = colocar(g, P0, def_limpia(
            g, CardType.ORO, excluir=[oro_rival.def_id]).numero,
            Zone.RESERVA_ORO)
        g.registrar_habilidades_de(oro_propio)
        self.assertEqual(E.desterrar(g, P0, 1, zonas=("en juego",),
                                     carta=guerr.uid, a="todos",
                                     fuente=oro_propio), [guerr.uid])
        self.assertIs(guerr.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
