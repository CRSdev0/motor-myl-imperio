"""F4 lote A9 (Descartar): #229 Santo, santo, santo.

Cláusulas (F4 lote N): «Sólo puede jugarse pagando su coste impreso»
(`solo_coste_impreso`), «Tu oponente Descarta tres cartas al azar de su mano»
(verbo descartar, n=3, al_azar) y, por cada carta descartada así, el oponente
puede Desterrar cuatro del tope de su Castillo para subirla a su mano y tú
Robas una (`por_cada_elegida`, AMB-188).

#001 Miguel (y reimpresiones #015 y #028) se RETIRA de F4: su ETB abre una
elección de descarte del rival que rompe fixtures de generar_oro y otras suites
ajenas (ver Documentacion/jugabilidad/F4_lotes_A5_A14.md).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, entrada_de, jugar_desde_mano, partida,
    relleno,
)


class SantoSantoSanto229(PlantillaCartas):
    def test_c229_entrada_del_catalogo(self):
        e = self.assert_entrada(229, completo_carta=True)
        paso = next(p for p in e["resolucion_talisman"]["programa"]
                    if p.get("v") == "descartar")
        self.assertEqual(paso["params"]["n"], 3)
        self.assertTrue(paso["params"]["al_azar"])

    def test_c229_oponente_descarta_tres_al_azar(self):
        g = partida(229)
        g.primer_turno = False
        relleno(g, 0, Zone.CASTILLO, 2)
        rival_mano = relleno(g, 1, Zone.MANO, 4)
        t = colocar(g, 0, 229, Zone.MANO)
        jugar_desde_mano(g, t)
        rival = g.state.jugadores[1]
        self.assertEqual(len(rival.mano), 1)
        self.assertEqual(len(rival.cementerio), 3)
        self.assertEqual(sum(1 for c in rival_mano if c.zona is Zone.CEMENTERIO), 3)
        self.assertIs(t.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
