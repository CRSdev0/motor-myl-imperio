"""F4 lote A7 (Oro generado y busquedas en Vigilia): #143, #076 y #123.

Un test por clausula conectada (``test_cNNN_*``, ver ``plantilla_cartas.py``).
Clausulas conectadas (activadas «En tu Vigilia, una vez por turno» o «una vez
por turno»):

* #143 Puerta del Firmamento: buscar un Tótem en tu Castillo y ponerlo en la
  mano, o generar un Oro para Tótem de coste 2 o mas.
* #076 Metatrón: buscar un Aliado o Tótem de coste 3 o mas en tu Castillo y
  ponerlo en la mano, o generar un Oro para jugar cartas de coste 3 o mas.
* #123 Ángel Raziel: mostrar hasta un Tótem y ponerlo en la mano, o generar un
  Oro para Tótem de coste 2 o mas.

No conectada: la activada de Chamuel (#005/#078), porque su opcion «Barajar hasta
dos cartas de coste 2 o menos» no pide la cantidad y el motor elige el maximo (ver
``Documentacion/jugabilidad/F4_lotes_A5_A14.md``). Tampoco las reducciones de
coste. La activada de convertir Tótems de #143 se conectó en F3 etapa 7B
(``test_cartas_F3_convertir_concedida.py``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, entrada_de,
    partida, relleno,
)


def activar(g, fuente):
    g.aplicar(Action.habilidad(fuente.uid))


def elegir(g, clave):
    g.aplicar(Action.elegir_opcion(clave))


def resolver_busqueda(g, carta):
    """Si la búsqueda abre una elección de carta, elige ``carta`` (J0)."""
    if g.elecciones_para(0):
        g.aplicar(Action.elegir_cartas([carta.uid]))


def creditos(g, jugador=0):
    return list(g.state.jugadores[jugador].creditos_oro_virtual)


def numero_sin_programa(g, tipo, *, coste_min=0, coste_max=99):
    """Numero de una carta del tipo y coste, de la reserva de fixtures."""
    from plantilla_cartas import candidatas_fixture

    for d in candidatas_fixture(tipo, g=g):
        coste = d.coste_oro or 0
        if coste_min <= coste <= coste_max:
            return d.numero
    raise AssertionError("no hay carta de fixture para ese coste")


class PuertaDelFirmamento143(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        puerta = colocar(g, 0, 143, Zone.LINEA_APOYO)
        return g, puerta

    def test_c143_entrada_del_catalogo(self):
        self.assert_entrada(143, completo_carta=True)   # F3 etapa 7B: extension
        self.assertEqual(entrada_de(143)["activadas"][0]["una_vez_por_turno"], True)

    def test_c143_buscar_totem_en_castillo_a_mano(self):
        g, puerta = self._montar(1431)
        tot = relleno(g, 0, Zone.CASTILLO, 1, CardType.TOTEM)[0]
        relleno(g, 0, Zone.CASTILLO, 2)
        activar(g, puerta)
        elegir(g, "buscar_totem")
        resolver_busqueda(g, tot)
        self.assertIs(tot.zona, Zone.MANO)

    def test_c143_oro_para_totem_de_coste_2_o_mas(self):
        g, puerta = self._montar(1432)
        activar(g, puerta)
        elegir(g, "generar_oro_totem_2")
        (c,) = creditos(g)
        self.assertEqual(c.cantidad, 1)
        self.assertEqual(c.restriccion.tipos, ("Tótems",))
        self.assertEqual(c.restriccion.coste_impreso_min, 2)

    def test_c143_una_vez_por_turno(self):
        g, puerta = self._montar(1433)
        activar(g, puerta)
        elegir(g, "generar_oro_totem_2")
        self.assertNotIn(Action.habilidad(puerta.uid),
                         g.acciones_legales(0))


class Metatron076(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        meta = colocar(g, 0, 76, Zone.LINEA_DEFENSA)
        return g, meta

    def test_c076_entrada_del_catalogo(self):
        # Completa desde F4 oleada 3 (D.COSTE + D.CANT): test_cartas_oleada3_cant.py.
        self.assert_entrada(76, completo_carta=True)

    def test_c076_buscar_aliado_o_totem_coste_3_o_mas(self):
        g, meta = self._montar(761)
        caro = colocar(g, 0, numero_sin_programa(g, CardType.ALIADO, coste_min=3),
                       Zone.CASTILLO)
        barato = colocar(g, 0, numero_sin_programa(g, CardType.ALIADO, coste_max=2),
                         Zone.CASTILLO)
        activar(g, meta)
        elegir(g, "buscar_aliado_o_totem")
        resolver_busqueda(g, caro)
        self.assertIs(caro.zona, Zone.MANO)
        self.assertIs(barato.zona, Zone.CASTILLO)

    def test_c076_oro_para_jugar_cartas_de_coste_3_o_mas(self):
        g, meta = self._montar(762)
        activar(g, meta)
        elegir(g, "generar_oro_coste_3")
        (c,) = creditos(g)
        self.assertEqual(c.restriccion.coste_impreso_min, 3)
        self.assertEqual(c.restriccion.tipos, ())


class AngelRaziel123(PlantillaCartas):
    def _montar(self, seed):
        g = partida(seed)
        raziel = colocar(g, 0, 123, Zone.LINEA_DEFENSA)
        return g, raziel

    def test_c123_entrada_del_catalogo(self):
        self.assert_entrada(123, completo_carta=True)

    def test_c123_mostrar_totem_y_ponerlo_en_mano(self):
        g, raziel = self._montar(1231)
        tot = relleno(g, 0, Zone.CASTILLO, 1, CardType.TOTEM)[0]
        relleno(g, 0, Zone.CASTILLO, 2)
        activar(g, raziel)
        elegir(g, "mostrar_totem_a_mano")
        self.assertIs(tot.zona, Zone.MANO)

    def test_c123_oro_para_totem_de_coste_2_o_mas(self):
        g, raziel = self._montar(1232)
        activar(g, raziel)
        elegir(g, "generar_oro_totem_2")
        (c,) = creditos(g)
        self.assertEqual(c.restriccion.coste_impreso_min, 2)
        self.assertEqual(c.restriccion.tipos, ("Tótems",))


if __name__ == "__main__":
    unittest.main()
