"""Lote 54 de la edicion Dracula: #1087 AJO PROTECTOR."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
AJO = 1087
DRAGON = 1156
BESTIA = 1050
SOMBRA = 1043
ALIADO2 = 1152
ARMA0 = 1013


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed, tipo, n=10):
    g = partida_dracula(seed)
    ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(ajo)
    for _ in range(n):
        poner(g, P0, tipo, Zone.CASTILLO)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g, ajo


class AjoProtector1087(PlantillaDracula):
    def test_c1087_entrada_del_catalogo(self):
        e = self.assert_entrada(AJO, completo_carta=True)
        self.assertTrue(def_de_dracula(AJO).es_oro_inicial)
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(e["restricciones"][0]["prohibe"],
                         "perder_habilidad")
        self.assertEqual(e["restricciones"][0]["objetivo_zona"], "cementerio")

    def test_c1087_bota_una_y_luego_su_coste(self):
        g, ajo = montar(1087001, ALIADO2)
        activar_dracula(g, ajo, 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 7)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 3)

    def test_c1087_coste_0_solo_bota_una(self):
        g, ajo = montar(1087002, ARMA0)
        activar_dracula(g, ajo, 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 9)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)

    def test_c1087_una_vez_por_turno(self):
        g, ajo = montar(1087003, ALIADO2)
        activar_dracula(g, ajo, 0)
        self.assertFalse(activaciones_dracula(g, ajo))

    def test_c1087_protege_cementerio_con_dragon(self):
        g = partida_dracula(1087004)
        ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(ajo)
        poner(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        cem = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        self.assertTrue(C.protegida(g, cem))
        self.assertEqual(E.perder_habilidad(g, P1, carta=cem.uid,
                                            duracion="turno"), [])
        self.assertFalse(C.silenciada(g, cem))

    def test_c1087_protege_con_bestia_o_sombra(self):
        for numero, seed in ((BESTIA, 1087005), (SOMBRA, 1087006)):
            g = partida_dracula(seed)
            ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
            g.registrar_habilidades_de(ajo)
            poner(g, P0, numero, Zone.LINEA_DEFENSA)
            cem = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
            self.assertTrue(C.protegida(g, cem))

    def test_c1087_sin_razas_no_protege(self):
        g = partida_dracula(1087007)
        ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(ajo)
        cem = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        self.assertFalse(C.protegida(g, cem))

    def test_c1087_no_protege_cementerio_rival(self):
        g = partida_dracula(1087008)
        ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(ajo)
        poner(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        cem_rival = poner(g, P1, ALIADO2, Zone.CEMENTERIO)
        self.assertFalse(C.protegida(g, cem_rival))

    def test_c1087_la_proteccion_cesa_al_salir_la_raza(self):
        g = partida_dracula(1087009)
        ajo = colocar_dracula(g, P0, AJO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(ajo)
        dragon = poner(g, P0, DRAGON, Zone.LINEA_DEFENSA)
        cem = poner(g, P0, ALIADO2, Zone.CEMENTERIO)
        self.assertTrue(C.protegida(g, cem))
        E.destruir(g, P0, 1, carta=dragon.uid, a="propio")
        self.assertFalse(C.protegida(g, cem))


if __name__ == "__main__":
    unittest.main()
