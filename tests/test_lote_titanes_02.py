"""Pruebas dirigidas del Lote 02 (Fase F0) de Kaiju vs Mecha: Titanes.

Cartas cubiertas (8 diseños únicos, 11 fichas):
- #4129 / #4189 Cuantum Megumi
- #4004 / #4034 Estrella de Kirin
- #4237 Biblioteca de Caballería
- #4003 / #4033 Fortaleza Hoshi
- #4253 Sheut
- #4299 Ciudad de los Césares
- #4267 Estaca
- #4276 Horda Tenebris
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
from myl.engine.timing import TP  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    activaciones_titanes,
    colocar_titanes,
    def_de_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
    poner_oro_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_de_coste(g, jugador: int, zona: Zone, coste: int) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.ALIADO)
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


def _totem_inerte_coste(g, jugador: int, zona: Zone, max_coste: int = 2, excluir_ids=()) -> CardInst:
    d = next(
        x for x in DB_TITANES.by_type(CardType.TOTEM)
        if x.coste_oro is not None and x.coste_oro <= max_coste and x.id not in excluir_ids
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


def _arma_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return relleno_titanes(g, jugador, zona, 1, tipo=CardType.ARMA)[0]


def _equipar_arma(g, portador: CardInst, arma: CardInst) -> None:
    """Coloca ``arma`` equipada en ``portador`` dentro de Línea de Apoyo/Juego."""
    if arma.uid not in portador.armas:
        portador.armas.append(arma.uid)


class LoteTitanes02(PlantillaTitanes):

    # ---- #4129 y #4189 Cuantum Megumi ------------------------------------
    def _test_megumi_activada(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        megumi = colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        en_mano = relleno_titanes(g, 0, Zone.MANO, 1)[0]
        en_cem = relleno_titanes(g, 0, Zone.CEMENTERIO, 3)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(
            g, megumi, 0,
            elegir=[en_mano.uid, en_cem[0].uid, en_cem[1].uid, en_cem[2].uid],
        )
        # Coste pagado + 3 de cementerio barajados + 1 robada (mano termina con 1)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(activaciones_titanes(g, megumi, 0), [])

    def _test_megumi_fase_final(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        cem_rival = relleno_titanes(g, 1, Zone.CEMENTERIO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_titanes(g, opcion="2", elegir=[cem_rival[0].uid, cem_rival[1].uid])
        self.assertIs(cem_rival[0].zona, Zone.DESTIERRO)
        self.assertIs(cem_rival[1].zona, Zone.DESTIERRO)

    def test_c4129_activada_baraja_cementerio_y_roba(self):
        self._test_megumi_activada(4129, 201)

    def test_c4129_fase_final_destierra_cementerios(self):
        self._test_megumi_fase_final(4129, 202)

    def test_c4189_activada_baraja_cementerio_y_roba(self):
        self._test_megumi_activada(4189, 203)

    def test_c4189_fase_final_destierra_cementerios(self):
        self._test_megumi_fase_final(4189, 204)

    # ---- #4004 y #4034 Estrella de Kirin ---------------------------------
    def _test_kirin_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        kirin = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 1)
        oro = _oro_inerte(g, 0, Zone.CASTILLO)
        arma = _arma_inerte(g, 0, Zone.CASTILLO)

        poner_oro_titanes(g, kirin)
        responder_titanes(g)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)

    def _test_kirin_activada(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        kirin = colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, kirin, 0, rival.uid)
        self.assertIs(kirin.zona, Zone.ORO_PAGADO)
        self.assertTrue(kirin.conversion and kirin.conversion.habilidad == "sin_habilidad")
        self.assertTrue(rival.conversion and rival.conversion.habilidad == "sin_habilidad")

    def test_c4004_etb_muestra_oro_y_arma_a_mano(self):
        self._test_kirin_etb(4004, 205)

    def test_c4004_activada_paga_y_convierte_en_sin_habilidad(self):
        self._test_kirin_activada(4004, 206)

    def test_c4034_etb_muestra_oro_y_arma_a_mano(self):
        self._test_kirin_etb(4034, 207)

    def test_c4034_activada_paga_y_convierte_en_sin_habilidad(self):
        self._test_kirin_activada(4034, 208)

    # ---- #4237 Biblioteca de Caballería ----------------------------------
    def test_c4237_fase_final_oponente_sin_aliados_roba_y_pone_tope_como_aliado(self):
        self.assert_entrada(4237, completo_carta=True)
        g = partida_titanes(seed=209)
        colocar_titanes(g, 0, 4237, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        tope_rival = _oro_inerte(g, 1, Zone.CASTILLO)
        # J0 no controla Aliados; entra Fase Final del oponente (J1)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        responder_titanes(g, opcion="rival")
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        en_def = g.state.jugadores[0].linea_defensa
        self.assertEqual(len(en_def), 1)
        self.assertIs(g.state.tipo_efectivo(en_def[0]), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(en_def[0]), 2)
        self.assertTrue(C.silenciada(g, en_def[0]))

    # ---- #4003 y #4033 Fortaleza Hoshi -----------------------------------
    def _test_hoshi_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        hoshi = colocar_titanes(g, 0, numero, Zone.MANO)
        t1 = _totem_inerte_coste(g, 0, Zone.CASTILLO, max_coste=2)
        t2 = _totem_inerte_coste(g, 0, Zone.CASTILLO, max_coste=2, excluir_ids=(t1.def_id,))

        jugar_titanes(g, hoshi)
        responder_titanes(g)
        self.assertIs(hoshi.zona, Zone.LINEA_APOYO)
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)

    def _test_hoshi_activada(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        hoshi = colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        _totem_inerte_coste(g, 0, Zone.LINEA_APOYO, max_coste=2)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        acciones = [a for a in g.acciones_legales(0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == hoshi.uid]
        declaraciones = g._activadas_de(hoshi)
        self.assertEqual({declaraciones[a.objetivo or 0].get("opcion") for a in acciones},
                         {"propio", "rival"})
        rival = next(a for a in acciones
                     if declaraciones[a.objetivo or 0].get("opcion") == "rival")
        g.aplicar(rival)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].destierro), 0)
        # 2 Tótems en juego -> rival destierra 2 cartas del tope de su Castillo
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c4003_etb_muestra_y_juega_dos_totems(self):
        self._test_hoshi_etb(4003, 210)

    def test_c4003_activada_destierra_por_cantidad_de_totems(self):
        self._test_hoshi_activada(4003, 211)

    def test_c4033_etb_muestra_y_juega_dos_totems(self):
        self._test_hoshi_etb(4033, 212)

    def test_c4033_activada_destierra_por_cantidad_de_totems(self):
        self._test_hoshi_activada(4033, 213)

    # ---- #4253 Sheut -----------------------------------------------------
    def test_c4253_descuento_con_menos_oros_y_anula_aliado_coste1(self):
        self.assert_entrada(4253, completo_carta=True)
        g = partida_titanes(seed=214)
        # J0 tiene 2 Oros, J1 tiene 0 Oros -> Sheut cuesta 0 para J1
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        sheut = colocar_titanes(g, 1, 4253, Zone.MANO)
        aliado1 = _aliado_de_coste(g, 0, Zone.MANO, 1)

        jugar_titanes(g, aliado1)
        legales = [
            a for a in g.acciones_legales(1)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == sheut.uid
        ]
        self.assertTrue(legales, "Sheut debe poder jugarse por 0 con menos Oros que el rival")
        g.aplicar(legales[0])
        responder_titanes(g, opcion="anular")
        self.assertIs(aliado1.zona, Zone.CEMENTERIO)
        self.assertIs(sheut.zona, Zone.DESTIERRO)

    # ---- #4299 Ciudad de los Césares -------------------------------------
    def test_c4299_etb_baraja_oponente_coste3_y_roba_dos(self):
        self.assert_entrada(4299, completo_carta=True)
        g = partida_titanes(seed=215)
        cesares = colocar_titanes(g, 0, 4299, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        rival3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)

        jugar_titanes(g, cesares)
        responder_titanes(g, elegir=[rival3.uid])
        self.assertIs(cesares.zona, Zone.LINEA_APOYO)
        self.assertIs(rival3.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4299_salida_baraja_oponente_y_roba_dos(self):
        g = partida_titanes(seed=216)
        cesares = colocar_titanes(g, 0, 4299, Zone.LINEA_APOYO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.destruir(cesares)
        responder_titanes(g, elegir=[rival2.uid])
        self.assertIs(rival2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4299_activada_baraja_mano_desterrar_coste1(self):
        g = partida_titanes(seed=217)
        cesares = colocar_titanes(g, 0, 4299, Zone.LINEA_APOYO)
        en_mano = relleno_titanes(g, 0, Zone.MANO, 1)[0]
        rival1 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, cesares, 1, elegir=[en_mano.uid, rival1.uid])
        self.assertIs(en_mano.zona, Zone.CASTILLO)
        self.assertIs(rival1.zona, Zone.DESTIERRO)

    # ---- #4267 Estaca ----------------------------------------------------
    def test_c4267_continua_portador_gana_fuerza_y_furia(self):
        self.assert_entrada(4267, completo_carta=True)
        g = partida_titanes(seed=218)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        fuerza_base = g.fuerza_efectiva(portador)
        estaca = colocar_titanes(g, 0, 4267, Zone.LINEA_DEFENSA)
        _equipar_arma(g, portador, estaca)
        self.assertEqual(g.fuerza_efectiva(portador), fuerza_base + 2)
        self.assertTrue(g.es_con_furia(portador))

    def test_c4267_activada_roba_tres_baraja_rival_y_mano(self):
        g = partida_titanes(seed=219)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        estaca = colocar_titanes(g, 0, 4267, Zone.LINEA_DEFENSA)
        _equipar_arma(g, portador, estaca)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, estaca, 0, elegir=[rival2.uid])
        # Robó 3 y barajó 2 de mano (coste de rival2) -> queda 1 carta en mano
        self.assertIs(rival2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4267_activada_desterrarla_previene_carta_afectada(self):
        g = partida_titanes(seed=220)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        estaca = colocar_titanes(g, 0, 4267, Zone.LINEA_DEFENSA)
        _equipar_arma(g, portador, estaca)
        aniquilar = colocar_titanes(g, 1, 4051, Zone.MANO)

        jugar_titanes(g, aniquilar)
        # J1 elige modo destruir y objetivo portador; luego J0 responde con Estaca
        resp_estaca = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 0:
                cands = [
                    a for a in g.acciones_legales(0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == estaca.uid
                ]
                if cands:
                    resp_estaca = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "destruir" if "destruir" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                pref = [portador.uid] if portador.uid in e.candidatos else list(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(resp_estaca, "Estaca debe poder responder para prevenir")
        g.aplicar(resp_estaca)
        responder_titanes(g, elegir=[portador.uid])
        self.assertIs(estaca.zona, Zone.DESTIERRO)
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)

    # ---- #4276 Horda Tenebris --------------------------------------------
    def test_c4276_etb_pone_oro_desde_cementerio(self):
        self.assert_entrada(4276, completo_carta=True)
        g = partida_titanes(seed=221)
        horda = colocar_titanes(g, 0, 4276, Zone.MANO)
        oro_cem = _oro_inerte(g, 0, Zone.CEMENTERIO)

        jugar_titanes(g, horda)
        responder_titanes(g, elegir=[oro_cem.uid])
        self.assertIs(horda.zona, Zone.LINEA_DEFENSA)
        self.assertIs(oro_cem.zona, Zone.RESERVA_ORO)

    def test_c4276_activada_bota_tres_sube_en_juego_y_cementerio(self):
        g = partida_titanes(seed=222)
        horda = colocar_titanes(g, 0, 4276, Zone.LINEA_DEFENSA)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        propio_cem = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, horda, 0, opcion="1", elegir=[rival2.uid, propio_cem.uid])
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)
        self.assertIs(rival2.zona, Zone.MANO)
        self.assertIs(propio_cem.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
