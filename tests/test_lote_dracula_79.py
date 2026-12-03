"""Lote 79 de la edicion Dracula: #1033 CASTILLO DRACULA.

Clausulas:
1. Al entrar, Baraja y/o Destierra hasta dos cartas en juego cuyos costes
   sumen 3 o menos, y Roba dos cartas.
2. Una vez por turno, paga un Oro para elegir entre no recibir dano de combate,
   no ser afectado por efectos oponentes, o que el oponente Bote cinco.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula,
)
from myl.engine.actions import Action  # noqa: E402

P0, P1 = 0, 1
CASTILLO = 1033
COSTE_1 = 1042
COSTE_2 = 1043
COSTE_3 = 1005
COSTE_4 = 1116


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def preparar_etb(seed):
    g = partida_dracula(seed)
    castillo = colocar_dracula(g, P0, CASTILLO, Zone.MANO)
    g.registrar_habilidades_de(castillo)
    relleno_dracula(g, P0, Zone.CASTILLO, 5)
    relleno_dracula(g, P1, Zone.CASTILLO, 5)
    return g, castillo


class CastilloDracula1033(PlantillaDracula):
    def test_c1033_entrada_del_catalogo(self):
        e = self.assert_entrada(CASTILLO, completo_carta=True)
        (etb,) = e["programa"]
        repartir, robar = etb["pasos"]
        self.assertEqual(repartir["op"], "repartir_unico")
        self.assertEqual(repartir["n"], 2)
        self.assertEqual(repartir["suma_coste_max"], 3)
        self.assertEqual(repartir["zonas"], [
            "linea_defensa", "linea_ataque", "linea_apoyo",
            "reserva_oro", "oro_pagado"])
        self.assertEqual([v["v"] for v in repartir["verbos"]],
                         ["barajar", "desterrar"])
        self.assertEqual(robar["params"], {"n": 2})
        (act,) = e["activadas"]
        self.assertEqual(act["coste"], {"tipo": "oro", "n": 1})
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["sin_dano_combate", "inmune_oponentes",
                          "bota_cinco"])

    def test_c1033_etb_reparte_dos_y_roba_dos(self):
        g, castillo = preparar_etb(1033001)
        uno = poner(g, P0, COSTE_1, Zone.LINEA_DEFENSA)
        dos = poner(g, P1, COSTE_2, Zone.LINEA_ATAQUE)
        jugar_dracula(g, castillo)
        g.aplicar(Action.elegir_cartas([uno.uid, dos.uid]))
        g.aplicar(Action.elegir_opcion("barajar"))
        g.aplicar(Action.elegir_opcion("desterrar"))
        self.assertIs(castillo.zona, Zone.LINEA_APOYO)
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(dos.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1033_etb_una_carta_de_coste_3(self):
        g, castillo = preparar_etb(1033002)
        carta = poner(g, P0, COSTE_3, Zone.LINEA_DEFENSA)
        jugar_dracula(g, castillo)
        g.aplicar(Action.elegir_cartas([carta.uid]))
        g.aplicar(Action.elegir_cartas([carta.uid]))
        g.aplicar(Action.elegir_opcion("desterrar"))
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1033_etb_sin_cartas_solo_roba_dos(self):
        g, castillo = preparar_etb(1033003)
        jugar_dracula(g, castillo)
        g.aplicar(Action.elegir_cartas([]))
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1033_etb_rechaza_suma_mayor_que_3(self):
        g, castillo = preparar_etb(1033004)
        uno = poner(g, P0, COSTE_1, Zone.LINEA_DEFENSA)
        caro = poner(g, P0, COSTE_4, Zone.LINEA_DEFENSA)
        jugar_dracula(g, castillo)
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas([uno.uid, caro.uid]))
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c1033_etb_no_ofrece_cartas_del_cementerio(self):
        g, castillo = preparar_etb(1033005)
        en_cementerio = poner(g, P0, COSTE_1, Zone.CEMENTERIO)
        jugar_dracula(g, castillo)
        eleccion = g.elecciones[0]
        self.assertNotIn(en_cementerio.uid, eleccion.candidatos)

    def _con_activada(self, seed):
        g = partida_dracula(seed)
        castillo = colocar_dracula(g, P0, CASTILLO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(castillo)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        g.state.oro_de_prueba(P0)
        return g, castillo

    def test_c1033_activada_suprime_dano_de_combate(self):
        g, castillo = self._con_activada(1033006)
        activar_dracula(g, castillo, 0)
        self.assertTrue(g.state.dano_suprimido(P0, "combate"))
        self.assertEqual(g.state.jugadores[P0].reserva_oro, [])

    def test_c1033_activada_protege_al_jugador(self):
        g, castillo = self._con_activada(1033007)
        activar_dracula(g, castillo, 1)
        (proteccion,) = g.state.protecciones_jugador
        self.assertEqual(proteccion["jugador"], P0)
        self.assertEqual(proteccion["hasta_turno"], g.state.turno + 2)

    def test_c1033_activada_hace_botar_cinco_al_rival(self):
        g, castillo = self._con_activada(1033008)
        activar_dracula(g, castillo, 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5)

    def test_c1033_activada_sin_oro_no_se_ofrece(self):
        g = partida_dracula(1033009)
        castillo = colocar_dracula(g, P0, CASTILLO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(castillo)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        self.assertEqual(activaciones_dracula(g, castillo), [])

    def test_c1033_activada_una_vez_por_turno(self):
        g, castillo = self._con_activada(1033010)
        activar_dracula(g, castillo, 2)
        self.assertEqual(activaciones_dracula(g, castillo), [])


if __name__ == "__main__":
    unittest.main()
