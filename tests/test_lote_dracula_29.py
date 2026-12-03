"""Lote 28 de la edicion Dracula: #1057 Zmeoaica.

Clausulas:
* no puedes controlar mas copias de esta carta;
* al entrar, si tienes un Aliado de coste 3 en la mano, lo muestras para Robar
  dos cartas;
* tus Aliados de coste 3 o mas reducen su coste en un Oro al jugarlos;
* tus Aliados de coste 3 o mas no pueden ser Desterrados en juego.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
ZMEOAICA = 1057
ALIADO3 = 1149       # Aliado de coste 3
ALIADO2 = 1152       # Aliado de coste 2
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Zmeoaica1057(PlantillaDracula):
    def test_c1057_entrada_del_catalogo(self):
        e = self.assert_entrada(1057, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        cond = e["programa"][0]["pasos"][0]["condicion"]
        self.assertEqual(cond["tipo"], "carta_en_zona")
        self.assertEqual(cond["filtro"],
                         {"tipo": "aliado", "coste_igual": 3})
        mostrar = e["programa"][0]["pasos"][0]["entonces"][0]
        self.assertEqual(mostrar["v"], "mostrar")
        self.assertEqual(mostrar["params"]["filtro"], "aliado_coste_3")
        robar = e["programa"][0]["pasos"][0]["entonces"][1]
        self.assertEqual(robar["params"]["n"], 2)
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "jugar")
        self.assertEqual(mod["efecto"], "reducir")
        self.assertEqual(mod["minimo"], 1)
        self.assertEqual(mod["objetivo"]["filtro"], "aliado_coste_3_o_mas")
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "ser_desterrado")
        self.assertEqual(restr["alcance"], "controlador")
        self.assertEqual(restr["filtro"], {"tipo": "aliado_coste_3_o_mas"})

    def test_c1057_reduce_el_coste_de_aliados_de_coste_3(self):
        g = partida_dracula(105701)
        colocar_dracula(g, P0, ZMEOAICA, Zone.LINEA_DEFENSA)
        a3 = poner(g, P0, ALIADO3, Zone.MANO)
        a2 = poner(g, P0, ALIADO2, Zone.MANO)
        self.assertEqual(g.coste_efectivo(a3),
                         g.db.get(a3.def_id).coste_oro - 1)
        self.assertEqual(g.coste_efectivo(a2),
                         g.db.get(a2.def_id).coste_oro)

    def test_c1057_etb_muestra_aliado_3_y_roba_dos(self):
        g = partida_dracula(105702)
        con_castillo(g, P0, 3, excluir=(ZMEOAICA, ALIADO3))
        elegido = poner(g, P0, ALIADO3, Zone.MANO)
        zmeoaica = colocar_dracula(g, P0, ZMEOAICA, Zone.MANO)
        jugar_dracula(g, zmeoaica)
        responder_dracula(g, elegir=[elegido.uid])
        self.assertIs(zmeoaica.zona, Zone.LINEA_DEFENSA)
        self.assertIs(elegido.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 3)
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)

    def test_c1057_sin_aliado_3_no_roba(self):
        g = partida_dracula(105703)
        con_castillo(g, P0, 3, excluir=(ZMEOAICA, ALIADO2))
        otro = poner(g, P0, ALIADO2, Zone.MANO)
        zmeoaica = colocar_dracula(g, P0, ZMEOAICA, Zone.MANO)
        jugar_dracula(g, zmeoaica)
        responder_dracula(g)
        self.assertIs(otro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 3)

    def test_c1057_protege_en_juego_pero_no_en_cementerio(self):
        g = partida_dracula(105704)
        colocar_dracula(g, P0, ZMEOAICA, Zone.LINEA_DEFENSA)
        en_juego = poner(g, P0, ALIADO3, Zone.LINEA_DEFENSA)
        en_cem = poner(g, P0, ALIADO3, Zone.CEMENTERIO)
        fuente_rival = poner(g, P1, RELLENO, Zone.LINEA_DEFENSA)
        self.assertFalse(g.desterrar(en_juego, fuente=fuente_rival))
        self.assertIs(en_juego.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(en_cem, fuente=fuente_rival))
        self.assertIs(en_cem.zona, Zone.DESTIERRO)

    def test_c1057_no_protege_a_los_de_coste_2(self):
        g = partida_dracula(105705)
        colocar_dracula(g, P0, ZMEOAICA, Zone.LINEA_DEFENSA)
        a2 = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        fuente_rival = poner(g, P1, RELLENO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(a2, fuente=fuente_rival))
        self.assertIs(a2.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
