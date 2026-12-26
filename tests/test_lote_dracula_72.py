"""Lote 72 de la edicion Dracula: #1061 REINA ANA.

Clausulas:
1. Cuando sea Barajado desde tu mano, puedes jugar esa misma copia del Castillo
   reduciendo su coste en un Oro.
2. Cuando entre o salga del juego, Roba una carta.
3. Al entrar o salir, los jugadores Barajan una carta de su mano.
4. Al entrar o salir, un Aliado no hace dano ese turno.
5. Los Aliados oponentes pierden 1 de Fuerza.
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
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import modificador_dano_combate  # noqa: E402

P0, P1 = 0, 1
REINA = 1061
ALIADO = 1152
ALIADO_2 = 1214
TOTEM = 1048
TALISMAN = 1119


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_reina_en_mano(seed):
    g = partida_dracula(seed)
    reina = colocar_dracula(g, P0, REINA, Zone.MANO)
    g.registrar_habilidades_de(reina)
    relleno_dracula(g, P0, Zone.CASTILLO, 4)
    relleno_dracula(g, P1, Zone.CASTILLO, 4)
    return g, reina


class ReinaAna1061(PlantillaDracula):
    def test_c1061_entrada_del_catalogo(self):
        e = self.assert_entrada(REINA, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["movida", "etb", "salida"])
        movida = e["programa"][0]
        self.assertEqual(movida["cuando"], {"de": ["Mano"],
                                            "causa": "barajada", "propia": True})
        self.assertTrue(movida["opcional"])
        paso = movida["pasos"][0]
        self.assertEqual(paso["v"], "jugar")
        jugar = paso["params"]
        self.assertEqual(jugar["origen"], "castillo")
        self.assertEqual(jugar["carta"], "fuente")
        self.assertEqual(jugar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        for clave in ("etb", "salida"):
            paso = next(p for p in e["programa"] if p["evento"] == clave)
            verbos = [x["v"] for x in paso["pasos"]]
            self.assertEqual(verbos, ["robar", "barajar", "barajar",
                                      "modificar_dano_combate"])
            self.assertEqual(paso["pasos"][1]["params"]["objetivo"], "mano")
            self.assertEqual(paso["pasos"][2]["params"]["objetivo"],
                             "mano_rival")
            self.assertEqual(paso["pasos"][3]["params"]["modo"], "anula")
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    def test_c1061_barajada_de_mano_la_juega_con_un_oro_menos(self):
        g, reina = con_reina_en_mano(1061001)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        E.barajar(g, P0, n=1, objetivo="mano", carta=reina.uid)
        self.assertIs(reina.zona, Zone.CASTILLO)
        responder_dracula(g)
        self.assertIs(reina.zona, Zone.LINEA_DEFENSA)
        pagos = g.st.log.of_type("coste_pagado")
        self.assertTrue(pagos)
        self.assertEqual(pagos[-1].datos["coste"], 1)

    def test_c1061_no_observa_barajada_de_otra_carta(self):
        for quien in (P0, P1):
            g = partida_dracula(1061991 + quien)
            reina = colocar_dracula(g, P0, REINA, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(reina)
            otra = poner(g, quien, ALIADO, Zone.MANO)
            relleno_dracula(g, quien, Zone.CASTILLO, 4)
            E.barajar(g, quien, n=1, objetivo="mano", carta=otra.uid)
            self.assertIs(otra.zona, Zone.CASTILLO)
            self.assertIs(reina.zona, Zone.LINEA_DEFENSA)
            self.assertFalse(g.st.log.of_type("movida_dispara"))
            self.assertFalse(g.elecciones)

    def test_c1061_no_juega_otra_copia_y_etb_no_dispara_movida(self):
        g, reina = con_reina_en_mano(1061993)
        otra = colocar_dracula(g, P0, REINA, Zone.CASTILLO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        propia = poner(g, P0, ALIADO_2, Zone.MANO)
        ajena = poner(g, P1, ALIADO, Zone.MANO)
        E.barajar(g, P0, n=1, objetivo="mano", carta=reina.uid)
        responder_dracula(g, elegir=[aliado.uid, propia.uid, ajena.uid])
        self.assertIs(reina.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(otra.zona.en_juego)
        movidas=g.st.log.of_type("movida_dispara")
        self.assertEqual([e.datos["carta"] for e in movidas],[reina.uid])
        self.assertFalse(any("movida_carta" in e.datos for e in movidas))

    def test_c1061_sin_oro_para_la_reduccion_no_la_juega(self):
        g, reina = con_reina_en_mano(1061002)
        E.barajar(g, P0, n=1, objetivo="mano", carta=reina.uid)
        responder_dracula(g)
        self.assertIs(reina.zona, Zone.CASTILLO)

    def test_c1061_etb_roba_baraja_y_anula_el_dano_elegido(self):
        g = partida_dracula(1061003)
        reina = colocar_dracula(g, P0, REINA, Zone.MANO)
        g.registrar_habilidades_de(reina)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_2, Zone.MANO)
        poner(g, P1, TOTEM, Zone.MANO)
        poner(g, P1, TALISMAN, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        relleno_dracula(g, P1, Zone.CASTILLO, 3)
        jugar_dracula(g, reina)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(modificador_dano_combate(aliado), "anula")

    def test_c1061_salida_roba_baraja_y_anula_el_dano(self):
        g = partida_dracula(1061004)
        reina = colocar_dracula(g, P0, REINA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(reina)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO_2, Zone.MANO)
        poner(g, P1, TOTEM, Zone.MANO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        relleno_dracula(g, P1, Zone.CASTILLO, 3)
        E.destruir(g, P0, 1, carta=reina.uid, a="propio")
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(reina.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), 0)
        self.assertEqual(modificador_dano_combate(aliado), "anula")

    def test_c1061_continuo_resta_1_a_los_aliados_oponentes(self):
        g = partida_dracula(1061005)
        reina = colocar_dracula(g, P0, REINA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(reina)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(propio),
                         def_de_dracula(ALIADO).fuerza)
        self.assertEqual(g.fuerza_efectiva(rival),
                         def_de_dracula(ALIADO).fuerza - 1)

    def test_c1061_sin_aliado_no_abre_etb_incompleto(self):
        g = partida_dracula(1061006)
        reina = colocar_dracula(g, P0, REINA, Zone.MANO)
        g.registrar_habilidades_de(reina)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        jugar_dracula(g, reina)
        responder_dracula(g)
        self.assertIs(reina.zona, Zone.LINEA_DEFENSA)

    def test_c1061_barajar_una_carta_es_opcional_si_la_mano_esta_vacia(self):
        g = partida_dracula(1061007)
        reina = colocar_dracula(g, P0, REINA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(reina)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 3)
        relleno_dracula(g, P1, Zone.CASTILLO, 3)
        E.destruir(g, P0, 1, carta=reina.uid, a="propio")
        responder_dracula(g, elegir=[aliado.uid])
        self.assertIs(reina.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[1].mano), 0)
        self.assertEqual(modificador_dano_combate(aliado), "anula")


if __name__ == "__main__":
    unittest.main()
