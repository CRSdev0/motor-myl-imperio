"""Lote 41 de la edicion Dracula (inicio): Prisionero de Dracula #1044."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, CardType, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
PRISIONERO = 1044
POVEGLIA = 1106


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def sin_habilidad(g, jugador, numero, zona=Zone.LINEA_DEFENSA):
    c = poner(g, jugador, numero, zona)
    E.convertir(g, jugador, carta=c.uid, a="mismo_tipo", sin_habilidad=True)
    return c


class Prisionero1044(PlantillaDracula):
    def test_c1044_convierte_aliado_en_totem_gana_control_y_roba(self):
        g = partida_dracula(1044001)
        objetivo = poner(g, P1, 1156, Zone.LINEA_DEFENSA)   # coste 3
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        talisman = colocar_dracula(g, P0, PRISIONERO, Zone.MANO)
        jugar_dracula(g, talisman)
        responder_dracula(g, elegir=[objetivo.uid])
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.TOTEM)
        self.assertEqual(objetivo.controller, P0)
        self.assertEqual(g.state.definicion_efectiva(objetivo).habilidad, "")
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)

    def test_c1044_no_convierte_coste_cuatro(self):
        g = partida_dracula(1044002)
        objetivo = poner(g, P1, 1154, Zone.LINEA_DEFENSA)   # coste 4
        talisman = colocar_dracula(g, P0, PRISIONERO, Zone.MANO)
        with self.assertRaises(Exception):
            jugar_dracula(g, talisman)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_c1044_cementerio_protege_sin_habilidad_propio(self):
        g = partida_dracula(1044003)
        prisionero = colocar_dracula(g, P0, PRISIONERO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(prisionero)
        carta = sin_habilidad(g, P0, 1156)
        self.assertTrue(C.prohibido_por_verbo(g, carta, "ser_barajado"))
        self.assertTrue(g.prohibe_ganar_control(carta, P1)[0])

    def test_c1044_cementerio_no_protege_carta_con_habilidad(self):
        g = partida_dracula(1044004)
        prisionero = colocar_dracula(g, P0, PRISIONERO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(prisionero)
        carta = colocar_dracula(g, P0, 1068, Zone.LINEA_DEFENSA)
        self.assertFalse(C.prohibido_por_verbo(g, carta, "ser_barajado"))

    def test_c1044_cementerio_no_protege_carta_del_rival(self):
        g = partida_dracula(1044005)
        prisionero = colocar_dracula(g, P0, PRISIONERO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(prisionero)
        carta = sin_habilidad(g, P1, 1156)
        self.assertFalse(C.prohibido_por_verbo(g, carta, "ser_barajado"))

    def test_c1044_protege_todas_las_zonas(self):
        g = partida_dracula(1044006)
        prisionero = colocar_dracula(g, P0, PRISIONERO, Zone.CEMENTERIO)
        g.registrar_habilidades_de(prisionero)
        carta = poner(g, P0, 1156, Zone.CEMENTERIO)
        E.perder_habilidad(g, P0, carta=carta.uid, duracion="fin_de_turno")
        self.assertTrue(C.prohibido_por_verbo(g, carta, "ser_barajado"))


class Poveglia1106(PlantillaDracula):
    def _partida(self, seed):
        g = partida_dracula(seed)
        poveglia = colocar_dracula(g, P0, POVEGLIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(poveglia)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        con_oro(g, P0, 1)
        return g, poveglia

    def test_c1106_bota_tres_para_jugarlo_desde_cementerio(self):
        g, poveglia = self._partida(1106001)
        antes_cem = len(g.state.jugadores[P0].cementerio)
        activar_dracula = __import__("plantilla_dracula").activar_dracula
        activar_dracula(g, poveglia, opcion="propio")
        self.assertIs(poveglia.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)

    def test_c1106_etb_convierte_tope_en_aliado_dos(self):
        g, poveglia = self._partida(1106002)
        tope = g.state.jugadores[P0].castillo[0]
        activar_dracula = __import__("plantilla_dracula").activar_dracula
        activar_dracula(g, poveglia, opcion="propio")
        # El ETB convierte la primera carta restante del Castillo.
        self.assertIs(g.state.tipo_efectivo(poveglia), CardType.TOTEM)
        self.assertEqual(len(g.state.jugadores[P0].linea_apoyo), 1)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 1)
        convertida = g.state.jugadores[P0].linea_defensa[0]
        self.assertIs(g.state.tipo_efectivo(convertida), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(convertida), 2)
        self.assertEqual(g.state.definicion_efectiva(convertida).habilidad, "")

    def test_c1106_salida_convierte_otro_tope(self):
        g, poveglia = self._partida(1106003)
        activar_dracula = __import__("plantilla_dracula").activar_dracula
        activar_dracula(g, poveglia, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 1)
        g.destruir(poveglia)
        responder_dracula(g, opcion="propio")
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 2)
        self.assertIs(poveglia.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
