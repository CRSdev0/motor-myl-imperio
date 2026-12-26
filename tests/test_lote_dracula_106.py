"""Lote 106 de la edicion Dracula: #1004 y #1023 ANGEL JEREMIEL.

Clausulas (texto identico en las dos cartas):
1. Cuando entra, el oponente elige dos cartas de su Mano; se convierten en
   Totem sin habilidad y entran bajo tu control (Linea de Apoyo, AMB-214).
2. Una vez por turno, destruye un Totem que controles para ganar el control de
   una carta oponente de coste impreso igual o menor (efecto + `hecho_previo`,
   AMB-215).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, entrada_de_dracula,
    eventos_dracula, jugar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import EXP_PERMANENTE, conversion_de  # noqa: E402

P0, P1 = 0, 1
JER = 1004
JER_R = 1023
TOTEM = 1105          # Totem coste 2
ALIADO_2 = 1152       # Aliado coste 2
ALIADO_3 = 1009       # Aliado coste 3
SANZIANA = 1060       # Aliado coste 1 con ETB Roba una
SABUESO = 1014        # otra carta para la Mano rival


def montar(seed, numero=JER):
    g = partida_dracula(seed)
    jer = colocar_dracula(g, P0, numero, Zone.MANO)
    g.registrar_habilidades_de(jer)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, jer


def jugar_jeremiel(g, jer, mano_rival, elegir=()):
    for c in mano_rival:
        colocar_dracula(g, P1, c, Zone.MANO)
    jugar_dracula(g, jer)
    if elegir:
        responder_dracula(g, elegir=list(elegir))
    else:
        responder_dracula(g)


def montar_control(seed, numero=JER, rival_num=ALIADO_2,
                   rival_zona=Zone.LINEA_DEFENSA):
    g = partida_dracula(seed)
    jer = colocar_dracula(g, P0, numero, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(jer)
    totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(totem)
    rival = colocar_dracula(g, P1, rival_num, rival_zona)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, jer, totem, rival


class Jeremiel1004(PlantillaDracula):
    def test_c1004_entrada_del_catalogo(self):
        e = self.assert_entrada(JER, completo_carta=True)
        (etb,) = e["programa"]
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "poner_en_juego")
        params = paso["params"]
        self.assertEqual((params["n"], params["desde"]),
                         (2, "mano_rival"))
        self.assertEqual(params["quien_elige"], "rival")
        self.assertEqual(params["destinatario"], "controlador")
        self.assertEqual(params["conversion"],
                         {"a": "totem", "sin_habilidad": True,
                          "entrada_como": "convertido"})
        (act,) = e["activadas"]
        self.assertIs(act["una_vez_por_turno"], True)
        totem, rival = act["objetivos_declaracion"]
        self.assertEqual((totem["de"], totem["filtro"]),
                         ("propio", "totem"))
        self.assertEqual(rival["coste_no_mayor_que"], "totem")
        self.assertEqual(act["programa"][0]["v"], "destruir")
        self.assertEqual(
            act["programa"][1]["condicion"]["tipo"], "hecho_previo")

    def test_c1004_etb_dos_cartas_bajo_tu_control(self):
        g, jer = montar(1061001)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        b = colocar_dracula(g, P1, SABUESO, Zone.MANO)
        c = colocar_dracula(g, P1, ALIADO_2, Zone.MANO)
        jugar_jeremiel(g, jer, [], elegir=[a.uid, b.uid])
        for elegida in (a, b):
            self.assertIs(elegida.zona, Zone.LINEA_APOYO)
            self.assertEqual((elegida.owner, elegida.controller), (P1, P0))
            self.assertIs(g.state.tipo_efectivo(elegida), CardType.TOTEM)
            conv = conversion_de(elegida)
            self.assertIsNotNone(conv)
            self.assertEqual(conv.expiracion, EXP_PERMANENTE)
            self.assertTrue(C.silenciada(g, elegida))
        self.assertIs(c.zona, Zone.MANO)

    def test_c1004_etb_eleccion_privada_del_rival(self):
        g, jer = montar(1061002)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        b = colocar_dracula(g, P1, SABUESO, Zone.MANO)
        c = colocar_dracula(g, P1, ALIADO_2, Zone.MANO)
        jugar_dracula(g, jer)
        (eleccion,) = g.elecciones
        self.assertEqual(eleccion.jugador, P1)
        self.assertTrue(eleccion.privada)
        self.assertFalse(eventos_dracula(g, "mostrar_carta"))
        responder_dracula(g, elegir=[a.uid, b.uid])

    def test_c1004_etb_con_una_sola_carta(self):
        g, jer = montar(1061003)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        jugar_jeremiel(g, jer, [])
        self.assertIs(a.zona, Zone.LINEA_APOYO)
        self.assertEqual(a.controller, P0)

    def test_c1004_etb_sin_cartas(self):
        g, jer = montar(1061004)
        jugar_jeremiel(g, jer, [])
        self.assertEqual(g.state.jugadores[P1].mano, [])
        self.assertEqual(g.state.jugadores[P0].linea_apoyo, [])

    def test_c1004_etb_no_dispara_el_etb_impreso(self):
        g, jer = montar(1061005)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        b = colocar_dracula(g, P1, SABUESO, Zone.MANO)
        jugar_jeremiel(g, jer, [], elegir=[a.uid, b.uid])
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertFalse([
            ev for ev in eventos_dracula(g, "etb_dispara")
            if ev.datos.get("carta") == a.uid])

    def test_c1004_activada_destruye_totem_y_gana_control(self):
        g, jer, totem, rival = montar_control(1061006)
        activar_dracula(g, jer, elegir=[totem.uid, rival.uid])
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertEqual((rival.controller, rival.zona),
                         (P0, Zone.LINEA_DEFENSA))
        self.assertTrue(eventos_dracula(g, "control_cambiado"))

    def test_c1004_activada_no_se_ofrece_sin_totem(self):
        g = partida_dracula(1061007)
        jer = colocar_dracula(g, P0, JER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(jer)
        colocar_dracula(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, jer), [])

    def test_c1004_activada_no_se_ofrece_sin_carta_de_coste_menor(self):
        g = partida_dracula(1061008)
        jer = colocar_dracula(g, P0, JER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(jer)
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)  # coste 2
        colocar_dracula(g, P1, ALIADO_3, Zone.LINEA_DEFENSA)  # coste 3
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, jer), [])

    def test_c1004_activada_una_vez_por_turno(self):
        g, jer, totem, rival = montar_control(1061009)
        activar_dracula(g, jer, elegir=[totem.uid, rival.uid])
        self.assertEqual(activaciones_dracula(g, jer), [])
        colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        colocar_dracula(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(activaciones_dracula(g, jer))

    def test_c1004_activada_control_permanente(self):
        g, jer, totem, rival = montar_control(1061010)
        activar_dracula(g, jer, elegir=[totem.uid, rival.uid])
        g.state.turno += 1
        self.assertEqual(rival.controller, P0)

    def test_c1004_activada_objetivo_en_ataque_va_a_defensa(self):
        g, jer, totem, rival = montar_control(
            1061011, rival_zona=Zone.LINEA_ATAQUE)
        activar_dracula(g, jer, elegir=[totem.uid, rival.uid])
        self.assertEqual((rival.controller, rival.zona),
                         (P0, Zone.LINEA_DEFENSA))

    def test_c1004_totem_convertido_va_al_cementerio_de_su_dueno(self):
        g, jer = montar(1061012)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        b = colocar_dracula(g, P1, SABUESO, Zone.MANO)
        jugar_jeremiel(g, jer, [], elegir=[a.uid, b.uid])
        rival = colocar_dracula(g, P1, SANZIANA, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        activar_dracula(g, jer, elegir=[a.uid, rival.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIn(a, g.state.jugadores[P1].cementerio)

    def test_c1004_si_el_totem_no_se_puede_destruir_no_hay_control(self):
        g, jer, totem, rival = montar_control(1061013)
        g.modo_ventana_respuesta = "siempre"
        E.conceder_keyword(g, P0, keyword="indestructible",
                           carta=totem.uid, duracion="turno")
        self.assertEqual(activaciones_dracula(g, jer), [])
        self.assertEqual(g.elecciones, [])
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertEqual(rival.controller, P1)

    def test_c1004_en_respuesta_el_totem_ya_se_destruyo_como_coste(self):
        g, jer, totem, rival = montar_control(1061014)
        g.modo_ventana_respuesta = "siempre"
        acc = [a for a in activaciones_dracula(g, jer) if a.objetivo is None]
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertEqual(rival.controller, P1)
        # Dar protección a esa carta después del coste no repone el Tótem.
        E.conceder_keyword(g, P0, keyword="indestructible",
                           carta=totem.uid, duracion="turno")
        responder_dracula(g)
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertEqual(rival.controller, P0)



class Jeremiel1023(PlantillaDracula):
    def test_c1023_entrada_del_catalogo(self):
        e = self.assert_entrada(JER_R, completo_carta=True)
        base = entrada_de_dracula(JER)
        self.assertEqual(e["texto"], base["texto"])
        self.assertEqual(e["programa"], base["programa"])
        self.assertEqual(e["activadas"], base["activadas"])

    def test_c1023_etb_dos_cartas_bajo_tu_control(self):
        g, jer = montar(1062001, JER_R)
        a = colocar_dracula(g, P1, SANZIANA, Zone.MANO)
        b = colocar_dracula(g, P1, SABUESO, Zone.MANO)
        jugar_jeremiel(g, jer, [], elegir=[a.uid, b.uid])
        self.assertIs(a.zona, Zone.LINEA_APOYO)
        self.assertEqual(a.controller, P0)

    def test_c1023_activada_gana_control(self):
        g, jer, totem, rival = montar_control(1062002, JER_R)
        activar_dracula(g, jer, elegir=[totem.uid, rival.uid])
        self.assertIs(totem.zona, Zone.CEMENTERIO)
        self.assertEqual(rival.controller, P0)


if __name__ == "__main__":
    unittest.main()
