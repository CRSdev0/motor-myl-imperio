"""Lote 87 de la edicion Dracula: #1027 DR. VAN HELSING (reimpresion).

Clausulas:
1. Al entrar o bloquear, puede jugar un Totem de su mano o Cementerio con -1
   Oro (minimo 0) y no puede ser Anulado.
2. Al salir, el oponente Bota una carta por cada Totem en juego y en tu
   Destierro.
3. No puede perder su habilidad ni ser Destruido.

#1027 es reimpresion con texto identico de #1008: comparte programa,
restricciones y pruebas propias por clausula.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, eventos_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
HELSING = 1027
HELSING_ORIGINAL = 1008
TOTEM_1 = 1048          # Abadia de Carfax, coste 1
TOTEM_2 = 1085          # Manicomio, coste 2
TOTEM_EXILIO = 1233     # Chestnut Hill, coste 1


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def montar(seed):
    g = partida_dracula(seed)
    helsing = colocar_dracula(g, P0, HELSING, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(helsing)
    return g, helsing


def disparar_etb(g, helsing):
    g._registrar_y_disparar_etb(helsing)


class DrVanHelsing1027(PlantillaDracula):
    def test_c1027_entrada_del_catalogo(self):
        e = self.assert_entrada(HELSING, completo_carta=True)
        original = self.assert_entrada(HELSING_ORIGINAL, completo_carta=True)
        self.assertEqual(e["texto"], original["texto"])
        self.assertEqual(e["programa"], original["programa"])
        self.assertEqual(e["restricciones"], original["restricciones"])
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "bloqueo", "salida"])
        for trigger in e["programa"][:2]:
            modos = trigger["modos_declaracion"]
            self.assertEqual([m["id"] for m in modos],
                             ["mano", "cementerio"])
            for modo in modos:
                paso = modo["pasos"][0]
                self.assertEqual(paso["v"], "jugar")
                self.assertTrue(paso["params"]["no_anulable"])
                self.assertEqual(paso["params"]["reduccion_coste"],
                                 {"cantidad": 1, "minimo": 0})
        self.assertEqual(
            [r["prohibe"] for r in e["restricciones"]],
            ["perder_habilidad", "ser_destruido"])

    def test_c1027_etb_juega_totem_de_la_mano_con_descuento(self):
        g, helsing = montar(1027001)
        totem = poner(g, P0, TOTEM_1, Zone.MANO)   # coste 1
        disparar_etb(g, helsing)
        responder_dracula(g, opcion="mano", elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        pagos = [e for e in eventos_dracula(g, "coste_pagado")
                 if e.datos.get("carta") == totem.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [0])
        self.assertTrue(
            any(e.datos.get("reduccion_efecto")
                for e in eventos_dracula(g, "carta_jugada")
                if e.datos.get("carta") == totem.uid))

    def test_c1027_etb_juega_totem_del_cementerio_con_descuento(self):
        g, helsing = montar(1027002)
        totem = poner(g, P0, TOTEM_2, Zone.CEMENTERIO)   # coste 2
        g.state.oro_de_prueba(P0)
        disparar_etb(g, helsing)
        responder_dracula(g, opcion="cementerio", elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        pagos = [e for e in eventos_dracula(g, "coste_pagado")
                 if e.datos.get("carta") == totem.uid]
        self.assertEqual([e.datos["coste"] for e in pagos], [1])

    def test_c1027_bloqueo_tambien_juega_totem(self):
        g, helsing = montar(1027003)
        totem = poner(g, P0, TOTEM_1, Zone.CEMENTERIO)
        g.disparar_evento_lote("bloqueo", [helsing])
        responder_dracula(g, opcion="cementerio", elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_c1027_sin_totem_no_juega(self):
        g, helsing = montar(1027004)
        aliado = poner(g, P0, 1152, Zone.MANO)
        disparar_etb(g, helsing)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1027_salida_bota_por_totems_en_juego_y_destierro(self):
        g, helsing = montar(1027005)
        poner(g, P0, TOTEM_1, Zone.LINEA_APOYO)
        poner(g, P0, TOTEM_2, Zone.LINEA_APOYO)
        poner(g, P0, TOTEM_EXILIO, Zone.DESTIERRO)
        relleno_dracula(g, P1, Zone.CASTILLO, 8)
        E.desterrar(g, P1, carta=helsing.uid, a="rival")
        responder_dracula(g)
        self.assertIs(helsing.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c1027_salida_sin_totems_no_bota(self):
        g, helsing = montar(1027006)
        relleno_dracula(g, P1, Zone.CASTILLO, 8)
        E.desterrar(g, P1, carta=helsing.uid, a="rival")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 8)

    def test_c1027_no_puede_perder_su_habilidad(self):
        g, helsing = montar(1027007)
        self.assertEqual(
            E.perder_habilidad(g, P1, carta=helsing.uid), [])
        self.assertFalse(C.silenciada(g, helsing))

    def test_c1027_no_puede_ser_destruido(self):
        g, helsing = montar(1027008)
        self.assertEqual(
            E.destruir(g, P1, carta=helsing.uid, a="todos"), [])
        self.assertIs(helsing.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
