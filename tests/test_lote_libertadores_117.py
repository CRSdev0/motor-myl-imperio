"""Lote 117 de Libertadores: 5 Talismanes (2075, 2218, 2229 [FAQ], 2233, 2253)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.efectos import botar, buscar_castillo, robar  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, def_de_libertadores, entrada_de_libertadores,
    eventos_libertadores, jugar_libertadores, partida_libertadores,
    relleno_libertadores,
)

P0, P1 = 0, 1


def _drenar_elecciones(g, *, cartas=()):
    while g.elecciones:
        e = g.elecciones[0]
        tipo = e.tipo.value
        if tipo == "respuesta":
            g.aplicar(Action.no_responder())
        elif tipo == "cartas":
            if cartas and all(u in e.candidatos for u in cartas):
                g.aplicar(Action.elegir_cartas(tuple(cartas)))
                cartas = ()
            else:
                elegidas = tuple(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(elegidas))
        elif tipo == "reparto":
            g.aplicar(Action.elegir_reparto(()))
        else:
            g.aplicar(Action.elegir_opcion(e.opciones[0]))


def _en_vigilia(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE


class LoteLibertadores117(unittest.TestCase):
    # ------------------------------------------------------------------
    # 2075 Cruzar la Cordillera
    # ------------------------------------------------------------------
    def test_c2075_se_destierra_roba_y_cobra_peaje_al_repetir_tipo(self):
        g = partida_libertadores(1)
        _en_vigilia(g, P0)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        cruzar = colocar_libertadores(g, P0, 2075, Zone.MANO)
        # Primer Talisman del turno: Cruzar la Cordillera.
        jugar_libertadores(g, cruzar)
        self.assertIs(cruzar.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)  # robo 1

        # Segundo Talisman en este mismo turno: debe Desterrar otra carta de su
        # Mano (la carta que se juega NO puede pagarse a si misma).
        t2 = colocar_libertadores(g, P0, 2253, Zone.MANO)  # Pie de Cueca C:0
        # Quitamos la carta robada para comprobar que sin otra carta en Mano no
        # se puede jugar t2.
        extra = [c for c in list(g.state.jugadores[P0].mano) if c is not t2][0]
        g.state.mover(extra, Zone.CEMENTERIO, razon="test")
        with self.assertRaises(GameError):
            jugar_libertadores(g, t2)

        # Devolvemos una carta de pago a la Mano: ahora si puede jugar t2 y
        # esa carta se Destierra como peaje.
        g.state.mover(extra, Zone.MANO, razon="test")
        relleno_libertadores(g, P1, Zone.CASTILLO, 8)
        jugar_libertadores(g, t2)
        self.assertIs(extra.zona, Zone.DESTIERRO)

    def test_c2075_jugable_al_comienzo_de_vigilia_y_dura_hasta_fin_proximo_turno(self):
        g = partida_libertadores(2)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        relleno_libertadores(g, P1, Zone.CASTILLO, 6)
        cruzar = colocar_libertadores(g, P0, 2075, Zone.MANO)
        g.state.oro_de_prueba(P0)
        # Al comienzo de la Vigilia oponente (turno de P1): P0 puede jugarlo.
        g.state.turno = 1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        self.assertEqual(g.state.ventana_fase, "vigilia_inicio")
        self.assertEqual(g.state.ventana_fase_jugador, P0)
        acciones = [a for a in g.acciones_legales() if a.uid == cruzar.uid]
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])
        self.assertIs(cruzar.zona, Zone.DESTIERRO)
        # Jugado en turno rival T=1 -> tu proximo turno es T=2; dura hasta el
        # final (paso c) del turno 2.
        peajes = [e for e in g.state.peajes_jugar_por_tipo
                  if e.get("fuente") == cruzar.uid]
        self.assertEqual(len(peajes), 1)
        self.assertEqual(peajes[0]["hasta_turno"], 2)
        self.assertTrue(peajes[0]["expira_fin_turno"])
        # En turno 2 sigue vigente; al expirar paso c del turno 2 desaparece.
        g.state.turno = 2
        g.state.expirar_reglas_turno()
        self.assertEqual(
            [e for e in g.state.peajes_jugar_por_tipo
             if e.get("fuente") == cruzar.uid],
            [],
        )

    def test_c2075_configuracion(self):
        e = entrada_de_libertadores(2075)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"], "destierro")

    # ------------------------------------------------------------------
    # 2218 Creacion de Temaukel
    # ------------------------------------------------------------------
    def test_c2218_destierra_copias_de_mano_y_no_busca_en_castillo(self):
        g = partida_libertadores(3)
        _en_vigilia(g, P0)
        temaukel = colocar_libertadores(g, P0, 2218, Zone.MANO)
        # Oponente tiene 2 copias de 2001 (Mocha Dick) en Mano y 1 en Castillo.
        m1 = colocar_libertadores(g, P1, 2001, Zone.MANO)
        m2 = colocar_libertadores(g, P1, 2001, Zone.MANO)
        c1 = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        relleno_libertadores(g, P1, Zone.CASTILLO, 4)

        jugar_libertadores(g, temaukel)
        self.assertEqual(len(g.elecciones), 1)
        nombre_mocha = def_de_libertadores(2001).nombre
        self.assertIn(nombre_mocha, g.elecciones[0].opciones)
        # No ofrece Oros al nombrar.
        self.assertNotIn(def_de_libertadores(2014).nombre,
                         g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion(nombre_mocha))

        self.assertIs(m1.zona, Zone.DESTIERRO)
        self.assertIs(m2.zona, Zone.DESTIERRO)
        # Como si desterro de la Mano, NO busca en el Castillo rival.
        self.assertIs(c1.zona, Zone.CASTILLO)

    def test_c2218_si_no_destierra_de_mano_busca_en_castillo_y_veta_rival(self):
        g = partida_libertadores(4)
        _en_vigilia(g, P0)
        g.state.turno = 1
        temaukel = colocar_libertadores(g, P0, 2218, Zone.MANO)
        # Rival no tiene 2001 en Mano, pero si 2 copias en su Castillo.
        colocar_libertadores(g, P1, 2002, Zone.MANO)
        c1 = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        c2 = colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        relleno_libertadores(g, P1, Zone.CASTILLO, 5)
        relleno_libertadores(g, P0, Zone.CASTILLO, 5)

        jugar_libertadores(g, temaukel)
        nombre_mocha = def_de_libertadores(2001).nombre
        g.aplicar(Action.elegir_opcion(nombre_mocha))
        # Se abre la busqueda en el Castillo rival con las 2 copias.
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(set(g.elecciones[0].candidatos), {c1.uid, c2.uid})
        g.aplicar(Action.elegir_cartas((c1.uid, c2.uid)))
        # Ambas copias del Castillo rival fueron desterradas.
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

        # Hasta tu proximo turno (turno 3), el rival NO puede Buscar ni Robar
        # por efectos, pero si robar en Fase Final natural (GameState.robar).
        mano_antes = len(g.state.jugadores[P1].mano)
        self.assertEqual(robar(g, P1, n=2), [])
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes)
        res_buscar = buscar_castillo(g, P1, n=1, origen="castillo_propio",
                                     destino="mano")
        self.assertEqual(res_buscar["estado"], "bloqueada_prohibicion")
        # Robo natural (regla de Fase Final) NO se bloquea.
        g.state.robar(P1, 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_antes + 1)
        # El controlador P0 sigue pudiendo robar normalmente.
        self.assertEqual(len(robar(g, P0, n=1)), 1)
        # En el proximo turno de P0 (turno 3) caduca la prohibicion.
        g.state.turno = 3
        self.assertIsNone(g.prohibicion_buscar(P1))
        self.assertIsNone(g.prohibicion_robar_por_efecto(P1))

    def test_c2218_configuracion(self):
        e = entrada_de_libertadores(2218)
        self.assertTrue(e["completo_carta"])

    # ------------------------------------------------------------------
    # 2229 Haka Pei (FAQ)
    # ------------------------------------------------------------------
    def test_c2229_faq_sin_objetivo_coste_1_o_menos_no_se_puede_jugar(self):
        g = partida_libertadores(5)
        _en_vigilia(g, P0)
        haka = colocar_libertadores(g, P0, 2229, Zone.MANO)
        # Rival solo tiene un Aliado de coste 2 y un Oro: ninguno es objetivo
        # valido de coste 1 o menos (FAQ Libertadores).
        colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # coste 2
        colocar_libertadores(g, P1, 2014, Zone.RESERVA_ORO)    # Oro
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        relleno_libertadores(g, P0, Zone.CEMENTERIO, 3)
        g.state.oro_de_prueba(P0)
        legales = [a for a in g.acciones_legales() if a.uid == haka.uid]
        self.assertEqual(legales, [])
        with self.assertRaises(GameError):
            jugar_libertadores(g, haka)

    def test_c2229_jugada_normal_desde_mano_va_al_cementerio(self):
        g = partida_libertadores(6)
        _en_vigilia(g, P0)
        haka = colocar_libertadores(g, P0, 2229, Zone.MANO)
        # Objetivo rival coste 1 (2019 San Martin, coste 1).
        objetivo = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)
        cem = relleno_libertadores(g, P0, Zone.CEMENTERIO, 2)
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        jugar_libertadores(g, haka)
        _drenar_elecciones(g, cartas=(cem[0].uid,))
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        # Jugado desde Mano, Haka Pei va al Cementerio (NO al Destierro).
        self.assertIs(haka.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c2229_botado_por_efecto_oponente_se_juega_gratis_y_se_destierra(self):
        g = partida_libertadores(7)
        _en_vigilia(g, P1)
        # Haka Pei en el tope del Castillo de P0; P1 tiene un objetivo coste 1.
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        haka = colocar_libertadores(g, P0, 2229, Zone.CASTILLO)
        g.state.jugadores[P0].castillo.remove(haka)
        g.state.jugadores[P0].castillo.appendleft(haka)
        objetivo = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)

        # Efecto oponente (P1) Bota 1 carta del Castillo de P0.
        botar(g, P1, n=1, a="rival")
        g.despachar_cementerio_pendientes()
        _drenar_elecciones(g)
        self.assertIsNot(objetivo.zona, Zone.LINEA_DEFENSA)
        # Al jugarse por su disparada de Cementerio, va al Destierro.
        self.assertIs(haka.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c2229_botado_sin_objetivo_permanece_en_cementerio(self):
        g = partida_libertadores(70)
        _en_vigilia(g, P1)
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        haka = colocar_libertadores(g, P0, 2229, Zone.CASTILLO)
        g.state.jugadores[P0].castillo.remove(haka)
        g.state.jugadores[P0].castillo.appendleft(haka)
        # P1 no tiene ninguna carta de coste 1 o menos en juego (FAQ).
        botar(g, P1, n=1, a="rival")
        g.despachar_cementerio_pendientes()
        self.assertIs(haka.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)

    def test_c2229_no_dispara_por_dano_de_combate_ni_efecto_propio(self):
        g = partida_libertadores(8)
        _en_vigilia(g, P1)
        relleno_libertadores(g, P0, Zone.CASTILLO, 4)
        haka = colocar_libertadores(g, P0, 2229, Zone.CASTILLO)
        g.state.jugadores[P0].castillo.remove(haka)
        g.state.jugadores[P0].castillo.appendleft(haka)
        objetivo = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)

        # Dano de combate (NO es efecto): Haka Pei se queda en Cementerio.
        g.state.danar_castillo(P0, 1, causante=P1)
        g.despachar_cementerio_pendientes()
        self.assertIs(haka.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

        # Efecto propio (P0 se bota a si mismo): tampoco dispara.
        g.state.mover(haka, Zone.CASTILLO, index="tope", razon="test")
        botar(g, P0, n=1, a="propio")
        g.despachar_cementerio_pendientes()
        self.assertIs(haka.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_c2229_configuracion(self):
        e = entrada_de_libertadores(2229)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"], "cementerio")
        self.assertEqual(e["programa"][0]["evento"], "carta_a_cementerio")

    # ------------------------------------------------------------------
    # 2233 Aringa Ora
    # ------------------------------------------------------------------
    def test_c2233_vigilia_oponente_destierra_roba_3_y_recarga_tipo_nombrado(self):
        g = partida_libertadores(9)
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        relleno_libertadores(g, P1, Zone.CASTILLO, 6)
        aringa = colocar_libertadores(g, P0, 2233, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)

        # Turno 1 del rival (P1): al comienzo de su Vigilia, P0 puede jugar
        # Aringa Ora.
        g.state.turno = 1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.auto_avanzar()
        self.assertEqual(g.state.ventana_fase, "vigilia_inicio")
        self.assertEqual(g.state.ventana_fase_jugador, P0)
        acciones = [a for a in g.acciones_legales() if a.uid == aringa.uid]
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])

        # Eleccion del tipo de carta (sin Aliado).
        self.assertEqual(len(g.elecciones), 1)
        self.assertNotIn("Aliado", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("Talismán"))

        self.assertIs(aringa.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)

        # Recargo +1 Oro a Talismanes para AMBOS jugadores en turno 1 y 2;
        # caduca al comenzar el proximo turno oponente (turno 3).
        t_rival = colocar_libertadores(g, P1, 2253, Zone.MANO)
        t_propio = colocar_libertadores(g, P0, 2253, Zone.MANO)
        a_rival = colocar_libertadores(g, P1, 2001, Zone.MANO)
        self.assertEqual(g.recargo_por_tipo_nombrado(t_rival), 1)
        self.assertEqual(g.recargo_por_tipo_nombrado(t_propio), 1)
        self.assertEqual(g.recargo_por_tipo_nombrado(a_rival), 0)
        g.state.turno = 2
        self.assertEqual(g.recargo_por_tipo_nombrado(t_propio), 1)
        g.state.turno = 3
        self.assertEqual(g.recargo_por_tipo_nombrado(t_rival), 0)

    def test_c2233_jugado_en_turno_propio_caduca_al_comienzo_del_turno_rival(self):
        g = partida_libertadores(10)
        _en_vigilia(g, P0)
        g.state.turno = 1
        relleno_libertadores(g, P0, Zone.CASTILLO, 6)
        aringa = colocar_libertadores(g, P0, 2233, Zone.MANO)
        jugar_libertadores(g, aringa)
        g.aplicar(Action.elegir_opcion("Arma"))
        arma = colocar_libertadores(g, P0, 2012, Zone.MANO)
        self.assertEqual(g.recargo_por_tipo_nombrado(arma), 1)
        # Al comenzar turno 2 (turno oponente), caduca.
        g.state.turno = 2
        self.assertEqual(g.recargo_por_tipo_nombrado(arma), 0)

    def test_c2233_configuracion(self):
        e = entrada_de_libertadores(2233)
        self.assertTrue(e["completo_carta"])
        self.assertIn("vigilia_oponente", e["resolucion_talisman"]["momentos"])

    # ------------------------------------------------------------------
    # 2253 Pie de Cueca
    # ------------------------------------------------------------------
    def test_c2253_muestra_ocho_destierra_rival_sube_propia_y_baraja(self):
        g = partida_libertadores(11)
        _en_vigilia(g, P0)
        pie = colocar_libertadores(g, P0, 2253, Zone.MANO)
        c_p0 = relleno_libertadores(g, P0, Zone.CASTILLO, 10)
        c_p1 = relleno_libertadores(g, P1, Zone.CASTILLO, 10)
        top8_p0 = {c.uid for c in c_p0[:8]}
        top8_p1 = {c.uid for c in c_p1[:8]}

        jugar_libertadores(g, pie)
        self.assertIs(pie.zona, Zone.CEMENTERIO)
        # Rival desterro exactamente 1 de sus 8 primeras cartas.
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertIn(g.state.jugadores[P1].destierro[0].uid, top8_p1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 9)
        # Controlador puso 1 de sus 8 primeras cartas en Mano.
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertIn(g.state.jugadores[P0].mano[0].uid, top8_p0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 9)

    def test_c2253_con_fonda_busca_otro_pie_de_cueca_y_con_menos_de_ocho(self):
        g = partida_libertadores(12)
        _en_vigilia(g, P0)
        pie = colocar_libertadores(g, P0, 2253, Zone.MANO)
        colocar_libertadores(g, P0, 2250, Zone.LINEA_APOYO)  # Fonda
        # Solo 3 cartas en Castillo propio (< 8) y 5 en rival (Fonda bota 2 al
        # jugar Talisman, dejando 3 al rival para que la partida continue).
        relleno_libertadores(g, P0, Zone.CASTILLO, 2)
        otro_pie = colocar_libertadores(g, P0, 2253, Zone.CASTILLO)
        relleno_libertadores(g, P1, Zone.CASTILLO, 5)

        jugar_libertadores(g, pie)
        # Si otro_pie no salio ya en la eleccion al azar, se abre la busqueda.
        if g.elecciones:
            self.assertIn(otro_pie.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas((otro_pie.uid,)))
        self.assertIs(otro_pie.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c2253_castillo_rival_con_una_carta_gana_por_derrota_inmediata(self):
        g = partida_libertadores(13)
        _en_vigilia(g, P0)
        pie = colocar_libertadores(g, P0, 2253, Zone.MANO)
        relleno_libertadores(g, P0, Zone.CASTILLO, 1)
        relleno_libertadores(g, P1, Zone.CASTILLO, 1)
        jugar_libertadores(g, pie)
        # Orden literal Q5b: rival destierra primero, vacia su Castillo y pierde.
        self.assertEqual(g.state.ganador, P0)

    def test_c2253_configuracion(self):
        e = entrada_de_libertadores(2253)
        self.assertTrue(e["completo_carta"])


if __name__ == "__main__":
    unittest.main()
