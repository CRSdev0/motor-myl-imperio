"""Lote 60 de la edicion Dracula: #1092 VALVA APEI.

Clausulas:
1. Una vez por turno, si controlas dos o mas Totem, convierte una carta de
   coste 2 o menos en un Totem sin habilidad y gana su control.
2. Cuando salga del juego, cada jugador recupera el control de las cartas de
   las que sea dueno que no sean Oro.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, eventos_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
VALVA = 1092
TOTEM_1 = 1048          # Abadia de Carfax, coste 1
TOTEM_2 = 1085          # Manicomio, coste 2
ALIADO_1 = 1050         # Lobos de los Carpatos, coste 1
ALIADO_2 = 1152         # Duque Godofredo, coste 2
ALIADO_3 = 1156         # Cathach, coste 3
ORO = 1086              # Hostias Consagradas, Oro
ARMA = 1162             # Espada Larga


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed, *, totems=2):
    g = partida_dracula(seed)
    valva = colocar_dracula(g, P0, VALVA, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(valva)
    for numero in (TOTEM_1, TOTEM_2)[:totems]:
        poner(g, P0, numero, Zone.LINEA_APOYO)
    return g, valva


def salir_valva(g, valva):
    E.destruir(g, P0, carta=valva.uid, a="propio")
    responder_dracula(g)


class ValvaApei1092(PlantillaDracula):
    def test_c1092_entrada_del_catalogo(self):
        e = self.assert_entrada(VALVA, completo_carta=True)
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["condiciones"],
                         [{"tipo": "controlas_al_menos",
                           "de": "totem", "n": 2}])
        conv = act["programa"][0]["params"]
        self.assertNotIn("coste", act)
        (ranura,) = act["objetivos_declaracion"]
        self.assertEqual(ranura, {
            "clave": "valva_apei_carta_c2", "clase": "carta",
            "zonas": ["linea_defensa", "linea_ataque", "linea_apoyo",
                      "reserva_oro", "oro_pagado"],
            "de": "cualquiera", "filtro": "coste_2_o_menos",
            "n": 1, "minimo": 1})
        self.assertEqual(conv["carta"], {"ref": ranura["clave"]})
        self.assertEqual(conv["duracion"], "permanente")
        self.assertEqual(set(conv),
                         {"carta", "a", "sin_habilidad", "duracion",
                          "control_si_hasta"})
        self.assertEqual(conv["a"], "totem")
        self.assertTrue(conv["sin_habilidad"])
        self.assertEqual(conv["control_si_hasta"], 1)
        (salida,) = e["programa"]
        self.assertEqual(salida["evento"], "salida")
        control = salida["pasos"][0]["params"]
        self.assertTrue(control["todas"])
        self.assertEqual(control["a"], "dueno")
        self.assertEqual(control["filtro"], "no_oro")

    def test_c1092_convierte_aliado_rival_de_coste_2(self):
        g, valva = montar(1092001)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, valva, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.LINEA_APOYO)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.TOTEM)
        self.assertTrue(C.silenciada(g, victima))
        self.assertEqual(victima.controller, P0)
        self.assertEqual(victima.owner, P1)
        self.assertTrue(
            any(e.datos.get("cartas") == [victima.uid]
                for e in eventos_dracula(g, "convertir_ganar_control")))

    def test_c1092_sin_dos_totems_no_se_ofrece(self):
        g, valva = montar(1092002, totems=1)
        self.assertEqual(activaciones_dracula(g, valva), [])

    def test_c1092_una_vez_por_turno(self):
        g, valva = montar(1092003)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, valva, elegir=[victima.uid])
        self.assertEqual(activaciones_dracula(g, valva), [])

    def test_c1092_coste_3_y_oro_no_son_objetivo(self):
        g, valva = montar(1092004)
        caro = poner(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        acc = activaciones_dracula(g, valva)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        candidatos = set(g.elecciones[0].candidatos)
        self.assertNotIn(caro.uid, candidatos)
        self.assertNotIn(oro.uid, candidatos)
        g.aplicar(Action.elegir_cartas((g.elecciones[0].candidatos[0],)))
        responder_dracula(g)

    def test_c1092_carta_propia_sigue_siendo_del_mismo_controlador(self):
        g, valva = montar(1092005)
        propia = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        activar_dracula(g, valva, elegir=[propia.uid])
        self.assertIs(g.state.tipo_efectivo(propia), CardType.TOTEM)
        self.assertTrue(C.silenciada(g, propia))
        self.assertIs(propia.zona, Zone.LINEA_APOYO)
        self.assertEqual(propia.controller, P0)
        self.assertEqual(propia.owner, P0)

    def test_c1092_al_salir_devuelve_las_cartas_no_oro(self):
        g, valva = montar(1092006)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        activar_dracula(g, valva, elegir=[victima.uid])
        self.assertEqual(victima.controller, P0)
        salir_valva(g, valva)
        self.assertIs(valva.zona, Zone.CEMENTERIO)
        self.assertEqual(victima.controller, P1)
        self.assertEqual(victima.owner, P1)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.TOTEM)
        self.assertTrue(C.silenciada(g, victima))
        self.assertTrue(
            any(e.datos.get("movidas") == [victima.uid]
                for e in eventos_dracula(g, "ganar_control_todas")))

    def test_c1092_al_salir_no_devuelve_los_oros(self):
        g, valva = montar(1092007)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        E.ganar_control(g, P0, carta=oro.uid, nuevo=P0)
        self.assertEqual(oro.controller, P0)
        salir_valva(g, valva)
        self.assertEqual(oro.controller, P0)
        self.assertEqual(oro.owner, P1)

    def test_c1092_al_salir_devuelve_un_arma_con_portador(self):
        g, valva = montar(1092008)
        portador_0 = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        portador_1 = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        arma = poner(g, P1, ARMA, Zone.LINEA_APOYO)
        E.ganar_control(g, P1, carta=arma.uid, nuevo=P0,
                        portador=portador_0.uid)
        self.assertEqual(arma.controller, P0)
        self.assertIn(arma.uid, portador_0.armas)
        salir_valva(g, valva)
        self.assertEqual(arma.controller, P1)
        self.assertEqual(arma.owner, P1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador_1.armas)
        self.assertNotIn(arma.uid, portador_0.armas)


if __name__ == "__main__":
    unittest.main()
