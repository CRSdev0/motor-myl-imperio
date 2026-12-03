"""Lote 20 de la edicion Dracula: #1179 Frumos el Paladin."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
ALIADO = 1152
ARMA = 1082
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class Frumos1179(PlantillaDracula):
    def test_c1179_entrada_del_catalogo(self):
        e = self.assert_entrada(1179, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["condiciones"],
                         [{"tipo": "controlas_al_menos", "de": "arma",
                           "n": 1}])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_todos")
        self.assertEqual(cont["filtro"], {"portando_arma": True})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "fuerza", "valor": 1},
                          {"tipo": "keyword", "keyword": "imbloqueable"}])

    def test_c1179_baraja_hasta_tres_y_roba_esa_cantidad(self):
        g = partida_dracula(117901)
        con_castillo(g, P0, 5, excluir=(1179,))
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        mano = [poner(g, P0, RELLENO, Zone.MANO) for _ in range(3)]
        frumos = colocar_dracula(g, P0, 1179, Zone.MANO)
        jugar_dracula(g, frumos)
        responder_dracula(g, elegir=[c.uid for c in mano[:2]])
        barajadas = [e for e in g.state.log.events
                     if e.tipo == "barajar_elegido"]
        self.assertEqual(len(barajadas), 1)
        self.assertEqual(len(barajadas[0].datos["barajadas"]), 2)
        robos = [e for e in g.state.log.events
                 if e.tipo == "robar" and e.datos.get("n")]
        self.assertEqual([e.datos["n"] for e in robos], [2])
        self.assertEqual(len(g.state.jugadores[0].mano), 3)
        self.assertEqual(len(g.state.jugadores[0].castillo), 5)
        self.assertIs(frumos.zona, Zone.LINEA_DEFENSA)

    def test_c1179_puede_barajar_cero(self):
        g = partida_dracula(117904)
        con_castillo(g, P0, 5, excluir=(1179,))
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        for _ in range(2):
            poner(g, P0, RELLENO, Zone.MANO)
        frumos = colocar_dracula(g, P0, 1179, Zone.MANO)
        jugar_dracula(g, frumos)
        responder_dracula(g, vaciar=True)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 5)
        self.assertFalse([e for e in g.state.log.events
                          if e.tipo == "robar" and e.datos.get("n")])

    def test_c1179_sin_armas_no_baraja_ni_roba(self):
        g = partida_dracula(117902)
        con_castillo(g, P0, 5, excluir=(1179,))
        for _ in range(2):
            poner(g, P0, RELLENO, Zone.MANO)
        frumos = colocar_dracula(g, P0, 1179, Zone.MANO)
        jugar_dracula(g, frumos)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 5)

    def test_c1179_aliados_con_arma_ganan_1_e_imbloqueable(self):
        g = partida_dracula(117903)
        colocar_dracula(g, P0, 1179, Zone.LINEA_DEFENSA)
        con_arma = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        sin_arma = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.LINEA_APOYO)
        con_arma.armas.append(arma.uid)
        base = g.db.get(con_arma.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(con_arma), base + 1)
        self.assertTrue(
            C.keywords_con_auras(g, con_arma, registrar=False)
            & KW_IMBLOQUEABLE)
        self.assertEqual(g.fuerza_efectiva(sin_arma), base)
        self.assertFalse(
            C.keywords_con_auras(g, sin_arma, registrar=False)
            & KW_IMBLOQUEABLE)

    def test_c1179_tambien_afecta_al_rival_armado(self):
        g = partida_dracula(117905)
        colocar_dracula(g, P0, 1179, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.LINEA_APOYO)
        rival.armas.append(arma.uid)
        base = g.db.get(rival.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(rival), base + 1)
        self.assertTrue(
            C.keywords_con_auras(g, rival, registrar=False)
            & KW_IMBLOQUEABLE)


if __name__ == "__main__":
    unittest.main()
