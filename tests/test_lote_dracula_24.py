"""Lote 23 de la edicion Dracula: #1047 Revolver Webley.

Clausulas:
* el portador gana 2 de Fuerza y Furia;
* al entrar, puedes jugar una carta de tu mano o Cementerio reduciendo su
  coste en un Oro, hasta un minimo de 0;
* el portador no puede ser afectado por efectos oponentes hasta tu proximo
  turno.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
WEBLEY = 1047
PORTADOR = 1152      # Aliado de coste 2
ALIADO1 = 1053       # Aliado de coste 1 (para el limite 0)
TOTEM = 1211         # Totem de coste 2
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    from plantilla_dracula import relleno_dracula

    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class RevolverWebley1047(PlantillaDracula):
    def test_c1047_entrada_del_catalogo(self):
        e = self.assert_entrada(1047, completo_carta=True)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["efectos"], [
            {"tipo": "fuerza", "valor": 2},
            {"tipo": "keyword", "keyword": "furia"},
        ])
        etb = e["programa"][0]
        jugar = etb["pasos"][0]
        self.assertEqual(jugar["v"], "jugar")
        self.assertEqual(jugar["params"]["origen"], ["mano", "cementerio"])
        self.assertEqual(jugar["params"]["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        self.assertTrue(jugar["params"]["opcional"])
        proteger = etb["pasos"][1]
        self.assertEqual(proteger["v"], "conceder_estado")
        self.assertEqual(proteger["params"]["estado"], "inmune_oponentes")
        self.assertEqual(proteger["params"]["duracion"], "proximo_turno")
        self.assertEqual(proteger["params"]["carta"], {"ref": "portador"})

    def test_c1047_portador_gana_2_y_furia(self):
        g = partida_dracula(104701)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        base = g.db.get(portador.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)

    def test_c1047_juega_de_la_mano_con_reduccion(self):
        g = partida_dracula(104702)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        for _ in range(10):
            g.state.oro_de_prueba(P0)
        totem = poner(g, P0, TOTEM, Zone.MANO)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g, elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado"]
        self.assertEqual(pagos, [2, 1])

    def test_c1047_juega_del_cementerio_con_reduccion(self):
        g = partida_dracula(104703)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        for _ in range(10):
            g.state.oro_de_prueba(P0)
        totem = poner(g, P0, TOTEM, Zone.CEMENTERIO)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g, elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado"]
        self.assertEqual(pagos, [2, 1])

    def test_c1047_portador_protegido_hasta_proximo_turno(self):
        g = partida_dracula(104704)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        otro = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g)
        self.assertTrue(estado_temporal(portador, "inmune_oponentes"))
        self.assertFalse(estado_temporal(otro, "inmune_oponentes"))

    def test_c1047_reduccion_no_baja_de_cero(self):
        g = partida_dracula(104706)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        for _ in range(10):
            g.state.oro_de_prueba(P0)
        aliado1 = poner(g, P0, ALIADO1, Zone.MANO)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g, elegir=[aliado1.uid])
        self.assertIs(aliado1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 10)

    def test_c1047_sin_carta_jugable_igual_protege(self):
        g = partida_dracula(104705)
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, WEBLEY, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g)
        self.assertTrue(estado_temporal(portador, "inmune_oponentes"))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)


if __name__ == "__main__":
    unittest.main()
