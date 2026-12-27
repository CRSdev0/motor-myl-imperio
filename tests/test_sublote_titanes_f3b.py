"""Tests del Sublote F3-B de Kaiju vs Mecha: Titanes (Talismanes pares Foil).

Cartas cubiertas (10 diseños / 20 fichas):
- #4118 / #4178 Cadenas de Titán
- #4120 / #4180 Saurial
- #4123 / #4183 Herido Peleo Mejor
- #4124 / #4184 Heraldos del Titán
- #4145 / #4205 Rayo Penetrante
- #4148 / #4208 Ruptura del Límite
- #4149 / #4209 Escudo Prisma Zeta
- #4150 / #4210 Liberar Esclavos
- #4151 / #4211 Niebla Cuántica
- #4152 / #4212 Protocolo Totémico
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine.actions import Action, ActionType
from myl.engine.cards import CardInst, CardType
from myl.engine.game import GameError
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activaciones_titanes,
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


def _totem_inerte(g, jugador: int, zona: Zone, coste: int = 2) -> CardInst:
    d = next(
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.tipo is CardType.TOTEM and d.coste_oro == coste
    )
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class SubloteTitanesF3B(PlantillaTitanes):
    # =========================================================================
    # #4118 / #4178 Cadenas de Titán
    # =========================================================================

    def _test_cadenas_condicion_y_efecto(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        for _ in range(4):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        # Sin aliado anulado este turno, no se puede jugar
        self.assertFalse(any(
            a.tipo.name == "JUGAR_CARTA" and a.uid == t.uid
            for a in g.acciones_legales(0)
        ))
        # Simulamos que un Aliado fue anulado este turno
        a_an = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        g.state.log.add("jugada_anulada", 1, carta=a_an.uid, tipo_carta="Aliado")
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 6)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        # No se pueden jugar más cartas este turno
        otro = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        self.assertFalse(any(
            a.tipo.name == "JUGAR_CARTA" and a.uid == otro.uid
            for a in g.acciones_legales(0)
        ))
        # El oponente no puede recibir daño este turno
        self.assertTrue(g.state.dano_suprimido(1, via="todo"))

    def test_c4118_cadenas_de_titan_condicion_destierro_y_bloqueo(self):
        self._test_cadenas_condicion_y_efecto(4118, 1601)

    def test_c4178_cadenas_de_titan_condicion_destierro_y_bloqueo(self):
        self._test_cadenas_condicion_y_efecto(4178, 1602)

    # =========================================================================
    # #4120 / #4180 Saurial
    # =========================================================================

    def _test_saurial_oros_a_aliados(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        o1 = _oro_inerte(g, 0, Zone.ORO_PAGADO)
        o2 = _oro_inerte(g, 0, Zone.ORO_PAGADO)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, elegir=(o1.uid, o2.uid))
        self.assertIs(g.state.tipo_efectivo(o1), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(o1), 4)
        self.assertEqual(g.state.nombre_de(o1), "Dinosaurio")
        self.assertTrue(bool(C.keywords_con_auras(g, o1) & C._bit_keyword("imbloqueable")))
        self.assertIn("no_sale", {ef.datos.get("estado") for ef in o1.efectos_temporales if ef.datos.get("estado")})

    def _test_saurial_desde_cementerio(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        o_cem = _oro_inerte(g, 0, Zone.CEMENTERIO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        activar_titanes(g, t, 0)
        self.assertIs(o_cem.zona, Zone.DESTIERRO)
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_c4120_oros_convertidos_en_dinosaurio_4f(self):
        self._test_saurial_oros_a_aliados(4120, 1603)

    def test_c4120_jugar_desde_cementerio_desterrando_oro(self):
        self._test_saurial_desde_cementerio(4120, 1604)

    def test_c4180_oros_convertidos_en_dinosaurio_4f(self):
        self._test_saurial_oros_a_aliados(4180, 1605)

    def test_c4180_jugar_desde_cementerio_desterrando_oro(self):
        self._test_saurial_desde_cementerio(4180, 1606)

    # =========================================================================
    # #4123 / #4183 Herido Peleo Mejor
    # =========================================================================

    def _test_herido_peleo_mejor(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, idx=0)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, idx=1)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, idx=2)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, idx=3)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1, idx=0)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1, idx=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        en_juego_0 = [c for c in C.cartas_en_juego_de(g, 0) if g.state.tipo_efectivo(c) is CardType.ALIADO]
        en_juego_1 = [c for c in C.cartas_en_juego_de(g, 1) if g.state.tipo_efectivo(c) is CardType.ALIADO]
        self.assertEqual(len(en_juego_0), 1)
        self.assertEqual(len(en_juego_1), 1)
        self.assertTrue(len(g.state.jugadores[0].creditos_oro_virtual) >= 1)

        # Caso < 3 barajados -> roba 2
        g2 = partida_titanes(seed=seed + 100)
        _en_vigilia(g2, 0)
        relleno_titanes(g2, 0, Zone.CASTILLO, 5)
        _aliado_inerte(g2, 0, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g2, 0, Zone.LINEA_DEFENSA, coste=1)
        t2 = colocar_titanes(g2, 0, numero, Zone.MANO)
        jugar_titanes(g2, t2)
        responder_titanes(g2)
        self.assertEqual(len(g2.state.jugadores[0].mano), 2)

    def test_c4123_herido_peleo_mejor_exhumar_y_barajar(self):
        self._test_herido_peleo_mejor(4123, 1607)

    def test_c4183_herido_peleo_mejor_exhumar_y_barajar(self):
        self._test_herido_peleo_mejor(4183, 1608)

    # =========================================================================
    # #4124 / #4184 Heraldos del Titán
    # =========================================================================

    def _test_heraldos_del_titan(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        a = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, elegir=(a.uid,))
        self.assertTrue(len(g.state.jugadores[0].creditos_oro_virtual) >= 1)

        # En turno rival: tus Aliados ganan +1F, Indestructible e Indesterrable
        g2 = partida_titanes(seed=seed + 100)
        _en_vigilia(g2, 1)
        prop = _aliado_inerte(g2, 0, Zone.LINEA_DEFENSA, coste=1)
        f_antes = g2.fuerza_efectiva(prop)
        riv = _aliado_inerte(g2, 1, Zone.LINEA_DEFENSA, coste=1)
        t2 = colocar_titanes(g2, 0, numero, Zone.MANO)
        g2.state.tp = TP.GUERRA_TALISMANES
        g2.state.prioridad = 0
        for _ in range(4):
            g2.state.oro_de_prueba(0)
        g2.aplicar(Action.jugar(t2.uid))
        responder_titanes(g2, elegir=(riv.uid,))
        self.assertEqual(g2.fuerza_efectiva(prop), f_antes + 1)
        self.assertTrue(g2.es_indestructible(prop))
        self.assertTrue(g2.es_indesterrable(prop))
        self.assertTrue(g2.state.puede_salir_del_juego(prop))

    def test_c4124_heraldos_obligar_y_oro_o_bono(self):
        self._test_heraldos_del_titan(4124, 1609)

    def test_c4184_heraldos_obligar_y_oro_o_bono(self):
        self._test_heraldos_del_titan(4184, 1610)

    # =========================================================================
    # #4145 / #4205 Rayo Penetrante
    # =========================================================================

    def _test_rayo_penetrante(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.prioridad = 0
        g.primer_turno = False
        obj_2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        cem_card = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        for _ in range(4):
            g.state.oro_de_prueba(0)
        g.aplicar(Action.jugar(t.uid))
        responder_titanes(g, opcion="desterrar_2_y_cem", elegir=(obj_2.uid, cem_card.uid))
        self.assertIs(obj_2.zona, Zone.DESTIERRO)

    def test_c4145_rayo_penetrante_fase_final_modal(self):
        self._test_rayo_penetrante(4145, 1611)

    def test_c4205_rayo_penetrante_fase_final_modal(self):
        self._test_rayo_penetrante(4205, 1612)

    # =========================================================================
    # #4148 / #4208 Ruptura del Límite
    # =========================================================================

    def _test_ruptura_del_limite(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 10)
        a1 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        a2 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="botar_4_y_repetir", elegir=(a1.uid, a2.uid))
        self.assertIn(t.zona, (Zone.DESTIERRO, Zone.CEMENTERIO))
        self.assertEqual(len(g.state.jugadores[1].cementerio), 8)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4148_ruptura_del_limite_botar_4_y_repetir(self):
        self._test_ruptura_del_limite(4148, 1613)

    def test_c4208_ruptura_del_limite_botar_4_y_repetir(self):
        self._test_ruptura_del_limite(4208, 1614)

    # =========================================================================
    # #4149 / #4209 Escudo Prisma Zeta
    # =========================================================================

    def _test_escudo_prisma_silenciar_y_robar(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="este_turno", elegir=(obj.uid,))
        self.assertTrue(C.silenciada(g, obj))
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def _test_escudo_prisma_vigilia_cementerio_subir(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        t = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        otra = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g.state.prioridad = 0
        g.primer_turno = False
        g.disparar_evento_lote("comienzo_vigilia", [t], hecho={"jugador_abs": 0})
        responder_titanes(g, elegir=(otra.uid,))
        self.assertIs(otra.zona, Zone.DESTIERRO)
        self.assertIs(t.zona, Zone.MANO)

    def test_c4149_perder_habilidad_y_robar_2(self):
        self._test_escudo_prisma_silenciar_y_robar(4149, 1615)

    def test_c4149_vigilia_cementerio_subir(self):
        self._test_escudo_prisma_vigilia_cementerio_subir(4149, 1616)

    def test_c4209_perder_habilidad_y_robar_2(self):
        self._test_escudo_prisma_silenciar_y_robar(4209, 1617)

    def test_c4209_vigilia_cementerio_subir(self):
        self._test_escudo_prisma_vigilia_cementerio_subir(4209, 1618)

    # =========================================================================
    # #4150 / #4210 Liberar Esclavos
    # =========================================================================

    def _test_liberar_esclavos(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        m1 = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        o_cem = _oro_inerte(g, 0, Zone.CEMENTERIO)
        tope = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertIs(m1.zona, Zone.CEMENTERIO)
        self.assertTrue(g._tiene_exhumar(a_cem))
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_desterrado", controlador=1))
        self.assertTrue(g._puede_poner_oro_desde_cementerio(o_cem, 0))
        # La identidad del tope permanece oculta hasta un intento explícito.
        self.assertNotIn(tope, g.cartas_jugables_por_permiso_castillo(0))
        self.assertFalse(any(a.uid == tope.uid for a in g.acciones_legales(0)))
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        reserva = g.state.jugadores[0].zona(Zone.RESERVA_ORO)
        pagado = g.state.jugadores[0].zona(Zone.ORO_PAGADO)
        antes = len(reserva), len(pagado)
        intento = Action(ActionType.INTENTAR_JUGAR_TOPE)
        self.assertIn(intento, g.acciones_legales(0))
        self.assertIs(tope.zona, Zone.CASTILLO)
        g.aplicar(intento)
        responder_titanes(g)
        self.assertIs(tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual((len(reserva), len(pagado)), (antes[0] - 1, antes[1] + 1))

    def test_c4150_liberar_esclavos_exhumar_oro_y_tope(self):
        self._test_liberar_esclavos(4150, 1619)

    def test_c4210_liberar_esclavos_exhumar_oro_y_tope(self):
        self._test_liberar_esclavos(4210, 1620)

    # =========================================================================
    # #4151 / #4211 Niebla Cuántica
    # =========================================================================

    def _test_niebla_cuantica_mostrar_7_y_desterrar(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        for _ in range(3):
            _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        for _ in range(4):
            _oro_inerte(g, 0, Zone.CASTILLO)
        for _ in range(7):
            _aliado_inerte(g, 1, Zone.CASTILLO, coste=1)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 3)

    def _test_niebla_cuantica_cementerio_ganar_exhumar(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        t = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        a1 = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        o1 = _oro_inerte(g, 0, Zone.MANO)
        t_mano = _totem_inerte(g, 0, Zone.MANO, coste=2)
        # Sin 3 cartas del mismo tipo o coste, no se ofrece activación
        self.assertFalse(activaciones_titanes(g, t, 0))
        # Con 3 Aliados en Mano, sí es pagable y gana Exhumar
        g.state.jugadores[0].mano.remove(o1)
        g.state.jugadores[0].mano.remove(t_mano)
        _aliado_inerte(g, 0, Zone.MANO, coste=2)
        _aliado_inerte(g, 0, Zone.MANO, coste=3)
        activar_titanes(g, t, 0)
        self.assertTrue(g._tiene_exhumar(t))

    def test_c4151_mostrar_7_y_desterrar_por_aliados(self):
        self._test_niebla_cuantica_mostrar_7_y_desterrar(4151, 1621)

    def test_c4151_cementerio_mostrar_3_ganar_exhumar(self):
        self._test_niebla_cuantica_cementerio_ganar_exhumar(4151, 1622)

    def test_c4211_mostrar_7_y_desterrar_por_aliados(self):
        self._test_niebla_cuantica_mostrar_7_y_desterrar(4211, 1623)

    def test_c4211_cementerio_mostrar_3_ganar_exhumar(self):
        self._test_niebla_cuantica_cementerio_ganar_exhumar(4211, 1624)

    # =========================================================================
    # #4152 / #4212 Protocolo Totémico
    # =========================================================================

    def _test_protocolo_totemico_modal(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        t = colocar_titanes(g, 0, numero, Zone.MANO)
        jugar_titanes(g, t)
        responder_titanes(g, opcion="destruir_coste_2", elegir=(obj.uid,))
        self.assertIs(obj.zona, Zone.CEMENTERIO)

    def _test_protocolo_totemico_cementerio_subir(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        t = colocar_titanes(g, 0, numero, Zone.CEMENTERIO)
        _aliado_inerte(g, 0, Zone.MANO, coste=2)
        _aliado_inerte(g, 0, Zone.MANO, coste=2)
        _totem_inerte(g, 0, Zone.MANO, coste=2)
        _totem_inerte(g, 0, Zone.MANO, coste=2)
        activar_titanes(g, t, 0)
        self.assertIs(t.zona, Zone.MANO)

    def test_c4152_modal_destruir_barajar_o_anular(self):
        self._test_protocolo_totemico_modal(4152, 1625)

    def test_c4152_cementerio_mostrar_4_para_subir(self):
        self._test_protocolo_totemico_cementerio_subir(4152, 1626)

    def test_c4212_modal_destruir_barajar_o_anular(self):
        self._test_protocolo_totemico_modal(4212, 1627)

    def test_c4212_cementerio_mostrar_4_para_subir(self):
        self._test_protocolo_totemico_cementerio_subir(4212, 1628)


if __name__ == "__main__":
    unittest.main()
