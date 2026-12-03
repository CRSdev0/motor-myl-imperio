"""#045 Libro de Enoc: ETB, veto de la Reserva y continua del Oro Pagado.

Cláusulas (todas las del texto impreso):

* ETB: Roba una carta.
* En la Reserva: los jugadores no pueden jugar cartas ni utilizar habilidades
  de cartas que estén en su Cementerio o Destierro, a menos que Barajen una
  carta de su mano.
* En el Oro Pagado: tus Aliados ganan 1 de Fuerza e Indestructible.

El «a menos que» se cobra en el Paso B (``peaje_fuera_de_zona``); la decisión
de qué carta se baraja es determinista (la última de la Mano, AMB-183).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, eventos,
    neutralizar, partida, relleno,
)

from myl.engine import GameError, continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def _aliado(g, jugador, zona=Zone.LINEA_DEFENSA):
    d = def_de(11)
    neutralizar(g, d)
    return colocar(g, jugador, 11, zona)


def _preparar(g, *, libro_zona=Zone.RESERVA_ORO, mano=0):
    """Oros de prueba primero (para no pagar con el propio Libro) y Libro."""
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    libro = colocar(g, P0, 45, libro_zona)
    for _ in range(mano):
        colocar(g, P0, 0, Zone.MANO)
    relleno(g, P0, Zone.CASTILLO, 8)
    g.state.turno_de = g.state.activo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    return libro


class LibroDeEnoc(PlantillaCartas):
    def test_c045_roba1(self):
        g = partida(301)
        self.assert_entrada(45, completo_carta=True)
        libro = colocar(g, P0, 45, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 5)
        n_mano = len(g.state.jugadores[P0].mano)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.PONER_ORO
        g._poner_oro(P0, libro.uid)
        self.assertEqual(len(g.state.jugadores[P0].mano), n_mano)
        self.assertTrue(eventos(g, "etb_dispara")[-1].datos["completa_carta"])

    def test_c045_reserva_bloquea_jugar_cementerio(self):
        g = partida(302)
        _preparar(g)
        d = def_de(92)          # Samael: Exhumar, ETB neutralizado
        neutralizar(g, d)
        samael = colocar(g, P0, 92, Zone.CEMENTERIO)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, samael.uid, None, via_exhumar=True)
        self.assertIsNotNone(
            g.prohibicion_jugar_desde_zona(P0, Zone.CEMENTERIO))

    def test_c045_reserva_barajar_permite_jugar(self):
        g = partida(303)
        _preparar(g, mano=1)
        d = def_de(92)
        neutralizar(g, d)
        samael = colocar(g, P0, 92, Zone.CEMENTERIO)
        mano_antes = [c.uid for c in g.state.jugadores[P0].mano]
        self.assertIsNone(g.prohibicion_jugar_desde_zona(P0, Zone.CEMENTERIO))
        g._jugar_carta(P0, samael.uid, None, via_exhumar=True)
        self.assertEqual(samael.zona, Zone.LINEA_DEFENSA)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].mano], [])
        self.assertEqual(len(mano_antes), 1)
        peajes = eventos(g, "peaje_fuera_de_zona")
        self.assertEqual(len(peajes), 1)
        self.assertEqual(peajes[0].datos["cartas"], mano_antes)
        self.assertEqual(peajes[0].datos["zona"], Zone.CEMENTERIO.value)

    def test_c045_reserva_bloquea_activar_cementerio(self):
        g = partida(304)
        _preparar(g)
        belial = colocar(g, P0, 237, Zone.CEMENTERIO)
        relleno(g, P0, Zone.CASTILLO, 6)
        puede, motivo = C.puede_activar_habilidades(g, belial)
        self.assertFalse(puede)
        self.assertIn("Libro de Enoc", motivo)
        # No se ofrece la activación (ni siquiera con la ventana abierta).
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.value == "activar_habilidad" and a.uid == belial.uid]
        self.assertEqual(acciones, [])

    def test_c045_reserva_barajar_permite_activar(self):
        g = partida(305)
        _preparar(g, mano=1)
        belial = colocar(g, P0, 237, Zone.CEMENTERIO)
        relleno(g, P0, Zone.CASTILLO, 6)
        puede, motivo = C.puede_activar_habilidades(g, belial)
        self.assertTrue(puede, motivo)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.value == "activar_habilidad" and a.uid == belial.uid]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertEqual(belial.zona, Zone.MANO)
        peajes = eventos(g, "peaje_fuera_de_zona")
        self.assertEqual(len(peajes), 1)
        self.assertEqual(peajes[0].datos["zona"], Zone.CEMENTERIO.value)

    def test_c045_no_bloquea_fuera_de_la_reserva(self):
        g = partida(306)
        _preparar(g, libro_zona=Zone.MANO, mano=0)
        d = def_de(92)
        neutralizar(g, d)
        samael = colocar(g, P0, 92, Zone.CEMENTERIO)
        self.assertIsNone(g.prohibicion_jugar_desde_zona(P0, Zone.CEMENTERIO))
        g._jugar_carta(P0, samael.uid, None, via_exhumar=True)
        self.assertEqual(samael.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(eventos(g, "peaje_fuera_de_zona"))

    def test_c045_afecta_a_los_dos_jugadores(self):
        g = partida(307)
        _preparar(g)
        self.assertIsNotNone(
            g.prohibicion_jugar_desde_zona(P1, Zone.CEMENTERIO))
        self.assertIsNotNone(
            g.prohibicion_activar_desde_zona(P1, Zone.DESTIERRO))

    def test_c045_oro_pagado_fuerza_indestructible(self):
        g = partida(308)
        _preparar(g, libro_zona=Zone.ORO_PAGADO)
        aliado = _aliado(g, P0)
        self.assertEqual(g.fuerza_efectiva(aliado), def_de(11).fuerza + 1)
        self.assertTrue(g.es_indestructible(aliado))
        # Fuera del Oro Pagado la continua deja de aplicar.
        libro = next(c for c in g.state.jugadores[P0].oro_pagado
                     if c.def_id == def_de(45).id)
        g.state.mover(libro, Zone.RESERVA_ORO, razon="prueba")
        self.assertEqual(g.fuerza_efectiva(aliado), def_de(11).fuerza)
        self.assertFalse(g.es_indestructible(aliado))



    def test_c045_no_ofrece_exhumar_si_no_puede_pagar_el_peaje(self):
        g = partida(307)
        _preparar(g, mano=0)
        baphomet = colocar(g, P0, 68, Zone.CEMENTERIO)   # Exhumar
        ofrecidas = [a for a in g.acciones_legales(P0) if a.uid == baphomet.uid]
        self.assertEqual(ofrecidas, [])
        # Con una carta en la Mano el peaje es pagable y la jugada se ofrece.
        colocar(g, P0, 0, Zone.MANO)
        ofrecidas = [a for a in g.acciones_legales(P0) if a.uid == baphomet.uid]
        self.assertTrue(ofrecidas)

    def test_c045_el_descarte_de_coste_no_consume_el_peaje(self):
        # Regresión (auditoría 4b7af04, semilla 159): Baphomet (#068) ofrece
        # descartar una carta para reducir su coste. Si el jugador descarta la
        # única carta de la Mano, ya no puede pagar el «a menos que» del Libro
        # de Enoc y la jugada ofrecida se rechaza. Se reserva esa carta.
        g = partida(309)
        _preparar(g, mano=1)
        baphomet = colocar(g, P0, 68, Zone.CEMENTERIO)   # Exhumar, coste 2
        ofrecidas = [a for a in g.acciones_legales(P0)
                     if a.uid == baphomet.uid and a.via_exhumar]
        self.assertTrue(ofrecidas)
        g.aplicar(ofrecidas[0])
        # No se abre descarte: la única carta de la Mano paga el peaje.
        self.assertFalse([e for e in g.elecciones
                          if e.clave.startswith("jugar_descarte")])
        self.assertEqual(baphomet.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(g, "peaje_fuera_de_zona")), 1)
        self.assertFalse(eventos(g, "jugada_no_realizada"))

    def test_c045_si_sobra_mano_el_descarte_sigue_disponible(self):
        # El descarte solo se recorta lo justo: con dos cartas en la Mano una
        # paga el peaje y la otra sigue siendo descartable.
        g = partida(310)
        _preparar(g, mano=2)
        baphomet = colocar(g, P0, 68, Zone.CEMENTERIO)
        ofrecidas = [a for a in g.acciones_legales(P0)
                     if a.uid == baphomet.uid and a.via_exhumar]
        self.assertTrue(ofrecidas)
        g.aplicar(ofrecidas[0])
        self.assertEqual(len(g.elecciones), 1)
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.maximo, 1)
        g.aplicar(Action.elegir_cartas(tuple(eleccion.candidatos[:1])))
        self.assertEqual(baphomet.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(g, "peaje_fuera_de_zona")), 1)
        self.assertFalse(eventos(g, "jugada_no_realizada"))


if __name__ == "__main__":
    unittest.main()
