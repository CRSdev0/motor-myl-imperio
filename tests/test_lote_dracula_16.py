"""Lote 15 de la edicion Dracula: #1219 Daga Bebedora."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
ALIADO = 1152


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


class DagaBebedora1219(PlantillaDracula):
    def test_c1219_entrada_del_catalogo(self):
        e = self.assert_entrada(1219, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"][1],
                         {"tipo": "keyword", "keyword": "imbloqueable"})
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["coste"], {"tipo":"accion","accion":"desterrar",
                                        "zona":"castillo","n":2})
        self.assertEqual(etb["pasos"][0]["op"], "pagar_coste_disparador")
        self.assertEqual(etb["pasos"][1]["params"]["filtro"],
                         "mismo_nombre")

    def test_c1219_portador_gana_1_e_imbloqueable(self):
        g = partida_dracula(121901)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        daga = colocar_dracula(g, P0, 1219, Zone.MANO)
        jugar_dracula(g, daga, portador.uid)
        responder_dracula(g)
        self.assertEqual(
            g.fuerza_efectiva(portador),
            g.db.get(portador.def_id).fuerza + 1)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False)
            & KW_IMBLOQUEABLE)

    def test_c1219_etb_destierra_dos_y_juega_una_copia(self):
        g = partida_dracula(121902)
        portador1 = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        portador2 = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P0, Zone.CASTILLO, 2, excluir=(1219,))
        copia = colocar_dracula(g, P0, 1219, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 3, excluir=(1219,))
        daga = colocar_dracula(g, P0, 1219, Zone.MANO)
        jugar_dracula(g, daga, portador1.uid)
        # Acepta la disparada de la primera Daga; la de la copia se declina.
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        responder_dracula(g, elegir=[copia.uid, portador2.uid],
                          aceptar=False)
        self.assertIs(copia.zona, Zone.LINEA_APOYO)
        self.assertIn(copia.uid, portador2.armas)
        self.assertEqual(len(g.state.jugadores[0].destierro), 2)


if __name__ == "__main__":
    unittest.main()
