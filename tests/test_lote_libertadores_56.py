"""Lote 56 de Libertadores: Chon Chón."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, entrada_de_libertadores, jugar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores56(unittest.TestCase):
    def test_c2111_etb_roba_descarta_y_destierra_del_tope_rival(self):
        g = partida_libertadores(1)
        chon = colocar_libertadores(g, P0, 2111, Zone.MANO)
        for _ in range(6):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        jugar_libertadores(g, chon)
        responder_libertadores(g, aceptar=True, opcion="rival")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 3)

    def test_c2111_proteccion_tras_buscar_en_castillo_rival(self):
        g = partida_libertadores(1)
        # Una inmunidad condicional de A se consulta en la zona de origen.
        # El motor nuevo captura esta inmunidad en jugada y ETB del marco;
        # no debe depender de una continua que exige estar ya en juego.
        chon = colocar_libertadores(g, P0, 2111, Zone.MANO)
        self.assertEqual(g.inmunidades_condicionales_de(chon,P0),frozenset())
        g.registrar_busqueda_efectuada(P0, {"origen": "castillo_propio"})
        self.assertEqual(g.inmunidades_condicionales_de(chon,P0),frozenset())
        g.registrar_busqueda_efectuada(P0, {"origen": "castillo_rival"})
        self.assertEqual(g.inmunidades_condicionales_de(chon,P0),frozenset({"anular","cancelar"}))

    def test_c2111_configuracion(self):
        e = entrada_de_libertadores(2111)
        self.assertEqual(len(e["programa"][0]["modos_declaracion"]), 2)
        self.assertEqual(e["inmunidades_condicionales"], [
            {"condicion":{"tipo":"busco_en_castillo_rival_reciente"},
             "inmunidades":["anular","cancelar"]}])
        self.assertFalse(e.get("restricciones"))


if __name__ == "__main__":
    unittest.main()
