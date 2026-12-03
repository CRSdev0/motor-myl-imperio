"""#026/#066 Trono del Dragón: ETB, aura de raza y protección D7.4.

Cláusulas (todas las del texto impreso):

* ETB: Baraja dos cartas de tu Mano y Roba tres.
* Continua: con 3+ Aliados de la misma Raza, tus Aliados ganan 1 de Fuerza y
  no pueden ser afectados por habilidades de cartas fuera del juego mientras
  atacan.

La protección se aplica de verdad en ``Game.puede_ser_afectado`` (D7.4); el
alcance «mientras atacan» es el default conservador de D7.2, documentado en
AMB-181.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de,
    eventos, neutralizar, partida, poner_oro_en_reserva, relleno,
)

from myl.engine import continuas as C  # noqa: E402


def dragon(g, jugador, zona=Zone.LINEA_DEFENSA):
    """Aliado Dragón inerte (Leviathan #011) para el umbral racial."""
    d = def_de(11)
    neutralizar(g, d)
    return colocar(g, jugador, 11, zona)


class TronoDelDragon(PlantillaCartas):
    def test_c026_baraja2_roba3(self):
        g = partida(101)
        self.assert_entrada(26, completo_carta=True)
        trono = colocar(g, 0, 26, Zone.MANO)
        for _ in range(4):
            colocar(g, 0, 0, Zone.MANO)
        relleno(g, 0, Zone.CASTILLO, 8)
        n_mano = len(g.state.jugadores[0].mano)
        n_cast = len(g.state.jugadores[0].castillo)
        poner_oro_en_reserva(g, trono)
        self.assertTrue(g.elecciones, "Baraja dos de la Mano debe abrir elección")
        # El programa está EN PAUSA: Robar tres todavía no se ejecutó.
        self.assertEqual(len(g.state.jugadores[0].mano), n_mano - 1)
        pend = g.elecciones[0]
        elegidas = list(pend.candidatos[:2])
        g.aplicar(Action.elegir_cartas(elegidas))
        self.assertFalse(g.elecciones)
        p = g.state.jugadores[0]
        # mano = inicial -1 (el Oro) -2 (barajadas) +3 (robadas)
        self.assertEqual(len(p.mano), n_mano - 1 - 2 + 3)
        self.assertEqual(len(p.castillo), n_cast - 3 + 2)
        self.assertTrue(eventos(g, "etb_dispara")[-1].datos["completa"])
        self.assertTrue(eventos(g, "etb_dispara")[-1].datos["completa_carta"])

    def test_c026_aura_3_raza(self):
        g = partida(102)
        colocar(g, 0, 26, Zone.RESERVA_ORO)
        uno = dragon(g, 0)
        dragon(g, 0)
        self.assertEqual(g.fuerza_efectiva(uno), def_de(11).fuerza)
        tercero = dragon(g, 0)
        self.assertEqual(g.fuerza_efectiva(uno), def_de(11).fuerza + 1)
        self.assertEqual(g.fuerza_efectiva(tercero), def_de(11).fuerza + 1)

    def test_c026_inmune_fuera_juego_atacando(self):
        g = partida(103)
        colocar(g, 0, 26, Zone.RESERVA_ORO)
        for _ in range(3):
            dragon(g, 0)
        atacante = dragon(g, 0, Zone.LINEA_ATAQUE)
        fuente_cem = colocar(g, 1, 0, Zone.CEMENTERIO)
        fuente_juego = colocar(g, 1, 0, Zone.LINEA_DEFENSA)
        self.assertTrue(C.es_inmune_fuera_del_juego(g, atacante))
        # Una habilidad de una carta fuera del juego no lo alcanza.
        self.assertFalse(g.puede_destruir(atacante, fuente=fuente_cem))
        self.assertFalse(g.puede_desterrar(atacante, fuente=fuente_cem))
        # Una carta EN JUEGO sí puede afectarlo.
        self.assertTrue(g.puede_destruir(atacante, fuente=fuente_juego))

    def test_c026_no_inmune_sin_atacar(self):
        g = partida(104)
        colocar(g, 0, 26, Zone.RESERVA_ORO)
        for _ in range(3):
            dragon(g, 0)
        defensor = dragon(g, 0, Zone.LINEA_DEFENSA)
        fuente_cem = colocar(g, 1, 0, Zone.CEMENTERIO)
        self.assertFalse(C.es_inmune_fuera_del_juego(g, defensor))
        self.assertTrue(g.puede_destruir(defensor, fuente=fuente_cem))

    def test_c026_no_protege_a_los_rivales(self):
        g = partida(105)
        colocar(g, 0, 26, Zone.RESERVA_ORO)
        for _ in range(3):
            dragon(g, 0)
        rival = dragon(g, 1, Zone.LINEA_ATAQUE)
        fuente_cem = colocar(g, 0, 0, Zone.CEMENTERIO)
        self.assertFalse(C.es_inmune_fuera_del_juego(g, rival))
        self.assertTrue(g.puede_destruir(rival, fuente=fuente_cem))


class TronoDelDragonReimpresion(PlantillaCartas):
    def test_c066_reimpresion_misma_aura(self):
        g = partida(106)
        self.assert_entrada(66, completo_carta=True)
        colocar(g, 0, 66, Zone.RESERVA_ORO)
        for _ in range(3):
            dragon(g, 0)
        atacante = dragon(g, 0, Zone.LINEA_ATAQUE)
        fuente_cem = colocar(g, 1, 0, Zone.CEMENTERIO)
        self.assertTrue(C.es_inmune_fuera_del_juego(g, atacante))
        self.assertFalse(g.puede_destruir(atacante, fuente=fuente_cem))

    def test_c066_reimpresion_baraja2_roba3(self):
        g = partida(107)
        trono = colocar(g, 0, 66, Zone.MANO)
        for _ in range(4):
            colocar(g, 0, 0, Zone.MANO)
        relleno(g, 0, Zone.CASTILLO, 8)
        n_mano = len(g.state.jugadores[0].mano)
        poner_oro_en_reserva(g, trono)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas(list(g.elecciones[0].candidatos[:2])))
        self.assertEqual(len(g.state.jugadores[0].mano), n_mano - 1 - 2 + 3)


if __name__ == "__main__":
    unittest.main()
