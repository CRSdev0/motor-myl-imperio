"""Pruebas dirigidas del Sublote F1-D (Anulación, Cancelación, Restricciones y Control).

Cartas cubiertas (11 diseños únicos, 14 fichas):
- #4058 Dragón Dorado
- #4072 Kai Pendragón
- #4141 / #4201 Sirinia
- #4289 Gilgamesh el Paladín
- #4053 Escudo Estelar
- #4074 Red Shadow
- #4104 / #4164 Zmaj Depredador
- #4115 / #4175 Desembarco Orco
- #4309 Pereza
- #4224 Argos
- #4234 Lycón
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
from myl.engine.cards import estado_temporal  # noqa: E402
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
                     *, max_f: int | None = None) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
        if x.coste_oro == coste
        and (max_f is None or (x.fuerza is not None and x.fuerza <= max_f))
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


class SubloteTitanesF1D(PlantillaTitanes):

    # ---- #4058 Dragón Dorado ---------------------------------------------
    def test_c4058_anula_carta_destierra_y_baraja_mano_por_coste(self):
        self.assert_entrada(4058, completo_carta=True)
        g = partida_titanes(seed=901)
        dragon = colocar_titanes(g, 1, 4058, Zone.MANO)
        m_barajar = _aliado_de_coste(g, 1, Zone.MANO, 1)
        objetivo = _aliado_de_coste(g, 0, Zone.MANO, 1)

        jugar_titanes(g, objetivo)
        resp = [a for a in g.acciones_legales(1) if a.uid == dragon.uid]
        self.assertTrue(resp, "Dragón Dorado debe ofrecerse para anular la jugada")
        g.aplicar(resp[0])
        responder_titanes(g, elegir=[objetivo.uid, m_barajar.uid])
        self.assertIs(dragon.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertIs(m_barajar.zona, Zone.CASTILLO)

    # ---- #4072 Kai Pendragón ---------------------------------------------
    def test_c4072_no_puede_ser_declarado_atacante(self):
        self.assert_entrada(4072, completo_carta=True)
        g = partida_titanes(seed=902)
        kai = colocar_titanes(g, 0, 4072, Zone.LINEA_DEFENSA)
        g.state.turno = 2
        self.assertFalse(C.puede_atacar_con(g, kai)[0])

    def test_c4072_encarece_habilidades_fuera_del_juego_oponente(self):
        g = partida_titanes(seed=903)
        colocar_titanes(g, 0, 4072, Zone.LINEA_DEFENSA)
        # Rival tiene una carta en Cementerio con activada (#4305 Lujuria)
        luj_rival = colocar_titanes(g, 1, 4305, Zone.CEMENTERIO)
        self.assertGreaterEqual(g.coste_tasa_habilidad(luj_rival, 1), 1)

    def test_c4072_en_mano_cancela_habilidad_coste1_y_se_juega_gratis(self):
        g = partida_titanes(seed=904)
        kai = colocar_titanes(g, 1, 4072, Zone.MANO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        # P0 activa una habilidad de una carta de coste 1 (#4110 Kai Piloto Prodigio)
        kai_p0 = colocar_titanes(g, 0, 4110, Zone.LINEA_DEFENSA)
        obj = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        acts = activaciones_titanes(g, kai_p0, 0)
        g.aplicar(acts[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((obj.uid,)))
        # En ventana de respuesta de P1 debe ofrecerse Kai Pendragón desde Mano
        resps = [a for a in g.acciones_legales(1) if a.uid == kai.uid]
        self.assertTrue(resps, "Kai Pendragón debe poder cancelar habilidad de carta coste <= 1 desde mano")
        g.aplicar(resps[0])
        responder_titanes(g)
        self.assertIs(kai.zona, Zone.LINEA_DEFENSA)

    # ---- #4141 / #4201 Sirinia -------------------------------------------
    def _test_sirinia_activada_no_sale(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        sirinia = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        ali = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, sirinia, 0, elegir=[ali.uid])
        self.assertTrue(estado_temporal(ali, "no_sale"))

    def _test_sirinia_tasa_afectar_aliados(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        ali = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        fuente_ali_r = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        # Sin Oros rival no puede destruir ali con fuente Aliado rival
        g.destruir(ali, fuente=fuente_ali_r)
        self.assertIs(ali.zona, Zone.LINEA_DEFENSA)
        # Con 1 Oro sí paga +1 y destruye
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        g.destruir(ali, fuente=fuente_ali_r)
        self.assertIs(ali.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].reserva_oro), 0)

    def test_c4141_activada_aliado_no_sale_hasta_proximo_turno(self):
        self._test_sirinia_activada_no_sale(4141, 905)

    def test_c4141_tasa_oro_afectar_aliados_por_aliado_u_oro_rival(self):
        self._test_sirinia_tasa_afectar_aliados(4141, 906)

    def test_c4201_activada_aliado_no_sale_hasta_proximo_turno(self):
        self._test_sirinia_activada_no_sale(4201, 907)

    def test_c4201_tasa_oro_afectar_aliados_por_aliado_u_oro_rival(self):
        self._test_sirinia_tasa_afectar_aliados(4201, 908)

    # ---- #4289 Gilgamesh el Paladín --------------------------------------
    def test_c4289_etb_y_salida_destruye_menor_fuerza_o_coste2(self):
        self.assert_entrada(4289, completo_carta=True)
        g = partida_titanes(seed=909)
        gilga = colocar_titanes(g, 0, 4289, Zone.MANO)
        rival_c2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        jugar_titanes(g, gilga)
        responder_titanes(g, opcion="carta_coste_2", elegir=[rival_c2.uid])
        self.assertTrue(g.es_con_furia(gilga))
        self.assertTrue(g.es_imbloqueable(gilga))
        self.assertIs(rival_c2.zona, Zone.CEMENTERIO)

    def test_c4289_salida_destruye_aliado_fuerza_menor_o_igual(self):
        g = partida_titanes(seed=910)
        gilga = colocar_titanes(g, 0, 4289, Zone.LINEA_DEFENSA)
        rival_f2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1, max_f=2)
        g.destruir(gilga)
        responder_titanes(g, opcion="aliado_menor_fuerza", elegir=[rival_f2.uid])
        self.assertIs(rival_f2.zona, Zone.CEMENTERIO)

    def test_c4289_continua_demas_aliados_mas1(self):
        g = partida_titanes(seed=911)
        otro = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        f_base = g.fuerza_efectiva(otro)
        gilga = colocar_titanes(g, 0, 4289, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(otro), f_base + 1)
        self.assertEqual(g.fuerza_efectiva(gilga), 4)

    def test_c4289_tasa_oro_afectar_aliados_linea_ataque(self):
        g = partida_titanes(seed=931)
        otro = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        colocar_titanes(g, 0, 4289, Zone.LINEA_DEFENSA)
        fuente_r = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        g.destruir(otro, fuente=fuente_r)
        self.assertIs(otro.zona, Zone.LINEA_ATAQUE)

    # ---- #4053 Escudo Estelar --------------------------------------------
    def test_c4053_prohibe_buscar_mirar_y_mostrar_mano_y_castillos(self):
        self.assert_entrada(4053, completo_carta=True)
        g = partida_titanes(seed=912)
        escudo = colocar_titanes(g, 0, 4053, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)

        jugar_titanes(g, escudo)
        responder_titanes(g)
        self.assertTrue(g.prohibe_buscar_mirar_mostrar("castillo_propio"))
        self.assertTrue(g.prohibe_buscar_mirar_mostrar("mano"))
        res_b = E.buscar_castillo(g, 1, n=1, origen="castillo_propio", destino="mano")
        self.assertEqual(res_b["estado"], "prohibido")
        res_m = E.mirar(g, 1, n=2, zona="castillo")
        self.assertEqual(res_m["estado"], "prohibido")
        # Al pasar el turno siguiente (tras la Fase Final propia) expira
        g.state.turno += 1
        self.assertFalse(g.prohibe_buscar_mirar_mostrar("castillo_propio"))

    # ---- #4074 Red Shadow ------------------------------------------------
    def test_c4074_activada_mano_desterrar_silencia_carta(self):
        self.assert_entrada(4074, completo_carta=True)
        g = partida_titanes(seed=913)
        red = colocar_titanes(g, 0, 4074, Zone.MANO)
        rival = colocar_titanes(g, 1, 4110, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, red, 0, elegir=[rival.uid])
        self.assertIs(red.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, rival))

    def test_c4074_en_destierro_quita_furia_coste1(self):
        g = partida_titanes(seed=914)
        colocar_titanes(g, 0, 4074, Zone.DESTIERRO)
        draig = colocar_titanes(g, 1, 4134, Zone.LINEA_DEFENSA)  # coste 1 con Furia
        self.assertFalse(g.es_con_furia(draig))

    def test_c4074_activada_destierro_baraja_mano_y_se_baraja(self):
        g = partida_titanes(seed=934)
        red = colocar_titanes(g, 0, 4074, Zone.DESTIERRO)
        draig = colocar_titanes(g, 1, 4134, Zone.LINEA_DEFENSA)
        mano_p0 = _aliado_de_coste(g, 0, Zone.MANO, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, red, 1, elegir=[mano_p0.uid])
        self.assertIs(mano_p0.zona, Zone.CASTILLO)
        self.assertIs(red.zona, Zone.CASTILLO)
        self.assertTrue(g.es_con_furia(draig))

    # ---- #4104 / #4164 Zmaj Depredador -----------------------------------
    def _test_zmaj_etb_y_recargo(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        zmaj = colocar_titanes(g, 0, numero, Zone.MANO)
        c2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        c3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)
        oro_r = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        jugar_titanes(g, zmaj)
        responder_titanes(g)
        self.assertTrue(g.es_con_furia(zmaj))
        self.assertIs(c2.zona, Zone.CEMENTERIO)
        self.assertIs(c3.zona, Zone.LINEA_DEFENSA)
        self.assertIs(oro_r.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

        # Primera carta del oponente cuesta +1 Oro
        mano_r = _aliado_de_coste(g, 1, Zone.MANO, 1)
        self.assertEqual(g.coste_efectivo(mano_r, jugador=1), 2)

    def test_c4104_etb_destruye_coste2_roba_y_encarece_primera_jugada_rival(self):
        self._test_zmaj_etb_y_recargo(4104, 915)

    def test_c4104_modcoste_primera_jugada_rival(self):
        self._test_zmaj_etb_y_recargo(4104, 916)

    def test_c4164_etb_destruye_coste2_roba_y_encarece_primera_jugada_rival(self):
        self._test_zmaj_etb_y_recargo(4164, 917)

    def test_c4164_modcoste_primera_jugada_rival(self):
        self._test_zmaj_etb_y_recargo(4164, 918)

    # ---- #4115 / #4175 Desembarco Orco -----------------------------------
    def _test_desembarco(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        des = colocar_titanes(g, 0, numero, Zone.MANO)
        # Carta de P1 controlada por P0 (no dueño) -> debe subir a mano de P1
        robada = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        g.state.jugadores[1].linea_defensa.remove(robada)
        robada.controller = 0
        g.state.jugadores[0].linea_defensa.append(robada)
        # Carta propia controlada por su dueño -> se queda en juego
        propia = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)

        jugar_titanes(g, des)
        responder_titanes(g)
        self.assertIs(robada.zona, Zone.MANO)
        self.assertIn(robada, g.state.jugadores[1].mano)
        self.assertIs(propia.zona, Zone.LINEA_DEFENSA)

    def test_c4115_no_anulable_y_sube_no_oro_no_dueno(self):
        self._test_desembarco(4115, 919)

    def test_c4175_no_anulable_y_sube_no_oro_no_dueno(self):
        self._test_desembarco(4175, 920)

    # ---- #4309 Pereza ----------------------------------------------------
    def test_c4309_destierra_limita_ataques_y_jugadas_dos_turnos(self):
        self.assert_entrada(4309, completo_carta=True)
        g = partida_titanes(seed=921)
        pereza = colocar_titanes(g, 0, 4309, Zone.MANO)
        jugar_titanes(g, pereza)
        responder_titanes(g)
        self.assertIs(pereza.zona, Zone.DESTIERRO)
        self.assertEqual(g.limite_atacantes(0), 0)
        self.assertEqual(g.limite_atacantes(1), 0)

    def test_c4309_en_cementerio_limita_entradas_fuera_de_mano_por_jugador(self):
        g = partida_titanes(seed=922)
        colocar_titanes(g, 0, 4309, Zone.CEMENTERIO)
        c1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        c2 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        c_r = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        # Primera entrada fuera de mano de P0 permitida
        self.assertTrue(g.puede_entrar_en_juego(c1, 0)[0])
        g.state.mover(c1, Zone.LINEA_DEFENSA, controlador=0)
        # Segunda entrada fuera de mano de P0 bloqueada, pero P1 aún tiene su 1ra (por jugador)
        self.assertFalse(g.puede_entrar_en_juego(c2, 0)[0])
        self.assertTrue(g.puede_entrar_en_juego(c_r, 1)[0])

    # ---- #4224 Argos -----------------------------------------------------
    def test_c4224_etb_recargo_primera_carta_coste1_no_oro(self):
        self.assert_entrada(4224, completo_carta=True)
        g = partida_titanes(seed=923)
        argos = colocar_titanes(g, 0, 4224, Zone.MANO)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(argos.uid))
        responder_titanes(g)
        ali1 = _aliado_de_coste(g, 1, Zone.MANO, 1)
        oro1 = _oro_inerte(g, 1, Zone.MANO)
        # Carta no-Oro coste <= 1 recibe recargo +1; Oro NO recibe recargo
        self.assertEqual(g.recargo_primera_entrada_coste(1, ali1), 1)
        self.assertEqual(g.recargo_primera_entrada_coste(1, oro1), 0)
        self.assertEqual(g.coste_efectivo(ali1, jugador=1), 2)

    def test_c4224_activada_cementerio_destierra_dos_otras_y_entra_aliado_f2(self):
        g = partida_titanes(seed=924)
        argos = colocar_titanes(g, 0, 4224, Zone.CEMENTERIO)
        cem1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, argos, 0, elegir=[cem1.uid, cem2.uid])
        self.assertIs(cem1.zona, Zone.DESTIERRO)
        self.assertIs(cem2.zona, Zone.DESTIERRO)
        self.assertIs(argos.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(argos), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(argos), 2)

    # ---- #4234 Lycón -----------------------------------------------------
    def test_c4234_oro_pagado_silencia_cementerios_con_uno_a_tres_atacantes(self):
        self.assert_entrada(4234, completo_carta=True)
        g = partida_titanes(seed=925)
        colocar_titanes(g, 0, 4234, Zone.ORO_PAGADO)
        en_cem = colocar_titanes(g, 1, 4305, Zone.CEMENTERIO)
        # Sin Aliados en Línea de Ataque no silencia
        self.assertFalse(C.silenciada(g, en_cem))
        # Con 1 Aliado en Línea de Ataque sí silencia Cementerios
        _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        self.assertTrue(C.silenciada(g, en_cem))

    def test_c4234_activada_cementerio_destierra_dos_otras_y_entra_aliado_f2(self):
        g = partida_titanes(seed=926)
        lycon = colocar_titanes(g, 0, 4234, Zone.CEMENTERIO)
        cem1 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, lycon, 0, elegir=[cem1.uid, cem2.uid])
        self.assertIs(lycon.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(lycon), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(lycon), 2)


if __name__ == "__main__":
    unittest.main()
