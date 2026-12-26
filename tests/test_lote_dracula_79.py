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
        baraja, destierra = etb["objetivos_declaracion"]
        self.assertEqual([r["clave"] for r in (baraja, destierra)],
                         ["castillo_1033_barajar", "castillo_1033_desterrar"])
        for r in (baraja, destierra):
            self.assertEqual(r["n"], 2)
            self.assertEqual(r["minimo"], 0)
            self.assertEqual(r["suma_coste_max"], 3)
            self.assertEqual(r["zonas"], [
                "linea_defensa", "linea_ataque", "linea_apoyo",
                "reserva_oro", "oro_pagado"])
            self.assertEqual(r["presupuesto"],
                             {"grupo": "castillo_dracula_reparto_1033", "max": 2})
        self.assertEqual(destierra["distinta_de"], [baraja["clave"]])
        self.assertEqual([p["v"] for p in etb["pasos"]],
                         ["desterrar", "barajar", "robar"])
        self.assertEqual(etb["pasos"][-1]["params"], {"n": 2})
        (act,) = e["activadas"]
        self.assertEqual(act["coste"], {"tipo": "oro", "n": 1})
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["sin_dano_combate", "inmune_oponentes",
                          "bota_cinco"])

    def _declarar_ranura(self, g, verbo, *uids):
        self.assertTrue(g.elecciones, "Falta el selector de Paso A.")
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "cartas")
        self.assertTrue(e.clave.endswith("castillo_1033_" + verbo), e.clave)
        self.assertTrue(set(uids) <= set(e.candidatos))
        g.aplicar(Action.elegir_cartas(uids))
        if g.elecciones and g.elecciones[0] is e:
            self.assertTrue(uids)
            self.assertEqual(set(e.eleccion_uids), set(uids))
            g.aplicar(Action.elegir_cartas(uids))
        self.assertTrue(not g.elecciones or g.elecciones[0] is not e)

    def test_c1033_exceso_entre_verbos_no_mutante(self):
        g, castillo = preparar_etb(1033090)
        baraja = poner(g, P0, COSTE_2, Zone.LINEA_DEFENSA)
        legal = poner(g, P1, COSTE_1, Zone.LINEA_ATAQUE)
        exceso = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, castillo)
        self._declarar_ranura(g, "barajar", baraja.uid)
        self.assertIn(legal.uid, g.elecciones[0].candidatos)
        self.assertNotIn(baraja.uid, g.elecciones[0].candidatos)
        self.assertNotIn(exceso.uid, g.elecciones[0].candidatos)
        antes = g.rng.getstate(), len(g.log.events), tuple(g.elecciones[0].candidatos)
        for invalida in (baraja.uid, exceso.uid):
            with self.assertRaises(Exception):
                g.aplicar(Action.elegir_cartas([invalida]))
            self.assertEqual(antes, (g.rng.getstate(), len(g.log.events),
                                    tuple(g.elecciones[0].candidatos)))
        self._declarar_ranura(g, "desterrar", legal.uid)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertIs(legal.zona, Zone.DESTIERRO)
        self.assertIs(exceso.zona, Zone.LINEA_DEFENSA)

    def test_c1033_etb_reparte_dos_y_roba_dos(self):
        g, castillo = preparar_etb(1033001)
        uno = poner(g, P0, COSTE_1, Zone.LINEA_DEFENSA)
        dos = poner(g, P1, COSTE_2, Zone.LINEA_ATAQUE)
        jugar_dracula(g, castillo)
        self._declarar_ranura(g, "barajar", uno.uid)
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)
        self.assertIs(dos.zona, Zone.LINEA_ATAQUE)
        self.assertFalse(g.state.jugadores[P0].mano)
        self._declarar_ranura(g, "desterrar", dos.uid)
        self.assertIs(castillo.zona, Zone.LINEA_APOYO)
        self.assertIs(uno.zona, Zone.CASTILLO)
        self.assertIs(dos.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1033_etb_una_carta_de_coste_3(self):
        g, castillo = preparar_etb(1033002)
        carta = poner(g, P0, COSTE_3, Zone.LINEA_DEFENSA)
        jugar_dracula(g, castillo)
        self._declarar_ranura(g, "barajar")
        self._declarar_ranura(g, "desterrar", carta.uid)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c1033_etb_sin_cartas_solo_roba_dos(self):
        g, castillo = preparar_etb(1033003)
        jugar_dracula(g, castillo)
        self._declarar_ranura(g, "barajar")
        self._declarar_ranura(g, "desterrar")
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
