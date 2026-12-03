"""Lote 62 de la edicion Dracula: #1184 MILENA.

Clausulas:
1. Una vez por turno, juega un Arma de tu mano o Cementerio con -1 Oro
   (minimo 0).
2. Tus Aliados que porten Armas ganan Furia.
3. Si ya tenian Furia de una fuente anterior, en vez de la Furia de Milena
   ganan Imbloqueable (DAR 7.4: primera en juego).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
MILENA = 1184
ALIADO = 1152           # Duque Godofredo, sin Furia
ALIADO_FURIA = 1050     # Lobos de los Carpatos, Furia impresa
ARMA_1 = 1080           # Kukri, coste 1
ARMA_2 = 1162           # Espada Larga, coste 2
WEBLEY = 1047           # portador gana 2 de Fuerza y Furia


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_milena(g):
    milena = colocar_dracula(g, P0, MILENA, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(milena)
    return milena


def portar(g, aliado, arma):
    aliado.armas.append(arma.uid)
    return aliado


def keywords(g, carta):
    flags = C.keywords_con_auras(g, carta)
    return bool(flags & KW_FURIA), bool(flags & KW_IMBLOQUEABLE)


class Milena1184(PlantillaDracula):
    def test_c1184_entrada_del_catalogo(self):
        e = self.assert_entrada(MILENA, completo_carta=True)
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        jugar = act["programa"][0]["params"]
        self.assertEqual(jugar["origen"], ["mano", "cementerio"])
        self.assertEqual(jugar["filtro"], "arma")
        self.assertEqual(jugar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 0})
        continuas = {c["clave"]: c for c in e["continuas"]}
        furia = continuas["cont:milena_furia_portadores"]
        self.assertEqual(furia["filtro"],
                         {"portando_arma": True, "furia_ajena": False})
        self.assertEqual(furia["efectos"],
                         [{"tipo": "keyword", "keyword": "furia"}])
        imb = continuas["cont:milena_imbloqueable_portadores_con_furia"]
        self.assertEqual(imb["filtro"],
                         {"portando_arma": True, "furia_ajena": True})
        self.assertEqual(imb["efectos"],
                         [{"tipo": "keyword", "keyword": "imbloqueable"}])

    def test_c1184_juega_arma_de_la_mano_con_descuento(self):
        g = partida_dracula(1184001)
        milena = con_milena(g)
        arma = poner(g, P0, ARMA_1, Zone.MANO)   # coste 1
        activar_dracula(g, milena, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)

    def test_c1184_juega_arma_del_cementerio_con_descuento(self):
        g = partida_dracula(1184002)
        milena = con_milena(g)
        arma = poner(g, P0, ARMA_2, Zone.CEMENTERIO)   # coste 2
        g.state.oro_de_prueba(P0)
        activar_dracula(g, milena, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)), 0)
        pagos = [e for e in g.state.log.events if e.tipo == "coste_pagado"
                 and e.datos.get("carta") == arma.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def test_c1184_una_vez_por_turno(self):
        g = partida_dracula(1184003)
        milena = con_milena(g)
        arma = poner(g, P0, ARMA_1, Zone.MANO)
        activar_dracula(g, milena, elegir=[arma.uid])
        self.assertEqual(activaciones_dracula(g, milena), [])

    def test_c1184_portador_sin_furia_gana_furia(self):
        g = partida_dracula(1184004)
        con_milena(g)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        portar(g, aliado, arma)
        self.assertEqual(keywords(g, aliado), (True, False))

    def test_c1184_portador_con_furia_impresa_gana_imbloqueable(self):
        g = partida_dracula(1184005)
        con_milena(g)
        aliado = poner(g, P0, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        portar(g, aliado, arma)
        self.assertEqual(keywords(g, aliado), (True, True))

    def test_c1184_furia_previa_de_un_arma_da_imbloqueable(self):
        g = partida_dracula(1184006)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        webley = colocar_dracula(g, P0, WEBLEY, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(webley)
        portar(g, aliado, webley)
        con_milena(g)
        self.assertEqual(keywords(g, aliado), (True, True))

    def test_c1184_furia_de_arma_posterior_no_da_imbloqueable(self):
        g = partida_dracula(1184007)
        con_milena(g)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        webley = colocar_dracula(g, P0, WEBLEY, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(webley)
        portar(g, aliado, webley)
        self.assertEqual(keywords(g, aliado), (True, False))

    def test_c1184_sin_arma_no_gana_furia(self):
        g = partida_dracula(1184008)
        con_milena(g)
        aliado = poner(g, P0, ALIADO_FURIA, Zone.LINEA_DEFENSA)
        self.assertEqual(keywords(g, aliado), (True, False))

    def test_c1184_dos_milenas_ordenadas_dan_furia_e_imbloqueable(self):
        g = partida_dracula(1184009)
        primera = con_milena(g)
        segunda = colocar_dracula(g, P0, MILENA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(segunda)
        self.assertLess(primera.uid, segunda.uid)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        portar(g, aliado, arma)
        self.assertEqual(keywords(g, aliado), (True, True))


if __name__ == "__main__":
    unittest.main()
