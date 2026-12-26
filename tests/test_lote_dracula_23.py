"""Lote 22 de la edicion Dracula: #1071 Las Novias de Dracula.

Clausulas:
* al entrar en juego o atacar, Destierra una carta del fondo de un Castillo
  (propio o rival, a eleccion);
* al entrar en juego, busca una carta Dracula en tu Castillo y la pone en tu
  mano;
* si la carta buscada es Las Novias de Dracula, la juega sin pagar su coste.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
NOVIAS = 1071
CONDE = 1009          # carta Dracula (nombre con la raiz)
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class NoviasDeDracula1071(PlantillaDracula):
    def test_c1071_entrada_del_catalogo(self):
        e = self.assert_entrada(1071, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "etb"])
        for programa in e["programa"][:2]:
            opciones = programa["modos_declaracion"]
            self.assertEqual([o["id"] for o in opciones], ["propio", "rival"])
            for modo in opciones:
                self.assertEqual(len(modo["pasos"]), 1)
                paso = modo["pasos"][0]
                self.assertEqual(paso["v"], "desterrar")
                self.assertEqual(paso["params"]["zonas"], ["fondo_castillo"])
                self.assertEqual(paso["params"]["n"], 1)
                self.assertEqual(paso["params"]["a"],
                                 "rival" if modo["id"] == "rival" else "controlador")
                self.assertEqual(paso["params"].get("afecta_jugador", False),
                                 modo["id"] == "rival")
        buscar = e["programa"][2]["pasos"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["origen"], "castillo_propio")
        self.assertEqual(buscar["params"]["destino"], "mano")
        self.assertEqual(buscar["params"]["filtro"], "nombre_dracula")
        cond = e["programa"][2]["pasos"][3]["condicion"]
        self.assertEqual(cond["tipo"], "carta_cumple")
        self.assertEqual(cond["filtro"], "nombre_las_novias")
        jugar = e["programa"][2]["pasos"][3]["entonces"][0]
        self.assertEqual(jugar["v"], "jugar")
        self.assertTrue(jugar["params"]["sin_coste"])

    def test_c1071_etb_destierra_el_fondo_y_busca_una_carta_dracula(self):
        g = partida_dracula(107101)
        conde = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(NOVIAS, CONDE))
        fondo = list(g.state.jugadores[0].castillo)[-1]
        novias = colocar_dracula(g, P0, NOVIAS, Zone.MANO)
        jugar_dracula(g, novias)
        responder_dracula(g, opcion="propio", elegir=[conde.uid])
        self.assertIs(fondo.zona, Zone.DESTIERRO)
        self.assertIs(conde.zona, Zone.MANO)
        self.assertIs(novias.zona, Zone.LINEA_DEFENSA)

    def test_c1071_si_la_buscada_no_es_las_novias_no_la_juega(self):
        g = partida_dracula(107102)
        conde = colocar_dracula(g, P0, CONDE, Zone.CASTILLO)
        con_castillo(g, P0, 4, excluir=(NOVIAS, CONDE))
        novias = colocar_dracula(g, P0, NOVIAS, Zone.MANO)
        jugar_dracula(g, novias)
        responder_dracula(g, opcion="propio", elegir=[conde.uid])
        self.assertIs(conde.zona, Zone.MANO)
        en_juego = [c for c in g.state.jugadores[0].linea_defensa
                    if c.def_id == def_de_dracula(NOVIAS).id]
        self.assertEqual(len(en_juego), 1)

    def test_c1071_si_la_buscada_es_las_novias_la_juega_sin_coste(self):
        g = partida_dracula(107103)
        con_castillo(g, P1, 4)
        con_castillo(g, P0, 4, excluir=(NOVIAS,))
        copia = colocar_dracula(g, P0, NOVIAS, Zone.CASTILLO)
        novias = colocar_dracula(g, P0, NOVIAS, Zone.MANO)
        jugar_dracula(g, novias)
        responder_dracula(g, opcion="rival", elegir=[copia.uid])
        self.assertIs(copia.zona, Zone.LINEA_DEFENSA)
        en_juego = [c for c in g.state.jugadores[0].linea_defensa
                    if c.def_id == def_de_dracula(NOVIAS).id]
        self.assertEqual({c.uid for c in en_juego},
                         {novias.uid, copia.uid})

    def test_c1071_al_atacar_destierra_el_fondo(self):
        g = partida_dracula(107104)
        con_castillo(g, P1, 4)
        fondo = list(g.state.jugadores[1].castillo)[-1]
        novias = colocar_dracula(g, P0, NOVIAS, Zone.LINEA_DEFENSA)
        novias.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.registrar_habilidades_de(novias)
        g._declarar_ataque([novias.uid])
        responder_dracula(g, opcion="rival")
        self.assertIs(fondo.zona, Zone.DESTIERRO)

    def test_c1071_castillo_elegido_sin_fondo_no_falla(self):
        g = partida_dracula(107105)
        con_castillo(g, P1, 3)
        novias = colocar_dracula(g, P0, NOVIAS, Zone.MANO)
        jugar_dracula(g, novias)
        responder_dracula(g, opcion="propio")
        self.assertIs(novias.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].destierro), 0)


if __name__ == "__main__":
    unittest.main()
