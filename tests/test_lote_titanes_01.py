"""Pruebas dirigidas del Lote 01 (Fase F0) de Kaiju vs Mecha: Titanes.

Cartas cubiertas (8 diseños únicos, 9 fichas):
- #4286 Oro 25 Años (sin habilidad, verificación de base)
- #4059 Cienpiés-SP
- #4262 Cambiar de Tamaño
- #4268 Frankenstein o el Moderno Prometeo
- #4269 Fisión Nuclear (programa parcial, peaje y diferido por la API)
- #4026 / #4293 Golpe Solar (representante y variante promocional)
- #4050 Activar Tenshi Z
- #4051 Aniquilar Titanes
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    activaciones_titanes,
    colocar_titanes,
    def_de_titanes,
    eventos_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)
from myl.engine import CardInst, catalogo  # noqa: E402
from tests.titanes_fision_api import paga_aniquilar, diferida  # noqa: E402


def _aliado_de_coste(g, jugador: int, zona: Zone, coste: int) -> CardInst:
    """Coloca un Aliado inerte de Titanes del coste exacto pedido."""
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


def _arma_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return relleno_titanes(g, jugador, zona, 1, tipo=CardType.ARMA)[0]


def _talisman_destruir_coste2(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4051, zona)


class LoteTitanes01(PlantillaTitanes):

    # ---- #4286 Oro 25 Años -----------------------------------------------
    def test_c4286_sin_habilidad_en_catalogo(self):
        e = self.assert_entrada(4286, completo_carta=True)
        self.assertTrue(e.get("sin_habilidades"))

    # ---- #4059 Cienpiés-SP -----------------------------------------------
    def test_c4059_anula_carta_coste_3_o_menos(self):
        self.assert_entrada(4059, completo_carta=True)
        g = partida_titanes(seed=101)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        aliado3 = _aliado_de_coste(g, 0, Zone.MANO, 3)
        jugar_titanes(g, aliado3)
        legales = [
            a for a in g.acciones_legales(1)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == cienpies.uid
        ]
        self.assertTrue(legales, "Cienpiés-SP debe poder responder a coste 3")
        g.aplicar(legales[0])
        responder_titanes(g)
        self.assertIs(aliado3.zona, Zone.CEMENTERIO)
        self.assertIs(cienpies.zona, Zone.CEMENTERIO)

    def test_c4059_no_anula_carta_coste_mayor_a_3(self):
        g = partida_titanes(seed=102)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        aliado5 = _aliado_de_coste(g, 0, Zone.MANO, 5)
        jugar_titanes(g, aliado5)
        legales = [
            a for a in g.acciones_legales(1)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == cienpies.uid
        ]
        self.assertEqual(legales, [])
        responder_titanes(g)
        self.assertIs(aliado5.zona, Zone.LINEA_DEFENSA)

    # ---- #4262 Cambiar de Tamaño -----------------------------------------
    def test_c4262_suprime_dano_destierra_por_fuerza_y_baraja_destierro(self):
        self.assert_entrada(4262, completo_carta=True)
        g = partida_titanes(seed=103)
        talisman = colocar_titanes(g, 0, 4262, Zone.MANO)
        atacante = _aliado_de_coste(g, 0, Zone.LINEA_ATAQUE, 1)
        g.state.registrar_historial(0, "ataque", inst=atacante)
        fuerza_atq = g.fuerza_efectiva(atacante)
        self.assertGreater(fuerza_atq, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, fuerza_atq + 3)
        dest = relleno_titanes(g, 0, Zone.DESTIERRO, 2)
        cast_rival_antes = len(g.state.jugadores[1].castillo)

        jugar_titanes(g, talisman)
        responder_titanes(g, elegir=[atacante.uid, dest[0].uid, dest[1].uid])

        self.assertTrue(eventos_titanes(g, "dano_suprimido"))
        self.assertEqual(
            len(g.state.jugadores[1].castillo),
            cast_rival_antes - fuerza_atq,
        )
        self.assertEqual(len(g.state.jugadores[1].destierro), fuerza_atq)
        for d_inst in dest:
            self.assertIs(d_inst.zona, Zone.CASTILLO)

    # ---- #4268 Frankenstein o el Moderno Prometeo ------------------------
    def test_c4268_descarta_pierde_habilidad_una_vez_por_turno(self):
        self.assert_entrada(4268, completo_carta=True)
        g = partida_titanes(seed=104)
        frank = colocar_titanes(g, 0, 4268, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.MANO, 2)
        objetivo = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, frank, 1, objetivo.uid)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        acts = [
            a for a in activaciones_titanes(g, frank, 0)
            if a.objetivo == 1
        ]
        self.assertEqual(acts, [])

    def test_c4268_en_tu_turno_paga_y_baraja_para_cancelar_habilidad(self):
        g = partida_titanes(seed=105)
        frank = colocar_titanes(g, 0, 4268, Zone.RESERVA_ORO)
        frank2 = colocar_titanes(g, 0, 4268, Zone.RESERVA_ORO)
        mano_extra = relleno_titanes(g, 0, Zone.MANO, 2)
        objetivo = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        acc = [
            a for a in activaciones_titanes(g, frank2, 0)
            if a.objetivo == 1
        ][0]
        g.aplicar(acc)
        # Responder coste/objetivo de frank2 hasta llegar a ventana de respuesta
        resp_frank = None
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                cands = [
                    a for a in g.acciones_legales(e.jugador)
                    if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == frank.uid
                ]
                if cands:
                    resp_frank = cands[0]
                    break
                g.aplicar(Action.no_responder())
            else:
                pref = [
                    u for u in (objetivo.uid, mano_extra[0].uid)
                    if u in e.candidatos
                ][:e.maximo]
                if len(pref) < e.minimo:
                    pref += [u for u in e.candidatos if u not in pref][:e.minimo - len(pref)]
                g.aplicar(Action.elegir_cartas(tuple(pref)))
        self.assertIsNotNone(
            resp_frank,
            "Frankenstein debe poder responder en tu turno para cancelar habilidad de un Oro",
        )
        g.aplicar(resp_frank)
        responder_titanes(g, elegir=[mano_extra[1].uid])
        self.assertIs(frank.zona, Zone.ORO_PAGADO)
        self.assertFalse(C.silenciada(g, objetivo))

    # ---- #4269 Fisión Nuclear --------------------------------------------
    def test_c4269_tasa_desterrar_mano_bloquea_sin_cartas_en_mano(self):
        datos, _ = catalogo.cargar_para_partida(DB_TITANES)
        self.assertIs(datos["cartas"]["4269"]["completo_carta"], False)
        for modo in ("declina", "sin_mano"):
            with self.subTest(modo=modo):
                funciona, evidencia = paga_aniquilar(modo)
                self.assertTrue(funciona, evidencia)
                self.assertTrue(evidencia["ofertas"], evidencia)
                eventos=evidencia["despues"]["eventos"]
                cobros=[e["pagado"] for e in eventos if e["tipo"]=="fision_peaje_resuelto"]
                self.assertEqual(cobros, [False] if modo=="declina" else [])

    def test_c4269_tasa_desterrar_mano_cobra_y_permite_afectar_con_mano(self):
        funciona, evidencia = paga_aniquilar("paga")
        self.assertTrue(funciona, evidencia)
        eventos = evidencia["despues"]["eventos"]
        self.assertEqual([e["pagado"] for e in eventos
                          if e["tipo"]=="fision_peaje_resuelto"], [True])

    def test_c4269_fase_final_oponente_barajar_obligatorio_o_robar_dos(self):
        for modo in ("barajar", "robar"):
            with self.subTest(modo=modo):
                funciona, evidencia = diferida(modo)
                self.assertTrue(funciona, evidencia)
                self.assertEqual(evidencia["ventana"]["actor"], 0)
                self.assertEqual(set(evidencia["ventana"]["opciones"]), {"barajar", "robar"})

    # ---- #4026 y #4293 Golpe Solar ---------------------------------------
    def test_c4026_destierra_descarta_reduce_coste_y_baraja_oponente(self):
        self.assert_entrada(4026, completo_carta=True)
        g = partida_titanes(seed=109)
        golpe = colocar_titanes(g, 0, 4026, Zone.MANO)
        descartes = relleno_titanes(g, 0, Zone.MANO, 2)
        aliado2 = _aliado_de_coste(g, 0, Zone.MANO, 2)
        rival1 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        jugar_titanes(g, golpe)
        responder_titanes(
            g, opcion="2",
            elegir=[rival1.uid, descartes[0].uid, descartes[1].uid, aliado2.uid],
        )
        self.assertIs(golpe.zona, Zone.DESTIERRO)
        self.assertIs(descartes[0].zona, Zone.CEMENTERIO)
        self.assertIs(descartes[1].zona, Zone.CEMENTERIO)
        self.assertIs(aliado2.zona, Zone.LINEA_DEFENSA)
        self.assertIs(rival1.zona, Zone.CASTILLO)

    def test_c4293_variante_promocional_juega_aliado_desde_cementerio(self):
        self.assert_entrada(4293, completo_carta=True)
        g = partida_titanes(seed=110)
        golpe = colocar_titanes(g, 0, 4293, Zone.MANO)
        descarte = relleno_titanes(g, 0, Zone.MANO, 1)[0]
        aliado1_cem = _aliado_de_coste(g, 0, Zone.CEMENTERIO, 1)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        jugar_titanes(g, golpe)
        # Primero elegir modo 'cementerio' si se pregunta, luego '1' en 'hasta'
        if g.elecciones and g.elecciones[0].tipo.value == "opcion" and "cementerio" in g.elecciones[0].opciones:
            g.aplicar(Action.elegir_opcion("cementerio"))
        responder_titanes(
            g, opcion="1",
            elegir=[aliado1_cem.uid, rival2.uid, descarte.uid],
        )
        self.assertIs(golpe.zona, Zone.DESTIERRO)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(aliado1_cem.zona, Zone.LINEA_DEFENSA)
        self.assertIs(rival2.zona, Zone.CASTILLO)

    # ---- #4050 Activar Tenshi Z ------------------------------------------
    def test_c4050_muestra_oro_a_pagado_y_arma_a_mano(self):
        self.assert_entrada(4050, completo_carta=True)
        g = partida_titanes(seed=111)
        tenshi = colocar_titanes(g, 0, 4050, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 1)
        oro = _oro_inerte(g, 0, Zone.CASTILLO)
        arma = _arma_inerte(g, 0, Zone.CASTILLO)

        jugar_titanes(g, tenshi)
        responder_titanes(g)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(tenshi.zona, Zone.CEMENTERIO)

    def test_c4050_destierra_desde_cementerio_pierde_habilidad(self):
        g = partida_titanes(seed=112)
        tenshi = colocar_titanes(g, 0, 4050, Zone.CEMENTERIO)
        objetivo = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 1)

        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, tenshi, 0, objetivo.uid)
        self.assertIs(tenshi.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, objetivo))

    # ---- #4051 Aniquilar Titanes -----------------------------------------
    def test_c4051_no_anulable_destruye_coste2_y_convierte_en_oro_pagado(self):
        self.assert_entrada(4051, completo_carta=True)
        g = partida_titanes(seed=113)
        aniquilar = colocar_titanes(g, 0, 4051, Zone.MANO)
        cienpies = colocar_titanes(g, 1, 4059, Zone.MANO)
        g.state.oro_de_prueba(1)
        rival2 = _aliado_de_coste(g, 1, Zone.LINEA_DEFENSA, 2)

        jugar_titanes(g, aniquilar)
        responder_titanes(g, opcion="destruir", elegir=[rival2.uid])
        self.assertIs(rival2.zona, Zone.CEMENTERIO)
        self.assertIs(aniquilar.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(aniquilar), CardType.ORO)
        self.assertTrue(C.silenciada(g, aniquilar))
        self.assertIs(cienpies.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
