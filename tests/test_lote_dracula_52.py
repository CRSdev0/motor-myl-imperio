"""Lote 51 de la edicion Dracula: #1191 URSITOARE."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
URSITOARE = 1191
COSTE1 = 1089
COSTE2 = 1152
COSTE3 = 1156


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed, *, propio=COSTE2, rival=COSTE2, rival_extra=None):
    g = partida_dracula(seed)
    ursitoare = colocar_dracula(g, P0, URSITOARE, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(ursitoare)
    aliado = poner(g, P0, propio, Zone.LINEA_DEFENSA)
    objetivo = poner(g, P1, rival, Zone.LINEA_DEFENSA)
    extra = (poner(g, P1, rival_extra, Zone.LINEA_DEFENSA)
             if rival_extra is not None else None)
    relleno_dracula(g, P0, Zone.CASTILLO, 5)
    relleno_dracula(g, P1, Zone.CASTILLO, 5)
    poner(g, P0, COSTE2, Zone.MANO)
    poner(g, P1, COSTE2, Zone.MANO)
    return g, ursitoare, aliado, objetivo, extra


class Ursitoare1191(PlantillaDracula):
    def test_c1191_entrada_del_catalogo(self):
        e = self.assert_entrada(URSITOARE, completo_carta=True)
        (etb,) = e["programa"]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["objetivos_declaracion"][1]["coste_no_mayor_que"],
                         "aliado")
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")

    def test_c1191_baraja_pareja_de_igual_coste(self):
        g, _, aliado, objetivo, _ = montar(1191001)
        g._registrar_y_disparar_etb(g.state.jugadores[P0].linea_defensa[0])
        responder_dracula(g, elegir=[aliado.uid, objetivo.uid])
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        robos = eventos_dracula(g, "robar")
        self.assertTrue(robos)
        self.assertEqual(robos[-1].datos.get("n"), 2)

    def test_c1191_admite_coste_menor(self):
        g, _, aliado, objetivo, _ = montar(
            1191002, propio=COSTE3, rival=COSTE1)
        g._registrar_y_disparar_etb(g.state.jugadores[P0].linea_defensa[0])
        responder_dracula(g, elegir=[aliado.uid, objetivo.uid])
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c1191_no_ofrece_coste_mayor(self):
        g, _, aliado, _, _ = montar(
            1191003, propio=COSTE1, rival=COSTE2)
        g._registrar_y_disparar_etb(g.state.jugadores[P0].linea_defensa[0])
        self.assertEqual(g.elecciones, [])
        self.assertTrue(eventos_dracula(g, "disparada_no_utilizada"))

    def test_c1191_sin_carta_legal_no_se_ofrece(self):
        g, _, _, _, _ = montar(1191004, propio=COSTE1, rival=COSTE3)
        g._registrar_y_disparar_etb(g.state.jugadores[P0].linea_defensa[0])
        self.assertEqual(g.elecciones, [])

    def test_c1191_es_opcional(self):
        g, _, aliado, objetivo, _ = montar(1191005)
        g._registrar_y_disparar_etb(g.state.jugadores[P0].linea_defensa[0])
        responder_dracula(g, aceptar=False)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(eventos_dracula(g, "robar"), [])

    def test_c1191_aliados_oponentes_pierden_uno(self):
        g, _, _, objetivo, _ = montar(
            1191006, propio=COSTE2, rival=COSTE2)
        self.assertEqual(g.fuerza_efectiva(objetivo), 1)


if __name__ == "__main__":
    unittest.main()
