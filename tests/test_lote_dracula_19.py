"""Lote 18 de la edicion Dracula: Capturar Cerbero y Carpa Dragon.

* #1167 CAPTURAR CERBERO — Única; al jugarlo se Destierra y Roba hasta igualar
  la mano del oponente.
* #1168 CARPA DRAGÓN — coste -1 por Aliado en juego (mínimo 1); Destruye todos
  los Aliados en juego.

Requiere la fórmula de cantidad `hasta_mano_rival` y el contador de coste
`aliados_en_juego`. Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1

ALIADO = 1152
ALIADO3 = 1149
ORO = 1129
TOTEM = 1211
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class CapturarCerbero1167(PlantillaDracula):
    def test_c1167_entrada_del_catalogo(self):
        e = self.assert_entrada(1167, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["destino_final"], "destierro")
        self.assertEqual(res["programa"][0]["params"]["n"],
                         {"tipo": "hasta_mano_rival"})

    def test_c1167_roba_hasta_igualar_la_mano_rival(self):
        g = partida_dracula(116701)
        con_castillo(g, P0, 6, excluir=(1167,))
        for _ in range(4):
            poner(g, P1, RELLENO, Zone.MANO)
        t = colocar_dracula(g, P0, 1167, Zone.MANO)
        jugar_dracula(g, t)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 4)

    def test_c1167_no_roba_si_ya_tiene_igual_o_mas(self):
        g = partida_dracula(116702)
        for _ in range(2):
            poner(g, P0, RELLENO, Zone.MANO)
        poner(g, P1, RELLENO, Zone.MANO)
        t = colocar_dracula(g, P0, 1167, Zone.MANO)
        jugar_dracula(g, t)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


class CarpaDragon1168(PlantillaDracula):
    def test_c1168_entrada_del_catalogo(self):
        e = self.assert_entrada(1168, completo_carta=True)
        self.assertEqual(e["coste_propio"][0]["por_cada"],
                         {"contar": "aliados_en_juego"})
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["v"], "destruir")
        self.assertTrue(paso["params"]["todas"])
        self.assertEqual(paso["params"]["a"], "todos")

    def test_c1168_coste_se_reduce_por_aliado_en_juego(self):
        g = partida_dracula(116801)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO3, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1168, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 4)

    def test_c1168_coste_minimo_1(self):
        g = partida_dracula(116802)
        for _ in range(10):
            poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        t = colocar_dracula(g, P0, 1168, Zone.MANO)
        self.assertEqual(g.coste_efectivo(t), 1)

    def test_c1168_destruye_todos_los_aliados(self):
        g = partida_dracula(116803)
        propios = [poner(g, P0, ALIADO, Zone.LINEA_DEFENSA),
                   poner(g, P0, ALIADO3, Zone.LINEA_DEFENSA)]
        rivales = [poner(g, P1, ALIADO, Zone.LINEA_DEFENSA),
                   poner(g, P1, ALIADO3, Zone.LINEA_DEFENSA)]
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        totem = poner(g, P0, TOTEM, Zone.LINEA_APOYO)
        t = colocar_dracula(g, P0, 1168, Zone.MANO)
        jugar_dracula(g, t)
        responder_dracula(g)
        for c in propios + rivales:
            self.assertIs(c.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)


if __name__ == "__main__":
    unittest.main()
