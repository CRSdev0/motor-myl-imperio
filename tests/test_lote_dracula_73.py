"""Lote 73 de la edicion Dracula: #1231 GUADANA DE SANTA MUERTE.

Clausulas:
1. No puede portarse en Aliados de Fuerza 2 o 3.
2. El portador gana 2 de Fuerza e Indestructible.
3. Cuando entra en juego, puedes Destruir un Aliado.
4. En tu Fase Final, si no controlas Aliados con Furia o Imbloqueable, agrupa
   un Oro y muestra del tope de tu Castillo hasta un Talisman, que pones en tu
   mano.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.zones import Zone as Z  # noqa: E402

P0, P1 = 0, 1
GUADANA = 1231
FUERZA_1 = 1039
FUERZA_2 = 1042
FUERZA_3 = 1005
FUERZA_4 = 1043
FURIA = 1214
TALISMAN = 1119


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_guadana(seed):
    g = partida_dracula(seed)
    arma = colocar_dracula(g, P0, GUADANA, Zone.MANO)
    g.registrar_habilidades_de(arma)
    portador = poner(g, P0, FUERZA_4, Zone.LINEA_DEFENSA)
    jugar_dracula(g, arma, portador.uid)
    responder_dracula(g, aceptar=False)
    return g, arma, portador


class GuadanaSantaMuerte1231(PlantillaDracula):
    def test_c1231_entrada_del_catalogo(self):
        e = self.assert_entrada(GUADANA, completo_carta=True)
        self.assertEqual(e["requisitos_portador"]["fuerza_prohibida"], [2, 3])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["efectos"],
                         [{"tipo": "fuerza", "valor": 2},
                          {"tipo": "keyword", "keyword": "indestructible"}])
        etb, final = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["pasos"][0]["v"], "destruir")
        self.assertEqual(final["evento"], "fase_final")
        self.assertEqual(final["turno"], "propio")
        self.assertEqual(final["condiciones"], [{
            "tipo": "no_controlas", "de": "aliado",
            "filtro": {"tipo": "con_furia_o_imbloqueable"},
        }])
        self.assertEqual([p["v"] for p in final["pasos"]],
                         ["agrupar", "mostrar"])
        self.assertEqual(final["pasos"][1]["params"]["requisitos"],
                         [{"filtro": "talisman", "destino": "mano"}])

    def test_c1231_no_puede_portarse_en_fuerza_2_o_3(self):
        g = partida_dracula(1231001)
        arma = colocar_dracula(g, P0, GUADANA, Zone.MANO)
        g.registrar_habilidades_de(arma)
        uno = poner(g, P0, FUERZA_1, Zone.LINEA_DEFENSA)
        dos = poner(g, P0, FUERZA_2, Zone.LINEA_DEFENSA)
        tres = poner(g, P0, FUERZA_3, Zone.LINEA_DEFENSA)
        cuatro = poner(g, P0, FUERZA_4, Zone.LINEA_DEFENSA)
        legales = {c.uid for c in g._portadores_legales_arma(P0, arma)}
        self.assertIn(uno.uid, legales)
        self.assertNotIn(dos.uid, legales)
        self.assertNotIn(tres.uid, legales)
        self.assertIn(cuatro.uid, legales)

    def test_c1231_portador_gana_2_e_indestructible(self):
        g, arma, portador = con_guadana(1231002)
        self.assertIn(arma.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador),
                         def_de_dracula(FUERZA_4).fuerza + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)

    def test_c1231_etb_puede_destruir_un_aliado(self):
        g = partida_dracula(1231003)
        arma = colocar_dracula(g, P0, GUADANA, Zone.MANO)
        g.registrar_habilidades_de(arma)
        portador = poner(g, P0, FUERZA_4, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, FUERZA_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1231_etb_se_puede_declinar(self):
        g = partida_dracula(1231004)
        arma = colocar_dracula(g, P0, GUADANA, Zone.MANO)
        g.registrar_habilidades_de(arma)
        portador = poner(g, P0, FUERZA_4, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, FUERZA_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g, aceptar=False)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    def test_c1231_fase_final_agrupa_y_sube_un_talisman(self):
        g, arma, portador = con_guadana(1231005)
        g.state.oro_de_prueba(P0)
        p = g.state.jugadores[P0]
        oro = p.reserva_oro[-1]
        g.state.mover(oro, Z.ORO_PAGADO, razon="test")
        talisman = poner(g, P0, TALISMAN, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        antes = len(p.oro_pagado)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_dracula(g)
        self.assertIs(talisman.zona, Zone.MANO)
        self.assertEqual(len(p.oro_pagado), antes - 1)

    def test_c1231_fase_final_no_dispara_con_furia_o_imbloqueable(self):
        g, arma, portador = con_guadana(1231006)
        poner(g, P0, FURIA, Zone.LINEA_APOYO)
        talisman = poner(g, P0, TALISMAN, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_dracula(g)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(g.elecciones, [])

    def test_c1231_fase_final_sin_talisman_no_mueve_nada(self):
        g, arma, portador = con_guadana(1231007)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)


if __name__ == "__main__":
    unittest.main()
