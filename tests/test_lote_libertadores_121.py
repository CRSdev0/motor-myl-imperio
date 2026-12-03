"""Lote 121 de Libertadores: 6 cartas (2045, 2053, 2067, 2109, 2161, 2195)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, ActionType, Zone  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.continuas import keywords_con_auras, puede_jugar_carta, silenciada  # noqa: E402
from myl.engine.costes import Coste, pagar_accion  # noqa: E402
from myl.engine.efectos import _flags_keyword, desterrar, destruir  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, partida_libertadores, relleno_libertadores,
)

P0, P1 = 0, 1

_EXCLUIR_RELLENO = (
    2045, 2053, 2067, 2109, 2161, 2195,
    2001, 2002, 2019, 2028, 2031, 2049, 2078, 2082, 2115, 2142, 2154, 2166, 2246,
)


def _nuevo_juego(seed: int = 121):
    g = partida_libertadores(seed=seed)
    relleno_libertadores(g, P0, Zone.CASTILLO, 14, excluir=_EXCLUIR_RELLENO)
    relleno_libertadores(g, P1, Zone.CASTILLO, 14, excluir=_EXCLUIR_RELLENO)
    return g


def _dar_oros(g, jugador: int, n: int):
    return [g.state.oro_de_prueba(jugador) for _ in range(n)]


def _cerrar_paso_d(g, max_pasos: int = 12) -> None:
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            break


def _avanzar_hasta_vigilia_de(g, jugador: int, max_pasos: int = 120) -> None:
    for _ in range(max_pasos):
        if g.state.ganador is not None:
            return
        g.auto_avanzar()
        if g.state.ganador is not None:
            return
        if (g.state.turno_de == jugador
                and g.state.tp is TP.VIGILIA_LIBRE
                and not g.elecciones):
            return
        if g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(list(e.candidatos[:e.minimo])))
            continue
        legales = g.acciones_legales()
        cand_paso = [
            a for a in legales
            if a.tipo.value.startswith("pasar") or a.tipo.value.startswith("omitir")
        ]
        g.aplicar(cand_paso[0] if cand_paso else legales[-1])


def _avanzar_hasta_siguiente_turno(g, max_pasos: int = 80) -> None:
    turno_ini = g.state.turno
    for _ in range(max_pasos):
        if g.state.ganador is not None or g.state.turno > turno_ini:
            return
        g.auto_avanzar()
        if g.state.ganador is not None or g.state.turno > turno_ini:
            return
        if g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                g.aplicar(Action.elegir_opcion(e.opciones[0]))
            else:
                g.aplicar(Action.elegir_cartas(list(e.candidatos[:e.minimo])))
            continue
        legales = g.acciones_legales()
        cand_paso = [
            a for a in legales
            if a.tipo.value.startswith("pasar") or a.tipo.value.startswith("omitir")
        ]
        g.aplicar(cand_paso[0] if cand_paso else legales[-1])


class TestLoteLibertadores121(unittest.TestCase):
    """Pruebas por cláusula del Lote 121 (2045, 2053, 2067, 2109, 2161, 2195)."""

    # ------------------------------------------------------------------
    # 2045 Carcancho
    # ------------------------------------------------------------------

    def test_c2045_pierde_fuerza_por_aliados_propios(self):
        """Carcancho pierde 1 de Fuerza por cada Aliado que controles (incluyéndose)."""
        g = _nuevo_juego(12101)
        carcancho = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)  # F:6
        self.assertEqual(g.fuerza_efectiva(carcancho), 5)  # 6 - 1
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carcancho), 4)  # 6 - 2
        # Aliados rivales no cuentan.
        colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(carcancho), 4)

    def test_c2045_reanimar_aliado_sin_habilidad(self):
        """Activada 1/turno: pone en juego Aliado de tu Cementerio sin habilidad (sin ETB)."""
        g = _nuevo_juego(12102)
        carcancho = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)
        # Sin Aliados en Cementerio propio no se ofrece la activada de reanimar (índice 0).
        acts0 = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == carcancho.uid and a.objetivo == 0
        ]
        self.assertFalse(acts0)

        pablo = colocar_libertadores(g, P0, 2142, Zone.CEMENTERIO)  # tiene ETB Robar 1
        mano_antes = len(g.state.jugadores[P0].mano)
        acts0 = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == carcancho.uid and a.objetivo == 0
        ]
        self.assertTrue(acts0)
        g.aplicar(acts0[0])
        _cerrar_paso_d(g)

        self.assertIs(pablo.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(silenciada(g, pablo))
        # No disparó ETB impreso de Pablo Pincheira.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

    def test_c2045_descartar_o_destruir_para_destruir_menor_igual_fuerza(self):
        """Activada modal 1/turno: Descartar (F impresa) o Destruir (F efectiva) Aliado propio -> Destruir Aliado <= F."""
        g = _nuevo_juego(12103)
        carcancho = colocar_libertadores(g, P0, 2045, Zone.LINEA_DEFENSA)  # F efectiva = 5
        aliado_mano = colocar_libertadores(g, P0, 2142, Zone.MANO)  # Pablo Pincheira F:2
        rival_f2 = colocar_libertadores(g, P1, 2142, Zone.LINEA_DEFENSA)  # F:2 (elegible)
        rival_f5 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # Mocha Dick F:5 (no elegible con F:2)

        # Rama Descartar (índice 1 en activadas expandidas).
        acts_desc = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == carcancho.uid
            and a.objetivo == 1
        ]
        self.assertTrue(acts_desc)
        g.aplicar(acts_desc[0])
        _cerrar_paso_d(g)
        if g.elecciones:
            self.assertIn(rival_f2.uid, g.elecciones[0].candidatos)
            self.assertNotIn(rival_f5.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([rival_f2.uid]))

        self.assertIs(aliado_mano.zona, Zone.CEMENTERIO)
        self.assertIs(rival_f2.zona, Zone.CEMENTERIO)
        self.assertIs(rival_f5.zona, Zone.LINEA_DEFENSA)

        # En una partida aparte probamos la rama Destruir con el propio Carcancho (F efectiva = 5 -> destruye rival F:5).
        g2 = _nuevo_juego(12104)
        carc2 = colocar_libertadores(g2, P0, 2045, Zone.LINEA_DEFENSA)  # F efectiva = 5
        rival2_f5 = colocar_libertadores(g2, P1, 2001, Zone.LINEA_DEFENSA)  # F:5
        acts_dest = [
            a for a in g2.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == carc2.uid
            and a.objetivo == 2
        ]
        self.assertTrue(acts_dest)
        g2.aplicar(acts_dest[0])
        _cerrar_paso_d(g2)
        if g2.elecciones:
            self.assertIn(rival2_f5.uid, g2.elecciones[0].candidatos)
            g2.aplicar(Action.elegir_cartas([rival2_f5.uid]))
        self.assertIs(carc2.zona, Zone.CEMENTERIO)
        self.assertIs(rival2_f5.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # 2053 Amaru
    # ------------------------------------------------------------------

    def test_c2053_indestructible_y_reduce_coste_por_oros_minimo_2(self):
        """Amaru es Indestructible y reduce su coste en 1 por cada Oro controlado (mínimo 2)."""
        g = _nuevo_juego(12105)
        amaru = colocar_libertadores(g, P0, 2053, Zone.MANO)  # coste impreso 5
        self.assertEqual(g.coste_efectivo(amaru, jugador=P0), 5)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        self.assertEqual(g.coste_efectivo(amaru, jugador=P0), 3)  # 5 - 2
        # Con 5 Oros no baja de 2.
        for _ in range(3):
            colocar_libertadores(g, P0, 2082, Zone.ORO_PAGADO)
        self.assertEqual(g.coste_efectivo(amaru, jugador=P0), 2)

        g.aplicar(Action.jugar(amaru.uid))
        _cerrar_paso_d(g)
        self.assertIs(amaru.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(amaru))

    def test_c2053_concede_barajar_cementerio_a_aliados_coste_3_o_mas(self):
        """Tus Aliados de coste >= 3 (incluido Amaru) ganan activada 1/turno en Vigilia de Barajar hasta 3 del Cementerio."""
        g = _nuevo_juego(12106)
        amaru = colocar_libertadores(g, P0, 2053, Zone.LINEA_DEFENSA)  # C:5 >= 3
        aliado_c3 = colocar_libertadores(g, P0, 2109, Zone.LINEA_DEFENSA)  # Isabel Riquelme C:4 >= 3
        aliado_c2 = colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # Mocha Dick C:2 < 3
        cem1 = colocar_libertadores(g, P0, 2031, Zone.CEMENTERIO)
        cem2 = colocar_libertadores(g, P0, 2078, Zone.CEMENTERIO)

        acts = g.acciones_legales()
        # Amaru e Isabel Riquelme ganan la activada; Mocha Dick (coste 2) NO.
        act_amaru = [a for a in acts if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == amaru.uid]
        act_c3 = [a for a in acts if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == aliado_c3.uid]
        self.assertTrue(act_amaru)
        self.assertTrue(act_c3)
        self.assertFalse(any(
            d.get("clave") == "activada:amaru_concedida_barajar_3"
            for d in g._activadas_de(aliado_c2)
        ))

        g.aplicar(act_amaru[0])
        _cerrar_paso_d(g)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        self.assertIs(cem1.zona, Zone.CASTILLO)
        self.assertIs(cem2.zona, Zone.CASTILLO)

    def test_c2053_concesion_cesa_al_salir_amaru(self):
        """Al salir Amaru del juego, los Aliados de coste >= 3 pierden la activada concedida."""
        g = _nuevo_juego(12107)
        amaru = colocar_libertadores(g, P0, 2053, Zone.LINEA_DEFENSA)
        aliado_c3 = colocar_libertadores(g, P0, 2109, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2031, Zone.CEMENTERIO)

        self.assertTrue(any(
            a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == aliado_c3.uid
            for a in g.acciones_legales()
        ))
        g.state.mover(amaru, Zone.DESTIERRO, razon="test")
        self.assertFalse(any(
            a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == aliado_c3.uid
            for a in g.acciones_legales()
        ))

    # ------------------------------------------------------------------
    # 2067 Brujo de Salamanca
    # ------------------------------------------------------------------

    def test_c2067_desterrado_por_sacerdote_nombra_y_prohibe_jugar_ambos(self):
        """Al ser puesto en Destierro por habilidad de Aliado Sacerdote, nombra una carta y prohíbe jugarla a ambos."""
        g = _nuevo_juego(12108)
        sacerdote = colocar_libertadores(g, P0, 2109, Zone.LINEA_DEFENSA)  # Isabel Riquelme (Sacerdote)
        brujo = colocar_libertadores(g, P0, 2067, Zone.LINEA_DEFENSA)

        desterrar(g, P0, carta=brujo.uid, fuente=sacerdote)
        self.assertIs(brujo.zona, Zone.DESTIERRO)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("Mocha Dick"))

        mocha_p0 = colocar_libertadores(g, P0, 2001, Zone.MANO)
        mocha_p1 = colocar_libertadores(g, P1, 2001, Zone.MANO)
        self.assertFalse(puede_jugar_carta(g, P0, mocha_p0)[0])
        self.assertFalse(puede_jugar_carta(g, P1, mocha_p1)[0])

    def test_c2067_desterrado_como_coste_de_sacerdote_dispara(self):
        """Desterrar Brujo de Salamanca como COSTE de un Aliado Sacerdote también dispara (CP-059)."""
        g = _nuevo_juego(12109)
        sacerdote = colocar_libertadores(g, P0, 2109, Zone.LINEA_DEFENSA)
        brujo = colocar_libertadores(g, P0, 2067, Zone.MANO)

        pagar_accion(
            g, P0,
            Coste(accion="desterrar", zona=Zone.MANO, n=1, seleccion=[brujo.uid]),
            fuente=sacerdote,
        )
        self.assertIs(brujo.zona, Zone.DESTIERRO)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("Mocha Dick"))
        mocha = colocar_libertadores(g, P1, 2001, Zone.MANO)
        self.assertFalse(puede_jugar_carta(g, P1, mocha)[0])

    def test_c2067_oponente_paga_1_oro_para_barajar_desde_destierro_y_libera(self):
        """El oponente paga 1 Oro para barajar Brujo de Salamanca desde tu Destierro y libera la prohibición."""
        g = _nuevo_juego(12110)
        sacerdote = colocar_libertadores(g, P0, 2109, Zone.LINEA_DEFENSA)
        brujo = colocar_libertadores(g, P0, 2067, Zone.LINEA_DEFENSA)

        desterrar(g, P0, carta=brujo.uid, fuente=sacerdote)
        g.aplicar(Action.elegir_opcion("Mocha Dick"))
        # El dueño (P0) NO puede activar la habilidad del oponente.
        _dar_oros(g, P0, 2)
        self.assertFalse(any(
            a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == brujo.uid
            for a in g.acciones_legales()
        ))

        # Avanzar a Vigilia de P1; P1 con 1 Oro SÍ puede activarla.
        _avanzar_hasta_vigilia_de(g, P1)
        self.assertEqual(g.state.turno_de, P1)
        _dar_oros(g, P1, 1)
        acts_p1 = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == brujo.uid
        ]
        self.assertTrue(acts_p1)
        g.aplicar(acts_p1[0])
        _cerrar_paso_d(g)

        self.assertIs(brujo.zona, Zone.CASTILLO)
        self.assertEqual(brujo.owner, P0)
        # Al salir del Destierro, la prohibición cesa.
        mocha_p1 = colocar_libertadores(g, P1, 2001, Zone.MANO)
        self.assertTrue(puede_jugar_carta(g, P1, mocha_p1)[0])

    # ------------------------------------------------------------------
    # 2109 Isabel Riquelme
    # ------------------------------------------------------------------

    def test_c2109_etb_convierte_todas_oponentes_incluidos_oros_sin_habilidad(self):
        """ETB: convierte todas las cartas oponentes en juego (incluidos Oros) en cartas del mismo tipo sin habilidad."""
        g = _nuevo_juego(12111)
        _dar_oros(g, P0, 4)
        isabel = colocar_libertadores(g, P0, 2109, Zone.MANO)
        rival_aliado = colocar_libertadores(g, P1, 2049, Zone.LINEA_DEFENSA)
        rival_oro = colocar_libertadores(g, P1, 2082, Zone.RESERVA_ORO)
        propio_aliado = colocar_libertadores(g, P0, 2049, Zone.LINEA_DEFENSA)

        g.aplicar(Action.jugar(isabel.uid))
        _cerrar_paso_d(g)

        self.assertTrue(silenciada(g, rival_aliado))
        self.assertIs(g.state.tipo_efectivo(rival_aliado), CardType.ALIADO)
        self.assertTrue(silenciada(g, rival_oro))
        self.assertIs(g.state.tipo_efectivo(rival_oro), CardType.ORO)
        self.assertFalse(silenciada(g, propio_aliado))

    def test_c2109_respuesta_desde_mano_previene_afectar_aliado(self):
        """Paso D desde Mano: pagar 1 Oro y desterrar Isabel previene que un Aliado sea afectado por efecto oponente."""
        g = _nuevo_juego(12112)
        isabel = colocar_libertadores(g, P1, 2109, Zone.MANO)
        _dar_oros(g, P1, 1)
        aliado_p1 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)  # para que 2115 pueda elegir aliado propio + rival
        _dar_oros(g, P0, 2)
        talisman = colocar_libertadores(g, P0, 2115, Zone.MANO)

        g.aplicar(Action.jugar(talisman.uid))
        while g.elecciones and g.elecciones[0].tipo.value == "cartas":
            e = g.elecciones[0]
            pick = aliado_p1.uid if aliado_p1.uid in e.candidatos else e.candidatos[0]
            g.aplicar(Action.elegir_cartas([pick]))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        acts_isabel = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == isabel.uid
        ]
        self.assertTrue(acts_isabel)
        g.aplicar(acts_isabel[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([aliado_p1.uid]))
        _cerrar_paso_d(g)

        self.assertIs(isabel.zona, Zone.DESTIERRO)
        self.assertIs(aliado_p1.zona, Zone.LINEA_DEFENSA)

    def test_c2109_respuesta_desde_cementerio_previene_afectar_aliado(self):
        """Paso D desde Cementerio: pagar 1 Oro y desterrar Isabel desde Cementerio previene afectar Aliado."""
        g = _nuevo_juego(12113)
        isabel = colocar_libertadores(g, P1, 2109, Zone.CEMENTERIO)
        _dar_oros(g, P1, 1)
        aliado_p1 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA)
        _dar_oros(g, P0, 2)
        talisman = colocar_libertadores(g, P0, 2115, Zone.MANO)

        g.aplicar(Action.jugar(talisman.uid))
        while g.elecciones and g.elecciones[0].tipo.value == "cartas":
            e = g.elecciones[0]
            pick = aliado_p1.uid if aliado_p1.uid in e.candidatos else e.candidatos[0]
            g.aplicar(Action.elegir_cartas([pick]))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        acts_isabel = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == isabel.uid
        ]
        self.assertTrue(acts_isabel)
        g.aplicar(acts_isabel[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas([aliado_p1.uid]))
        _cerrar_paso_d(g)

        self.assertIs(isabel.zona, Zone.DESTIERRO)
        self.assertIs(aliado_p1.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # 2161 Mina Maldita
    # ------------------------------------------------------------------

    def test_c2161_etb_destierra_oponentes_coste_2_o_menos_no_oros(self):
        """ETB: destierra todas las cartas oponentes no Oro de coste <= 2 (no Oros, no coste 3+)."""
        g = _nuevo_juego(12114)
        _dar_oros(g, P0, 4)
        mina = colocar_libertadores(g, P0, 2161, Zone.MANO)
        rival_c2 = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)  # C:2 -> Destierro
        rival_c3 = colocar_libertadores(g, P1, 2109, Zone.LINEA_DEFENSA)  # C:4 -> queda
        rival_oro = colocar_libertadores(g, P1, 2082, Zone.RESERVA_ORO)   # Oro -> queda

        g.aplicar(Action.jugar(mina.uid))
        _cerrar_paso_d(g)

        self.assertIs(rival_c2.zona, Zone.DESTIERRO)
        self.assertIs(rival_c3.zona, Zone.LINEA_DEFENSA)
        self.assertIs(rival_oro.zona, Zone.RESERVA_ORO)

    def test_c2161_activada_modal_roba_dos(self):
        """Activada modal 1/turno opción 0: Roba 2 cartas."""
        g = _nuevo_juego(12115)
        mina = colocar_libertadores(g, P0, 2161, Zone.LINEA_APOYO)
        mano_antes = len(g.state.jugadores[P0].mano)
        acts = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mina.uid and a.objetivo == 0
        ]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        _cerrar_paso_d(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 2)

    def test_c2161_activada_modal_roba_carta_mano_rival_como_oro_pagado(self):
        """Activada modal 1/turno opción 1: carta al azar de Mano rival -> Oro sin habilidad en tu Oro Pagado."""
        g = _nuevo_juego(12116)
        mina = colocar_libertadores(g, P0, 2161, Zone.LINEA_APOYO)
        # Sin cartas en Mano rival, opción 1 no se ofrece.
        self.assertFalse(any(
            a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mina.uid and a.objetivo == 1
            for a in g.acciones_legales()
        ))

        carta_rival = colocar_libertadores(g, P1, 2001, Zone.MANO)
        acts = [
            a for a in g.acciones_legales()
            if a.tipo is ActionType.ACTIVAR_HABILIDAD and a.uid == mina.uid and a.objetivo == 1
        ]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        _cerrar_paso_d(g)

        self.assertIs(carta_rival.zona, Zone.ORO_PAGADO)
        self.assertEqual(carta_rival.controller, P0)
        self.assertIs(g.state.tipo_efectivo(carta_rival), CardType.ORO)
        self.assertTrue(silenciada(g, carta_rival))

    # ------------------------------------------------------------------
    # 2195 ¡Al Abordaje Muchachos!
    # ------------------------------------------------------------------

    def test_c2195_convierte_hasta_oros_ambos_en_aliados_f3_furia_no_salen_guerra(self):
        """Convierte hasta tantos del Cementerio como Oros reales en juego (ambos) en Aliados F:3 Furia no salen en Guerra."""
        g = _nuevo_juego(12117)
        # 2 Oros reales de P0 + 1 Oro real de P1 = 3 Oros reales (Oros de prueba no cuentan).
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        colocar_libertadores(g, P1, 2082, Zone.RESERVA_ORO)
        _dar_oros(g, P0, 2)  # Oros de prueba (no cuentan para N)
        cem1 = colocar_libertadores(g, P0, 2031, Zone.CEMENTERIO)
        cem2 = colocar_libertadores(g, P0, 2078, Zone.CEMENTERIO)
        cem3 = colocar_libertadores(g, P0, 2142, Zone.CEMENTERIO)
        cem4 = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        abordaje = colocar_libertadores(g, P0, 2195, Zone.MANO)

        g.aplicar(Action.jugar(abordaje.uid))
        _cerrar_paso_d(g)
        self.assertTrue(g.elecciones)
        # Máximo = 3 (Oros reales de ambos jugadores, ignorando Oros de prueba).
        self.assertEqual(g.elecciones[0].maximo, 3)
        g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))

        for inst in (cem1, cem2):
            self.assertIs(inst.zona, Zone.LINEA_DEFENSA)
            self.assertIs(g.state.tipo_efectivo(inst), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(inst), 3)
            self.assertTrue(bool(keywords_con_auras(g, inst) & _flags_keyword("furia")))
        self.assertIs(cem3.zona, Zone.CEMENTERIO)
        self.assertIs(cem4.zona, Zone.CEMENTERIO)

        # En Guerra de Talismanes NO pueden salir del juego.
        g.state.tp = TP.GUERRA_TALISMANES
        destruir(g, P1, carta=cem1.uid, a="todos")
        self.assertIs(cem1.zona, Zone.LINEA_DEFENSA)

    def test_c2195_fase_final_baraja_supervivientes_y_roba_tres_una_vez(self):
        """En Fase Final, baraja solo los supervivientes en juego y Roba 3 UNA SOLA VEZ."""
        g = _nuevo_juego(12118)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        colocar_libertadores(g, P0, 2082, Zone.RESERVA_ORO)
        cem1 = colocar_libertadores(g, P0, 2031, Zone.CEMENTERIO)
        cem2 = colocar_libertadores(g, P0, 2078, Zone.CEMENTERIO)
        abordaje = colocar_libertadores(g, P0, 2195, Zone.MANO)

        g.aplicar(Action.jugar(abordaje.uid))
        _cerrar_paso_d(g)
        g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([cem1.uid, cem2.uid]))
        # cem2 sale antes de Fase Final -> no se baraja; cem1 sobrevive -> se baraja.
        g.state.mover(cem2, Zone.DESTIERRO, razon="test")
        mano_antes_ff = len(g.state.jugadores[P0].mano)

        _avanzar_hasta_siguiente_turno(g)
        self.assertIs(cem1.zona, Zone.CASTILLO)
        self.assertIs(cem2.zona, Zone.DESTIERRO)
        # Robó 3 por ¡Al Abordaje! + 1 obligatorio de Fase Final = +4 cartas (respetando tope mano 8).
        self.assertEqual(len(g.state.jugadores[P0].mano), min(8, mano_antes_ff + 4))

    def test_c2195_jugable_con_cementerio_vacio_roba_tres_en_fase_final(self):
        """¡Al Abordaje Muchachos! es jugable con Cementerio vacío y Roba 3 en Fase Final."""
        g = _nuevo_juego(12119)
        _dar_oros(g, P0, 2)
        abordaje = colocar_libertadores(g, P0, 2195, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 0)

        g.aplicar(Action.jugar(abordaje.uid))
        _cerrar_paso_d(g)
        mano_antes_ff = len(g.state.jugadores[P0].mano)
        _avanzar_hasta_siguiente_turno(g)
        # +3 de ¡Al Abordaje! +1 de Fase Final = +4.
        self.assertEqual(len(g.state.jugadores[P0].mano), min(8, mano_antes_ff + 4))


if __name__ == "__main__":
    unittest.main()
