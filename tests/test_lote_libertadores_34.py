"""Lote 34 de Libertadores: Sable Corto, Abuelito Huenteao y Piruquina."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores34(unittest.TestCase):
    # ------------------------------------------------------------ 2160
    def test_c2160_reduce_coste_si_controlas_armas(self):
        g = partida_libertadores(1)
        sable = colocar_libertadores(g, P0, 2160, Zone.MANO)
        colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(sable, jugador=P0), 2 - 1)

    def test_c2160_portador_mas1_e_indestructible(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2160, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 5 + 1)
        # Imagen LTD 151-157 V y articulo oficial Nacional Imperio 2026.
        self.assertTrue(g.es_indesterrable(portador))
        self.assertFalse(g.es_indestructible(portador))

    def test_c2160_oponente_muestra_tantas_como_fuerza(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2160, Zone.LINEA_APOYO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        for _ in range(8):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.aplicar(activaciones_libertadores(g, arma)[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 5)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)

    # ------------------------------------------------------------ 2137
    def test_c2137_etb_roba_dos(self):
        g = partida_libertadores(1)
        huenteao = colocar_libertadores(g, P0, 2137, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        jugar_libertadores(g, huenteao)
        self.assertTrue([e for e in eventos_libertadores(g, "robar")
                         if e.datos.get("n") == 2])

    def test_c2137_juega_totem_con_descuento(self):
        e = entrada_de_libertadores(2137)
        pasos = [p for p in e["programa"] if p["evento"] == "comienzo_vigilia"]
        self.assertEqual(pasos[0]["v"], "jugar")
        self.assertEqual(pasos[0]["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})

    def test_c2137_guerra_juega_totem(self):
        e = entrada_de_libertadores(2137)
        self.assertEqual(e["activadas"][0]["momentos"], ["guerra"])
        self.assertEqual(e["activadas"][0]["programa"][0]["v"], "jugar")

    # ------------------------------------------------------------ 2134
    def test_c2134_reduce_coste_por_oros(self):
        g = partida_libertadores(1)
        piruquina = colocar_libertadores(g, P0, 2134, Zone.MANO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2035, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(piruquina, jugador=P0), 3)

    def test_c2134_desde_mano_al_fondo_y_escudo(self):
        g = partida_libertadores(1)
        piruquina = colocar_libertadores(g, P0, 2134, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones_libertadores(g, piruquina)[0])
        self.assertIs(piruquina.zona, Zone.CASTILLO)
        self.assertTrue(g.state.jugadores[P0].escudos_dano)


if __name__ == "__main__":
    unittest.main()
