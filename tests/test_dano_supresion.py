"""F4 oleada 3 / D.DANO 1C: supresión del daño RECIBIDO.

Contrato (EDE-003, EIM-001):

* `Game.dano_recibido(jugador, cantidad, via)` es el punto único. Devuelve 0 si
  una restricción de jugador `recibir_dano` (#109) o una supresión con duración
  cubre la vía; si no, la cantidad.
* Duraciones: `fin_turno` (paso c, #218), `inicio_turno_propio` (paso 1 de la
  Agrupación, #149) y `turno_ordinal` (dos turnos globales, #297).
* Vías: `combate`, `directo` (Botar de un efecto) y `todo`. El Botar pagado
  como coste NO pasa por aquí.
* La supresión no consume el Escudo de Daño diferido (#192/CP-085): no hay daño
  que prevenir (AMB-016).
* Consulta PURA: ni log ni RNG.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, definicion_libre,
    eventos, jugar_desde_mano, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, activar, responder  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


class SupresionMotor(PlantillaCartas):
    def test_combate_suprime_solo_la_via_combate(self):
        g = partida(201)
        g.state.suprimir_dano(P1, via="combate", hasta="fin_turno")
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P1, 5, via="directo"), 5)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 5)

    def test_todo_suprime_las_dos_vias(self):
        g = partida(202)
        g.state.suprimir_dano(P1, via="todo", hasta="fin_turno")
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P1, 5, via="directo"), 0)

    def test_fin_de_turno_vence_en_el_paso_c(self):
        g = partida(203)
        g.state.suprimir_dano(P1, via="todo", hasta="fin_turno")
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.dano_recibido(P1, 5, via="todo"), 5)

    def test_hasta_tu_proximo_turno_vence_al_comenzar_su_turno(self):
        g = partida(204)
        g.state.suprimir_dano(P1, via="combate", hasta="inicio_turno_propio")
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 0)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 0)
        g.state.expirar_efectos_comienzo_turno(P1)
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 5)

    def test_dos_turnos_globales(self):
        g = partida(205)
        g.state.suprimir_dano(P1, via="combate", hasta="turno_ordinal",
                              hasta_turno=g.state.turno + 1)
        g.state.expirar_efectos_fin_turno()          # fin del turno actual
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 0)
        g.state.turno += 1
        g.state.expirar_efectos_fin_turno()          # fin del siguiente
        self.assertEqual(g.dano_recibido(P1, 5, via="combate"), 5)

    def test_la_consulta_es_pura(self):
        g = partida(206)
        g.state.suprimir_dano(P1, via="todo", hasta="fin_turno")
        antes = len(g.state.log.events)
        for _ in range(4):
            self.assertEqual(g.dano_recibido(P1, 5, via="todo"), 0)
        self.assertEqual(len(g.state.log.events), antes)

    def test_no_consume_el_escudo_diferido(self):
        g = partida(207)
        g.state.jugadores[P1].escudos_dano.append(
            {"fuente": None, "turno": g.state.turno})
        g.state.suprimir_dano(P1, via="todo", hasta="fin_turno")
        aplicado = g.dano_recibido(P1, 5, via="todo")
        self.assertEqual(aplicado, 0)
        g.state.danar_castillo(P1, aplicado)
        self.assertEqual(len(g.state.jugadores[P1].escudos_dano), 1)

    def test_el_botar_de_un_efecto_pasa_por_el_punto_unico(self):
        g = partida(208)
        relleno(g, P1, Zone.CASTILLO, 8)
        g.state.suprimir_dano(P1, via="directo", hasta="fin_turno")
        antes = len(g.state.jugadores[P1].castillo)
        E.botar(g, P0, 3, a="rival")
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)
        self.assertEqual(eventos(g, "dano_hecho"), [])


class C149GuardianDelTiempo(PlantillaCartas):
    def test_c149_entrada_del_catalogo(self):
        e = self.assert_entrada(149, completo_carta=True)
        self.assertEqual(e["programa"][0]["evento"], "etb")

    def test_c149_etb_suprime_el_dano_de_combate_hasta_tu_proximo_turno(self):
        g = partida(211)
        guardian = colocar(g, P0, 149, Zone.MANO)
        jugar_desde_mano(g, guardian)
        responder(g)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 5)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 5)

    def test_c149_activada_oponente_descarta_una(self):
        g = partida(212)
        relleno(g, P1, Zone.MANO, 3)
        guardian = colocar(g, P0, 149, Zone.MANO)
        jugar_desde_mano(g, guardian)
        responder(g)
        mano = len(g.state.jugadores[P1].mano)
        activar(g, guardian, 0)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano - 1)

    def test_c149_con_armas_descarta_una_adicional(self):
        g = partida(213)
        relleno(g, P1, Zone.MANO, 4)
        colocar(g, P0, 186, Zone.LINEA_APOYO)   # un Arma cualquiera
        guardian = colocar(g, P0, 149, Zone.MANO)
        jugar_desde_mano(g, guardian)
        responder(g)
        mano = len(g.state.jugadores[P1].mano)
        activar(g, guardian, 0)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano - 2)


class C297CambiarDeTamano(PlantillaCartas):
    def test_c297_entrada_del_catalogo(self):
        e = self.assert_entrada(297, completo_carta=True)
        self.assertIn("resolucion_talisman", e)

    def test_c297_los_dos_jugadores_no_reciben_dano_de_combate(self):
        g = partida(221)
        t = colocar(g, P0, 297, Zone.MANO)
        jugar_desde_mano(g, t)
        responder(g)
        for j in (P0, P1):
            self.assertEqual(g.dano_recibido(j, 5, via="combate"), 0)
            self.assertEqual(g.dano_recibido(j, 5, via="directo"), 5)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        g.state.turno += 1
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 5)


class C218GuitarraMorisca(PlantillaCartas):
    def test_c218_entrada_del_catalogo(self):
        e = self.assert_entrada(218, completo_carta=True)
        self.assertEqual(len(e["activadas"]), 2)

    def test_c218_destruirla_suprime_todo_el_dano_del_turno(self):
        g = partida(231)
        oro = colocar(g, P0, 218, Zone.RESERVA_ORO)
        activar(g, oro, 0)
        self.assertIs(oro.zona, Zone.CEMENTERIO)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 0)
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 5)

    def test_c218_desterrarla_del_cementerio_baraja_hasta_tres(self):
        g = partida(232)
        oro = colocar(g, P0, 218, Zone.CEMENTERIO)
        cementerio = relleno(g, P0, Zone.CEMENTERIO, 4)
        antes = len(g.state.jugadores[P0].cementerio)
        activar(g, oro, 1, *[c.uid for c in cementerio[:3]])
        self.assertIs(oro.zona, Zone.DESTIERRO)
        self.assertLess(len(g.state.jugadores[P0].cementerio), antes)


class C109CetroDemoniaco(PlantillaCartas):
    def test_c109_entrada_del_catalogo(self):
        e = self.assert_entrada(109, completo_carta=True)
        self.assertEqual(e["restricciones"][0]["prohibe"], "recibir_dano")
        self.assertEqual(e["restricciones"][1]["prohibe"],
                         "desterrar_del_castillo")
        self.assertEqual(e["coste_propio"][0]["clave"],
                         "coste:certro_menos1_armas_o_lucifer")
        self.assertEqual(e["activadas"][0]["clave"],
                         "activada:certro_genera_oro_y_destierra_cuatro")

    def test_c109_no_recibe_dano_mientras_el_arma_esta_en_juego(self):
        g = partida(241)
        arma = colocar(g, P0, 109, Zone.LINEA_APOYO)
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador),
                         g.db.get(portador.def_id).fuerza + 3)
        self.assertEqual(g.dano_recibido(P0, 5, via="combate"), 0)
        self.assertEqual(g.dano_recibido(P0, 5, via="directo"), 0)
        g.state.mover(arma, Zone.CEMENTERIO, razon="test")
        self.assertEqual(g.dano_recibido(P0, 5, via="todo"), 5)

    def test_c109_coste_menos1_si_controlas_o_jugaste_armas_o_lucifer(self):
        # Sin Armas ni Lucifer: coste impreso.
        g = partida(242)
        cetro = colocar(g, P0, 109, Zone.MANO)
        self.assertEqual(g.coste_efectivo(cetro), 3)
        # Controlar un Arma.
        colocar(g, P0, 187, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_efectivo(cetro), 2)
        # Haber jugado un Arma este turno aunque ya no la controles.
        g2 = partida(243)
        cetro2 = colocar(g2, P0, 109, Zone.MANO)
        portador = colocar(g2, P0, 33, Zone.LINEA_DEFENSA)
        arma2 = colocar(g2, P0, 187, Zone.MANO)
        jugar_desde_mano(g2, arma2, objetivo=portador.uid)
        g2.state.mover(arma2, Zone.CEMENTERIO, razon="test")
        self.assertEqual(g2.coste_efectivo(cetro2), 2)
        # Controlar a Lucifer (#008, nombre propio exacto).
        g3 = partida(244)
        cetro3 = colocar(g3, P0, 109, Zone.MANO)
        colocar(g3, P0, 8, Zone.LINEA_DEFENSA)
        self.assertEqual(g3.coste_efectivo(cetro3), 2)
        # «Lucifer, el Caido» (#300) NO es «Lucifer» (AMB-156).
        g4 = partida(245)
        cetro4 = colocar(g4, P0, 109, Zone.MANO)
        colocar(g4, P0, 300, Zone.LINEA_DEFENSA)
        self.assertEqual(g4.coste_efectivo(cetro4), 3)

    def _cetro_en_juego(self, g):
        portador = colocar(g, P0, 33, Zone.LINEA_DEFENSA)
        cetro = colocar(g, P0, 109, Zone.LINEA_DEFENSA)
        portador.armas.append(cetro.uid)
        g.registrar_habilidades_de(cetro)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        return cetro

    def test_c109_activa_genera_un_oro_y_destierra_cuatro_del_tope(self):
        g = partida(246)
        cetro = self._cetro_en_juego(g)
        for _ in range(5):
            colocar(g, P0, 77, Zone.CASTILLO)
        rivales = [colocar(g, P1, 77, Zone.CASTILLO) for _ in range(5)]
        activar(g, cetro, 1)          # indice 1: castillo rival
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(
            {c.uid for c in g.state.jugadores[1].destierro},
            {c.uid for c in rivales[:4]})
        self.assertEqual(len(g.state.jugadores[1].castillo), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 5,
                         "el Castillo propio no se toca en esta opcion")
        # Una vez por turno: ya no se ofrece.
        self.assertEqual(activaciones(g, cetro), [])

    def test_c109_rival_no_destierra_cartas_de_tu_castillo(self):
        g = partida(247)
        self._cetro_en_juego(g)
        colocar(g, P0, 77, Zone.CASTILLO)
        colocar(g, P0, 77, Zone.CASTILLO)
        # El rival no puede; el controlador del Cetro si.
        self.assertEqual(
            E.desterrar(g, P1, n=1, zonas=("tope_castillo",), a="rival"), [])
        self.assertEqual(g.state.jugadores[0].destierro, [])
        tope = g.state.jugadores[0].castillo[0].uid
        self.assertEqual(
            E.desterrar(g, P0, n=1, zonas=("tope_castillo",),
                        a="controlador"),
            [tope])


if __name__ == "__main__":
    unittest.main()
