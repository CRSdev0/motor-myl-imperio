"""Pruebas dirigidas del Lote 05 (Fase F0 — cierre de F0) de Kaiju vs Mecha: Titanes.

Cartas cubiertas (7 diseños únicos, 7 fichas):
- #4030 Duelo Espacial
- #4275 Legión Paladín
- #4272 Sombrerero Loco
- #4301 Patria Vieja
- #4277 Espíritu Desafiante
- #4278 Caleuche
- #4031 Acabar la Esperanza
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
    eventos_titanes,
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


def _talisman_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return relleno_titanes(g, jugador, zona, 1, tipo=CardType.TALISMAN)[0]


class LoteTitanes05(PlantillaTitanes):

    # ---- #4030 Duelo Espacial --------------------------------------------
    def test_c4030_busca_en_castillo_y_pone_en_oro_pagado_sin_habilidad(self):
        self.assert_entrada(4030, completo_carta=True)
        g = partida_titanes(seed=501)
        duelo = colocar_titanes(g, 0, 4030, Zone.MANO)
        carta_cast = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, duelo)
        responder_titanes(g, opcion="castillo_propio", elegir=[carta_cast.uid])
        self.assertIs(carta_cast.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(carta_cast), CardType.ORO)
        self.assertTrue(carta_cast.conversion and carta_cast.conversion.habilidad == "sin_habilidad")

    def test_c4030_en_cementerio_no_desterrable_y_roba_una_por_turno(self):
        g = partida_titanes(seed=502)
        duelo = colocar_titanes(g, 0, 4030, Zone.CEMENTERIO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)

        # En tu Cementerio no puede ser Desterrada
        self.assertTrue(g.no_desterrable_en_su_zona(duelo))
        g.desterrar(duelo)
        self.assertIs(duelo.zona, Zone.CEMENTERIO)

        # Activada en tu Vigilia: roba 1 carta (una vez por turno)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, duelo, 0)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(activaciones_titanes(g, duelo, 0), [])

    # ---- #4275 Legión Paladín --------------------------------------------
    def test_c4275_etb_roba_genera_oro_y_sube_cementerio(self):
        self.assert_entrada(4275, completo_carta=True)
        g = partida_titanes(seed=503)
        legion = colocar_titanes(g, 0, 4275, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        cem = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)

        jugar_titanes(g, legion)
        responder_titanes(g, opcion="1", elegir=[cem.uid])
        self.assertIs(legion.zona, Zone.LINEA_DEFENSA)
        # Robó 1 + subió cem -> 2 cartas en mano + 1 Oro virtual generado
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertIs(cem.zona, Zone.MANO)
        self.assertTrue(
            g.state.jugadores[0].oro_virtual >= 1
            or eventos_titanes(g, "oro_generado")
        )

    def test_c4275_activada_desterrarlo_previene_salida_de_aliado(self):
        g = partida_titanes(seed=504)
        legion = colocar_titanes(g, 0, 4275, Zone.LINEA_DEFENSA)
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
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == legion.uid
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
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g, elegir=[aliado_propio.uid])
        self.assertIs(legion.zona, Zone.DESTIERRO)
        self.assertIs(aliado_propio.zona, Zone.LINEA_DEFENSA)

    # ---- #4272 Sombrerero Loco -------------------------------------------
    def test_c4272_jugable_en_fase_final(self):
        self.assert_entrada(4272, completo_carta=True)
        g = partida_titanes(seed=505)
        somb = colocar_titanes(g, 0, 4272, Zone.MANO)
        g.state.oro_de_prueba(0)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.FASE_FINAL_LIBRE
        jugables = [
            a for a in g.acciones_legales(0)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == somb.uid
        ]
        self.assertTrue(jugables)

    def test_c4272_no_anulable(self):
        g = partida_titanes(seed=506)
        somb = colocar_titanes(g, 0, 4272, Zone.MANO)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, somb)
        responder_titanes(g, opcion="buscar")
        self.assertIs(somb.zona, Zone.LINEA_DEFENSA)
        self.assertIs(cienpies.zona, Zone.MANO)

    def test_c4272_etb_busca_carta_en_castillo_a_mano(self):
        g = partida_titanes(seed=507)
        somb = colocar_titanes(g, 0, 4272, Zone.MANO)
        cast = relleno_titanes(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, somb)
        responder_titanes(g, opcion="buscar", elegir=[cast[0].uid])
        self.assertIs(cast[0].zona, Zone.MANO)

    def test_c4272_continua_aliados_oponentes_pierden_1_fuerza(self):
        g = partida_titanes(seed=508)
        rival = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        f_antes = g.fuerza_efectiva(rival)
        colocar_titanes(g, 0, 4272, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), max(0, f_antes - 1))

    # ---- #4301 Patria Vieja ----------------------------------------------
    def test_c4301_activada_mira_seis_y_pone_oro_en_reserva(self):
        self.assert_entrada(4301, completo_carta=True)
        g = partida_titanes(seed=509)
        patria = colocar_titanes(g, 0, 4301, Zone.RESERVA_ORO)
        oro_cast = _oro_inerte(g, 0, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        g.state.jugadores[0].oro_puesto_este_turno = False
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE

        activar_titanes(g, patria, 0, elegir=[oro_cast.uid])
        self.assertIs(oro_cast.zona, Zone.RESERVA_ORO)

    def test_c4301_continua_aliados_coste1_ganan_1_fuerza(self):
        g = partida_titanes(seed=510)
        aliado1 = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        f_base = g.fuerza_efectiva(aliado1)
        colocar_titanes(g, 0, 4301, Zone.RESERVA_ORO)
        self.assertEqual(g.fuerza_efectiva(aliado1), f_base + 1)

    def test_c4301_continua_no_destruidos_al_bloquear(self):
        g = partida_titanes(seed=511)
        patria = colocar_titanes(g, 0, 4301, Zone.RESERVA_ORO)
        bloqueador = _aliado_de_coste(g, 0, Zone.LINEA_DEFENSA, 1)
        atacante = _aliado_de_coste(g, 1, Zone.LINEA_ATAQUE, 3)
        g.bloqueos = {bloqueador.uid: atacante.uid}
        self.assertIn(patria.def_id, g.continuas_declaradas)
        self.assertTrue(C.no_destruido_al_bloquear(g, bloqueador))

    # ---- #4277 Espíritu Desafiante ---------------------------------------
    def test_c4277_etb_busca_talisman_en_castillo_a_mano(self):
        self.assert_entrada(4277, completo_carta=True)
        g = partida_titanes(seed=512)
        esp = colocar_titanes(g, 0, 4277, Zone.MANO)
        tal = _talisman_inerte(g, 0, Zone.CASTILLO)

        jugar_titanes(g, esp)
        responder_titanes(g, opcion="castillo", elegir=[tal.uid])
        self.assertIs(esp.zona, Zone.LINEA_DEFENSA)
        self.assertIs(tal.zona, Zone.MANO)

    def test_c4277_indestructible_impresa(self):
        g = partida_titanes(seed=513)
        esp = colocar_titanes(g, 0, 4277, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(esp))
        g.destruir(esp)
        self.assertIs(esp.zona, Zone.LINEA_DEFENSA)

    def test_c4277_activada_barajarlo_anula_carta(self):
        g = partida_titanes(seed=514)
        esp = colocar_titanes(g, 1, 4277, Zone.LINEA_DEFENSA)
        aliado1 = _aliado_de_coste(g, 0, Zone.MANO, 1)

        jugar_titanes(g, aliado1)
        resp = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta" and e.jugador == 1:
                cands = [
                    a for a in g.acciones_legales(1)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == esp.uid
                ]
                if cands:
                    resp = cands[0]
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertIsNotNone(resp)
        g.aplicar(resp)
        responder_titanes(g)
        self.assertIs(esp.zona, Zone.CASTILLO)
        self.assertIs(aliado1.zona, Zone.CEMENTERIO)

    # ---- #4278 Caleuche --------------------------------------------------
    def test_c4278_no_anulable_baraja_coste2_y_roba_dos(self):
        self.assert_entrada(4278, completo_carta=True)
        g = partida_titanes(seed=515)
        caleuche = colocar_titanes(g, 0, 4278, Zone.MANO)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        jugar_titanes(g, caleuche)
        responder_titanes(g, opcion="barajar_robar", elegir=[rival2.uid])
        self.assertIs(rival2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertIs(cienpies.zona, Zone.MANO)

    # ---- #4031 Acabar la Esperanza ---------------------------------------
    def test_c4031_convierte_carta_y_muestra_hasta_dos_del_mismo_tipo(self):
        self.assert_entrada(4031, completo_carta=True)
        g = partida_titanes(seed=516)
        acabar = colocar_titanes(g, 0, 4031, Zone.MANO)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)
        a1 = _aliado_de_coste(g, 0, Zone.CASTILLO, 1)
        a2 = _aliado_de_coste(g, 0, Zone.CASTILLO, 2)

        jugar_titanes(g, acabar)
        responder_titanes(g, elegir=[rival2.uid])
        self.assertTrue(rival2.conversion and rival2.conversion.habilidad == "sin_habilidad")
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
