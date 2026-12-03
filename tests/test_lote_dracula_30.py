"""Lote 29 de la edicion Dracula: #1019 Caliz de Sangre.

Clausulas:
* en tu Vigilia, una vez por turno, puedes Barajar un Oro de tu Reserva; si lo
  haces, pon un Oro desde tu mano en tu Reserva;
* en tu Fase Final, puedes Barajar hasta dos cartas de tu Cementerio o
  Desterrar una carta de un Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula,
)

P0, P1 = 0, 1
CALIZ = 1019
ORO = 1129
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


def preparar_fase_final(g):
    g.state.turno_de = P0
    g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.FASE_FINAL_LIBRE


class CalizDeSangre1019(PlantillaDracula):
    def test_c1019_entrada_del_catalogo(self):
        e = self.assert_entrada(1019, completo_carta=True)
        vigilia, final = e["activadas"]
        self.assertEqual(vigilia["momentos"], ["vigilia_propia"])
        self.assertTrue(vigilia["una_vez_por_turno"])
        self.assertEqual(vigilia["coste"]["accion"], "barajar")
        self.assertEqual(vigilia["coste"]["zona"], "reserva_oro")
        self.assertEqual(vigilia["programa"][0]["v"], "poner_en_reserva")
        self.assertEqual(vigilia["programa"][0]["params"]["n"], 1)
        self.assertEqual(final["momentos"], ["fase_final_propia"])
        opciones = final["programa"][0]["opciones"]
        self.assertEqual([o["clave"] for o in opciones],
                         ["barajar", "desterrar_propio", "desterrar_rival"])

    def test_c1019_vigilia_baraja_reserva_y_pone_oro_de_la_mano(self):
        g = partida_dracula(101901)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        r1 = poner(g, P0, ORO, Zone.RESERVA_ORO)
        r2 = poner(g, P0, ORO, Zone.RESERVA_ORO)
        mano = poner(g, P0, ORO, Zone.MANO)
        activar_dracula(g, caliz, 0, elegir=[mano.uid])
        self.assertIs(mano.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)
        self.assertIs(caliz.zona, Zone.ORO_PAGADO)

    def test_c1019_vigilia_sin_oro_en_mano_no_falla(self):
        g = partida_dracula(101902)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        poner(g, P0, ORO, Zone.RESERVA_ORO)
        activar_dracula(g, caliz, 0)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 0)
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)

    def test_c1019_fase_final_baraja_dos_del_cementerio(self):
        g = partida_dracula(101903)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        propios = con_cementerio(g, P0, 3, excluir=(CALIZ,))
        preparar_fase_final(g)
        elegidos = [c.uid for c in propios[:2]]
        activar_dracula(g, caliz, 1, elegir=elegidos, opcion="barajar")
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1019_fase_final_destierra_del_cementerio_propio(self):
        g = partida_dracula(101904)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        propio = con_cementerio(g, P0, 1, excluir=(CALIZ,))
        preparar_fase_final(g)
        activar_dracula(g, caliz, 1, opcion="desterrar_propio")
        self.assertIs(propio[0].zona, Zone.DESTIERRO)

    def test_c1019_fase_final_destierra_del_cementerio_rival(self):
        g = partida_dracula(101905)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        rival = con_cementerio(g, P1, 1)
        preparar_fase_final(g)
        activar_dracula(g, caliz, 1, opcion="desterrar_rival")
        self.assertIs(rival[0].zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
