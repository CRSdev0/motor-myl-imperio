"""F4 lote A10 (Robar): #244 Altar de Moloch, #024/#060 Estirpe Maldita, #097 Pacto Sangriento.

Un test por clausula conectada (nombres ``test_cNNN_*``, ver ``plantilla_cartas.py``).
Clausulas conectadas: "Cuando entra en juego, Roba una carta" (#244) y
"Roba dos cartas" como paso de la resolucion del Talisman (#024, #060, #097).
El resto de clausulas de estas cartas NO estan conectadas (ver
``Documentacion/jugabilidad/F4_lotes_A4_A8_A10_A14.md``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, entrada_de, eventos,
    jugar_desde_mano, partida, poner_oro_en_reserva, relleno,
)


def elegir_modo(g):
    """Resuelve el Paso A de un Talisman con ``modos_declaracion``."""
    if g.elecciones and g.elecciones[0].tipo.value == "opcion":
        g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))


def montar(seed):
    """Partida real con la primera ronda ya pasada (Robar no se salta por turno)."""
    g = partida(seed)
    g.primer_turno = False
    return g


class AltarMoloch244(PlantillaCartas):
    def test_c244_entrada_del_catalogo(self):
        e = self.assert_entrada(244, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")
        self.assertEqual(e["programa"][0]["pasos"][0]["v"], "robar")
        self.assertEqual(e["programa"][0]["pasos"][0]["params"]["n"], 1)

    def test_c244_etb_roba_una_carta(self):
        g = montar(21)
        relleno(g, 0, Zone.CASTILLO, 3)
        oro = colocar(g, 0, 244, Zone.MANO)
        poner_oro_en_reserva(g, oro)
        p = g.state.jugadores[0]
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(p.mano), 1)
        self.assertEqual(len(p.castillo), 2)
        self.assertEqual(eventos(g, "etb_efecto")[0].datos["clave"], "etb:roba1")


class EstirpeMaldita(PlantillaCartas):
    def test_c024_entrada_del_catalogo(self):
        e = self.assert_entrada(24, completo_carta=True)
        r = e["resolucion_talisman"]
        self.assertEqual(r["modos_declaracion"][0]["programa"][0]["op"],
                         "por_cada")
        self.assertEqual(r["modos_declaracion"][0]["programa"][1]["v"], "robar")
        self.assertEqual(
            r["modos_declaracion"][0]["programa"][1]["params"]["n"], 2)

    def test_c024_roba_dos_al_jugarlo(self):
        g = montar(22)
        relleno(g, 0, Zone.CASTILLO, 4)
        t = colocar(g, 0, 24, Zone.MANO)
        jugar_desde_mano(g, t)
        elegir_modo(g)
        p = g.state.jugadores[0]
        self.assertEqual(len(p.mano), 2)
        self.assertEqual(len(p.castillo), 2)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c060_entrada_del_catalogo(self):
        # #060 es reimpresion de #024: su entrada la genera tools/generar_reimpresiones.py.
        e = self.assert_entrada(60, completo_carta=True)
        self.assertEqual(e["resolucion_talisman"],
                         entrada_de(24)["resolucion_talisman"])

    def test_c060_roba_dos_al_jugarlo(self):
        g = montar(23)
        relleno(g, 0, Zone.CASTILLO, 4)
        t = colocar(g, 0, 60, Zone.MANO)
        jugar_desde_mano(g, t)
        elegir_modo(g)
        p = g.state.jugadores[0]
        self.assertEqual(len(p.mano), 2)
        self.assertEqual(len(p.castillo), 2)
        self.assertIs(t.zona, Zone.CEMENTERIO)


class PactoSangriento97(PlantillaCartas):
    def test_c097_entrada_del_catalogo(self):
        e = self.assert_entrada(97, completo_carta=True)
        pasos = e["resolucion_talisman"]["programa"]
        self.assertTrue(any(p.get("v") == "robar" and
                            (p.get("params") or {}).get("n") == 2
                            for p in pasos))

    def test_c097_roba_dos_al_jugarlo(self):
        g = montar(24)
        relleno(g, 0, Zone.CASTILLO, 4)
        t = colocar(g, 0, 97, Zone.MANO)
        jugar_desde_mano(g, t)
        p = g.state.jugadores[0]
        self.assertEqual(len(p.mano), 2)
        self.assertEqual(len(p.castillo), 2)
        self.assertIs(t.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
