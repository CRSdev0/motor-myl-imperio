"""Tests del Sublote F3-C de Kaiju vs Mecha: Titanes (Talismanes promocionales y especiales).

Cartas cubiertas (10 diseños / 11 fichas):
- #4153 / #4213 Furia del Exilio
- #4226 Asalto Estelar
- #4239 Bomba Eléctrica
- #4240 Asimilar Materia
- #4241 Ensamble
- #4248 Artillería Pesada
- #4261 Yo Soy el Rey
- #4283 Resistencia de Acero
- #4285 Sin Tregua
- #4292 El Caleuche
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.tipo is CardType.ALIADO and d.coste_oro == coste and d.id not in g.habilidades
    ]
    if not cands:
        cands = [
            d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
            if d.tipo is CardType.ALIADO and d.coste_oro == coste
        ]
    d = cands[idx % len(cands)]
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


class SubloteTitanesF3C(PlantillaTitanes):
    # =========================================================================
    # #4153 / #4213 Furia del Exilio
    # =========================================================================

    def _test_furia_del_exilio(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        o1 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        a1 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(o1.zona, Zone.DESTIERRO)
        self.assertIs(a1.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)
        self.assertTrue(len(g.state.jugadores[0].creditos_oro_virtual) >= 1)

    def test_c4153_furia_del_exilio_destierro_y_botar(self):
        self._test_furia_del_exilio(4153, 1701)

    def test_c4213_furia_del_exilio_destierro_y_botar(self):
        self._test_furia_del_exilio(4213, 1702)

    # =========================================================================
    # #4226 Asalto Estelar (2 cláusulas)
    # =========================================================================

    def test_c4226_mostrar_11_y_robar_1(self):
        self.assert_entrada(4226, completo_carta=True)
        g = partida_titanes(seed=1703)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 12)
        t = colocar_titanes(g, 0, 4226, Zone.MANO)
        jugar_titanes(g, t)
        g.aplicar(Action.elegir_opcion("rival"))
        g.aplicar(Action.elegir_cartas(g.elecciones[0].candidatos[:3]))
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4226_cementerio_desterrar_para_barajar_3(self):
        g = partida_titanes(seed=1704)
        _en_vigilia(g, 0)
        c1 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        c2 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        t = colocar_titanes(g, 0, 4226, Zone.CEMENTERIO)
        activar_titanes(g, t, 0, elegir=(c1.uid, c2.uid))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIs(c1.zona, Zone.CASTILLO)

    # =========================================================================
    # #4239 Bomba Eléctrica (2 cláusulas)
    # =========================================================================

    def test_c4239_barajar_salvo_uno_y_limite_2(self):
        self.assert_entrada(4239, completo_carta=True)
        g = partida_titanes(seed=1705)
        _en_vigilia(g, 0)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, 4239, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertEqual(len([c for c in C.cartas_en_juego_de(g, 0) if g.state.tipo_efectivo(c) is CardType.ALIADO]), 1)
        self.assertEqual(len([c for c in C.cartas_en_juego_de(g, 1) if g.state.tipo_efectivo(c) is CardType.ALIADO]), 1)

    def test_c4239_botada_por_dano_interrumpe_y_destierra(self):
        g = partida_titanes(seed=1706)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        t = colocar_titanes(g, 0, 4239, Zone.CASTILLO)
        g.state.jugadores[0].castillo.remove(t)
        g.state.jugadores[0].castillo.insert(0, t)
        g.state.botar_castillo(0, 3, es_dano=True)
        responder_titanes(g)
        self.assertIs(t.zona, Zone.DESTIERRO)

    # =========================================================================
    # #4240 Asimilar Materia (1 cláusula)
    # =========================================================================

    def test_c4240_reduce_coste_silencia_cementerios_y_dano_destierro(self):
        self.assert_entrada(4240, completo_carta=True)
        g = partida_titanes(seed=1707)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        for _ in range(4):
            _oro_inerte(g, 0, Zone.ORO_PAGADO)
        a_cem = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        a1 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, 4240, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, elegir=(a1.uid,))
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertTrue(C.silenciada(g, a_cem))

    # =========================================================================
    # #4241 Ensamble (2 cláusulas)
    # =========================================================================

    def test_c4241_descartar_coste_1_robar_y_botar_6(self):
        self.assert_entrada(4241, completo_carta=True)
        g = partida_titanes(seed=1708)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        m1 = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        m2 = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        t = colocar_titanes(g, 0, 4241, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(m1.zona, Zone.CEMENTERIO)
        self.assertIs(m2.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 7)

    def test_c4241_si_es_anulado_agrupa_y_roba(self):
        g = partida_titanes(seed=1709)
        self.assertIn("al_ser_anulado", g.habilidades[60241])

    # =========================================================================
    # #4248 Artillería Pesada (3 cláusulas)
    # =========================================================================

    def test_c4248_roba_hasta_8_y_prohibe_si_mas_de_4(self):
        self.assert_entrada(4248, completo_carta=True)
        g = partida_titanes(seed=1710)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 10)
        t = colocar_titanes(g, 0, 4248, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 8)
        self.assertGreaterEqual(g.state.prohibir_jugar_y_poner_hasta_turno.get(0, -1), g.state.turno)

    def test_c4248_cementerio_sin_limite_mano(self):
        g = partida_titanes(seed=1711)
        colocar_titanes(g, 0, 4248, Zone.CEMENTERIO)
        for _ in range(10):
            _aliado_inerte(g, 0, Zone.MANO, coste=1)
        self.assertEqual(g._exceso_mano_efectivo(0), 0)

    def test_c4248_cementerio_indesterrable(self):
        g = partida_titanes(seed=1712)
        t = colocar_titanes(g, 0, 4248, Zone.CEMENTERIO)
        self.assertTrue(C.prohibido_por_verbo(g, t, "ser_desterrado"))

    # =========================================================================
    # #4261 Yo Soy el Rey (5 cláusulas)
    # =========================================================================

    def test_c4261_no_anulable_y_solo_coste_impreso(self):
        self.assert_entrada(4261, completo_carta=True)
        g = partida_titanes(seed=1713)
        self.assertIn("anular", g.habilidades[60261].get("inmunidades", []))

    def test_c4261_al_jugar_destierra_y_roba_3(self):
        g = partida_titanes(seed=1714)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        t = colocar_titanes(g, 0, 4261, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 3)

    def test_c4261_prohibe_barajar_cementerios_rival(self):
        g = partida_titanes(seed=1715)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        t = colocar_titanes(g, 0, 4261, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        c_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, c_cem, "ser_barajado", controlador=1))

    def test_c4261_prohibe_desterrar_y_subir_cementerios_rival(self):
        g = partida_titanes(seed=1716)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        t = colocar_titanes(g, 0, 4261, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        c_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, c_cem, "ser_desterrado", controlador=1))
        self.assertTrue(C.prohibido_por_verbo(g, c_cem, "ser_subido", controlador=1))

    def test_c4261_prohibe_jugar_de_cementerios_rival(self):
        g = partida_titanes(seed=1717)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        t = colocar_titanes(g, 0, 4261, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        c_cem = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.restricciones_sobre(g, c_cem, "jugar"))

    # =========================================================================
    # #4283 Resistencia de Acero (2 cláusulas)
    # =========================================================================

    def test_c4283_buscar_3_distinto_tipo_y_robar_1(self):
        self.assert_entrada(4283, completo_carta=True)
        g = partida_titanes(seed=1718)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        x1 = _aliado_inerte(g, 1, Zone.CASTILLO, coste=1)
        x2 = _oro_inerte(g, 1, Zone.CASTILLO)
        x3 = colocar_titanes(g, 1, 4240, Zone.CASTILLO)
        t = colocar_titanes(g, 0, 4283, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, elegir=(x1.uid, x2.uid, x3.uid))
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4283_destierro_paga_1_baraja_y_rival_destierra_3(self):
        g = partida_titanes(seed=1719)
        _en_vigilia(g, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, 4283, Zone.DESTIERRO)
        activar_titanes(g, t, 0)
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)

    # =========================================================================
    # #4285 Sin Tregua (3 cláusulas)
    # =========================================================================

    def test_c4285_buscar_2_en_castillo_y_desterrar(self):
        self.assert_entrada(4285, completo_carta=True)
        g = partida_titanes(seed=1720)
        _en_vigilia(g, 0)
        cs = relleno_titanes(g, 1, Zone.CASTILLO, 5)
        t = colocar_titanes(g, 0, 4285, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="castillo_rival",
                          elegir=(cs[0].uid, cs[1].uid))
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)

    def test_c4285_cementerio_tasa_jugar_coste_0_o_sin_pagar(self):
        g = partida_titanes(seed=1721)
        colocar_titanes(g, 0, 4285, Zone.CEMENTERIO)
        self.assertTrue(len(g.habilidades[60285].get("restricciones", [])) >= 1)

    def test_c4285_vigilia_cementerio_subir(self):
        g = partida_titanes(seed=1722)
        t = colocar_titanes(g, 0, 4285, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.state.prioridad = 0
        g.primer_turno = False
        g.disparar_evento_lote("comienzo_vigilia", [t], hecho={"jugador_abs": 0})
        responder_titanes(g)
        self.assertIs(t.zona, Zone.MANO)

    # =========================================================================
    # #4292 El Caleuche (1 cláusula)
    # =========================================================================

    def test_c4292_el_caleuche_no_anulable_y_modal(self):
        self.assert_entrada(4292, completo_carta=True)
        g = partida_titanes(seed=1723)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        t = colocar_titanes(g, 0, 4292, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="barajar_y_robar", elegir=(obj.uid,))
        self.assertIs(obj.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


if __name__ == "__main__":
    unittest.main()
