"""Lote 64 de la edicion Dracula: #1006 y #1025 VLAD EL EMPALADOR.

Clausulas:
1. Al entrar o atacar, muestra del tope del Castillo hasta un Aliado de coste 1
   y lo juega sin pagar su coste.
2. Una vez por turno, solo en tu turno, cuando este u otro de tus Aliados salga
   del juego, puedes Barajar hasta una carta de coste 3 o menos en juego
   (propia o rival). El oponente Bota tres cartas aunque no se baraje ninguna.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
VLAD = 1006
VLAD_REIMPRESION = 1025
ALIADO_1 = 1050         # Lobos de los Carpatos, coste 1
ALIADO_2 = 1152         # Duque Godofredo, coste 2
TOTEM_1 = 1048          # Abadia de Carfax, coste 1


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def entra(g, numero):
    carta = colocar_dracula(g, P0, numero, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(carta)
    return carta


def resolver_opcionales(g, elegir_barajar=()):
    declaracion = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(tuple(declaracion.candidatos)))
    if g.elecciones:
        g.aplicar(Action.elegir_cartas(tuple(elegir_barajar)))
    responder_dracula(g)


class VladEmpalador1006(PlantillaDracula):
    def test_c1006_entrada_del_catalogo(self):
        e = self.assert_entrada(VLAD, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "salida_aliado"])
        salida = e["programa"][2]
        self.assertEqual(salida["cuando"],
                         {"jugador": "propio", "tipos": ["aliado"]})
        self.assertEqual(salida["condiciones"], [{"tipo": "turno_propio"}])
        self.assertTrue(salida["una_vez_por_turno"])
        self.assertTrue(salida["opcional"])
        (ranura,) = salida["objetivos_declaracion"]
        self.assertEqual((ranura["zonas"],ranura["de"],ranura["filtro"]),
                         (["en_juego"],"cualquiera","coste_3_o_menos"))
        self.assertEqual((ranura["minimo"],ranura["n"]), (0,1))
        self.assertEqual(salida["pasos"][0],
                         {"v":"barajar","params":{"carta":{"ref":ranura["clave"]}}})
        self.assertEqual(salida["pasos"][1]["params"],
                         {"n": 3, "a": "rival"})

    def test_c1006_etb_muestra_y_juega_aliado_coste_1(self):
        g = partida_dracula(1006001)
        vlad = entra(g, VLAD)
        aliado = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        g._registrar_y_disparar_etb(vlad)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e for e in eventos_dracula(g, "coste_pagado")
             if e.datos.get("carta") == aliado.uid], [])

    def test_c1006_ataque_muestra_y_juega_aliado_coste_1(self):
        g = partida_dracula(1006002)
        vlad = colocar_dracula(g, P0, VLAD, Zone.LINEA_ATAQUE)
        g.registrar_habilidades_de(vlad)
        aliado = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        g.disparar_evento_lote("ataque", [vlad])
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1006_salida_bota_tres_aunque_no_baraje(self):
        g = partida_dracula(1006003)
        entra(g, VLAD)
        aliado = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P0, carta=aliado.uid, a="propio")
        resolver_opcionales(g, elegir_barajar=())
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)
        elegidos = [e for e in eventos_dracula(g, "barajar_en_juego_elegido")]
        if elegidos:      # si el barajar opcional se resolvio, fue con cero
            self.assertEqual(elegidos[-1].datos.get("barajadas"), [])

    def test_c1006_salida_baraja_una_carta_de_coste_3_o_menos(self):
        g = partida_dracula(1006004)
        entra(g, VLAD)
        aliado = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        objetivo = poner(g, P1, TOTEM_1, Zone.LINEA_APOYO)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P0, carta=aliado.uid, a="propio")
        resolver_opcionales(g, elegir_barajar=[objetivo.uid])
        decl = [e for e in eventos_dracula(g,"objetivos_declarados")
                if e.datos.get("clave")=="salida_aliado:vlad_empalador_baraja_y_bota"]
        self.assertTrue(decl)
        self.assertEqual([x["uid"] for x in decl[-1].datos["objetivos"]], [objetivo.uid])
        movimientos=[e for e in eventos_dracula(g,"mover")
                     if e.datos.get("carta")==objetivo.uid
                     and e.datos.get("a")==Zone.CASTILLO.value]
        self.assertTrue(movimientos)
        self.assertEqual(movimientos[-1].datos.get("dueno"), P1)
        self.assertEqual(objetivo.owner, P1)
        # Puede ser Botada tras barajarse: no exigir que siga en Castillo.
        self.assertIn(objetivo.zona, (Zone.CASTILLO, Zone.CEMENTERIO))

    def test_vlad_declina_disparada_entera_segun_contrato_existente(self):
        for numero in (VLAD, VLAD_REIMPRESION):
            with self.subTest(numero=numero):
                g=partida_dracula(1006012+numero)
                entra(g,numero)
                aliado=poner(g,P0,ALIADO_2,Zone.LINEA_DEFENSA)
                relleno_dracula(g,P1,Zone.CASTILLO,10)
                E.destruir(g,P0,carta=aliado.uid,a="propio")
                self.assertTrue(g.elecciones)
                g.aplicar(Action.elegir_cartas(()))
                responder_dracula(g)
                self.assertEqual(len(g.state.jugadores[P1].castillo),10)

    def test_c1006_una_vez_por_turno(self):
        g = partida_dracula(1006005)
        entra(g, VLAD)
        uno = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        dos = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P0, carta=uno.uid, a="propio")
        resolver_opcionales(g, elegir_barajar=())
        E.destruir(g, P0, carta=dos.uid, a="propio")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)

    def test_c1006_solo_dispara_en_tu_turno(self):
        g = partida_dracula(1006006)
        entra(g, VLAD)
        aliado = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        E.destruir(g, P0, carta=aliado.uid, a="propio")
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)

    def test_c1006_su_propia_salida_dispara(self):
        g = partida_dracula(1006007)
        vlad = entra(g, VLAD)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P0, carta=vlad.uid, a="propio")
        resolver_opcionales(g, elegir_barajar=())
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)
        self.assertTrue(eventos_dracula(g, "salida_aliado_dispara"))


class VladEmpalador1025(PlantillaDracula):
    def test_c1025_entrada_del_catalogo(self):
        e = self.assert_entrada(VLAD_REIMPRESION, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque", "salida_aliado"])

    def test_c1025_etb_juega_aliado_coste_1(self):
        g = partida_dracula(1025001)
        vlad = entra(g, VLAD_REIMPRESION)
        aliado = poner(g, P0, ALIADO_1, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        g._registrar_y_disparar_etb(vlad)
        responder_dracula(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c1025_salida_bota_tres(self):
        g = partida_dracula(1025002)
        entra(g, VLAD_REIMPRESION)
        aliado = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        E.destruir(g, P0, carta=aliado.uid, a="propio")
        resolver_opcionales(g, elegir_barajar=())
        self.assertEqual(len(g.state.jugadores[P1].castillo), 7)


if __name__ == "__main__":
    unittest.main()
