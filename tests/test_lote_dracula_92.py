"""Lote 92 de la edicion Dracula: #1016 TRANSFORMACION DE LUCY.

Clausulas:
1. Cuando lo juegues, Destiérralo.
2. Elige un efecto: gana el control de un Aliado o Tótem del que seas dueño y
   Descarta tantas cartas de tu mano como su coste.
3. O al final del turno, un Aliado gana 2 de Fuerza permanentemente e
   Indesterrable.

El +2/Indesterrable se aplica al resolver y es permanente; se registra la
desviacion de temporizacion frente a «al final del turno».
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

P0, P1 = 0, 1
LUCY = 1016
ALIADO_2 = 1152
ALIADO_1 = 1050
TOTEM = 1211


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    lucy = colocar_dracula(g, P0, LUCY, Zone.MANO)
    g.registrar_habilidades_de(lucy)
    return g, lucy


class TransformacionDeLucy1016(PlantillaDracula):
    def test_c1016_entrada_del_catalogo(self):
        e = self.assert_entrada(LUCY, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        modos = {m["id"]: m for m in res["modos_declaracion"]}
        self.assertEqual(set(modos), {"control", "fuerza"})
        (ranura,) = modos["control"]["objetivos_declaracion"]
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["propietario"], "propio")
        self.assertEqual(ranura["filtro"], "aliado_o_totem")
        self.assertEqual([p["v"] for p in modos["control"]["programa"]],
                         ["descartar", "ganar_control"])
        self.assertEqual(modos["control"]["programa"][0]["params"]["n"],
                         {"tipo": "coste_carta",
                          "carta": {"ref": "carta"}})
        (retardar,) = modos["fuerza"]["programa"]
        self.assertEqual(retardar["v"], "retardar")
        self.assertEqual(retardar["params"]["evento"], "fase_final")
        self.assertEqual(retardar["params"]["cuando"], "este_turno")
        self.assertEqual(retardar["params"]["carta"], {"ref": "aliado"})
        internos = retardar["params"]["programa"][0]["entonces"]
        self.assertEqual([p["v"] for p in internos],
                         ["modificar_fuerza", "conceder_keyword"])
        self.assertEqual(internos[0]["params"]["n"], 2)
        self.assertEqual(internos[0]["params"]["duracion"], "permanente")
        self.assertEqual(internos[1]["params"]["keyword"], "indesterrable")
        self.assertEqual(internos[1]["params"]["duracion"], "permanente")

    def test_c1016_gana_control_y_descarta_por_su_coste(self):
        g, lucy = montar(1016001)
        mio = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA, controlador=P1)
        mano = [poner(g, P0, ALIADO_1, Zone.MANO) for _ in range(3)]
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="control", elegir=[mio.uid])
        self.assertEqual(mio.controller, P0)
        self.assertIs(mio.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(g.state.jugadores[P0].mano[0].uid, mano[-1].uid)
        self.assertIs(lucy.zona, Zone.DESTIERRO)

    def test_c1016_sin_suficientes_cartas_descarta_las_que_hay(self):
        g, lucy = montar(1016002)
        mio = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA, controlador=P1)
        poner(g, P0, ALIADO_1, Zone.MANO)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="control", elegir=[mio.uid])
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertEqual(mio.controller, P0)

    def test_c1016_solo_aliados_o_totems_propios_controlados_por_el_rival(self):
        g, lucy = montar(1016003)
        ajeno = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)   # dueño rival
        mio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA, controlador=P1)
        otro = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA, controlador=P1)
        jugar_dracula(g, lucy)
        g.aplicar(Action.elegir_opcion("control"))
        candidatos = g.elecciones[0].candidatos
        self.assertIn(mio.uid, candidatos)
        self.assertIn(otro.uid, candidatos)
        self.assertNotIn(ajeno.uid, candidatos)
        responder_dracula(g, elegir=[mio.uid])
        self.assertEqual(ajeno.controller, P1)

    def test_c1016_da_fuerza_e_indesterrable_permanentes(self):
        g, lucy = montar(1016004)
        aliado = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(aliado)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="fuerza", elegir=[aliado.uid])
        # Se aplica al final del turno (retardado a la Fase Final).
        self.assertEqual(g.fuerza_efectiva(aliado), base)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)
        self.assertIs(lucy.zona, Zone.DESTIERRO)

    def test_c1016_si_el_aliado_sale_antes_no_gana_nada(self):
        g, lucy = montar(1016005)
        aliado = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, lucy)
        responder_dracula(g, opcion="fuerza", elegir=[aliado.uid])
        g.state.mover(aliado, Zone.CEMENTERIO, razon="prueba")
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g._disparar_ventana("fase_final")
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)
        self.assertFalse(C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)


if __name__ == "__main__":
    unittest.main()
