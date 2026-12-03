"""BORRADOR (no registrado): Rafael #003/#034 y Corona de la Bestia #113.

Retirados del lote A2 porque, al conectarlos, rompen fixtures AJENOS que eligen
"la primera carta sin programa":
  * #003/#034: `tests/test_triggers.py` T3 toma el primer Aliado de la mano
    (sale #034 Rafael) y exige que no tenga programa.
  * #113: `tests/test_ventanas_turno.py` toma el primer Oro sin programa (pasa a
    ser #114, del que el oponente tiene copia y dispara dos veces).
Para reactivarlos: copiar `A2_bloqueadas_por_fixtures.json` a `datos/programas/`,
este archivo a `tests/` (renombrado `test_cartas_A2b.py`), ejecutar
`python tools/generar_reimpresiones.py` y hacer robustos los dos fixtures
(p. ej. anadir `and c.def_id not in g.habilidades` en la seleccion).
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


def activar(g, fuente, indice=0):
    acc = [a for a in g.acciones_legales(fuente.owner)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid
           and a.objetivo in (None, indice)]
    assert len(acc) == 1, acc
    g.aplicar(acc[0])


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
    """Aliado de relleno (sin programa) del coste dado."""
    d = next(d for d in DB.all() if d.tipo is CardType.ALIADO
             and d.id not in g.habilidades and (d.coste_oro or 0) == n)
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
                         ("barajar_una", "barajar_ninguna", "robar_dos"))
        g.aplicar(Action.elegir_opcion("barajar_una"))
        e = g.elecciones[0]
        self.assertIn(chica.uid, e.candidatos)
        self.assertIn(propia.uid, e.candidatos)        # abierto: tambien las propias
        self.assertNotIn(grande.uid, e.candidatos)     # coste mayor al limite
        g.aplicar(Action.elegir_cartas((chica.uid,)))
        self.assertIs(chica.zona, Zone.CASTILLO)
        self.assertEqual(chica.owner, 1)               # al Castillo de su dueño
        self.assertEqual(len(g.state.jugadores[0].mano), 0)

    def modo_barajar_ninguna(self):
        g, carta, chica, grande, propia = self._jugar(70 + self.num)
        g.aplicar(Action.elegir_opcion("barajar_ninguna"))
        self.assertFalse(g.elecciones)
        self.assertIs(chica.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)

    def modo_robar(self):
        g, carta, chica, grande, propia = self._jugar(80 + self.num)
        g.aplicar(Action.elegir_opcion("robar_dos"))
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertIs(chica.zona, Zone.LINEA_DEFENSA)


class Rafael003(BarajaORoba, PlantillaCartas):
    num = 3
    tope = 3

    def test_c003_entrada_del_catalogo(self):
        e = self.assert_entrada(3, completo_carta=False)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertEqual(e["programa"][0]["pasos"][0]["op"], "elegir_entre")
        self.assertEqual(self.assert_entrada(34, completo_carta=False)["nombre"],
                         "Rafael")                      # reimpresion generada

    def test_c003_etb_modo_barajar_hasta_una_de_coste_3_o_menos(self):
        self.modo_barajar()

    def test_c003_etb_barajar_hasta_permite_ninguna(self):
        self.modo_barajar_ninguna()

    def test_c003_etb_modo_robar_dos(self):
        self.modo_robar()


class CoronaBestia113(PlantillaCartas):
    def test_c113_entrada_del_catalogo(self):
        e = self.assert_entrada(113, completo_carta=False)
        self.assertEqual([p["v"] for p in e["activadas"][0]["programa"]],
                         ["robar", "barajar"])

    def test_c113_activada_roba_y_baraja_una_de_la_mano(self):
        g = montar(90)
        castillo = relleno(g, 0, Zone.CASTILLO, 3)
        mano = relleno(g, 0, Zone.MANO, 2)
        corona = colocar(g, 0, 113, Zone.RESERVA_ORO)
        activar(g, corona)
        p = g.state.jugadores[0]
        # Roba una carta (la del tope) y luego elige cual de su mano barajar.
        self.assertIn(castillo[0].uid, [c.uid for c in p.mano])
        e = g.elecciones[0]
        self.assertEqual(len(e.candidatos), 3)         # incluye la recien robada
        g.aplicar(Action.elegir_cartas((mano[1].uid,)))
        self.assertIs(mano[1].zona, Zone.CASTILLO)
        self.assertEqual(len(p.mano), 2)
        self.assertEqual(len(p.castillo), 3)           # -1 robada, +1 barajada

    def test_c113_una_vez_por_turno(self):
        g = montar(91)
        relleno(g, 0, Zone.CASTILLO, 4)
        mano = relleno(g, 0, Zone.MANO, 2)
        corona = colocar(g, 0, 113, Zone.RESERVA_ORO)
        activar(g, corona)
        g.aplicar(Action.elegir_cartas((mano[0].uid,)))
        acc = [a for a in g.acciones_legales(0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == corona.uid]
        self.assertFalse(acc)


if __name__ == "__main__":
    unittest.main()
