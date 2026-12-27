"""Lote 102 de Libertadores: Arturo Prat (intercambio)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores102(unittest.TestCase):
    def _base(self):
        g = partida_libertadores(1)
        arturo = colocar_libertadores(g, P0, 2197, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        return g, arturo

    def test_c2197_intercambia_control_hasta_un_oro_mas(self):
        g, arturo = self._base()
        propia = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        rival = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        acc = activaciones_libertadores(g, arturo)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[propia.uid, rival.uid])
        self.assertEqual(propia.controller, P1)
        self.assertEqual(rival.controller, P0)

    def test_c2197_no_ofrece_rival_demasiado_caro(self):
        g, arturo = self._base()
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P1, 2135, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones_libertadores(g, arturo)[0])
        candidatos = [e.candidatos for e in g.elecciones]
        self.assertTrue(all(caro.uid not in c for c in candidatos))

    def test_c2197_entrada_baraja_hasta_dos_y_roba(self):
        g, arturo = self._base()
        c1 = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        c2 = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g.disparar_evento_lote("entrada", (arturo,))
        responder_libertadores(g, opcion="cementerio_propio",
                               elegir=[c1.uid, c2.uid])
        # El robo posterior puede tomar una de las recién Barajadas.
        self.assertIsNot(c1.zona, Zone.CEMENTERIO)
        self.assertIsNot(c2.zona, Zone.CEMENTERIO)
        self.assertTrue(g.state.jugadores[P0].mano)

    def test_c2197_configuracion(self):
        e = entrada_de_libertadores(2197)
        self.assertTrue(e["completo_carta"])
        rival = e["activadas"][0]["objetivos_declaracion"][1]
        self.assertEqual(rival["coste_no_mayor_que"],
                         {"clave": "propia", "extra": 1})
        self.assertEqual(e["programa"][0]["veces_por_turno"], 3)


if __name__ == "__main__":
    unittest.main()
