"""Pruebas dirigidas del Sublote F1-B (Búsqueda, Mostrar, Arquetipos Titán/Ignis/Daikaiju).

Cartas cubiertas (10 diseños únicos, 14 fichas):
- #4084 Tumulto Voraz
- #4086 Revivir Campeón
- #4065 Duvel
- #4066 Fénix Ardiente
- #4075 Agentes de Killbird
- #4062 Hanta el Samurai
- #4154 / #4214 Kaiju de Luz
- #4147 / #4207 Colaborador Titán
- #4113 / #4173 Ignis Desatado
- #4119 / #4179 Tifón de Huesos
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import Action, CardInst, CardType, Zone  # noqa: E402
from myl.engine import efectos as E, keywords as K  # noqa: E402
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
                     *, max_f: int | None = None,
                     min_f: int | None = None) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
        if x.coste_oro == coste
        and (max_f is None or (x.fuerza is not None and x.fuerza <= max_f))
        and (min_f is None or (x.fuerza is not None and x.fuerza >= min_f))
    )
    neutralizar_titanes(g, d)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _talisman_de_coste(g, jugador: int, zona: Zone, coste: int) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.TALISMAN)
        if x.coste_oro == coste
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


def _arma_de_coste(g, jugador: int, zona: Zone, coste: int) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ARMA)
        if x.coste_oro == coste
    )
    neutralizar_titanes(g, d)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


class SubloteTitanesF1B(PlantillaTitanes):

    # ---- #4084 Tumulto Voraz ---------------------------------------------
    def test_c4084_muestra_hasta_oro_y_dispara_al_buscar_en_castillo_rival(self):
        self.assert_entrada(4084, completo_carta=True)
        g = partida_titanes(seed=701)
        tumulto = colocar_titanes(g, 0, 4084, Zone.MANO)
        # Castillo propio: primero un Aliado y debajo un Oro (tope es índice 0)
        _aliado_de_coste(g, 0, Zone.CASTILLO, 1)
        oro_cast = _oro_inerte(g, 0, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        # Castillo rival: varias cartas
        relleno_titanes(g, 1, Zone.CASTILLO, 5)

        jugar_titanes(g, tumulto)
        responder_titanes(g)
        self.assertIs(oro_cast.zona, Zone.ORO_PAGADO)
        self.assertIs(tumulto.zona, Zone.CEMENTERIO)

        # Al buscar en Castillo PROPIO no dispara
        dest_antes = len(g.state.jugadores[1].destierro)
        E.aplicar_programa(g, [{"v": "buscar", "params": {"n": 1, "origen": "castillo_propio", "destino": "mano"}}], 0)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), dest_antes)

        # Al buscar en Castillo OPONENTE (incluso 2 cartas) dispara 1 vez por evento -> rival destierra 1 del tope
        E.aplicar_programa(g, [{"v": "buscar", "params": {"n": 2, "de": "rival", "origen": "castillo_rival", "destino": "mano"}}], 0)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), dest_antes + 1)

        # Sigue vigente en el turno rival (hasta tu próximo turno)
        g.state.turno += 1
        g.state.turno_de = 1
        E.aplicar_programa(g, [{"v": "buscar", "params": {"n": 1, "de": "rival", "origen": "castillo_rival", "destino": "mano"}}], 0)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), dest_antes + 2)

        # Al llegar tu próximo turno expira
        g.state.turno += 1
        g.state.turno_de = 0
        E.aplicar_programa(g, [{"v": "buscar", "params": {"n": 1, "de": "rival", "origen": "castillo_rival", "destino": "mano"}}], 0)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), dest_antes + 2)

    # ---- #4086 Revivir Campeón -------------------------------------------
    def test_c4086_snapshot_fuerza0_no_modifica_y_busca_talisman_y_aliado(self):
        self.assert_entrada(4086, completo_carta=True)
        g = partida_titanes(seed=702)
        revivir = colocar_titanes(g, 0, 4086, Zone.MANO)
        chico_presente = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        grande = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)
        f_grande = g.fuerza_efectiva(grande)

        otra_revivir = colocar_titanes(g, 0, 4086, Zone.CASTILLO)
        otro_tal = _talisman_de_coste(g, 0, Zone.CASTILLO, 1)
        ali_cem = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)

        jugar_titanes(g, revivir)
        responder_titanes(g, elegir=[otro_tal.uid, ali_cem.uid])

        # Presente de coste <= 2 queda con Fuerza 0 y no puede modificar su Fuerza
        self.assertEqual(g.fuerza_efectiva(chico_presente), 0)
        E.modificar_fuerza(g, 1, carta=chico_presente.uid, n=3, signo="gana", duracion="turno")
        self.assertEqual(g.fuerza_efectiva(chico_presente), 0)
        # Aliado coste 3 no afectado
        self.assertEqual(g.fuerza_efectiva(grande), f_grande)
        # Snapshot: un Aliado coste <= 2 que entra DESPUÉS no queda en Fuerza 0
        entrante = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        self.assertGreater(g.fuerza_efectiva(entrante), 0)
        # Buscó otro Talismán (no Revivir Campeón) y Aliado del Cementerio
        self.assertIs(otro_tal.zona, Zone.MANO)
        self.assertIs(otra_revivir.zona, Zone.CASTILLO)
        self.assertIs(ali_cem.zona, Zone.MANO)

    # ---- #4065 Duvel -----------------------------------------------------
    def test_c4065_activada_descarta_destruir_o_buscar_y_activada_furia_fuerza(self):
        self.assert_entrada(4065, completo_carta=True)
        g = partida_titanes(seed=703)
        duvel = colocar_titanes(g, 0, 4065, Zone.LINEA_DEFENSA)
        self.assertTrue(bool(g.db.get(duvel.def_id).texto_flags & K.KW_EXHUMAR))
        descarte = _aliado_de_coste(g, 0, Zone.MANO, 1)
        objetivo_rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        ali_propio = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(ali_propio)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        # Activada 1 (grupo duvel_descarta): destruir no-Oro descartando 1
        # Activada 0 (grupo duvel_descarta): destruir no-Oro descartando 1
        activar_titanes(g, duvel, 0, elegir=[descarte.uid, objetivo_rival.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo_rival.zona, Zone.CEMENTERIO)

        # La segunda rama del mismo grupo (índice 1: buscar) ya no está disponible este turno
        acts_desp = activaciones_titanes(g, duvel, 0)
        self.assertFalse(any(a.objetivo == 1 for a in acts_desp))

        # Activada 2: Furia y +1F a un Aliado
        activar_titanes(g, duvel, 2, elegir=[ali_propio.uid])
        self.assertTrue(g.es_con_furia(ali_propio))
        self.assertEqual(g.fuerza_efectiva(ali_propio), f_base + 1)

    # ---- #4066 Fénix Ardiente --------------------------------------------
    def test_c4066_activadas_baraja_o_destierra_mano_y_destierra_rival(self):
        self.assert_entrada(4066, completo_carta=True)
        g = partida_titanes(seed=704)
        fenix = colocar_titanes(g, 0, 4066, Zone.LINEA_DEFENSA)
        ali_mano = _aliado_de_coste(g, 0, Zone.MANO, 1)
        tal_cast = _talisman_de_coste(g, 0, Zone.CASTILLO, 1)
        cem_pago = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        rival_c3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE

        # 1) Baraja Aliado de mano para buscar Aliado o Talismán (índice 0)
        # Nota: como ali_mano entra al Castillo antes del buscar, elegimos tal_cast explícitamente
        g.aplicar(next(a for a in activaciones_titanes(g, fenix, 0) if a.objetivo == 0))
        responder_titanes(g, elegir=[tal_cast.uid])
        self.assertIs(ali_mano.zona, Zone.CASTILLO)
        self.assertIs(tal_cast.zona, Zone.MANO)
        # Comparte grupo_limite -> ya no puede usar destierra_mano_busca (índice 1) este turno
        acts2 = activaciones_titanes(g, fenix, 0)
        self.assertFalse(any(a.objetivo in (0, 1) for a in acts2))

        # 2) Destierra carta del Cementerio para Desterrar carta oponente coste <= 3 (índice 3)
        activar_titanes(g, fenix, 3, elegir=[cem_pago.uid, rival_c3.uid])
        self.assertIs(cem_pago.zona, Zone.DESTIERRO)
        self.assertIs(rival_c3.zona, Zone.DESTIERRO)

    # ---- #4075 Agentes de Killbird ---------------------------------------
    def test_c4075_etb_busca_aliado_y_talisman_coste2_y_bloquea_etb_y_salida_f2(self):
        self.assert_entrada(4075, completo_carta=True)
        g = partida_titanes(seed=705)
        agentes = colocar_titanes(g, 0, 4075, Zone.MANO)
        ali_c1 = _aliado_de_coste(g, 0, Zone.CASTILLO, 1)
        ali_c2 = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)
        tal_c1 = _talisman_de_coste(g, 0, Zone.CASTILLO, 1)
        tal_c2 = _talisman_de_coste(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, agentes)
        responder_titanes(g, aceptar=True, elegir=[ali_c2.uid, tal_c2.uid])
        self.assertIs(ali_c2.zona, Zone.MANO)
        self.assertIs(tal_c2.zona, Zone.MANO)
        self.assertIs(ali_c1.zona, Zone.CASTILLO)
        self.assertIs(tal_c1.zona, Zone.CASTILLO)

        # Aliado oponente de Fuerza <= 2 (#4300 Guerrillero Rodríguez, coste 1, F=2, ETB roba 1)
        guerr_rival = colocar_titanes(g, 1, 4300, Zone.MANO)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        mano_r_antes = len(g.state.jugadores[1].mano) - 1
        g.state.turno_de = g.state.activo = 1
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_titanes(g, guerr_rival)
        responder_titanes(g)
        self.assertIs(guerr_rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[1].mano), mano_r_antes)

        # Aliado rival F <= 2 no dispara al salir del juego; Aliado rival F >= 3 sí puede
        from myl.engine import continuas as C
        ali_f3_rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2, min_f=3)
        self.assertFalse(C.puede_disparar_habilidades(g, guerr_rival, "salida")[0])
        self.assertTrue(C.puede_disparar_habilidades(g, ali_f3_rival, "salida")[0])

    # ---- #4062 Hanta el Samurai ------------------------------------------
    def test_c4062_etb_juega_arma_descuento_y_fase_final_destierra_por_armas(self):
        self.assert_entrada(4062, completo_carta=True)
        g = partida_titanes(seed=706)
        hanta = colocar_titanes(g, 0, 4062, Zone.MANO)
        arma1 = _arma_de_coste(g, 0, Zone.MANO, 1)
        cem1 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 2)
        cem3 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 3)

        # Jugar Hanta (coste 1) y jugar Arma coste 1 gratis (descuento -1 min 0) portándola en Hanta
        jugar_titanes(g, hanta)
        responder_titanes(g, aceptar=True, elegir=[arma1.uid, hanta.uid])
        self.assertIs(hanta.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma1.zona, Zone.LINEA_APOYO)

        # En tu Fase Final: 1 Arma controlada + 1 = hasta 2 cartas de un Cementerio
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_titanes(g, opcion="rival", elegir=[cem1.uid, cem2.uid])
        self.assertIs(cem1.zona, Zone.DESTIERRO)
        self.assertIs(cem2.zona, Zone.DESTIERRO)
        self.assertIs(cem3.zona, Zone.CEMENTERIO)

    # ---- #4154 / #4214 Kaiju de Luz --------------------------------------
    def _test_kaiju_de_luz(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        kaiju = colocar_titanes(g, 0, numero, Zone.MANO)
        m_ali = _aliado_de_coste(g, 0, Zone.MANO, 1)
        m_tal = _talisman_de_coste(g, 0, Zone.MANO, 1)
        m_oro = _oro_inerte(g, 0, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)

        # Baraja 1 carta (m_oro) -> roba 1+1 = 2; muestra 2 de distinto tipo (m_ali y m_tal) -> rival bota 2
        jugar_titanes(g, kaiju)
        # 1) Barajar cualquier cantidad: elegir m_oro y confirmar
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((m_oro.uid,)))
        if g.elecciones and "barajar" in g.elecciones[0].clave:
            g.aplicar(Action.elegir_cartas((m_oro.uid,)))
        # 2) Mostrar cualquier cantidad: elegir m_ali y m_tal y confirmar
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((m_ali.uid, m_tal.uid)))
        if g.elecciones and "mostrar" in g.elecciones[0].clave:
            g.aplicar(Action.elegir_cartas((m_ali.uid, m_tal.uid)))
        responder_titanes(g)
        self.assertIs(m_oro.zona, Zone.CASTILLO)
        # Mano: tenia 3 aparte de kaiju, barajo 1 (quedan 2), robo 2 -> 4 cartas
        self.assertEqual(len(g.state.jugadores[0].mano), 4)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

    def test_c4154_baraja_roba_mas_uno_y_muestra_tipos_distintos_bota(self):
        self._test_kaiju_de_luz(4154, 707)

    def test_c4214_baraja_roba_mas_uno_y_muestra_tipos_distintos_bota(self):
        self._test_kaiju_de_luz(4214, 708)

    # ---- #4147 / #4207 Colaborador Titán ---------------------------------
    def _test_colaborador_titan(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        colab = colocar_titanes(g, 0, numero, Zone.MANO)
        # Aliados Titán/Ignis en juego: #4113 Ignis Desatado (coste 2) y #4045 (coste 1? consultemos)
        ignis = colocar_titanes(g, 0, 4113, Zone.LINEA_DEFENSA)
        titan_ali = colocar_titanes(g, 0, 4045, Zone.LINEA_DEFENSA)
        neutralizar_titanes(g, g.db.get(titan_ali.def_id))
        descarte_ignis = colocar_titanes(g, 0, 4076, Zone.MANO)
        suma_esperada = g.coste_en_juego(ignis) + g.coste_en_juego(titan_ali)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, suma_esperada + 3)

        # Juega descartando 1 Aliado Ignis para pagar coste 3 - 1 = 2 Oros
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        # Solo 2 Oros disponibles: exige usar la reducción por descarte
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(colab.uid))
        responder_titanes(g, opcion="descartar", elegir=[descarte_ignis.uid])

        self.assertIs(descarte_ignis.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].destierro), suma_esperada)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4147_reduce_coste_destierra_tope_por_coste_titan_ignis_y_roba_dos(self):
        self._test_colaborador_titan(4147, 709)

    def test_c4207_reduce_coste_destierra_tope_por_coste_titan_ignis_y_roba_dos(self):
        self._test_colaborador_titan(4207, 710)

    # ---- #4113 / #4173 Ignis Desatado ------------------------------------
    def _test_ignis_desatado(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        ignis = colocar_titanes(g, 0, numero, Zone.MANO)
        self.assertTrue(bool(g.db.get(ignis.def_id).texto_flags & K.KW_EXHUMAR))
        rival_c2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        # Carta Titán en Castillo de coste 1 -> con -1 min 0 se juega gratis
        titan_cast = colocar_titanes(g, 0, 4045, Zone.CASTILLO)
        neutralizar_titanes(g, g.db.get(titan_cast.def_id))
        # Damos 2 Oros extra por si #4045 cuesta > 1
        for _ in range(3):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)

        jugar_titanes(g, ignis)
        responder_titanes(g, opcion="castillo", elegir=[rival_c2.uid, titan_cast.uid])
        self.assertIs(ignis.zona, Zone.LINEA_DEFENSA)
        self.assertIs(rival_c2.zona, Zone.DESTIERRO)
        self.assertTrue(titan_cast.zona.en_juego)

    def test_c4113_etb_destierra_aliado_coste3_y_juega_ignis_o_titan_reducido(self):
        self._test_ignis_desatado(4113, 711)

    def test_c4173_etb_destierra_aliado_coste3_y_juega_ignis_o_titan_reducido(self):
        self._test_ignis_desatado(4173, 712)

    # ---- #4119 / #4179 Tifón de Huesos -----------------------------------
    def _test_tifon_de_huesos(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        tifon = colocar_titanes(g, 0, numero, Zone.MANO)
        cem_a = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        cem_b = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 2)
        daikaiju = colocar_titanes(g, 0, 4008, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        # Jugable al comienzo de Fase Final
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.INICIO_FASE_FINAL
        jugar_titanes(g, tifon)
        responder_titanes(g, elegir=[cem_a.uid, cem_b.uid, daikaiju.uid])

        self.assertIs(tifon.zona, Zone.CASTILLO)
        self.assertIs(daikaiju.zona, Zone.MANO)
        # Robó 1 carta además de poner el Daikaiju en mano
        self.assertGreaterEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4119_comienzo_fase_reparte_cementerios_roba_baraja_y_busca_daikaiju(self):
        self._test_tifon_de_huesos(4119, 713)

    def test_c4179_comienzo_fase_reparte_cementerios_roba_baraja_y_busca_daikaiju(self):
        self._test_tifon_de_huesos(4179, 714)


    # ---- Cobertura granular por cláusula (F1-B) --------------------------
    def test_c4084_resolucion_muestra_hasta_oro_a_oro_pagado(self):
        g = partida_titanes(seed=720)
        tumulto = colocar_titanes(g, 0, 4084, Zone.MANO)
        _aliado_de_coste(g, 0, Zone.CASTILLO, 2)
        oro = _oro_inerte(g, 0, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        jugar_titanes(g, tumulto)
        responder_titanes(g)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c4065_activada_descarta_busca_aliado(self):
        g = partida_titanes(seed=721)
        duvel = colocar_titanes(g, 0, 4065, Zone.LINEA_DEFENSA)
        descarte = _aliado_de_coste(g, 0, Zone.MANO, 1)
        ali_cast = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, duvel, 1, elegir=[descarte.uid, ali_cast.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(ali_cast.zona, Zone.MANO)

    def test_c4065_activada_concede_furia_y_mas_uno_fuerza(self):
        g = partida_titanes(seed=722)
        duvel = colocar_titanes(g, 0, 4065, Zone.LINEA_DEFENSA)
        ali = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(ali)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, duvel, 2, elegir=[ali.uid])
        self.assertTrue(g.es_con_furia(ali))
        self.assertEqual(g.fuerza_efectiva(ali), f_base + 1)

    def test_c4066_activada_destierra_aliado_mano_busca(self):
        g = partida_titanes(seed=723)
        fenix = colocar_titanes(g, 0, 4066, Zone.LINEA_DEFENSA)
        ali_mano = _aliado_de_coste(g, 0, Zone.MANO, 1)
        ali_cast = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, fenix, 1, elegir=[ali_mano.uid, ali_cast.uid])
        self.assertIs(ali_mano.zona, Zone.DESTIERRO)
        self.assertIs(ali_cast.zona, Zone.MANO)

    def test_c4066_activada_destierra_mano_destierra_rival(self):
        g = partida_titanes(seed=724)
        fenix = colocar_titanes(g, 0, 4066, Zone.LINEA_DEFENSA)
        carta_mano = _talisman_de_coste(g, 0, Zone.MANO, 1)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, fenix, 2, elegir=[carta_mano.uid, rival.uid])
        self.assertIs(carta_mano.zona, Zone.DESTIERRO)
        self.assertIs(rival.zona, Zone.DESTIERRO)

    def test_c4066_activada_destierra_cementerio_destierra_rival(self):
        g = partida_titanes(seed=725)
        fenix = colocar_titanes(g, 0, 4066, Zone.LINEA_DEFENSA)
        cem = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, fenix, 3, elegir=[cem.uid, rival.uid])
        self.assertIs(cem.zona, Zone.DESTIERRO)
        self.assertIs(rival.zona, Zone.DESTIERRO)

    def test_c4075_restriccion_bloquea_etb_aliado_rival_f2(self):
        from myl.engine import continuas as C
        g = partida_titanes(seed=726)
        colocar_titanes(g, 0, 4075, Zone.LINEA_DEFENSA)
        ali_f2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1, max_f=2)
        ali_f3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2, min_f=3)
        self.assertFalse(C.puede_disparar_habilidades(g, ali_f2, "etb")[0])
        self.assertTrue(C.puede_disparar_habilidades(g, ali_f3, "etb")[0])

    def test_c4075_restriccion_bloquea_salida_aliado_rival_f2(self):
        from myl.engine import continuas as C
        g = partida_titanes(seed=727)
        colocar_titanes(g, 0, 4075, Zone.LINEA_DEFENSA)
        ali_f2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1, max_f=2)
        self.assertFalse(C.puede_disparar_habilidades(g, ali_f2, "salida")[0])

    def test_c4062_fase_final_destierra_cementerio_sin_armas_mas_uno(self):
        g = partida_titanes(seed=728)
        colocar_titanes(g, 0, 4062, Zone.LINEA_DEFENSA)
        cem1 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 1)
        cem2 = _aliado_de_coste(g, 1, Zone.CEMENTERIO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_titanes(g, opcion="rival", elegir=[cem1.uid])
        self.assertIs(cem1.zona, Zone.DESTIERRO)
        self.assertIs(cem2.zona, Zone.CEMENTERIO)

    def _test_ignis_ataque(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        ignis = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        titan_cem = colocar_titanes(g, 0, 4045, Zone.CEMENTERIO)
        neutralizar_titanes(g, g.db.get(titan_cem.def_id))
        for _ in range(3):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar((ignis.uid,)))
        responder_titanes(g, opcion="cementerio", elegir=[rival.uid, titan_cem.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertTrue(titan_cem.zona.en_juego)

    def test_c4113_ataque_destierra_aliado_y_juega_desde_cementerio(self):
        self._test_ignis_ataque(4113, 729)

    def test_c4173_ataque_destierra_aliado_y_juega_desde_cementerio(self):
        self._test_ignis_ataque(4173, 730)

if __name__ == "__main__":
    unittest.main()
