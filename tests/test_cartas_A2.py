"""F4 lote A2 (Barajar): clausulas de barajar en cartas parciales.

Carta: #032 Cain. ECL-019 b / ECL-012 Q7: el modo (barajar «hasta una» o robar
dos) se elige en el Paso A junto con su objetivo (`modos_declaracion`); «hasta
una» es una ranura de minimo 0. Un test por clausula (``test_cNNN_*``). Sin zona = en juego de ambos jugadores (ECL-012 Q1).
Registro: ``Documentacion/jugabilidad/F4_lotes_A1_A2_A3.md``.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, DB, CardInst, CardType, PlantillaCartas, Zone, colocar,
    partida, relleno,
)


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    return g


def jugar(g, inst):
    """Juega ``inst`` pagando con Oros REALES en la Reserva (el ``oro_de_prueba``
    tiene def_id -1 y no es filtrable por los verbos que recorren la mesa)."""
    for _ in range(DB.get(inst.def_id).coste_oro or 0):
        colocar(g, inst.owner, 227, Zone.RESERVA_ORO)
    g.aplicar(Action.jugar(inst.uid))


def con_coste(g, jugador, zona, n):
    """Aliado de relleno del coste dado (fixture inocuo)."""
    from plantilla_cartas import candidatas_fixture

    d = candidatas_fixture(CardType.ALIADO, g=g, coste=n)[0]
    inst = CardInst(uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
                    controller=jugador if zona.en_juego else None, zona=zona,
                    texto_flags=d.texto_flags)
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


class BarajaORoba:
    """Cuerpo comun de Rafael #003 y Cain #032 (ETB «Baraja hasta una carta de
    coste N o menos o Roba dos cartas»)."""

    num = 0
    tope = 0

    def _jugar(self, seed):
        g = montar(seed)
        relleno(g, 0, Zone.CASTILLO, 5)
        chica = con_coste(g, 1, Zone.LINEA_DEFENSA, self.tope)
        grande = con_coste(g, 1, Zone.LINEA_ATAQUE, self.tope + 1)
        propia = con_coste(g, 0, Zone.LINEA_APOYO, self.tope)
        carta = colocar(g, 0, self.num, Zone.MANO)
        jugar(g, carta)
        return g, carta, chica, grande, propia

    def modo_barajar(self):
        g, carta, chica, grande, propia = self._jugar(60 + self.num)
        self.assertEqual(g.elecciones[0].opciones,
                         ("barajar_una", "robar_dos"))
        self.assertFalse(g.elecciones[0].privada)       # el modo es publico (A)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertIn(chica.uid, e.candidatos)
        self.assertIn(propia.uid, e.candidatos)        # abierto: tambien las propias
        self.assertNotIn(grande.uid, e.candidatos)     # coste mayor al limite
        self.assertEqual((e.minimo, e.maximo), (0, 1))   # «hasta una»
        g.aplicar(Action.elegir_cartas((chica.uid,)))
        self.assertIs(chica.zona, Zone.CASTILLO)
        self.assertEqual(chica.owner, 1)               # al Castillo de su dueño
        self.assertEqual(len(g.state.jugadores[0].mano), 0)

    def modo_barajar_ninguna(self):
        g, carta, chica, grande, propia = self._jugar(70 + self.num)
        g.aplicar(Action.elegir_opcion("barajar_una"))
        g.aplicar(Action.elegir_cartas(()))               # «hasta»: cero vale
        self.assertFalse(g.elecciones)
        self.assertIs(chica.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)

    def modo_robar(self):
        g, carta, chica, grande, propia = self._jugar(80 + self.num)
        g.aplicar(Action.elegir_opcion("robar_dos"))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertIs(chica.zona, Zone.LINEA_DEFENSA)


class Cain032(BarajaORoba, PlantillaCartas):
    num = 32
    tope = 2

    def test_c032_entrada_del_catalogo(self):
        e = self.assert_entrada(32, completo_carta=True)
        modo = e["programa"][0]["modos_declaracion"][0]
        self.assertEqual(modo["objetivos_declaracion"][0]["filtro"],
                         "coste_2_o_menos")
        self.assertEqual(modo["objetivos_declaracion"][0]["minimo"], 0)

    def test_c032_etb_modo_barajar_hasta_una_de_coste_2_o_menos(self):
        self.modo_barajar()

    def test_c032_etb_barajar_hasta_permite_ninguna(self):
        self.modo_barajar_ninguna()

    def test_c032_etb_modo_robar_dos(self):
        self.modo_robar()


if __name__ == "__main__":
    unittest.main()
