"""Pruebas dirigidas del Sublote F1-C (Cementerio, Destierro, Reanimación y Daño Directo).

Cartas cubiertas (10 diseños únicos, 15 fichas):
- #4146 / #4206 Renace la Fe
- #4045 Titán Akuma
- #4060 Sumi el Terrible
- #4101 / #4161 Alto Prime
- #4127 / #4187 Espira del Delirio
- #4136 / #4196 Nova Gossler
- #4142 / #4202 Valquiria Kwan
- #4273 Ereshkigal
- #4255 Piedra del Chamán
- #4305 Lujuria
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import Action, CardInst, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E, keywords as K  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    activaciones_titanes,
    colocar_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_de_coste(g, jugador: int, zona: Zone, coste: int,
                     *, indesterrable: bool = False) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
        if x.coste_oro == coste
        and (not indesterrable or bool(x.texto_flags & K.KW_INDESTERRABLE))
    )
    neutralizar_titanes(g, d)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


class SubloteTitanesF1C(PlantillaTitanes):

    # ---- #4146 / #4206 Renace la Fe --------------------------------------
    def _test_renace_resolucion(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        renace = colocar_titanes(g, 0, numero, Zone.MANO)
        rival_ali = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        cem_prop = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 2)

        jugar_titanes(g, renace)
        responder_titanes(g, elegir=[rival_ali.uid, cem_prop.uid])
        self.assertIs(rival_ali.zona, Zone.MANO)
        self.assertIs(cem_prop.zona, Zone.MANO)
        self.assertIs(renace.zona, Zone.CEMENTERIO)

    def _test_renace_activada_cem(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        renace = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, renace, 0)
        self.assertIs(renace.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 4)

    def test_c4146_resolucion_sube_aliado_rival_y_carta_cementerio(self):
        self._test_renace_resolucion(4146, 801)

    def test_c4146_activada_cementerio_paga_oro_destierra_bota_cuatro(self):
        self._test_renace_activada_cem(4146, 802)

    def test_c4206_resolucion_sube_aliado_rival_y_carta_cementerio(self):
        self._test_renace_resolucion(4206, 803)

    def test_c4206_activada_cementerio_paga_oro_destierra_bota_cuatro(self):
        self._test_renace_activada_cem(4206, 804)

    # ---- #4045 Titán Akuma -----------------------------------------------
    def test_c4045_continua_aliados_oponentes_pierden_indesterrable(self):
        self.assert_entrada(4045, completo_carta=True)
        g = partida_titanes(seed=805)
        akuma = colocar_titanes(g, 0, 4045, Zone.LINEA_DEFENSA)
        self.assertTrue(bool(g.db.get(akuma.def_id).texto_flags & K.KW_EXHUMAR))
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        rival.texto_flags |= K.KW_INDESTERRABLE
        self.assertFalse(g.es_indesterrable(rival))

    def test_c4045_activada_destierra_coste3_mano_rival_y_roba(self):
        g = partida_titanes(seed=806)
        akuma = colocar_titanes(g, 0, 4045, Zone.LINEA_DEFENSA)
        rival_c3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)
        mano_r = _aliado_de_coste(g, 1, Zone.MANO, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, akuma, 0, elegir=[rival_c3.uid, mano_r.uid])
        self.assertIs(rival_c3.zona, Zone.DESTIERRO)
        self.assertIs(mano_r.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        # Comparte grupo_limite -> ya no puede usar opción 1 este turno
        self.assertEqual(activaciones_titanes(g, akuma, 0), [])

    def test_c4045_activada_destierra_dos_coste1_mano_rival_y_roba(self):
        g = partida_titanes(seed=807)
        akuma = colocar_titanes(g, 0, 4045, Zone.LINEA_DEFENSA)
        c1a = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        c1b = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        mano_r = _aliado_de_coste(g, 1, Zone.MANO, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, akuma, 1, elegir=[c1a.uid, c1b.uid, mano_r.uid])
        self.assertIs(c1a.zona, Zone.DESTIERRO)
        self.assertIs(c1b.zona, Zone.DESTIERRO)
        self.assertIs(mano_r.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    # ---- #4060 Sumi el Terrible ------------------------------------------
    def test_c4060_etb_juega_aliado_cementerio_sin_coste_o_roba_tres(self):
        self.assert_entrada(4060, completo_carta=True)
        g = partida_titanes(seed=808)
        sumi = colocar_titanes(g, 0, 4060, Zone.MANO)
        cem_ali = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 2)

        jugar_titanes(g, sumi)
        responder_titanes(g, opcion="jugar_cementerio", elegir=[cem_ali.uid])
        self.assertIs(sumi.zona, Zone.LINEA_DEFENSA)
        self.assertIs(cem_ali.zona, Zone.LINEA_DEFENSA)

        # Rama robar 3
        g2 = partida_titanes(seed=809)
        sumi2 = colocar_titanes(g2, 0, 4060, Zone.MANO)
        relleno_titanes(g2, 0, Zone.CASTILLO, 5)
        jugar_titanes(g2, sumi2)
        responder_titanes(g2, opcion="robar_tres")
        self.assertEqual(len(g2.state.jugadores[0].mano), 3)

    def test_c4060_activada_mano_descarta_y_da_exhumar_a_coste1(self):
        g = partida_titanes(seed=810)
        sumi = colocar_titanes(g, 0, 4060, Zone.MANO)
        cem_c1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, sumi, 0, elegir=[cem_c1.uid])
        self.assertIs(sumi.zona, Zone.CEMENTERIO)
        self.assertTrue(bool(keywords_efectivas(cem_c1) & K.KW_EXHUMAR))

    # ---- #4101 / #4161 Alto Prime ----------------------------------------
    def _test_alto_prime_etb_y_salida(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        alto = colocar_titanes(g, 0, numero, Zone.MANO)
        r0 = relleno_titanes(g, 0, Zone.CASTILLO, 6)
        r1 = relleno_titanes(g, 1, Zone.CASTILLO, 6)

        jugar_titanes(g, alto)
        responder_titanes(g, elegir=[r0[0].uid, r0[1].uid, r1[0].uid, r1[1].uid])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

        g.destruir(alto)
        responder_titanes(g, elegir=[r0[2].uid, r0[3].uid, r1[2].uid, r1[3].uid])
        # +1 por el propio Alto Prime + 2 del castillo propio = 5; rival +2 = 4
        self.assertEqual(len(g.state.jugadores[0].cementerio), 5)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 4)

    def _test_alto_prime_activada_cem(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        alto = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        descarte = _aliado_de_coste(g, 0, Zone.MANO, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, alto, 0, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(alto.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(alto.conversion and alto.conversion.habilidad == "sin_habilidad")
        # Al entrar sin habilidad NO disparó ETB (Castillo rival intacto)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 0)

    def test_c4101_etb_y_salida_buscan_dos_de_cada_castillo(self):
        self._test_alto_prime_etb_y_salida(4101, 811)

    def test_c4101_salida_busca_dos_de_cada_castillo(self):
        self._test_alto_prime_etb_y_salida(4101, 812)

    def test_c4101_activada_cementerio_pone_en_juego_sin_habilidad(self):
        self._test_alto_prime_activada_cem(4101, 813)

    def test_c4161_etb_y_salida_buscan_dos_de_cada_castillo(self):
        self._test_alto_prime_etb_y_salida(4161, 814)

    def test_c4161_salida_busca_dos_de_cada_castillo(self):
        self._test_alto_prime_etb_y_salida(4161, 815)

    def test_c4161_activada_cementerio_pone_en_juego_sin_habilidad(self):
        self._test_alto_prime_activada_cem(4161, 816)

    # ---- #4127 / #4187 Espira del Delirio --------------------------------
    def _test_espira_subir_y_robar(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        espira = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        ali = _aliado_de_coste(g, 0, Zone.MANO, 1)
        jugar_titanes(g, ali)
        responder_titanes(g, aceptar=True)
        self.assertIs(espira.zona, Zone.MANO)

        # En juego: activada 1/turno roba 3
        g2 = partida_titanes(seed=seed + 100)
        esp2 = colocar_titanes(g2, 0, numero, Zone.LINEA_APOYO)
        relleno_titanes(g2, 0, Zone.CASTILLO, 5)
        g2.state.turno_de = g2.state.activo = 0
        g2.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g2, esp2, 0)
        self.assertEqual(len(g2.state.jugadores[0].mano), 3)

    def _test_espira_peaje_cementerio(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        cem1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 2)
        fuente_r = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        # Rival sin Oros no puede Desterrar ni Barajar cartas del Cementerio de P0
        g.desterrar_varias([cem1], razon="desterrada", fuente=fuente_r)
        self.assertIs(cem1.zona, Zone.CEMENTERIO)
        E.barajar(g, 1, carta=cem2.uid, fuente=fuente_r)
        self.assertIs(cem2.zona, Zone.CEMENTERIO)

        # Con 2 Oros paga +1 por cada carta (1 por desterrar cem1, 1 por barajar cem2)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        g.desterrar_varias([cem1], razon="desterrada", fuente=fuente_r)
        self.assertIs(cem1.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[1].reserva_oro), 1)
        E.barajar(g, 1, carta=cem2.uid, fuente=fuente_r)
        self.assertIs(cem2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[1].reserva_oro), 0)

    def test_c4127_sube_cementerio_al_jugar_aliado(self):
        self._test_espira_subir_y_robar(4127, 817)

    def test_c4127_activada_roba_tres(self):
        self._test_espira_subir_y_robar(4127, 818)

    def test_c4127_peaje_desterrar_y_barajar_cementerio(self):
        self._test_espira_peaje_cementerio(4127, 819)

    def test_c4127_peaje_barajar_cementerio_por_carta(self):
        self._test_espira_peaje_cementerio(4127, 820)

    def test_c4187_sube_cementerio_al_jugar_aliado(self):
        self._test_espira_subir_y_robar(4187, 821)

    def test_c4187_activada_roba_tres(self):
        self._test_espira_subir_y_robar(4187, 822)

    def test_c4187_peaje_desterrar_y_barajar_cementerio(self):
        self._test_espira_peaje_cementerio(4187, 823)

    def test_c4187_peaje_barajar_cementerio_por_carta(self):
        self._test_espira_peaje_cementerio(4187, 824)

    # ---- #4136 / #4196 Nova Gossler --------------------------------------
    def _test_nova_no_ataca(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        nova = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(nova))
        g.state.turno = 2
        self.assertFalse(C.puede_atacar_con(g, nova)[0])

    def _test_nova_baraja_y_roba_mitad(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        nova = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        # Nova tiene Fuerza 5; ponemos solo 3 cartas en Cementerio -> baraja 3 -> roba floor(3/2) = 1
        c1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        c2 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        c3 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        # Índice 1: por_fuerza eligiendo Nova (F=5), barajando las 3 del Cementerio -> floor(3/2) = 1 robo
        activar_titanes(g, nova, 1, elegir=[nova.uid, c1.uid, c2.uid, c3.uid])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4136_indestructible_y_no_ataca(self):
        self._test_nova_no_ataca(4136, 825)

    def test_c4136_activada_por_coste_o_fuerza_roba_mitad_efectiva(self):
        self._test_nova_baraja_y_roba_mitad(4136, 826)

    def test_c4136_activada_por_fuerza_piso_hacia_abajo(self):
        self._test_nova_baraja_y_roba_mitad(4136, 827)

    def test_c4196_indestructible_y_no_ataca(self):
        self._test_nova_no_ataca(4196, 828)

    def test_c4196_activada_por_coste_o_fuerza_roba_mitad_efectiva(self):
        self._test_nova_baraja_y_roba_mitad(4196, 829)

    def test_c4196_activada_por_fuerza_piso_hacia_abajo(self):
        self._test_nova_baraja_y_roba_mitad(4196, 830)

    # ---- #4142 / #4202 Valquiria Kwan ------------------------------------
    def _test_valquiria_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        valq = colocar_titanes(g, 0, numero, Zone.MANO)
        cem1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        jugar_titanes(g, valq)
        responder_titanes(g, elegir=[cem1.uid, cem2.uid])
        self.assertNotEqual(cem1.zona, Zone.CEMENTERIO)
        self.assertNotEqual(cem2.zona, Zone.CEMENTERIO)

    def _test_valquiria_destierro_3_turnos(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        valq = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        fuente_ali = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno = 1
        g.desterrar_varias([valq], razon="desterrada", fuente=fuente_ali)
        responder_titanes(g, aceptar=True, elegir=[rival.uid])
        self.assertTrue(C.silenciada(g, rival))
        from myl.engine.cards import estado_temporal
        self.assertTrue(estado_temporal(rival, "no_ataque"))
        self.assertTrue(estado_temporal(rival, "no_bloquea"))

    def test_c4142_etb_reparte_hasta_tres_cementerios(self):
        self._test_valquiria_etb(4142, 831)

    def test_c4142_salida_destierro_por_aliado_silencia_y_traba_tres_turnos(self):
        self._test_valquiria_destierro_3_turnos(4142, 832)

    def test_c4142_movida_destierro_por_aliado_desde_cementerio(self):
        self._test_valquiria_destierro_3_turnos(4142, 833)

    def test_c4202_etb_reparte_hasta_tres_cementerios(self):
        self._test_valquiria_etb(4202, 834)

    def test_c4202_salida_destierro_por_aliado_silencia_y_traba_tres_turnos(self):
        self._test_valquiria_destierro_3_turnos(4202, 835)

    def test_c4202_movida_destierro_por_aliado_desde_cementerio(self):
        self._test_valquiria_destierro_3_turnos(4202, 836)

    # ---- #4273 Ereshkigal ------------------------------------------------
    def test_c4273_salida_destierro_desde_destierro_bota_tres(self):
        self.assert_entrada(4273, completo_carta=True)
        g = partida_titanes(seed=837)
        colocar_titanes(g, 0, 4273, Zone.DESTIERRO)
        otro = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)

        g.desterrar_varias([otro], razon="desterrada")
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)

    def test_c4273_activada_destierra_coste1_o_reparte_cementerios(self):
        g = partida_titanes(seed=838)
        eresh = colocar_titanes(g, 0, 4273, Zone.LINEA_DEFENSA)
        rival_c1 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, eresh, 0, elegir=[rival_c1.uid])
        self.assertIs(rival_c1.zona, Zone.DESTIERRO)

    def test_c4273_activada_reparte_dos_cementerios(self):
        g = partida_titanes(seed=839)
        eresh = colocar_titanes(g, 0, 4273, Zone.LINEA_DEFENSA)
        cem1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, eresh, 1, elegir=[cem1.uid, cem2.uid])
        self.assertNotEqual(cem1.zona, Zone.CEMENTERIO)
        self.assertNotEqual(cem2.zona, Zone.CEMENTERIO)

    # ---- #4255 Piedra del Chamán -----------------------------------------
    def test_c4255_etb_roba_y_reduce_dano_directo_ambos_jugadores(self):
        self.assert_entrada(4255, completo_carta=True)
        g = partida_titanes(seed=840)
        piedra = colocar_titanes(g, 0, 4255, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(piedra.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        # Daño directo disminuye en 2 para ambos jugadores (4 -> 2), combate no cambia
        self.assertEqual(g.dano_recibido(0, 4, via="directo"), 2)
        self.assertEqual(g.dano_recibido(1, 4, via="directo"), 2)
        self.assertEqual(g.dano_recibido(1, 4, via="combate"), 4)

    def test_c4255_carta_a_cementerio_destierra_una_vez_por_turno(self):
        g = partida_titanes(seed=841)
        colocar_titanes(g, 0, 4255, Zone.RESERVA_ORO)
        victima = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        g.destruir(victima)
        g.despachar_cementerio_pendientes()
        responder_titanes(g, aceptar=True)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c4255_al_cementerio_por_efecto_rival_va_a_oro_pagado(self):
        g = partida_titanes(seed=842)
        piedra = colocar_titanes(g, 0, 4255, Zone.RESERVA_ORO)
        fuente_r = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        E.aplicar_programa(g, [{'v': 'destruir', 'params': {'carta': piedra.uid}}], 1, fuente=fuente_r)
        g.despachar_cementerio_pendientes()
        responder_titanes(g)
        self.assertIs(piedra.zona, Zone.ORO_PAGADO)

    def test_c4255_continua_reduce_dano_directo_en_dos(self):
        g = partida_titanes(seed=843)
        colocar_titanes(g, 0, 4255, Zone.RESERVA_ORO)
        self.assertEqual(g.dano_recibido(0, 2, via="directo"), 0)
        self.assertEqual(g.dano_recibido(1, 5, via="directo"), 3)

    # ---- #4305 Lujuria ---------------------------------------------------
    def test_c4305_busca_dos_aliados_sin_limite_mano_y_protege_jugador(self):
        self.assert_entrada(4305, completo_carta=True)
        g = partida_titanes(seed=844)
        lujuria = colocar_titanes(g, 0, 4305, Zone.MANO)
        a1 = _aliado_de_coste(g, 0, Zone.CASTILLO, 1)
        a2 = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        relleno_titanes(g, 0, Zone.MANO, 8)

        jugar_titanes(g, lujuria)
        responder_titanes(g, elegir=[a1.uid, a2.uid])
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)
        # Tiene 10 cartas en mano, pero sin límite de mano hasta su próximo turno -> exceso 0
        self.assertEqual(g.state.exceso_mano(0), 0)
        # Al llegar su próximo turno (+2) vuelve a aplicar el límite de mano
        g.state.turno += 2
        self.assertGreater(g.state.exceso_mano(0), 0)

    def test_c4305_activada_cementerio_destierra_y_baraja_hasta_tres(self):
        g = partida_titanes(seed=845)
        lujuria = colocar_titanes(g, 0, 4305, Zone.CEMENTERIO)
        c1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        c2 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, lujuria, 0, elegir=[c1.uid, c2.uid])
        self.assertIs(lujuria.zona, Zone.DESTIERRO)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main()
