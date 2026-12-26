"""Lote 69 de la edicion Dracula: #1235 CRANEOS VIVOS.

Clausulas:
1. Al entrar, un jugador muestra del tope de su Castillo hasta dos cartas de
   distinto tipo y las Destierra.
2. Puede pagarse y convertirse en un Oro sin habilidad para que el oponente
   Bote tantas cartas como tipos distintos haya en los Destierros.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, eventos_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
CRANEOS = 1235
ALIADO = 1152
TOTEM = 1048
ARMA = 1013


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def entra(g, seed):
    g = partida_dracula(seed)
    craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(craneos)
    return g, craneos


class CraneosVivos1235(PlantillaDracula):
    def test_c1235_entrada_del_catalogo(self):
        e = self.assert_entrada(CRANEOS, completo_carta=True)
        (etb,) = e["programa"]
        elegir = etb["pasos"][0]
        self.assertEqual(elegir["op"], "elegir_entre")
        opciones = elegir["opciones"]
        self.assertEqual([o["clave"] for o in opciones], ["propio", "rival"])
        for opcion in opciones:
            mostrar = opcion["pasos"][0]["params"]
            self.assertEqual(mostrar["requisitos"][0]["distinto"], "tipo")
            self.assertEqual(mostrar["requisitos"][0]["n"], 2)
            self.assertEqual(mostrar["destino"], "destierro")
        (act,) = e["activadas"]
        self.assertEqual(act["coste"]["tipo"], "compuesto")
        self.assertEqual(act["coste"]["acciones"], [
            {"tipo": "accion", "accion": "pagar", "fuente": True},
            {"tipo": "accion", "accion": "convertir_oro_sin_habilidad", "fuente": True},
        ])
        self.assertEqual([p["v"] for p in act["programa"]], ["botar"])
        botar = act["programa"][0]["params"]
        self.assertEqual(botar["a"], "rival")
        self.assertEqual(botar["n"]["tipo"], "conteo_distintos")
        self.assertEqual(botar["n"]["por"], "tipo")
        self.assertEqual(botar["n"]["zona"], "destierro")
        self.assertEqual(botar["n"]["a"], "ambos")

    def test_c1235_etb_propio_destierra_dos_tipos(self):
        g, craneos = entra(partida_dracula(1235001), 1235001)
        aliado = poner(g, P0, ALIADO, Zone.CASTILLO)
        totem = poner(g, P0, TOTEM, Zone.CASTILLO)
        arma = poner(g, P0, ARMA, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 4)
        g._registrar_y_disparar_etb(craneos)
        responder_dracula(g, opcion="propio")
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.DESTIERRO)
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)

    def test_c1235_etb_rival_destierra_en_el_destierro_rival(self):
        g = partida_dracula(1235002)
        craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(craneos)
        aliado = poner(g, P1, ALIADO, Zone.CASTILLO)
        totem = poner(g, P1, TOTEM, Zone.CASTILLO)
        g._registrar_y_disparar_etb(craneos)
        responder_dracula(g, opcion="rival")
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)

    def test_c1235_etb_un_solo_tipo_destierra_una(self):
        g = partida_dracula(1235003)
        craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(craneos)
        uno = poner(g, P0, ALIADO, Zone.CASTILLO)
        dos = poner(g, P0, 1050, Zone.CASTILLO)
        g._registrar_y_disparar_etb(craneos)
        responder_dracula(g, opcion="propio")
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(dos.zona, Zone.CASTILLO)

    def test_c1235_activada_paga_convierte_y_bota_por_tipos(self):
        g = partida_dracula(1235004)
        craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(craneos)
        poner(g, P0, ALIADO, Zone.DESTIERRO)
        poner(g, P0, TOTEM, Zone.DESTIERRO)
        poner(g, P1, ARMA, Zone.DESTIERRO)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        self.assertTrue([a for a in activaciones_dracula(g, craneos)])
        activar_dracula(g, craneos)
        self.assertIs(craneos.zona, Zone.ORO_PAGADO)
        self.assertTrue(C.silenciada(g, craneos))
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)

    def test_c1235_activada_sin_tipos_en_destierros_no_bota(self):
        g = partida_dracula(1235005)
        craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(craneos)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        activar_dracula(g, craneos)
        self.assertIs(craneos.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)

    def test_c1235_distinto_tipo_no_repite_tipo(self):
        g = partida_dracula(1235006)
        craneos = colocar_dracula(g, P0, CRANEOS, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(craneos)
        uno = poner(g, P0, ALIADO, Zone.CASTILLO)
        dos = poner(g, P0, 1050, Zone.CASTILLO)     # otro Aliado
        totem = poner(g, P0, TOTEM, Zone.CASTILLO)
        g._registrar_y_disparar_etb(craneos)
        responder_dracula(g, opcion="propio")
        self.assertIs(uno.zona, Zone.DESTIERRO)
        self.assertIs(totem.zona, Zone.DESTIERRO)
        self.assertIs(dos.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main()
