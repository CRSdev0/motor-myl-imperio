"""ECL-011 P1: «un Cementerio» frente a «los Cementerios» (#226, #233, #115).

Semantica adoptada (F4_adopciones.md, ECL-011):
  * «un Cementerio»: el de cualquier jugador, todas las cartas del mismo;
  * «de los Cementerios»: se pueden mezclar;
  * elige el controlador; puede elegir 0; cada carta va al Castillo de su dueño,
    se muestra, y solo se baraja el Castillo que recibe cartas.
Un test por clausula (``test_cNNN_*``). CP-064: se aplico la regla «mismo
Cementerio»; CP-065: una carta de Cementerio ajeno vuelve al Castillo de su dueño.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, eventos,
    jugar_desde_mano, partida, poner_oro_en_reserva, relleno, uids,
)
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def cp(g, criterio):
    return [e for e in g.state.log.of_type("criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def elegir(g, elegidas):
    """Elige y, si es un «hasta» incompleto, confirma (protocolo de elecciones)."""
    elegidas = tuple(elegidas)
    g.aplicar(Action.elegir_cartas(elegidas))
    if g.elecciones and tuple(g.elecciones[0].eleccion_uids) == elegidas:
        g.aplicar(Action.elegir_cartas(elegidas))


def barajados(g):
    return [e.jugador for e in eventos(g, "barajar_castillo")]


def montar(seed, n_propio=3, n_rival=3):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 8)
    cp0 = relleno(g, 0, Zone.CEMENTERIO, n_propio)
    cp1 = relleno(g, 1, Zone.CEMENTERIO, n_rival)
    g.state.log.clear()
    return g, cp0, cp1


def hidromiel(g, modo="cementerio_rival"):
    """Pone #226 y elige de que Cementerio Barajar («de un Cementerio»)."""
    h = colocar(g, 0, 226, Zone.MANO)
    poner_oro_en_reserva(g, h)
    g.aplicar(Action.elegir_opcion(modo))
    return h


class Hidromiel226(PlantillaCartas):
    def test_c226_entrada_del_catalogo(self):
        e = self.assert_entrada(226, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")

    def test_c226_etb_baraja_del_cementerio_rival_y_roba_dos(self):
        g, cp0, cp1 = montar(1)
        mano_antes = len(g.state.jugadores[0].mano)
        hidromiel(g)
        e = g.elecciones[0]
        self.assertEqual(e.minimo, 0)
        self.assertEqual(set(e.candidatos), set(uids(cp1)))
        elegidas = uids(cp1[:2])
        elegir(g, tuple(elegidas))
        p0, p1 = g.state.jugadores
        for u in elegidas:
            self.assertIn(u, uids(p1.castillo))
        self.assertEqual(len(p1.cementerio), 1)
        self.assertEqual(len(p0.cementerio), 3)
        self.assertEqual(barajados(g), [1])
        self.assertEqual(len(p0.mano), mano_antes + 2)
        self.assertEqual(len(cp(g, "CP-065")), 1)

    def test_c226_baraja_del_cementerio_propio_solo_baraja_el_propio(self):
        g, cp0, cp1 = montar(2)
        hidromiel(g, "cementerio_propio")
        elegir(g, tuple(uids(cp0[:3])))
        p0, p1 = g.state.jugadores
        self.assertEqual(len(p0.cementerio), 0)
        self.assertEqual(len(p1.cementerio), 3)
        self.assertEqual(barajados(g), [0])
        self.assertEqual(cp(g, "CP-065"), [])

    def test_c226_rechaza_seleccion_de_dos_cementerios(self):
        g, cp0, cp1 = montar(3)
        hidromiel(g)
        antes = (uids(g.state.jugadores[0].cementerio),
                 uids(g.state.jugadores[1].cementerio), len(g.state.log))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((cp0[0].uid, cp1[0].uid)))
        despues = (uids(g.state.jugadores[0].cementerio),
                   uids(g.state.jugadores[1].cementerio), len(g.state.log))
        self.assertEqual(antes, despues)
        # las acciones ofrecidas nunca mezclan Cementerios
        for a in g.acciones_legales():
            duenos = {next(c.owner for c in cp0 + cp1 if c.uid == u)
                      for u in a.uids}
            self.assertLessEqual(len(duenos), 1)

    def test_c226_puede_elegir_cero_y_no_baraja_nada(self):
        g, cp0, cp1 = montar(4)
        mano_antes = len(g.state.jugadores[0].mano)
        hidromiel(g)
        elegir(g, ())
        self.assertEqual(barajados(g), [])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)
        self.assertEqual(cp(g, "CP-065"), [])

    def test_c226_sin_cartas_en_los_cementerios_solo_roba(self):
        g, _, _ = montar(5, 0, 0)
        mano_antes = len(g.state.jugadores[0].mano)
        hidromiel(g)
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)

    def test_c226_hasta_tres_aunque_el_cementerio_tenga_menos(self):
        g, cp0, cp1 = montar(6, 2, 5)
        hidromiel(g)
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 3)
        elegir(g, tuple(uids(cp1[:3])))
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

    def test_c226_las_cartas_barajadas_se_muestran(self):
        g, cp0, cp1 = montar(7)
        hidromiel(g)
        elegir(g, (cp1[0].uid,))
        self.assertTrue(any(
            e.datos.get("motivo") == "barajada_desde_cementerio"
            for e in g.state.log.events))


