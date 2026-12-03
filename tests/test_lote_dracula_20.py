"""Lote 19 de la edicion Dracula: #1176 Hy Brasil."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activar_dracula, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
    uids,
)

P0, P1 = 0, 1
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class HyBrasil1176(PlantillaDracula):
    def test_c1176_entrada_del_catalogo(self):
        e = self.assert_entrada(1176, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)
        act = e["activadas"][0]
        self.assertEqual(act["programa"][0]["params"]["n"],
                         {"tipo": "conteo", "zona": "en_juego",
                          "a": "ambos", "filtro": "totem"})
        opciones = e["activadas"][1]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["talisman", "totem"])
        self.assertTrue(all("respuesta" in o for o in opciones))

    def test_c1176_bota_por_cada_totem_y_destierra_tres(self):
        g = partida_dracula(117601)
        hy = colocar_dracula(g, P0, 1176, Zone.LINEA_APOYO)
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        con_castillo(g, P1, 5)
        propios = relleno_dracula(g, P0, Zone.CEMENTERIO, 3, excluir=(1176,))
        activar_dracula(g, hy, 0, *uids(propios), opcion="propio")
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[0].destierro), 3)

    def test_c1176_solo_un_totem_bota_una(self):
        g = partida_dracula(117602)
        hy = colocar_dracula(g, P0, 1176, Zone.LINEA_APOYO)
        con_castillo(g, P1, 4)
        activar_dracula(g, hy, 0, opcion="propio")
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1176_la_respuesta_anula_talisman_o_totem(self):
        e = self.assert_entrada(1176, completo_carta=True)
        act = e["activadas"][1]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "n": 1, "zona": "mano"})
        for opcion in act["opciones"]:
            self.assertEqual(opcion["respuesta"]["categoria"], "anular")
            self.assertEqual(opcion["objetivos_declaracion"][0]["clase"],
                             "jugada_en_curso")


if __name__ == "__main__":
    unittest.main()
