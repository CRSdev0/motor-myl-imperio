"""Lote 8 de la edicion Dracula.

* #1053 HUSAR CAZADOR — al entrar o atacar cada jugador Descarta una; una vez
  por turno juega un Arma propia del Cementerio pagando su coste; puede portar
  un Arma adicional.
* #1200 CARMILLA — Exhumar; ETB opcional que Destruye una carta de coste 3 o
  menos y Roba; activada que nombra una carta no Oro y Destierra una copia de
  la mano o Castillo oponente.
* #1216 IANTHE — activada que mira tres del tope, pone una en la mano y ordena
  el resto; Aliados oponentes -2 y sin Indestructible/Indesterrable; no puede
  ser Barajada ni convertida.
* #1204 HATCHET — Exhumar; portador +2 y no puede ser Barajado ni cambiar de
  controlador; una vez por turno silencia un Oro y hasta una carta oponente
  hasta tu proximo turno y Roba dos.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
ALIADO3 = 1149         # coste 3
ORO = 1129
ARMA = 1082
TALISMAN = 1164
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class HusarCazador1053(PlantillaDracula):
    def test_c1053_entrada_del_catalogo(self):
        e = self.assert_entrada(1053, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque"])
        (act,) = e["activadas"]
        self.assertEqual(act["programa"][0]["v"], "jugar")
        (captura,) = act["objetivos_declaracion"]
        self.assertEqual((captura["zonas"], captura["de"], captura["filtro"]),
                         (["cementerio"], "propio", "arma"))
        self.assertEqual(act["programa"][0]["params"], {
            "carta": {"ref": captura["clave"]}, "sin_coste": False})
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "capacidad_armas", "n": 2}])

    def test_c1053_etb_cada_jugador_descarta_una(self):
        g = partida_dracula(105301)
        poner(g, P0, RELLENO, Zone.MANO)
        poner(g, P1, RELLENO, Zone.MANO)
        c = colocar_dracula(g, P0, 1053, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[1].mano), 0)

    def test_c1053_al_atacar_cada_jugador_descarta_una(self):
        g = partida_dracula(105302)
        c = colocar_dracula(g, P0, 1053, Zone.LINEA_DEFENSA)
        poner(g, P0, RELLENO, Zone.MANO)
        poner(g, P1, RELLENO, Zone.MANO)
        c.turno_entrada_juego = g.state.turno - 1
        g.registrar_habilidades_de(c)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([c.uid])
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)
        self.assertEqual(len(g.state.jugadores[1].mano), 0)

    def test_c1053_puede_portar_un_arma_adicional(self):
        g = partida_dracula(105303)
        c = colocar_dracula(g, P0, 1053, Zone.LINEA_DEFENSA)
        self.assertEqual(g.capacidad_armas(c), 2)

    def test_c1053_juega_un_arma_del_cementerio_pagando_su_coste(self):
        g = partida_dracula(105304)
        c = colocar_dracula(g, P0, 1053, Zone.LINEA_DEFENSA)
        arma = poner(g, P0, ARMA, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        activar_dracula(g, c, 0, arma.uid, c.uid)
        self.assertFalse(any(e.tipo.startswith("buscar_") for e in g.log.events))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, c.armas)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)


class Carmilla1200(PlantillaDracula):
    def test_c1200_entrada_del_catalogo(self):
        e = self.assert_entrada(1200, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["objetivos_declaracion"][0]["filtro"],
                         "coste_3_o_menos")
        (act,) = e["activadas"]
        self.assertEqual(act["programa"][0]["v"], "nombrar")
        self.assertEqual(act["programa"][0]["params"]["excluir_tipo"], "Oro")

    def test_c1200_etb_destruye_coste_3_y_roba(self):
        g = partida_dracula(120001)
        con_castillo(g, P0, 4, excluir=(1200,))
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        c = colocar_dracula(g, P0, 1200, Zone.MANO)
        jugar_dracula(g, c)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c1200_la_activada_no_permite_nombrar_oros(self):
        g = partida_dracula(120002)
        c = colocar_dracula(g, P0, 1200, Zone.LINEA_DEFENSA)
        activaciones = activaciones_dracula(g, c)
        self.assertTrue(activaciones)
        g.aplicar(activaciones[0])
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "opcion")
        nombres_oro = {
            d.nombre for d in g.db.all() if d.tipo.value == "Oro"
        }
        self.assertFalse(set(e.opciones) & nombres_oro)


class Ianthe1216(PlantillaDracula):
    def test_c1216_entrada_del_catalogo(self):
        e = self.assert_entrada(1216, completo_carta=True)
        (act,) = e["activadas"]
        self.assertEqual(act["programa"][0]["params"]["n"], 3)
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["ser_barajado", "ser_convertido"])

    def test_c1216_mira_tres_y_pone_una_en_la_mano(self):
        g = partida_dracula(121601)
        c = colocar_dracula(g, P0, 1216, Zone.LINEA_DEFENSA)
        castillo = con_castillo(g, P0, 3, excluir=(1216,))
        activar_dracula(g, c, 0, castillo[0].uid)
        self.assertIs(castillo[0].zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1216_oponentes_menos2_y_sin_keywords(self):
        g = partida_dracula(121602)
        colocar_dracula(g, P0, 1216, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        victima.texto_flags |= KW_INDESTRUCTIBLE | KW_INDESTERRABLE
        base = g.db.get(victima.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(victima), base - 2)
        kw = C.keywords_con_auras(g, victima, registrar=False)
        self.assertFalse(kw & KW_INDESTRUCTIBLE)
        self.assertFalse(kw & KW_INDESTERRABLE)

    def test_c1216_no_puede_ser_barajada_ni_convertida(self):
        g = partida_dracula(121603)
        c = colocar_dracula(g, P0, 1216, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(g, c, "ser_barajado"))
        self.assertTrue(C.prohibido_por_verbo(g, c, "ser_convertido"))


class Hatchet1204(PlantillaDracula):
    def test_c1204_entrada_del_catalogo(self):
        e = self.assert_entrada(1204, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"],
                         [{"tipo": "fuerza", "valor": 2}])
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["ser_barajado", "cambiar_control"])

    def test_c1204_portador_gana_2_y_no_cambia_de_control(self):
        g = partida_dracula(120401)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1204, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertEqual(
            g.fuerza_efectiva(portador),
            g.db.get(portador.def_id).fuerza + 2)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))
        self.assertTrue(C.prohibido_por_verbo(g, portador, "cambiar_control"))

    def test_c1204_el_portador_no_puede_ser_barajado(self):
        g = partida_dracula(120403)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1204, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))

    def test_c1204_activada_silencia_oro_y_carta_y_roba_dos(self):
        g = partida_dracula(120402)
        con_castillo(g, P0, 4, excluir=(1204,))
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1204, Zone.MANO)
        jugar_dracula(g, arma, portador.uid)
        responder_dracula(g)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        victima = colocar_dracula(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, arma, 0, oro.uid, victima.uid)
        self.assertTrue(C.silenciada(g, oro))
        self.assertTrue(C.silenciada(g, victima))
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


if __name__ == "__main__":
    unittest.main()
