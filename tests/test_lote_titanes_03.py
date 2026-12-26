"""Pruebas dirigidas del Lote 03 (Fase F0) de Kaiju vs Mecha: Titanes.

Cartas cubiertas (8 diseños únicos, 11 fichas):
- #4232 Lanza Argenta
- #4279 Trempilcahue
- #4001 / #4027 / #4302 Transformación
- #4002 / #4029 Sacrificio Solar
- #4236 Depredar
- #4266 Visión Heroica
- #4282 Cuervo Nocturno
- #4291 Colmillo de Vampiro (incluye extensión data-only tasa_afectar_oro)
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
    eventos_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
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


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _equipar_arma(portador: CardInst, arma: CardInst) -> None:
    if arma.uid not in portador.armas:
        portador.armas.append(arma.uid)


class LoteTitanes03(PlantillaTitanes):

    # ---- #4232 Lanza Argenta ---------------------------------------------
    def test_c4232_continua_portador_gana_fuerza_e_indesterrable(self):
        self.assert_entrada(4232, completo_carta=True)
        g = partida_titanes(seed=301)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(portador)
        lanza = colocar_titanes(g, 0, 4232, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, lanza)
        self.assertEqual(g.fuerza_efectiva(portador), f_base + 2)
        self.assertTrue(g.es_indesterrable(portador))

    def test_c4232_activada_destruirla_roba_tres(self):
        g = partida_titanes(seed=302)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        lanza = colocar_titanes(g, 0, 4232, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, lanza)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        # Índice 1 suele ser Robar 3 (no respuesta)
        acts = activaciones_titanes(g, lanza, 0)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 3)

    def test_c4232_activada_destruirla_cancela_habilidad(self):
        g = partida_titanes(seed=303)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        lanza = colocar_titanes(g, 0, 4232, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, lanza)
        # J1 activa Frankenstein (descarta 1 para silenciar portador)
        frank = colocar_titanes(g, 1, 4268, Zone.RESERVA_ORO)
        relleno_titanes(g, 1, Zone.MANO, 1)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [a for a in activaciones_titanes(g, frank, 1) if a.objetivo == 1][0]
        g.aplicar(acc)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 0:
                cands = [
                    a for a in g.acciones_legales(0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == lanza.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                pref = [portador.uid] if portador.uid in e.candidatos else list(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g)
        self.assertFalse(C.silenciada(g, portador))

    def test_c4232_al_cementerio_baraja_esta_y_hasta_dos(self):
        g = partida_titanes(seed=304)
        portador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        lanza = colocar_titanes(g, 0, 4232, Zone.LINEA_DEFENSA)
        _equipar_arma(portador, lanza)
        cem = relleno_titanes(g, 0, Zone.CEMENTERIO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.destruir(lanza)
        responder_titanes(g, opcion="propio", elegir=[cem[0].uid, cem[1].uid])
        self.assertIs(lanza.zona, Zone.CASTILLO)
        self.assertIs(cem[0].zona, Zone.CASTILLO)
        self.assertIs(cem[1].zona, Zone.CASTILLO)

    # ---- #4279 Trempilcahue ----------------------------------------------
    def test_c4279_destierra_busca_roba_y_prohibe_jugar_mas_cartas(self):
        self.assert_entrada(4279, completo_carta=True)
        g = partida_titanes(seed=305)
        tremp = colocar_titanes(g, 0, 4279, Zone.MANO)
        cast = relleno_titanes(g, 0, Zone.CASTILLO, 3)

        jugar_titanes(g, tremp)
        responder_titanes(g, opcion="buscar", elegir=[cast[0].uid])
        self.assertIs(tremp.zona, Zone.DESTIERRO)
        # Buscó 1 + robó 1 -> 2 cartas en mano
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        # Ya no puede jugar más cartas este turno
        extra = _aliado_de_coste(g, 0, Zone.MANO, 1)
        g.state.oro_de_prueba(0)
        jugables = [
            a for a in g.acciones_legales(0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == extra.uid
        ]
        self.assertEqual(jugables, [])

    # ---- #4001 / #4027 / #4302 Transformación ----------------------------
    def _test_transformacion_previene_carta(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        transf = colocar_titanes(g, 0, numero, Zone.MANO)
        g.state.oro_de_prueba(0)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        aliado_propio = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 2)
        aniquilar = colocar_titanes(g, 1, 4051, Zone.MANO)

        jugar_titanes(g, aniquilar)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 0:
                cands = [
                    a for a in g.acciones_legales(0)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == transf.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "destruir" if "destruir" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                pref = [aliado_propio.uid] if aliado_propio.uid in e.candidatos else list(e.candidatos[:e.minimo])
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(resp, f"Transformación #{numero} debe poder responder")
        g.aplicar(resp)
        responder_titanes(g, opcion="carta", elegir=[aliado_propio.uid])
        self.assertIs(transf.zona, Zone.DESTIERRO)
        self.assertIs(aliado_propio.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4001_previene_carta_propia_y_roba(self):
        self._test_transformacion_previene_carta(4001, 306)

    def test_c4027_previene_carta_propia_y_roba(self):
        self._test_transformacion_previene_carta(4027, 307)

    def test_c4302_previene_carta_propia_y_roba(self):
        self._test_transformacion_previene_carta(4302, 308)

    # ---- #4002 y #4029 Sacrificio Solar ----------------------------------
    def _test_sacrificio_anula_coste0(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        sacr = colocar_titanes(g, 1, numero, Zone.MANO)
        # J0 juega Trempilcahue (coste 0)
        tremp = colocar_titanes(g, 0, 4279, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        jugar_titanes(g, tremp)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 1:
                cands = [
                    a for a in g.acciones_legales(1)
                    if a.tipo.name == "JUGAR_CARTA" and a.uid == sacr.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "opcion":
                clave = "buscar" if "buscar" in e.opciones else e.opciones[0]
                g.aplicar(Action.elegir_opcion(clave))
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g, opcion="anular")
        self.assertIs(sacr.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 0)

    def _test_sacrificio_activada_mano(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        sacr = colocar_titanes(g, 0, numero, Zone.MANO)
        g.state.oro_de_prueba(0)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, sacr, 0, opcion="desterrar", elegir=[rival2.uid])
        self.assertIs(sacr.zona, Zone.CASTILLO)
        self.assertIs(rival2.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4002_anula_carta_coste_0(self):
        self._test_sacrificio_anula_coste0(4002, 309)

    def test_c4002_activada_desde_mano_desterrar_y_robar(self):
        self._test_sacrificio_activada_mano(4002, 310)

    def test_c4029_anula_carta_coste_0(self):
        self._test_sacrificio_anula_coste0(4029, 311)

    def test_c4029_activada_desde_mano_desterrar_y_robar(self):
        self._test_sacrificio_activada_mano(4029, 312)

    # ---- #4236 Depredar --------------------------------------------------
    def test_c4236_reduce_coste_silencia_fuerza0_e_indestructible(self):
        self.assert_entrada(4236, completo_carta=True)
        g = partida_titanes(seed=313)
        # 3 Aliados en juego reducen el coste de Depredar de 3 a 0
        a1 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        a2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        depredar = colocar_titanes(g, 0, 4236, Zone.MANO)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        # Juega sin Oros en Reserva gracias a la reducción por 3 Aliados
        g.aplicar(Action.jugar(depredar.uid))
        responder_titanes(g, elegir=[a1.uid, a2.uid])
        self.assertTrue(C.silenciada(g, a1))
        self.assertEqual(g.fuerza_efectiva(a1), 0)
        self.assertTrue(C.silenciada(g, a2))
        self.assertEqual(g.fuerza_efectiva(a2), 0)
        # No pueden ser Destruidos este turno
        g.destruir(a1)
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)

    # ---- #4266 Visión Heroica --------------------------------------------
    def test_c4266_baraja_carta_coste_3_o_menos(self):
        self.assert_entrada(4266, completo_carta=True)
        g = partida_titanes(seed=314)
        vision = colocar_titanes(g, 0, 4266, Zone.MANO)
        rival3 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 3)

        jugar_titanes(g, vision)
        responder_titanes(g, opcion="barajar", elegir=[rival3.uid])
        self.assertIs(rival3.zona, Zone.CASTILLO)
        self.assertIs(vision.zona, Zone.CEMENTERIO)

    def test_c4266_activada_desde_cementerio_sube_y_roba(self):
        g = partida_titanes(seed=315)
        vision = colocar_titanes(g, 0, 4266, Zone.CEMENTERIO)
        g.state.oro_de_prueba(0)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, vision, 0)
        self.assertIs(vision.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # ---- #4282 Cuervo Nocturno -------------------------------------------
    def test_c4282_no_anulable_destierra_seis_del_tope_rival(self):
        self.assert_entrada(4282, completo_carta=True)
        g = partida_titanes(seed=316)
        cuervo = colocar_titanes(g, 0, 4282, Zone.MANO)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)

        jugar_titanes(g, cuervo)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 6)
        self.assertEqual(len(g.state.jugadores[1].castillo), 2)
        self.assertIs(cienpies.zona, Zone.MANO)

    def test_c4282_exhumar_si_atacaste_turno_anterior(self):
        g = partida_titanes(seed=317)
        cuervo = colocar_titanes(g, 0, 4282, Zone.CEMENTERIO)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        g.state.oro_de_prueba(0)
        g.state.oro_de_prueba(0)
        g.state.jugadores[0].ataco_turno_anterior = True
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE

        legales = [
            a for a in g.acciones_legales(0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == cuervo.uid
        ]
        self.assertTrue(legales, "Cuervo Nocturno debe poder jugarse desde Cementerio si atacaste en tu turno anterior")
        g.aplicar(legales[0])
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 6)

    def test_c4282_activada_desde_mano_fondo_castillo_y_roba_dos(self):
        g = partida_titanes(seed=318)
        cuervo = colocar_titanes(g, 0, 4282, Zone.MANO)
        otra = relleno_titanes(g, 0, Zone.MANO, 1)[0]
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, cuervo, 0, elegir=[otra.uid])
        self.assertIs(cuervo.zona, Zone.CASTILLO)
        self.assertIs(otra.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # ---- #4291 Colmillo de Vampiro ---------------------------------------
    def test_c4291_comienzo_vigilia_baraja_cementerios_y_roba_sin_oros_en_reserva(self):
        self.assert_entrada(4291, completo_carta=True)
        g = partida_titanes(seed=319)
        # Colmillo está en Oro Pagado (0 Oros en Reserva) + 1 Aliado en juego
        colocar_titanes(g, 0, 4291, Zone.ORO_PAGADO)
        _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        cem = relleno_titanes(g, 1, Zone.CEMENTERIO, 2)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_titanes(g, opcion="barajar", elegir=[cem[0].uid, cem[1].uid])
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4291_tasa_oro_bloquea_y_cobra_afectar_demas_oros_por_oro_rival(self):
        g = partida_titanes(seed=320)
        colmillo = colocar_titanes(g, 0, 4291, Zone.RESERVA_ORO)
        otro_oro = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        fuente_oro_rival = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        # Sin Oro disponible para J1 (movemos su Oro a Oro Pagado), no puede afectar otro_oro
        g.state.jugadores[1].reserva_oro.remove(fuente_oro_rival)
        fuente_oro_rival.zona = Zone.ORO_PAGADO
        g.state.jugadores[1].oro_pagado.append(fuente_oro_rival)

        # Consulta pura: sin Oro disponible -> bloqueado para otro_oro, pero NO para el propio Colmillo
        self.assertFalse(g.puede_ser_afectado(otro_oro, fuente_oro_rival, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(colmillo, fuente_oro_rival, registrar=False)[0])

        # Con 1 Oro disponible en Reserva de J1 -> cobra el Oro adicional y afecta otro_oro
        oro_pago = g.state.oro_de_prueba(1)
        self.assertTrue(g.puede_ser_afectado(otro_oro, fuente_oro_rival, registrar=False)[0])
        ok, _ = g.puede_ser_afectado(otro_oro, fuente_oro_rival, registrar=True)
        self.assertTrue(ok)
        self.assertIs(oro_pago.zona, Zone.ORO_PAGADO)
        self.assertTrue(eventos_titanes(g, "tasa_afectar_pagada"))

    def test_c4291_tasa_oro_aplica_a_aliado_atacante_por_aliado_rival_no_por_talisman(self):
        g = partida_titanes(seed=321)
        colocar_titanes(g, 0, 4291, Zone.RESERVA_ORO)
        atacante = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        defensor = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        fuente_aliado_rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)
        fuente_talisman_rival = colocar_titanes(g, 1, 4051, Zone.MANO)

        # J1 sin Oros: Aliado rival NO puede afectar atacante, pero SÍ a defensor; Talismán rival NO paga tasa
        self.assertFalse(g.puede_ser_afectado(atacante, fuente_aliado_rival, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(defensor, fuente_aliado_rival, registrar=False)[0])
        self.assertTrue(g.puede_ser_afectado(atacante, fuente_talisman_rival, registrar=False)[0])

        # Con 1 Oro disponible, Aliado rival paga la tasa y afecta al atacante
        oro_pago = g.state.oro_de_prueba(1)
        g.destruir(atacante, fuente=fuente_aliado_rival)
        self.assertIs(oro_pago.zona, Zone.ORO_PAGADO)
        self.assertIs(atacante.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
