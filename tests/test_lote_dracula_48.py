"""Lote 47 de la edicion Dracula: #1095 VALERIOUS."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import estado_temporal  # noqa: E402

P0, P1 = 0, 1
VALERIOUS = 1095
ALIADO2 = 1152
TOTEM = 1048
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def jugada_rival(g, numero=ALIADO2):
    carta = colocar_dracula(g, P1, numero, Zone.MANO)
    con_castillo(g, P1, 3)
    jugar_dracula(g, carta)
    return carta


class Valerious1095(PlantillaDracula):
    def test_c1095_entrada_del_catalogo(self):
        e = self.assert_entrada(VALERIOUS, completo_carta=True)
        self.assertEqual(e["programa"][0]["condiciones"],
                         [{"tipo": "fuente_pago_coste"}])
        self.assertEqual(e["programa"][1]["evento"], "jugada")
        self.assertEqual(e["programa"][1]["cuando"], {"jugador": "rival"})
        self.assertEqual(e["programa"][1]["desde_zonas"], ["Mano"])

    def test_c1095_etb_pagando_baraja_cartas_oponentes_no_oro(self):
        g = partida_dracula(1095001)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        aliado = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        totem = poner(g, P1, TOTEM, Zone.LINEA_APOYO)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        con_castillo(g, P0, 3)
        jugar_dracula(g, valerious)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.CASTILLO)
        self.assertIs(totem.zona, Zone.CASTILLO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c1095_entrada_por_efecto_no_baraja(self):
        g = partida_dracula(1095002)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        aliado = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        r = E.poner_en_juego(g, P0, n=1, desde="mano", alcance="propio",
                             filtro="aliado")
        self.assertEqual(r["estado"], "puesta")
        self.assertIs(valerious.zona, Zone.LINEA_DEFENSA)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1095_desde_mano_destierra_y_obliga_atacar(self):
        g = partida_dracula(1095003)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        g.registrar_habilidades_de(valerious)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        jugada_rival(g)
        responder_dracula(g)
        self.assertIs(valerious.zona, Zone.DESTIERRO)
        self.assertTrue(estado_temporal(rival, "debe_atacar"))

    def test_c1095_en_juego_destierra_y_obliga_atacar(self):
        g = partida_dracula(1095004)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(valerious)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        jugada_rival(g)
        responder_dracula(g)
        self.assertIs(valerious.zona, Zone.DESTIERRO)
        self.assertTrue(estado_temporal(rival, "debe_atacar"))

    def test_c1095_es_opcional(self):
        g = partida_dracula(1095005)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        g.registrar_habilidades_de(valerious)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        jugada_rival(g)
        responder_dracula(g, aceptar=False)
        self.assertIs(valerious.zona, Zone.MANO)
        self.assertFalse(estado_temporal(rival, "debe_atacar"))

    def test_c1095_no_dispara_con_jugada_propia(self):
        g = partida_dracula(1095006)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        g.registrar_habilidades_de(valerious)
        propia = colocar_dracula(g, P0, ALIADO2, Zone.MANO)
        con_castillo(g, P0, 3)
        jugar_dracula(g, propia)
        responder_dracula(g)
        self.assertIs(valerious.zona, Zone.MANO)
        self.assertEqual(
            [e for e in eventos_dracula(g, "jugada_efecto")
             if e.datos.get("clave") ==
             "jugada:valerious_destierra_y_obliga_atacar"], [])

    def test_c1095_sin_aliado_oponente_no_se_ofrece(self):
        g = partida_dracula(1095007)
        valerious = colocar_dracula(g, P0, VALERIOUS, Zone.MANO)
        g.registrar_habilidades_de(valerious)
        jugada_rival(g)
        responder_dracula(g)
        self.assertIs(valerious.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
