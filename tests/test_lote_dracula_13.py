"""Lote 12 de la edicion Dracula: #1175 Hacha de Seth (reimpresion con errata).

El texto de Dracula dice «en el mano» donde AyD dice «en la mano»; es la misma
carta. Se copia la declaracion completa de AyD #0188 y se prueba sobre la base
de Dracula.

Interpretacion conservadora (texto literal + reimpresion), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1

ALIADO = 1152
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


class HachaDeSeth1175(PlantillaDracula):
    def test_c1175_entrada_del_catalogo(self):
        e = self.assert_entrada(1175, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 2}])
        self.assertEqual(len(e["activadas"]), 2)
        reparto = e["activadas"][1]["programa"][0]
        self.assertEqual(reparto["op"], "elegir_entre")
        self.assertEqual(len(reparto["opciones"]), 4)

    def test_c1175_portador_gana_2(self):
        g = partida_dracula(117501)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1175, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertEqual(
            g.fuerza_efectiva(portador),
            g.db.get(portador.def_id).fuerza + 2)

    def test_c1175_baraja_una_carta_de_coste_2_o_menos(self):
        g = partida_dracula(117502)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1175, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)   # coste 2
        activar_dracula(g, arma, 0, victima.uid)
        self.assertIs(victima.zona, Zone.CASTILLO)

    def test_c1175_reparte_una_carta_de_cada_castillo(self):
        e = self.assert_entrada(1175, completo_carta=True)
        opciones = e["activadas"][1]["programa"][0]["opciones"]
        claves = {o["clave"] for o in opciones}
        self.assertEqual(claves, {
            "propio_cementerio_rival_mano",
            "propio_cementerio_rival_destierro",
            "rival_cementerio_propio_mano",
            "rival_cementerio_propio_destierro",
        })
        for o in opciones:
            self.assertEqual(len(o["pasos"]), 2)


if __name__ == "__main__":
    unittest.main()
