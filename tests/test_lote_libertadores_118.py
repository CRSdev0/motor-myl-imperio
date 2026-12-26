"""Lote 118 de Libertadores: 5 cartas (2024, 2146, 2242, 2249, 2085)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, partida_libertadores, relleno_libertadores,
)

P0, P1 = 0, 1


_EXCLUIR_RELLENO = (
    2024, 2146, 2242, 2249, 2085, 2252, 2253, 2019, 2001, 2002, 2003, 2012, 2013,
)


def _nuevo_juego(seed: int = 118):
    g = partida_libertadores(seed=seed)
    relleno_libertadores(g, P0, Zone.CASTILLO, 15, excluir=_EXCLUIR_RELLENO)
    relleno_libertadores(g, P1, Zone.CASTILLO, 15, excluir=_EXCLUIR_RELLENO)
    return g


def _dar_oros(g, jugador: int, n: int):
    return [g.state.oro_de_prueba(jugador) for _ in range(n)]


def _cerrar_paso_d(g, max_pasos: int = 12) -> None:
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            break


def _avanzar_a_ataque(g) -> None:
    for _ in range(16):
        if not g.elecciones:
            g.auto_avanzar()
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if g.state.tp is TP.DECLARAR_ATAQUE and g.state.ventana_fase is None:
            return
        candidatos = [a for a in g.acciones_legales() if a.tipo in (
            ActionType.CERRAR_VENTANA_ORO, ActionType.CERRAR_VENTANA_FASE,
            ActionType.CERRAR_VIGILIA)]
        assert candidatos, (g.state.tp,g.elecciones)
        g.aplicar(candidatos[0])
    raise AssertionError("no llego a Paso C1")


def _pasar_al_siguiente_turno(g, max_pasos: int = 80) -> None:
    turno_ini = g.state.turno
    for _ in range(max_pasos):
        if g.state.ganador is not None:
            return
        if not g.elecciones:
            g.auto_avanzar()
        if g.state.ganador is not None:
            return
        if g.state.turno > turno_ini and g.state.tp is TP.VIGILIA_LIBRE:
            return
        if g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
            elif e.tipo.value == "reparto":
                g.aplicar(Action.elegir_reparto(()))
            else:
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        accs = g.acciones_legales()
        if not accs:
            return
        elegida = next(
            (a for a in accs if a.tipo in (
                ActionType.PASAR_PRIORIDAD, ActionType.NO_RESPONDER,
                ActionType.DESCARTAR, ActionType.DECLARAR_BLOQUEO,
            )),
            accs[0],
        )
        g.aplicar(elegida)


class LoteLibertadores118(unittest.TestCase):

    # ------------------------------------------------------------------
    # 2024 José Miguel Carrera
    # ------------------------------------------------------------------
    def test_c2024_furia_y_ataque_un_aliado_nombra_coste_recargo_activada_y_disparada(self):
        g = _nuevo_juego(11801)
        st = g.state
        carrera = colocar_libertadores(g, P0, 2024, Zone.LINEA_DEFENSA)
        carrera.turno_entrada_juego = st.turno  # entra este turno, Furia permite atacar
        sm = colocar_libertadores(g, P1, 2019, Zone.LINEA_DEFENSA)  # Aliado coste 1
        sm.turno_entrada_juego = 0
        otro_c2 = colocar_libertadores(g, P1, 2002, Zone.LINEA_DEFENSA)  # Aliado coste 2
        otro_c2.turno_entrada_juego = 0

        self.assertIn(carrera, g.atacantes_posibles(P0))
        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([carrera.uid]))
        _cerrar_paso_d(g)

        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn("1", pend.opciones)
        self.assertIn("0", pend.opciones)
        g.aplicar(Action.elegir_opcion("1"))
        _cerrar_paso_d(g)

        self.assertEqual(g._coste_adicional_temporal(sm, P1, "habilidades"), 1)
        self.assertEqual(g.recargo_disparar(P1, sm), 1)
        self.assertEqual(g._coste_adicional_temporal(otro_c2, P1, "habilidades"), 0)
        self.assertEqual(g.recargo_disparar(P1, otro_c2), 0)
        self.assertEqual(g._coste_adicional_temporal(carrera, P0, "habilidades"), 0)

        turno_ini = st.turno
        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 1)
        self.assertEqual(st.turno_de, P1)
        self.assertEqual(g._coste_adicional_temporal(sm, P1, "habilidades"), 1)
        self.assertEqual(g.recargo_disparar(P1, sm), 1)

        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 2)
        self.assertEqual(st.turno_de, P0)
        self.assertEqual(g._coste_adicional_temporal(sm, P1, "habilidades"), 0)
        self.assertEqual(g.recargo_disparar(P1, sm), 0)

    def test_c2024_no_dispara_con_dos_atacantes_si_con_otro_aliado_solo(self):
        g = _nuevo_juego(11802)
        carrera = colocar_libertadores(g, P0, 2024, Zone.LINEA_DEFENSA)
        carrera.turno_entrada_juego = 0
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        aliado.turno_entrada_juego = 0

        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([carrera.uid, aliado.uid]))
        _cerrar_paso_d(g)
        self.assertFalse(any(e.clave.startswith("nombrar_coste:") for e in g.elecciones))

        g2 = _nuevo_juego(11803)
        c2 = colocar_libertadores(g2, P0, 2024, Zone.LINEA_DEFENSA)
        c2.turno_entrada_juego = 0
        a2 = colocar_libertadores(g2, P0, 2001, Zone.LINEA_DEFENSA)
        a2.turno_entrada_juego = 0
        _avanzar_a_ataque(g2)
        g2.aplicar(Action.atacar([a2.uid]))
        _cerrar_paso_d(g2)
        self.assertTrue(any(e.clave.startswith("nombrar_coste:") for e in g2.elecciones))

    def test_c2024_salida_aliado_propio_y_si_mismo_roba_una_vez_por_turno(self):
        g = _nuevo_juego(11804)
        st = g.state
        colocar_libertadores(g, P0, 2024, Zone.LINEA_DEFENSA)
        a1 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        a2 = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        mano_ini = len(st.jugadores[P0].mano)

        g.destruir(a1)
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].mano), mano_ini + 1)

        g.destruir(a2)
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].mano), mano_ini + 1)

        g2 = _nuevo_juego(11805)
        c2 = colocar_libertadores(g2, P0, 2024, Zone.LINEA_DEFENSA)
        m2 = len(g2.state.jugadores[P0].mano)
        g2.destruir(c2)
        _cerrar_paso_d(g2)
        self.assertEqual(len(g2.state.jugadores[P0].mano), m2 + 1)

    # ------------------------------------------------------------------
    # 2146 Huaso Bueras
    # ------------------------------------------------------------------
    def test_c2146_inmune_a_talismanes_en_juego(self):
        g = _nuevo_juego(11806)
        huaso = colocar_libertadores(g, P0, 2146, Zone.LINEA_DEFENSA)
        tal_propio = colocar_libertadores(g, P0, 2249, Zone.MANO)
        tal_rival = colocar_libertadores(g, P1, 2249, Zone.MANO)

        self.assertFalse(g.puede_ser_afectado(huaso, tal_propio)[0])
        self.assertFalse(g.puede_ser_afectado(huaso, tal_rival)[0])
        aliado_r = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertTrue(g.puede_ser_afectado(huaso, aliado_r)[0])

    def test_c2146_ataque_solo_baraja_oponentes_y_prohibe_jugar_coste_impreso(self):
        g = _nuevo_juego(11807)
        st = g.state
        huaso = colocar_libertadores(g, P0, 2146, Zone.LINEA_DEFENSA)
        huaso.turno_entrada_juego = st.turno  # Furia
        op_c2_a = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        op_c2_t = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        op_c3 = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)
        op_oro = st.oro_de_prueba(P1)
        prop_c2 = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        mano_p0_c2 = colocar_libertadores(g, P0, 2001, Zone.MANO)
        mano_p1_c2 = colocar_libertadores(g, P1, 2002, Zone.MANO)
        mano_p1_c1 = colocar_libertadores(g, P1, 2012, Zone.MANO)

        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([huaso.uid]))
        _cerrar_paso_d(g)

        self.assertTrue(any(e.clave.startswith("nombrar_coste:") for e in g.elecciones))
        g.aplicar(Action.elegir_opcion("2"))
        _cerrar_paso_d(g)

        self.assertIs(op_c2_a.zona, Zone.CASTILLO)
        self.assertIs(op_c2_t.zona, Zone.CASTILLO)
        self.assertIs(op_c3.zona, Zone.LINEA_DEFENSA)
        self.assertIs(op_oro.zona, Zone.RESERVA_ORO)
        self.assertIs(prop_c2.zona, Zone.LINEA_DEFENSA)

        self.assertFalse(g.puede_jugar_carta(P0, mano_p0_c2)[0])
        self.assertFalse(g.puede_jugar_carta(P1, mano_p1_c2)[0])
        self.assertTrue(g.puede_jugar_carta(P1, mano_p1_c1)[0])

        turno_ini = st.turno
        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 1)
        self.assertFalse(g.puede_jugar_carta(P1, mano_p1_c2)[0])

        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 2)
        self.assertTrue(g.puede_jugar_carta(P0, mano_p0_c2)[0])

    def test_c2146_no_dispara_si_ataca_acompanado(self):
        g = _nuevo_juego(11808)
        huaso = colocar_libertadores(g, P0, 2146, Zone.LINEA_DEFENSA)
        otro = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        huaso.turno_entrada_juego = 0
        otro.turno_entrada_juego = 0
        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([huaso.uid, otro.uid]))
        _cerrar_paso_d(g)
        self.assertFalse(any(e.clave.startswith("nombrar_coste:") for e in g.elecciones))

    # ------------------------------------------------------------------
    # 2242 Gurzil
    # ------------------------------------------------------------------
    def test_c2242_coste_alternativo_dos_oros_si_ataco_turno_anterior(self):
        g = _nuevo_juego(11809)
        st = g.state
        gurzil = colocar_libertadores(g, P0, 2242, Zone.MANO)
        _dar_oros(g, P0, 2)  # solo 2 Oros (coste impreso es 3)

        self.assertFalse(g.puede_sin_coste_alternativo(P0, gurzil)[0])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(gurzil.uid, sin_coste=True))

        st.jugadores[P0].ataco_turno_anterior = True
        self.assertTrue(g.puede_sin_coste_alternativo(P0, gurzil)[0])
        accs = g.acciones_legales(P0)
        self.assertTrue(any(
            a.tipo is ActionType.JUGAR_CARTA and a.uid == gurzil.uid and a.sin_coste
            for a in accs
        ))

        g.aplicar(Action.jugar(gurzil.uid, sin_coste=True))
        _cerrar_paso_d(g)
        self.assertIs(gurzil.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(gurzil.jugada_sin_coste_impreso)
        self.assertEqual(len(st.jugadores[P0].oro_pagado), 2)

    def test_c2242_ataque_muestra_por_fuerza_hasta_dos_aliados_y_roba(self):
        g = _nuevo_juego(11810)
        st = g.state
        gurzil = colocar_libertadores(g, P0, 2242, Zone.LINEA_DEFENSA)
        gurzil.turno_entrada_juego = st.turno  # Furia, F:5
        aliado_f4 = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)  # F:4
        aliado_f4.turno_entrada_juego = 0

        castillo_r_ini = len(st.jugadores[P1].castillo)
        mano_ini = len(st.jugadores[P0].mano)

        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([gurzil.uid]))
        _cerrar_paso_d(g)

        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((gurzil.uid, aliado_f4.uid)))
        _cerrar_paso_d(g)

        self.assertEqual(len(st.jugadores[P1].destierro), 9)
        self.assertEqual(len(st.jugadores[P1].castillo), castillo_r_ini - 9)
        self.assertEqual(len(st.jugadores[P0].mano), mano_ini + 1)

    def test_c2242_ataque_cero_aliados_elegidos_no_baraja_y_roba_igual(self):
        g = _nuevo_juego(11811)
        st = g.state
        gurzil = colocar_libertadores(g, P0, 2242, Zone.LINEA_DEFENSA)
        gurzil.turno_entrada_juego = st.turno
        orden_castillo_r = [c.uid for c in st.jugadores[P1].castillo]
        mano_ini = len(st.jugadores[P0].mano)

        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([gurzil.uid]))
        _cerrar_paso_d(g)

        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas(()))
        _cerrar_paso_d(g)

        self.assertEqual(len(st.jugadores[P1].destierro), 0)
        self.assertEqual([c.uid for c in st.jugadores[P1].castillo], orden_castillo_r)
        self.assertEqual(len(st.jugadores[P0].mano), mano_ini + 1)

    # ------------------------------------------------------------------
    # 2249 Terremoto
    # ------------------------------------------------------------------
    def test_c2249_solo_vigilia_y_maximo_uno_por_turno(self):
        g = _nuevo_juego(11812)
        t1 = colocar_libertadores(g, P0, 2249, Zone.MANO)
        t2 = colocar_libertadores(g, P0, 2249, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)  # F:4
        aliado.turno_entrada_juego = 0
        _dar_oros(g, P0, 3)

        g.aplicar(Action.jugar(t1.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        _cerrar_paso_d(g)
        self.assertEqual(g.fuerza_efectiva(aliado), 8)

        self.assertFalse(g.puede_entrar_en_juego(t2, P0, via="jugar")[0])
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t2.uid))

        # En Guerra de Talismanes NO puede jugarse
        g2 = _nuevo_juego(11813)
        t_g = colocar_libertadores(g2, P0, 2249, Zone.MANO)
        a_g = colocar_libertadores(g2, P0, 2001, Zone.LINEA_DEFENSA)
        a_g.turno_entrada_juego = 0
        _dar_oros(g2, P0, 2)
        _avanzar_a_ataque(g2)
        g2.aplicar(Action.atacar([a_g.uid]))
        _cerrar_paso_d(g2)
        g2.auto_avanzar()
        g2.aplicar(Action.bloquear([]))
        g2.auto_avanzar()
        self.assertIs(g2.state.tp, TP.GUERRA_TALISMANES)
        accs = g2.acciones_legales(g2.state.activo)
        self.assertFalse(any(a.tipo is ActionType.JUGAR_CARTA and a.uid == t_g.uid for a in accs))

    def test_c2249_duplica_fuerza_peaje_botar_5_y_expiracion(self):
        g = _nuevo_juego(11814)
        st = g.state
        t = colocar_libertadores(g, P0, 2249, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # F:5 (Mocha Dick)
        aliado.turno_entrada_juego = 0
        _dar_oros(g, P0, 1)

        g.aplicar(Action.jugar(t.uid))
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        _cerrar_paso_d(g)

        self.assertEqual(g.fuerza_efectiva(aliado), 10)
        castillo_antes = len(st.jugadores[P0].castillo)
        tope_5 = [c.uid for c in list(st.jugadores[P0].castillo)[:5]]
        _avanzar_a_ataque(g)
        g.aplicar(Action.atacar([aliado.uid]))
        _cerrar_paso_d(g)
        self.assertEqual(len(st.jugadores[P0].castillo), castillo_antes - 5)
        cem_uids = [c.uid for c in st.jugadores[P0].cementerio]
        for u in tope_5:
            self.assertIn(u, cem_uids)

        # Con <5 cartas en Castillo NO puede declararse atacante
        g2 = _nuevo_juego(11815)
        st2 = g2.state
        while len(st2.jugadores[P0].castillo) > 4:
            st2.jugadores[P0].castillo.pop()
        t2 = colocar_libertadores(g2, P0, 2249, Zone.MANO)
        a2 = colocar_libertadores(g2, P0, 2001, Zone.LINEA_DEFENSA)
        a2.turno_entrada_juego = 0
        _dar_oros(g2, P0, 1)
        g2.aplicar(Action.jugar(t2.uid))
        if g2.elecciones and g2.elecciones[0].tipo.value == "cartas":
            g2.aplicar(Action.elegir_cartas((a2.uid,)))
        _cerrar_paso_d(g2)
        self.assertFalse(g2.puede_atacar_aliado(a2)[0])
        self.assertNotIn(a2, g2.atacantes_posibles(P0))

        # Sigue activo en turno rival y caduca en próximo turno propio
        turno_ini = st.turno
        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 1)
        self.assertEqual(g.fuerza_efectiva(aliado), 10)
        _pasar_al_siguiente_turno(g)
        self.assertEqual(st.turno, turno_ini + 2)
        self.assertEqual(g.fuerza_efectiva(aliado), 5)
        self.assertTrue(g.puede_atacar_aliado(aliado)[0])

    def test_c2249_si_porta_anticucho_busca_pie_de_cueca(self):
        g = _nuevo_juego(11816)
        t = colocar_libertadores(g, P0, 2249, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        anticucho = colocar_libertadores(g, P0, 2252, Zone.LINEA_DEFENSA)
        aliado.armas.append(anticucho.uid)
        pie = colocar_libertadores(g, P0, 2253, Zone.CASTILLO)
        _dar_oros(g, P0, 1)

        g.aplicar(Action.jugar(t.uid))
        if (g.elecciones and g.elecciones[0].tipo.value == "cartas"
                and aliado.uid in g.elecciones[0].candidatos):
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        _cerrar_paso_d(g)

        self.assertTrue(g.elecciones)
        self.assertIn(pie.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((pie.uid,)))
        _cerrar_paso_d(g)
        self.assertIs(pie.zona, Zone.MANO)

    # ------------------------------------------------------------------
    # 2085 Gigantes de la Frontera
    # ------------------------------------------------------------------
    def test_c2085_reduccion_por_mostrar_dos_armas_totems_mano_y_cementerio(self):
        g = _nuevo_juego(11817)
        st = g.state
        gigantes = colocar_libertadores(g, P0, 2085, Zone.MANO)  # C:4
        arma_mano = colocar_libertadores(g, P0, 2012, Zone.MANO)
        totem_cem = colocar_libertadores(g, P0, 2013, Zone.CEMENTERIO)
        _dar_oros(g, P0, 2)

        accs = g.acciones_legales(P0)
        self.assertTrue(any(a.tipo is ActionType.JUGAR_CARTA and a.uid == gigantes.uid for a in accs))

        g.aplicar(Action.jugar(gigantes.uid))
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertEqual(pend.minimo, 2)
        self.assertEqual(pend.maximo, 2)
        # Intentar cerrar con solo 1 carta debe rechazarse (exige 2)
        g.aplicar(Action.elegir_cartas((arma_mano.uid,)))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((arma_mano.uid,)))
        g.aplicar(Action.elegir_cartas((arma_mano.uid, totem_cem.uid)))
        _cerrar_paso_d(g)

        self.assertIs(gigantes.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(st.jugadores[P0].oro_pagado), 2)
        self.assertIs(arma_mano.zona, Zone.MANO)
        self.assertIs(totem_cem.zona, Zone.CEMENTERIO)

    def test_c2085_etb_baraja_hasta_una_no_oro_y_roba_tres(self):
        g = _nuevo_juego(11818)
        st = g.state
        gigantes = colocar_libertadores(g, P0, 2085, Zone.MANO)
        op_totem = colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        op_oro = st.oro_de_prueba(P1)
        _dar_oros(g, P0, 4)
        mano_ini = len(st.jugadores[P0].mano) - 1

        g.aplicar(Action.jugar(gigantes.uid))
        _cerrar_paso_d(g)
        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(op_totem.uid, pend.candidatos)
        self.assertNotIn(op_oro.uid, pend.candidatos)
        g.aplicar(Action.elegir_cartas((op_totem.uid,)))
        _cerrar_paso_d(g)

        self.assertIs(op_totem.zona, Zone.CASTILLO)
        self.assertEqual(len(st.jugadores[P0].mano), mano_ini + 3)

    def test_c2085_continua_aliados_coste_3_o_mas_mas1_indestructible_indesterrable(self):
        g = _nuevo_juego(11819)
        gigantes = colocar_libertadores(g, P0, 2085, Zone.LINEA_DEFENSA)  # C:4 F:4
        aliado_c3 = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)  # C:3 F:6
        aliado_c2 = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)  # C:2 F:4
        op_c3 = colocar_libertadores(g, P1, 2003, Zone.LINEA_DEFENSA)

        self.assertEqual(g.fuerza_efectiva(gigantes), 5)
        self.assertTrue(g.es_indestructible(gigantes))
        self.assertTrue(g.es_indesterrable(gigantes))

        self.assertEqual(g.fuerza_efectiva(aliado_c3), 7)
        self.assertTrue(g.es_indestructible(aliado_c3))
        self.assertTrue(g.es_indesterrable(aliado_c3))

        self.assertEqual(g.fuerza_efectiva(aliado_c2), 4)
        self.assertFalse(g.es_indestructible(aliado_c2))
        self.assertEqual(g.fuerza_efectiva(op_c3), 6)


if __name__ == "__main__":
    unittest.main()
