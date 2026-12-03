"""Lote 116 de Libertadores: Danza Celestial (2215)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.efectos import convertir  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, def_de_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    relleno_libertadores,
)

P0, P1 = 0, 1


def _base():
    g = partida_libertadores(1)
    danza = colocar_libertadores(g, P0, 2215, Zone.MANO)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, danza


class LoteLibertadores116(unittest.TestCase):
    def test_c2215_se_destierra_al_jugarlo_y_baraja_cuatro(self):
        g, danza = _base()
        cementerio = relleno_libertadores(g, P0, Zone.CEMENTERIO, 4)
        relleno_libertadores(g, P0, Zone.CASTILLO, 8)
        jugar_libertadores(g, danza)
        # Sin cartas sin habilidad, el unico modo aplicable es Barajar: la
        # primera eleccion es la de las cuatro cartas del Cementerio.
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        g.aplicar(Action.elegir_cartas(
            tuple(c.uid for c in cementerio)))
        self.assertIs(danza.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 0)
        # 8 del Castillo + 4 Barajadas - 3 Robadas.
        self.assertEqual(len(g.state.jugadores[P0].castillo), 9)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)

    def test_c2215_destierra_sin_habilidad_y_la_juega_con_reduccion(self):
        g, danza = _base()
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        convertir(g, P0, carta=aliado.uid, a="mismo_tipo",
                  sin_habilidad=True, fuente=danza)
        self.assertEqual(def_de_libertadores(2001).coste_oro, 2)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, danza)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        self.assertIn("jugar", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("jugar"))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(aliado.controller, P0)
        # Coste 2 reducido en 1: paga 1. Danza cuesta 1: total 2 Oros.
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        pagos = [e.datos for e in eventos_libertadores(g, "coste_pagado")
                 if e.datos.get("carta") == aliado.uid]
        self.assertEqual(len(pagos), 1)
        self.assertEqual(pagos[0]["coste"], 1)

    def test_c2215_solo_elige_cartas_sin_habilidad_de_las_que_sea_dueno(self):
        g, danza = _base()
        propio = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        # Aliado del rival controlado por P0: se controla, pero NO es su dueno.
        ajeno = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA,
                                     controlador=P0)
        for carta in (propio, ajeno):
            convertir(g, P0, carta=carta.uid, a="mismo_tipo",
                      sin_habilidad=True, fuente=danza)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        jugar_libertadores(g, danza)
        g.aplicar(Action.elegir_opcion("jugar"))
        self.assertIs(ajeno.zona, Zone.LINEA_DEFENSA)
        self.assertIs(ajeno.owner, P1)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        pagos = [e.datos for e in eventos_libertadores(g, "coste_pagado")
                 if e.datos.get("carta") == propio.uid]
        self.assertEqual(pagos[0]["coste"], 1)

    def test_c2215_sin_candidatas_no_ofrece_el_modo_jugar(self):
        g, danza = _base()
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        relleno_libertadores(g, P0, Zone.CEMENTERIO, 5)
        jugar_libertadores(g, danza)
        # La carta conserva su habilidad: no es candidata del modo jugar, asi
        # que no hay eleccion de modo y se abre directamente Barajar.
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        self.assertNotIn("jugar", g.elecciones[0].opciones)

    def test_c2215_configuracion(self):
        e = entrada_de_libertadores(2215)
        self.assertTrue(e["completo_carta"])
        resolucion = e["resolucion_talisman"]
        self.assertEqual(resolucion["destino_final"], "destierro")
        self.assertEqual(resolucion["elige"], 1)
        self.assertEqual([m["id"] for m in resolucion["modos_declaracion"]],
                         ["barajar", "jugar"])
        ranura = resolucion["modos_declaracion"][1][
            "objetivos_declaracion"][0]
        self.assertEqual(ranura["filtro"], "sin_habilidad_no_oro")
        self.assertEqual(ranura["propietario"], "propio")
        pasos = resolucion["modos_declaracion"][1]["programa"]
        self.assertEqual(pasos[0]["params"]["deja_referencia"], True)
        self.assertEqual(pasos[1]["v"], "jugar_mostradas")
        self.assertEqual(pasos[1]["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})


if __name__ == "__main__":
    unittest.main()
