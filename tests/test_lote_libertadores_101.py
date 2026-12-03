"""Lote 101 de Libertadores: Antu."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores101(unittest.TestCase):
    def test_c2055_etb_muestra_cinco_y_sube_aliados(self):
        g = partida_libertadores(1)
        antu = colocar_libertadores(g, P0, 2055, Zone.LINEA_DEFENSA)
        aliados = [colocar_libertadores(g, P0, n, Zone.CASTILLO)
                   for n in (2018, 2001, 2202, 2035, 2018)]
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (antu,))
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion("aliado"))
            elif e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                break
        mano = {c.uid for c in g.state.jugadores[P0].mano}
        self.assertTrue({aliados[0].uid, aliados[1].uid, aliados[4].uid}
                        <= mano)
        self.assertNotIn(aliados[2].uid, mano)  # Totem
        self.assertNotIn(aliados[3].uid, mano)  # Oro

    def test_c2055_salida_repite_la_eleccion(self):
        g = partida_libertadores(1)
        antu = colocar_libertadores(g, P0, 2055, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("salida", (antu,))
        self.assertTrue(g.elecciones)
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion("aliado"))
            elif e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            else:
                break
        self.assertTrue(g.state.jugadores[P0].mano)

    def test_c2055_desterrarlo_sube_aliado_del_cementerio(self):
        g = partida_libertadores(1)
        antu = colocar_libertadores(g, P0, 2055, Zone.CEMENTERIO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, antu)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(antu.zona, Zone.DESTIERRO)

    def test_c2055_configuracion(self):
        e = entrada_de_libertadores(2055)
        self.assertTrue(e["completo_carta"])
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        buscar = e["programa"][0]["pasos"][0]["opciones"][0]["pasos"][0]
        self.assertTrue(buscar["params"]["todas"])
        self.assertEqual(buscar["params"]["tope"], 5)


if __name__ == "__main__":
    unittest.main()
