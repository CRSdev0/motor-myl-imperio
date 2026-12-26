"""Tests del Sublote F3-A de Kaiju vs Mecha: Titanes (Talismanes de ventana/fase y disrupción).

Cartas cubiertas (10 diseños / 11 fichas):
- #4046 Pulso Kaiju (2 cláusulas)
- #4047 Duelo en Marte (3 cláusulas)
- #4048 Absorber Kaiju (3 cláusulas)
- #4049 Hambre del Vacío (3 cláusulas)
- #4078 Sentir Energía (2 cláusulas)
- #4079 Silenciar Mundo (2 cláusulas)
- #4080 Invasión (3 cláusulas)
- #4082 Misiles de Rastreo (2 cláusulas)
- #4087 ¡No Más Bichos! (2 cláusulas)
- #4117 / #4177 Cortar las Cadenas (2 cláusulas × 2 fichas)
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine import modcoste as MC
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.titanes_reparto_api import elegir_busqueda_repartida

from tests.plantilla_titanes import (
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, nombre_idx: int = 0) -> CardInst:
    cands = []
    for d in sorted(g.db._defs.values(), key=lambda x: x.id):
        if d.tipo is CardType.ALIADO and d.coste_oro == coste and d.id not in g.habilidades:
            cands.append(d)
    if not cands:
        cands = [d for d in sorted(g.db._defs.values(), key=lambda x: x.id) if d.tipo is CardType.ALIADO and d.coste_oro == coste]
    d = cands[nombre_idx % len(cands)]
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class SubloteTitanesF3A(PlantillaTitanes):
    # =========================================================================
    # #4046 Pulso Kaiju (2 cláusulas)
    # =========================================================================

    def test_c4046_buscar_3_aliados_distinto_nombre_y_robar(self):
        self.assert_entrada(4046, completo_carta=True)
        g = partida_titanes(seed=1501)
        a1 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1, nombre_idx=0)
        a2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=2, nombre_idx=0)
        a3 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=3, nombre_idx=0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        t = colocar_titanes(g, 0, 4046, Zone.MANO)
        a1_copia = colocar_titanes(g, 0, g.db.get(a1.def_id).numero, Zone.CASTILLO)
        jugar_titanes(g, t)
        elegir_busqueda_repartida(g, (a1, a2, a3), (a1,), prohibida=a1_copia)
        responder_titanes(g)
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.CEMENTERIO)
        self.assertIs(a3.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)  # a1 + 1 robada

    def test_c4046_cementerio_rival_no_destierra_aliados(self):
        g = partida_titanes(seed=1502)
        colocar_titanes(g, 0, 4046, Zone.CEMENTERIO)
        ali = _aliado_inerte(g, 0, Zone.CEMENTERIO)
        fuente_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        restrs = C.restricciones_sobre(g, ali, "ser_desterrado")
        self.assertTrue(any(C.fuente_bloqueada(g, r, fuente_riv, 0) for r in restrs))

    # =========================================================================
    # #4047 Duelo en Marte (3 cláusulas)
    # =========================================================================

    def test_c4047_buscar_3_armas_o_totem_repartiendo(self):
        self.assert_entrada(4047, completo_carta=True)
        g = partida_titanes(seed=1503)
        w1 = colocar_titanes(g, 0, 4091, Zone.CASTILLO)
        w2 = colocar_titanes(g, 0, 4092, Zone.CASTILLO)
        tot = colocar_titanes(g, 0, 4128, Zone.CASTILLO)
        t = colocar_titanes(g, 0, 4047, Zone.MANO)
        ali = _aliado_inerte(g, 0, Zone.CASTILLO)
        jugar_titanes(g, t)
        elegir_busqueda_repartida(g, (w1, w2, tot), (w1,), no_candidata=ali)
        responder_titanes(g)
        self.assertIs(w1.zona, Zone.MANO)
        self.assertIs(w2.zona, Zone.CEMENTERIO)
        self.assertIs(tot.zona, Zone.CEMENTERIO)

    def test_c4047_cementerio_armas_y_totem_no_barajados_en_juego(self):
        g = partida_titanes(seed=1504)
        colocar_titanes(g, 0, 4047, Zone.CEMENTERIO)
        arma = colocar_titanes(g, 0, 4091, Zone.LINEA_DEFENSA)
        self.assertTrue(len(C.restricciones_sobre(g, arma, "ser_barajado")) >= 1)

    def test_c4047_cementerio_armas_y_totem_no_desterrados_de_cementerio(self):
        g = partida_titanes(seed=1505)
        colocar_titanes(g, 0, 4047, Zone.CEMENTERIO)
        tot = colocar_titanes(g, 1, 4128, Zone.CEMENTERIO)
        self.assertTrue(len(C.restricciones_sobre(g, tot, "ser_desterrado")) >= 1)

    # =========================================================================
    # #4048 Absorber Kaiju (3 cláusulas)
    # =========================================================================

    def test_c4048_reduce_coste_por_aliados_minimo_1(self):
        self.assert_entrada(4048, completo_carta=True)
        g = partida_titanes(seed=1506)
        _en_vigilia(g, 0)
        for _ in range(6):
            _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)  # solo 1 Oro: coste base 5 -> reducido a minimo 1
        t = colocar_titanes(g, 0, 4048, Zone.MANO)
        g.aplicar(Action.jugar(t.uid))
        responder_titanes(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c4048_anular_cuesta_oro_adicional(self):
        g = partida_titanes(seed=1507)
        _en_vigilia(g, 0)
        for _ in range(5):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        anulador = colocar_titanes(g, 1, 4058, Zone.MANO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)  # 0 de Dragón Dorado + 1 de la tasa
        pagado_antes = len(g.state.jugadores[1].oro_pagado)
        t = colocar_titanes(g, 0, 4048, Zone.MANO)
        g.aplicar(Action.jugar(t.uid))
        marco = g._marco_jugada(t.uid)
        self.assertEqual(g.tasa_anular_de_marco(marco), 1)
        pago = Action.jugar(anulador.uid)
        self.assertIn(pago, g.acciones_legales(1))
        g.aplicar(pago)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].oro_pagado) - pagado_antes, 1)
        self.assertIs(anulador.zona, Zone.DESTIERRO)

    def test_c4048_sin_oro_no_abre_d_para_anulacion_inviable(self):
        g = partida_titanes(seed=1507)
        _en_vigilia(g, 0)
        for _ in range(5):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        self.assertFalse(g.state.jugadores[1].reserva_oro)
        anulador = colocar_titanes(g, 1, 4058, Zone.MANO)
        t = colocar_titanes(g, 0, 4048, Zone.MANO)
        g.aplicar(Action.jugar(t.uid))
        self.assertIsNone(g._marco_jugada(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIs(anulador.zona, Zone.MANO)

    def test_c4048_aliados_pierden_habilidad_y_son_barajados(self):
        g = partida_titanes(seed=1508)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        a1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        t = colocar_titanes(g, 0, 4048, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(a0.zona, Zone.CASTILLO)
        self.assertIs(a1.zona, Zone.CASTILLO)

    # =========================================================================
    # #4049 Hambre del Vacío (3 cláusulas)
    # =========================================================================

    def test_c4049_fase_final_roba_y_convierte_2_oros_rivales(self):
        self.assert_entrada(4049, completo_carta=True)
        g = partida_titanes(seed=1509)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        o1 = colocar_titanes(g, 1, 4054, Zone.RESERVA_ORO)
        o2 = colocar_titanes(g, 1, 4055, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, 4049, Zone.MANO)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.primer_turno = False
        g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(t.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertTrue(C.silenciada(g, o1))
        self.assertTrue(C.silenciada(g, o2))

    def test_c4049_cementerio_indesterrable(self):
        g = partida_titanes(seed=1510)
        t = colocar_titanes(g, 0, 4049, Zone.CEMENTERIO)
        self.assertTrue(len(C.restricciones_sobre(g, t, "ser_desterrado")) >= 1)

    def test_c4049_cementerio_cartas_en_juego_no_pierden_habilidad(self):
        g = partida_titanes(seed=1511)
        colocar_titanes(g, 0, 4049, Zone.CEMENTERIO)
        a = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        self.assertTrue(len(C.restricciones_sobre(g, a, "perder_habilidad")) >= 1)

    # =========================================================================
    # #4078 Sentir Energía (2 cláusulas)
    # =========================================================================

    def test_c4078_barajar_cementerio_y_robar(self):
        self.assert_entrada(4078, completo_carta=True)
        g = partida_titanes(seed=1512)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        c_cem = _oro_inerte(g, 0, Zone.CEMENTERIO)
        t = colocar_titanes(g, 0, 4078, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="barajar_cementerio", elegir=[c_cem.uid])
        self.assertIs(c_cem.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4078_activada_cementerio_prevenir_perder_habilidad(self):
        from tests.plantilla_titanes import activaciones_titanes, eventos_titanes
        # El ID interno del evento no prueba el efecto: Red Shadow sí pierde
        # la habilidad, otro Talismán que sólo afecta no permite responder.
        for j in (0, 1):
            for positiva in (True, False):
                with self.subTest(asiento=j, perdida=positiva):
                    rival = 1 - j
                    g = partida_titanes(seed=1513 + j)
                    g.modo_ventana_respuesta = "siempre"
                    g.state.activo = g.state.turno_de = rival
                    g.state.inactivo = j
                    g.state.tp = TP.VIGILIA_LIBRE
                    g.primer_turno = False
                    t = colocar_titanes(g, j, 4078, Zone.CEMENTERIO)
                    objetivo = colocar_titanes(g, j, 4139, Zone.LINEA_DEFENSA)
                    relleno_titanes(g, j, Zone.CASTILLO, 4, excluir=(4078, 4074, 4030, 4139))
                    atacante = colocar_titanes(g, rival, 4074 if positiva else 4030, Zone.MANO)
                    if positiva:
                        a = activaciones_titanes(g, atacante, rival)
                        self.assertTrue(a)
                        g.aplicar(a[0])
                    else:
                        jugar_titanes(g, atacante)
                    for _ in range(10):
                        e = g.elecciones[0]
                        if e.tipo.value == "respuesta":
                            break
                        if e.tipo.value == "opcion":
                            g.aplicar(Action.elegir_opcion(e.opciones[0]))
                        elif e.tipo.value == "cartas":
                            elegido = [objetivo.uid] if objetivo.uid in e.candidatos else []
                            g.aplicar(Action.elegir_cartas(tuple(elegido or list(e.candidatos)[:e.minimo])))
                        else:
                            self.fail(f"Paso inesperado: {e.tipo.value}")
                    activadas = activaciones_titanes(g, t, j)
                    if positiva:
                        self.assertEqual(len(activadas), 1)
                        g.aplicar(activadas[0])
                        responder_titanes(g, elegir=[objetivo.uid])
                        self.assertIs(t.zona, Zone.CASTILLO)
                        self.assertFalse(C.silenciada(g, objetivo))
                        self.assertTrue(eventos_titanes(g, "accion_prevenida"))
                    else:
                        self.assertFalse(activadas)
                        self.assertIs(t.zona, Zone.CEMENTERIO)

    # =========================================================================
    # #4079 Silenciar Mundo (2 cláusulas)
    # =========================================================================

    def test_c4079_armas_y_totem_rivales_pierden_habilidad(self):
        self.assert_entrada(4079, completo_carta=True)
        g = partida_titanes(seed=1514)
        tot = colocar_titanes(g, 1, 4128, Zone.LINEA_APOYO)
        t = colocar_titanes(g, 0, 4079, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertTrue(C.silenciada(g, tot))

    def test_c4079_si_coste_total_3_o_menos_roba_hasta_2(self):
        g = partida_titanes(seed=1515)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        colocar_titanes(g, 1, 4128, Zone.LINEA_APOYO)  # coste <= 3
        t = colocar_titanes(g, 0, 4079, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # =========================================================================
    # #4080 Invasión (3 cláusulas)
    # =========================================================================

    def test_c4080_solo_pagando_coste_y_no_anulable(self):
        self.assert_entrada(4080, completo_carta=True)
        g = partida_titanes(seed=1516)
        self.assertTrue(g.habilidades[60080]["solo_pagando_coste"])
        self.assertIn("anular", g.habilidades[60080]["inmunidades"])

    def test_c4080_desterrar_oro_oponente_y_robar_2(self):
        g = partida_titanes(seed=1517)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        oro_riv = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, 4080, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="oro_oponente", elegir=[oro_riv.uid])
        self.assertIs(oro_riv.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4080_desterrar_hasta_2_no_oro_y_robar_2(self):
        g = partida_titanes(seed=1518)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        a1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        a2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        t = colocar_titanes(g, 0, 4080, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="hasta_2_no_oro", elegir=[a1.uid, a2.uid])
        self.assertIs(a1.zona, Zone.DESTIERRO)
        self.assertIs(a2.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # =========================================================================
    # #4082 Misiles de Rastreo (2 cláusulas)
    # =========================================================================

    def test_c4082_buscar_copia_oro_y_desterrar_coste_3(self):
        self.assert_entrada(4082, completo_carta=True)
        g = partida_titanes(seed=1519)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        oro_copia = _oro_inerte(g, 1, Zone.CASTILLO)
        a_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        t = colocar_titanes(g, 0, 4082, Zone.MANO)
        jugar_titanes(g, t)
        # El efecto permite escoger UN Castillo; no depender del primero del menú.
        responder_titanes(g, opcion="castillo_rival", elegir=[a_riv.uid, oro_copia.uid])
        self.assertIs(oro_copia.zona, Zone.RESERVA_ORO)
        self.assertEqual(oro_copia.controller, 0)
        self.assertEqual(oro_copia.owner, 1)
        self.assertIn(oro_copia, g.state.jugadores[0].reserva_oro)
        self.assertNotIn(oro_copia, g.state.jugadores[1].reserva_oro)
        self.assertIs(a_riv.zona, Zone.DESTIERRO)

    def test_c4082_activada_cementerio_barajar_4_y_robar_2(self):
        g = partida_titanes(seed=1520)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        c1 = _oro_inerte(g, 0, Zone.CEMENTERIO)
        c2 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        t = colocar_titanes(g, 0, 4082, Zone.CEMENTERIO)
        activar_titanes(g, t, 0, elegir=[c1.uid, c2.uid])
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # =========================================================================
    # #4087 ¡No Más Bichos! (2 cláusulas)
    # =========================================================================

    def test_c4087_baraja_coste_1_y_roba_5_menos_barajadas(self):
        self.assert_entrada(4087, completo_carta=True)
        g = partida_titanes(seed=1521)
        relleno_titanes(g, 0, Zone.CASTILLO, 8)
        a1 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        a2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, 4087, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(a1.zona, Zone.CASTILLO)
        self.assertIs(a2.zona, Zone.CASTILLO)
        # 5 - 2 barajadas = 3 robadas
        self.assertEqual(len(g.state.jugadores[0].mano), 3)

    def test_c4087_activada_cementerio_descartar_para_barajar(self):
        g = partida_titanes(seed=1522)
        _en_vigilia(g, 0)
        d_mano = _oro_inerte(g, 0, Zone.MANO)
        t = colocar_titanes(g, 0, 4087, Zone.CEMENTERIO)
        activar_titanes(g, t, 0, elegir=[d_mano.uid])
        self.assertIs(d_mano.zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CASTILLO)

    # =========================================================================
    # #4117 / #4177 Cortar las Cadenas (2 cláusulas × 2 fichas)
    # =========================================================================

    def _test_cortar_cadenas_botar(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 5)

    def _test_cortar_cadenas_destierro(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, numero, Zone.DESTIERRO)
        activar_titanes(g, t, 0, opcion="robar")
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4117_botar_5_cartas(self):
        self._test_cortar_cadenas_botar(4117, 1523)

    def test_c4117_destierro_robar_2_o_buscar_tenshi(self):
        self._test_cortar_cadenas_destierro(4117, 1623)

    def test_c4177_botar_5_cartas(self):
        self._test_cortar_cadenas_botar(4177, 1524)

    def test_c4177_destierro_robar_2_o_buscar_tenshi(self):
        self._test_cortar_cadenas_destierro(4177, 1624)


if __name__ == "__main__":
    unittest.main()