class MiguelGrau233(PlantillaCartas):
    def test_c233_etb_baraja_de_los_cementerios_mezclando_y_roba_dos(self):
        g, cp0, cp1 = montar(11, 2, 2)
        grau = colocar(g, 0, 233, Zone.MANO)
        mano_antes = len(g.state.jugadores[0].mano) - 1
        jugar_desde_mano(g, grau)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), set(uids(cp0 + cp1)))
        elegidas = (cp0[0].uid, cp1[0].uid, cp1[1].uid)
        elegir(g, elegidas)
        p0, p1 = g.state.jugadores
        self.assertEqual(len(p0.cementerio), 1)
        self.assertEqual(len(p1.cementerio), 0)
        self.assertEqual(set(barajados(g)), {0, 1})
        self.assertEqual(len(p0.mano), mano_antes + 2)
        # «los Cementerios» no aplica la regla del mismo Cementerio
        self.assertEqual(cp(g, "CP-064"), [])

    def test_c233_etb_puede_elegir_cero(self):
        g, cp0, cp1 = montar(12, 2, 2)
        grau = colocar(g, 0, 233, Zone.MANO)
        jugar_desde_mano(g, grau)
        elegir(g, ())
        self.assertEqual(barajados(g), [])


class LibroObras115(PlantillaCartas):
    def test_c115_etb_baraja_hasta_cuatro_de_los_cementerios_y_roba_una(self):
        g, cp0, cp1 = montar(21, 2, 3)
        libro = colocar(g, 0, 115, Zone.MANO)
        mano_antes = len(g.state.jugadores[0].mano) - 1
        poner_oro_en_reserva(g, libro)
        e = g.elecciones[0]
        self.assertEqual(e.maximo, 4)
        elegir(g, tuple(uids(cp0 + cp1[:2])))
        p0, p1 = g.state.jugadores
        self.assertEqual(len(p0.cementerio), 0)
        self.assertEqual(len(p1.cementerio), 1)
        self.assertEqual(sorted(barajados(g)), [0, 1])
        self.assertEqual(len(p0.mano), mano_antes + 1)

    def test_c115_entrada_completa_en_catalogo(self):
        e = self.assert_entrada(115, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertEqual(e["limites"][0]["tipo"], "controlar_copias")
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "convertir")

    def _montar_activa(self, seed, *, oros_rival=4, pagado_rival=True):
        from myl.engine import continuas as C
        from plantilla_cartas import definicion_libre

        g = partida(seed)
        g.primer_turno = False
        g.state.turno = 2
        libro = colocar(g, 0, 115, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(libro)
        d_oro = definicion_libre(g, CardType.ORO)
        for _ in range(max(0, oros_rival - (1 if pagado_rival else 0))):
            colocar(g, 1, d_oro.numero, Zone.RESERVA_ORO)
        pagado = (colocar(g, 1, d_oro.numero, Zone.ORO_PAGADO)
                  if pagado_rival else None)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, libro, pagado, C

    def _activaciones(self, g, libro, jugador=0):
        return [a for a in g.acciones_legales(jugador)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == libro.uid]

    def test_c115_activa_convierte_el_libro_y_sube_un_oro_oponente(self):
        from myl.engine import CardType

        g, libro, pagado, C = self._montar_activa(1150)
        acts = self._activaciones(g, libro)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        self.assertIs(pagado.zona, Zone.MANO)       # a la mano de su dueño
        self.assertEqual(pagado.owner, 1)
        self.assertIs(libro.zona, Zone.RESERVA_ORO)
        self.assertIs(g.state.tipo_efectivo(libro), CardType.ORO)
        self.assertTrue(C.silenciada(g, libro))     # Oro sin habilidad
        self.assertFalse(self._activaciones(g, libro))

    def test_c115_activa_exige_dos_oros_mas_del_rival(self):
        g, libro, _pagado, _C = self._montar_activa(1151, oros_rival=2)
        self.assertFalse(self._activaciones(g, libro))

    def test_c115_activa_exige_un_oro_rival_en_el_oro_pagado(self):
        g, libro, _pagado, _C = self._montar_activa(
            1152, oros_rival=4, pagado_rival=False)
        self.assertFalse(self._activaciones(g, libro))

    def test_c115_activa_solo_en_tu_turno(self):
        g, libro, _pagado, _C = self._montar_activa(1153)
        g.state.turno_de = g.state.activo = 1
        self.assertFalse(self._activaciones(g, libro, jugador=0))

    def test_c115_no_puedes_controlar_mas_copias(self):
        from myl.engine.game import GameError

        g = partida(1154)
        g.primer_turno = False
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 0
        primero = colocar(g, 0, 115, Zone.MANO)
        segundo = colocar(g, 0, 115, Zone.MANO)
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[0].oro_puesto_este_turno = False
        g._poner_oro(0, primero.uid)
        with self.assertRaises(GameError):
            g.state.jugadores[0].oro_puesto_este_turno = False
            g._poner_oro(0, segundo.uid)


if __name__ == "__main__":
    unittest.main()
