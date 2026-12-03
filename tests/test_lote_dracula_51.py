"""Lote 50 de la edicion Dracula: #1040 COCHERO DE SOMBRAS."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
COCHERO = 1040
ALIADO1 = 1089
ALIADO2 = 1152
ALIADO3 = 1156


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def atacar(g, atacantes):
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.DECLARAR_ATAQUE
    for c in atacantes:
        c.turno_entrada_juego = 0
    g._declarar_ataque([c.uid for c in atacantes])


class CocheroDeSombras1040(PlantillaDracula):
    def test_c1040_entrada_del_catalogo(self):
        e = self.assert_entrada(COCHERO, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["ataque", "dano_combate"])
        self.assertEqual(e["programa"][0]["pasos"][0]["v"],
                         "elegir_bloqueador")
        modos = [m["id"] for m in e["programa"][1]["modos_declaracion"]]
        self.assertEqual(modos, ["destruir", "jugar"])

    def test_c1040_fuerza_bloqueo_sobre_otro_atacante(self):
        g = partida_dracula(1040001)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(cochero)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        atacar(g, [cochero, otro])
        responder_dracula(g, elegir=[bloqueador.uid, otro.uid])
        self.assertEqual(g.bloqueos.get(bloqueador.uid), otro.uid)
        self.assertIsNone(g.bloqueador_de(cochero.uid))

    def test_c1040_puede_no_forzar_bloqueo(self):
        g = partida_dracula(1040002)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(cochero)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        atacar(g, [cochero, otro])
        responder_dracula(g, elegir=[otro.uid])
        self.assertEqual(g.bloqueos, {})

    def test_c1040_dano_destruye_carta_de_coste_2(self):
        g = partida_dracula(1040003)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(cochero)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("dano_combate", [cochero])
        responder_dracula(g, opcion="destruir", elegir=[victima.uid])
        self.assertIs(cochero.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1040_dano_juega_aliado_coste_1_sin_pagar(self):
        g = partida_dracula(1040004)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(cochero)
        barato = poner(g, P0, ALIADO1, Zone.MANO)
        caro = poner(g, P0, ALIADO2, Zone.MANO)
        g.disparar_evento_lote("dano_combate", [cochero])
        responder_dracula(g, opcion="jugar")
        self.assertIs(cochero.zona, Zone.CASTILLO)
        self.assertIs(barato.zona, Zone.LINEA_DEFENSA)
        self.assertIs(caro.zona, Zone.MANO)
        self.assertEqual(
            list(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), [])

    def test_c1040_sin_coste_1_solo_destruir(self):
        g = partida_dracula(1040005)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(cochero)
        poner(g, P0, ALIADO2, Zone.MANO)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("dano_combate", [cochero])
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos)))
        # Sin Aliado/Arma de coste 1, el unico modo posible es Destruir y el
        # motor lo resuelve con el unico objetivo legal.
        self.assertEqual(g.elecciones, [])
        self.assertIs(cochero.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1040_dano_es_opcional(self):
        g = partida_dracula(1040006)
        cochero = colocar_dracula(g, P0, COCHERO, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(cochero)
        victima = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        g.disparar_evento_lote("dano_combate", [cochero])
        responder_dracula(g, aceptar=False)
        self.assertIs(cochero.zona, Zone.LINEA_ATAQUE)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(eventos_dracula(g, "dano_combate_efecto"), [])


if __name__ == "__main__":
    unittest.main()
