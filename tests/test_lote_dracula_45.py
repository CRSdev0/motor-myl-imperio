"""Lote 44 de la edicion Dracula: bloqueo de Imbloqueables y ataque forzado.

* #1240 ESPADA CEREMONIAL - Oro: ETB baraja hasta dos del Cementerio y roba
  una; si no tienes Oros en tu Reserva (sin contar la propia carta), tus
  Aliados pueden bloquear Aliados Imbloqueables y ganan 1 de Fuerza al bloquear.
* #1067 ELIJAH - Indestructible; jugable al comienzo del Bloqueo; ETB opcional
  roba una y un Aliado gana 2 de Fuerza por el turno; puede bloquear Aliados
  Imbloqueables; el oponente debe atacar cada turno si puede.
* #1060 SANZIANA - Indestructible; ETB roba una y baraja hasta una de la mano;
  los Aliados oponentes pierden 1 de Fuerza y deben atacar si pueden.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
ESPADA = 1240
ELIJAH = 1067
SANZIANA = 1060
IMBLOQUEABLE = 1183      # Zhong Kui, coste 2 / Fuerza 3
ALIADO2 = 1152           # Duque Godofredo, coste 2 / Fuerza 2
ORO = 1129


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def declarar_ataque(g, atacante, defensor_es=P0):
    g.state.turno_de = g.state.activo = 1 - defensor_es
    g.state.inactivo = defensor_es
    g.state.tp = TP.DECLARAR_ATAQUE
    atacante.turno_entrada_juego = 0
    g._declarar_ataque([atacante.uid])
    g.auto_avanzar()


def bloqueos(g, jugador, atacante):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "DECLARAR_BLOQUEO" and a.pares]


class EspadaCeremonial1240(PlantillaDracula):
    def test_c1240_entrada_del_catalogo(self):
        e = self.assert_entrada(ESPADA, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])
        claves = [c["clave"] for c in e["continuas"]]
        self.assertEqual(claves,
                         ["cont:espada_ceremonial_bloquea_imbloqueables",
                          "cont:espada_ceremonial_fuerza_al_bloquear"])
        self.assertTrue(all(
            c["condiciones"][0]["excluir_fuente"] for c in e["continuas"]))

    def test_c1240_etb_baraja_dos_y_roba_una(self):
        g = partida_dracula(1240001)
        cem = relleno_dracula(g, P0, Zone.CEMENTERIO, 3)
        con_castillo(g, P0, 3)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        g._registrar_y_disparar_etb(espada)
        g.aplicar(Action.elegir_cartas((cem[0].uid, cem[1].uid)))
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1240_etb_puede_barajar_cero(self):
        g = partida_dracula(1240002)
        relleno_dracula(g, P0, Zone.CEMENTERIO, 3)
        con_castillo(g, P0, 3)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        g._registrar_y_disparar_etb(espada)
        g.aplicar(Action.elegir_cartas(()))
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)

    def test_c1240_aura_activa_sin_otros_oros(self):
        g = partida_dracula(1240003)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        aliado = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertTrue(C.puede_bloquear_imbloqueables(g, aliado))

    def test_c1240_aura_inactiva_con_otro_oro(self):
        g = partida_dracula(1240004)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        aliado = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        poner(g, P0, ORO, Zone.RESERVA_ORO)
        self.assertFalse(C.puede_bloquear_imbloqueables(g, aliado))

    def test_c1240_gana_uno_al_bloquear(self):
        g = partida_dracula(1240005)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        aliado = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 2)
        g.bloqueos[aliado.uid] = 999
        self.assertEqual(g.fuerza_efectiva(aliado), 3)

    def test_c1240_bloquea_aliado_imbloqueable(self):
        g = partida_dracula(1240006)
        espada = colocar_dracula(g, P0, ESPADA, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(espada)
        atacante = poner(g, P1, IMBLOQUEABLE, Zone.LINEA_DEFENSA)
        bloqueador = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        declarar_ataque(g, atacante)
        acciones = bloqueos(g, P0, atacante)
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertEqual(g.bloqueador_de(atacante.uid), bloqueador.uid)

    def test_c1240_sin_aura_no_bloquea_imbloqueable(self):
        g = partida_dracula(1240007)
        atacante = poner(g, P1, IMBLOQUEABLE, Zone.LINEA_DEFENSA)
        poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        declarar_ataque(g, atacante)
        self.assertFalse(bloqueos(g, P0, atacante))


class Elijah1067(PlantillaDracula):
    def test_c1067_entrada_del_catalogo(self):
        e = self.assert_entrada(ELIJAH, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["bloqueo_defensor"])
        self.assertEqual([c["clave"] for c in e["continuas"]],
                         ["cont:elijah_bloquea_imbloqueables"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "saltar_batalla")
        self.assertTrue(def_de_dracula(ELIJAH).texto_flags
                        & KW_INDESTRUCTIBLE)

    def test_c1067_se_juega_al_comienzo_del_bloqueo(self):
        g = partida_dracula(1067001)
        atacante = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.MANO)
        g.state.oro_de_prueba(P0)
        declarar_ataque(g, atacante)
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        self.assertEqual(g.state.ventana_fase_jugador, P0)
        ofertas = [a for a in g.acciones_legales(P0) if a.uid == elijah.uid]
        self.assertTrue(ofertas)
        g.aplicar(ofertas[0])
        responder_dracula(g)
        self.assertIs(elijah.zona, Zone.LINEA_DEFENSA)

    def test_c1067_fuera_de_la_ventana_no_se_ofrece(self):
        g = partida_dracula(1067002)
        atacante = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.MANO)
        g.state.oro_de_prueba(P0)
        declarar_ataque(g, atacante)
        g.state.ventana_fase = None
        g.state.tp = TP.DECLARAR_BLOQUEO
        self.assertFalse([a for a in g.acciones_legales(P0)
                          if a.uid == elijah.uid])

    def test_c1067_etb_roba_y_da_dos_de_fuerza(self):
        g = partida_dracula(1067003)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(elijah)
        aliado = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        con_castillo(g, P0, 3)
        g._registrar_y_disparar_etb(elijah)
        responder_dracula(g, elegir=[aliado.uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(g.fuerza_efectiva(aliado), 4)

    def test_c1067_etb_es_opcional(self):
        g = partida_dracula(1067004)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(elijah)
        aliado = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        con_castillo(g, P0, 3)
        g._registrar_y_disparar_etb(elijah)
        responder_dracula(g, aceptar=False)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(g.fuerza_efectiva(aliado), 2)

    def test_c1067_bloquea_imbloqueable(self):
        g = partida_dracula(1067005)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(elijah)
        otro = poner(g, P0, ALIADO2, Zone.LINEA_DEFENSA)
        atacante = poner(g, P1, IMBLOQUEABLE, Zone.LINEA_DEFENSA)
        declarar_ataque(g, atacante)
        self.assertTrue(C.puede_bloquear_imbloqueables(g, elijah))
        self.assertFalse(C.puede_bloquear_imbloqueables(g, otro))
        acciones = bloqueos(g, P0, atacante)
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        self.assertEqual(g.bloqueador_de(atacante.uid), elijah.uid)

    def test_c1067_oponente_debe_atacar(self):
        g = partida_dracula(1067006)
        elijah = colocar_dracula(g, P0, ELIJAH, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(elijah)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        rival.turno_entrada_juego = 0
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertEqual(g.atacantes_obligados(P1), [])
        self.assertTrue(g.debe_iniciar_batalla(P1))

    def test_c1067_sin_elijah_no_obliga(self):
        g = partida_dracula(1067007)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        rival.turno_entrada_juego = 0
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertEqual(g.atacantes_obligados(P1), [])


class Sanziana1060(PlantillaDracula):
    def test_c1060_entrada_del_catalogo(self):
        e = self.assert_entrada(SANZIANA, completo_carta=True)
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual([ef["tipo"] for ef in cont["efectos"]],
                         ["fuerza", "debe_atacar"])
        self.assertTrue(def_de_dracula(SANZIANA).texto_flags
                        & KW_INDESTRUCTIBLE)

    def test_c1060_etb_roba_y_baraja_cero(self):
        g = partida_dracula(1060001)
        con_castillo(g, P0, 4)
        sanziana = colocar_dracula(g, P0, SANZIANA, Zone.MANO)
        jugar_dracula(g, sanziana)
        responder_dracula(g, opcion="0")
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 3)

    def test_c1060_etb_roba_y_baraja_una(self):
        g = partida_dracula(1060002)
        con_castillo(g, P0, 4)
        sanziana = colocar_dracula(g, P0, SANZIANA, Zone.MANO)
        jugar_dracula(g, sanziana)
        responder_dracula(g, opcion="1")
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1060_aliados_oponentes_pierden_uno(self):
        g = partida_dracula(1060003)
        sanziana = colocar_dracula(g, P0, SANZIANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sanziana)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 1)

    def test_c1060_aliados_oponentes_deben_atacar(self):
        g = partida_dracula(1060004)
        sanziana = colocar_dracula(g, P0, SANZIANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(sanziana)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        rival.turno_entrada_juego = 0
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertTrue(C.obliga_atacar(g, rival))
        self.assertIn(rival, g.atacantes_obligados(P1))

    def test_c1060_sin_sanziana_no_obliga(self):
        g = partida_dracula(1060005)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        rival.turno_entrada_juego = 0
        g.state.turno_de = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertEqual(g.atacantes_obligados(P1), [])


if __name__ == "__main__":
    unittest.main()
