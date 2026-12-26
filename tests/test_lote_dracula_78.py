"""Lote 78 de la edicion Dracula: #1203 SEDUCCION.

Clausulas:
1. Al jugarlo, elige un efecto y se Destierra.
2. Modo Robar: cada jugador Roba hasta tres; por cada carta robada por el
   oponente, Destierra dos del tope de su Castillo.
3. Modo Oro: cada jugador pone un Oro de su Mano en su Oro Pagado; el Oro
   oponente pierde su habilidad por el turno.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import Action, continuas as C  # noqa: E402

P0, P1 = 0, 1
SEDUCCION = 1203
ORO_1 = 1019
ORO_2 = 1014


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def jugar_modo(g, modo, seed, castillo_rival=10):
    g = partida_dracula(seed)
    carta = colocar_dracula(g, P0, SEDUCCION, Zone.MANO)
    g.registrar_habilidades_de(carta)
    relleno_dracula(g, P0, Zone.CASTILLO, 6)
    if castillo_rival:
        relleno_dracula(g, P1, Zone.CASTILLO, castillo_rival)
    jugar_dracula(g, carta)
    if modo == "robar_y_desterrar":
        g.aplicar(Action.elegir_opcion(modo))
        responder_dracula(g, opcion="3")
    else:
        responder_dracula(g, opcion=modo)
    return g, carta


class Seduccion1203(PlantillaDracula):
    def test_c1203_entrada_del_catalogo(self):
        e = self.assert_entrada(SEDUCCION, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        resolucion = e["resolucion_talisman"]
        self.assertEqual(resolucion["elige"], 1)
        modos = {m["id"]: m for m in resolucion["modos_declaracion"]}
        self.assertEqual(list(modos), ["robar_y_desterrar",
                                       "oro_sin_habilidad"])
        robar = modos["robar_y_desterrar"]["programa"]
        self.assertEqual(robar[0]["op"], "registro_pasos")
        self.assertEqual(robar[1]["params"], {"n": 3, "a": "rival", "hasta": True})
        self.assertEqual(robar[3]["params"], {"n": 3, "a": "propio", "hasta": True})
        cantidad = robar[4]["params"]["n"]
        self.assertEqual(cantidad["tipo"], "resultado_paso")
        self.assertEqual(cantidad["multiplicador"], 2)
        self.assertEqual(cantidad["dueno"], "rival")
        self.assertEqual(cantidad["razon"], "robar")
        oro = modos["oro_sin_habilidad"]["programa"]
        self.assertEqual(oro[0]["params"]["desde"], "mano")
        self.assertEqual(oro[2]["params"]["desde"], "mano_rival")
        self.assertEqual(oro[2]["params"]["quien_elige"], "tenedor")
        self.assertEqual(oro[4]["params"]["carta"],
                         {"paso": "seduccion_oro_rival"})

    def test_c1203_modo_robar_roba_tres_y_destierra_seis(self):
        g, carta = jugar_modo(None, "robar_y_desterrar", 1203001)
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)
        self.assertEqual(len(g.state.jugadores[P1].mano), 3)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)

    def test_c1203_modo_robar_con_castillo_corto_destierra_lo_posible(self):
        g, _carta = jugar_modo(None, "robar_y_desterrar", 1203002,
                               castillo_rival=4)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(list(g.state.jugadores[P1].castillo), [])

    def test_c1203_modo_oro_pone_ambos_y_silencia_el_rival(self):
        g = partida_dracula(1203004)
        carta = colocar_dracula(g, P0, SEDUCCION, Zone.MANO)
        g.registrar_habilidades_de(carta)
        propio = poner(g, P0, ORO_1, Zone.MANO)
        rival = poner(g, P1, ORO_2, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        jugar_dracula(g, carta)
        responder_dracula(g, opcion="oro_sin_habilidad")
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertIs(propio.zona, Zone.ORO_PAGADO)
        self.assertIs(rival.zona, Zone.ORO_PAGADO)
        self.assertFalse(C.silenciada(g, propio))
        self.assertTrue(C.silenciada(g, rival))

    def test_c1203_modo_oro_sin_oro_rival_no_falla(self):
        g = partida_dracula(1203005)
        carta = colocar_dracula(g, P0, SEDUCCION, Zone.MANO)
        g.registrar_habilidades_de(carta)
        propio = poner(g, P0, ORO_1, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        relleno_dracula(g, P1, Zone.CASTILLO, 4)
        jugar_dracula(g, carta)
        responder_dracula(g, opcion="oro_sin_habilidad")
        self.assertIs(carta.zona, Zone.DESTIERRO)
        self.assertIs(propio.zona, Zone.ORO_PAGADO)
        self.assertEqual(g.state.jugadores[P1].destierro, [])


if __name__ == "__main__":
    unittest.main()
