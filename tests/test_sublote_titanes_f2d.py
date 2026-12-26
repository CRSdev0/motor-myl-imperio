"""Tests del Sublote F2-D de Kaiju vs Mecha: Titanes (Oros Iniciales y reglas especiales).

Cartas cubiertas (8 diseños / 8 fichas):
- #4095 Mente Suprema (3 cláusulas)
- #4096 Terminal P-12 (4 cláusulas)
- #4223 Embrión Titán (3 cláusulas + coste de poner en juego)
- #4235 Lágrima de Dragón (5 cláusulas)
- #4243 Matriz V (3 cláusulas)
- #4252 Pallax (3 cláusulas)
- #4256 Corazón de Muerte (2 cláusulas)
- #4281 Escarapela Nacional (2 cláusulas)
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import GameError
from myl.engine import continuas as C
from myl.engine import efectos as E
from myl.engine.actions import Action, ActionType
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    neutralizar_titanes,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    partida_titanes,
    poner_oro_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, fuerza: int | None = None) -> CardInst:
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        neutralizar_titanes(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(),
            def_id=d.id,
            owner=jugador,
            controller=jugador if zona.en_juego else None,
            zona=zona,
            texto_flags=d.texto_flags,
        )
        if fuerza is not None:
            inst.fuerza_mod = fuerza - (d.fuerza or 0)
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError(f"Sin Aliado inerte coste={coste}")


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.tp = TP.VIGILIA_LIBRE


class SubloteTitanesF2D(PlantillaTitanes):
    # =========================================================================
    # #4095 Mente Suprema (3 cláusulas)
    # =========================================================================

    def test_c4095_talismanes_al_cementerio_se_destierran(self):
        self.assert_entrada(4095, completo_carta=True)
        g = partida_titanes(seed=1301)
        colocar_titanes(g, 0, 4095, Zone.RESERVA_ORO)
        # Sin 2 Aliados con habilidad: Talismán va normal al Cementerio
        t1 = colocar_titanes(g, 1, 4086, Zone.MANO)
        g.state.mover(t1, Zone.CEMENTERIO)
        self.assertIs(t1.zona, Zone.CEMENTERIO)

        # Con 2 Aliados con habilidad: Talismán que iría al Cementerio se Destierra
        colocar_titanes(g, 0, 4006, Zone.LINEA_DEFENSA)
        colocar_titanes(g, 0, 4007, Zone.LINEA_DEFENSA)
        t2 = colocar_titanes(g, 1, 4086, Zone.MANO)
        g.state.mover(t2, Zone.CEMENTERIO)
        self.assertIs(t2.zona, Zone.DESTIERRO)

        # Aliado que va al Cementerio NO se destierra
        a_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        g.state.mover(a_riv, Zone.CEMENTERIO)
        self.assertIs(a_riv.zona, Zone.CEMENTERIO)

    def test_c4095_limite_robos_por_efectos(self):
        g = partida_titanes(seed=1302)
        colocar_titanes(g, 0, 4095, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        mano_ini = len(g.state.jugadores[0].mano)
        E.robar(g, 0, 2, por_efecto=True)
        E.robar(g, 0, 1, por_efecto=True)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_ini + 2)

    def test_c4095_limite_jugar_talismanes(self):
        g = partida_titanes(seed=1303)
        colocar_titanes(g, 0, 4095, Zone.RESERVA_ORO)
        self.assertEqual(C.limite_jugadas_por_tipo(g, jugador=0, tipo="talisman"), 2)
        self.assertEqual(C.limite_jugadas_por_tipo(g, jugador=1, tipo="talisman"), 2)

    # =========================================================================
    # #4096 Terminal P-12 (4 cláusulas)
    # =========================================================================

    def test_c4096_cartas_no_pierden_habilidad_en_reserva(self):
        self.assert_entrada(4096, completo_carta=True)
        g = partida_titanes(seed=1304)
        oro = colocar_titanes(g, 0, 4096, Zone.RESERVA_ORO)
        a = colocar_titanes(g, 0, 4006, Zone.LINEA_DEFENSA)
        self.assertTrue(len(C.restricciones_sobre(g, a, "perder_habilidad")) >= 1)
        g.state.mover(oro, Zone.ORO_PAGADO)
        self.assertEqual(C.restricciones_sobre(g, a, "perder_habilidad"), [])

    def test_c4096_oponente_no_puede_mirar_mano_ni_castillo(self):
        g = partida_titanes(seed=1305)
        oro = colocar_titanes(g, 0, 4096, Zone.RESERVA_ORO)
        self.assertIsNotNone(g.prohibicion_mirar(1, 0, "mano"))
        self.assertIsNotNone(g.prohibicion_mirar(1, 0, "castillo"))
        self.assertIsNone(g.prohibicion_mirar(0, 0, "mano"))
        g.state.mover(oro, Zone.ORO_PAGADO)
        self.assertIsNone(g.prohibicion_mirar(1, 0, "mano"))

    def test_c4096_limite_busquedas_por_efectos(self):
        g = partida_titanes(seed=1306)
        colocar_titanes(g, 0, 4096, Zone.RESERVA_ORO)
        self.assertEqual(C.limite_busquedas_turno(g, 0), 2)
        self.assertEqual(C.limite_busquedas_turno(g, 1), 2)

    def test_c4096_limite_habilidades_fuera_del_juego(self):
        g = partida_titanes(seed=1307)
        colocar_titanes(g, 0, 4096, Zone.RESERVA_ORO)
        r0 = C.restricciones_sobre_jugador(g, 0, "limite_habilidades_fuera_del_juego")
        r1 = C.restricciones_sobre_jugador(g, 1, "limite_habilidades_fuera_del_juego")
        self.assertEqual(r0[0].n, 2)
        self.assertEqual(r1[0].n, 2)

    # =========================================================================
    # #4223 Embrión Titán (3 cláusulas + coste de poner en juego)
    # =========================================================================

    def test_c4223_inmune_en_cualquier_zona(self):
        self.assert_entrada(4223, completo_carta=True)
        g = partida_titanes(seed=1308)
        oro = colocar_titanes(g, 0, 4223, Zone.MANO)
        fuente_riv = colocar_titanes(g, 1, 4006, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(oro, fuente_riv)[0])
        g.state.mover(oro, Zone.RESERVA_ORO)
        self.assertFalse(g.puede_ser_afectado(oro, fuente_riv)[0])
        g.state.mover(oro, Zone.CEMENTERIO)
        self.assertFalse(g.puede_ser_afectado(oro, fuente_riv)[0])

    def test_c4223_cuenta_como_dos_oros(self):
        g = partida_titanes(seed=1309)
        oro = colocar_titanes(g, 0, 4223, Zone.RESERVA_ORO)
        self.assertEqual(C.unidades_oro(g, oro), 2)

    def test_c4223_coste_subir_oro_y_etb_buscar_o_robar(self):
        g = partida_titanes(seed=1310)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        g.state.jugadores[0].reserva_oro.clear()
        embrion = colocar_titanes(g, 0, 4223, Zone.MANO)
        acciones_sin_oro = [
            a for a in g.acciones_legales(0)
            if a.tipo == "oro" and a.uid == embrion.uid
        ]
        self.assertEqual(acciones_sin_oro, [])

        oro_prev = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        mano_antes = len(g.state.jugadores[0].mano)
        g.aplicar(Action.oro(embrion.uid))
        responder_titanes(g, elegir=[oro_prev.uid], opcion="robar")
        self.assertIs(embrion.zona, Zone.RESERVA_ORO)
        self.assertIs(oro_prev.zona, Zone.MANO)
        # Mano: -1 (embrion) +1 (oro_prev subido) +2 (robadas por ETB) = +2
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)

    # =========================================================================
    # #4235 Lágrima de Dragón (5 cláusulas)
    # =========================================================================

    def test_c4235_no_pierde_habilidad(self):
        self.assert_entrada(4235, completo_carta=True)
        g = partida_titanes(seed=1311)
        oro = colocar_titanes(g, 0, 4235, Zone.RESERVA_ORO)
        self.assertTrue(len(C.restricciones_sobre(g, oro, "perder_habilidad")) >= 1)

    def test_c4235_cartas_no_cambian_control(self):
        g = partida_titanes(seed=1312)
        colocar_titanes(g, 0, 4235, Zone.RESERVA_ORO)
        a = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        self.assertTrue(len(C.restricciones_sobre(g, a, "cambiar_control")) >= 1)

    def test_c4235_deben_atacar(self):
        g = partida_titanes(seed=1313)
        _en_vigilia(g, 0)
        colocar_titanes(g, 0, 4235, Zone.RESERVA_ORO)
        a = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        a.turno_entrada_juego = g.state.turno - 1
        self.assertNotIn(ActionType.SALTAR_BATALLA,
                         [act.tipo for act in g.acciones_legales(0)])
        with self.assertRaises(GameError):
            g.aplicar(Action(ActionType.SALTAR_BATALLA))

    def test_c4235_deben_bloquear(self):
        g = partida_titanes(seed=1314)
        _en_vigilia(g, 0)
        colocar_titanes(g, 0, 4235, Zone.RESERVA_ORO)
        atk = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        atk.turno_entrada_juego = g.state.turno - 1
        blk = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        blk.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([atk.uid]))
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)
        self.assertEqual(g.quien_decide(), 1)
        legales = [act.pares for act in g.acciones_legales(1)
                   if act.tipo is ActionType.DECLARAR_BLOQUEO]
        self.assertEqual(legales, [((blk.uid, atk.uid),)])
        with self.assertRaises(GameError):
            g.aplicar(Action.bloquear([]))
        g.aplicar(Action.bloquear((blk.uid, atk.uid)))
        self.assertIn((blk.uid, atk.uid), g.pares_de_bloqueo())

    def test_c4235_robar_al_destruir_aliado_oponente_en_asignacion_dano(self):
        g = partida_titanes(seed=1315)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        colocar_titanes(g, 0, 4235, Zone.RESERVA_ORO)
        atk = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=5)
        atk.turno_entrada_juego = g.state.turno - 1
        blk = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=1)
        blk.turno_entrada_juego = g.state.turno - 1
        mano_antes = len(g.state.jugadores[0].mano)

        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([atk.uid]))
        g.state.tp = TP.DECLARAR_BLOQUEO
        g.aplicar(Action.bloquear((blk.uid, atk.uid)))
        g.state.tp = TP.ASIGNACION_DANO
        g._asignar_dano()
        responder_titanes(g)
        self.assertIs(blk.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)

    # =========================================================================
    # #4243 Matriz V (3 cláusulas)
    # =========================================================================

    def test_c4243_no_puede_ser_convertida(self):
        self.assert_entrada(4243, completo_carta=True)
        g = partida_titanes(seed=1316)
        oro = colocar_titanes(g, 0, 4243, Zone.RESERVA_ORO)
        self.assertTrue(len(C.restricciones_sobre(g, oro, "ser_convertido")) >= 1)

    def test_c4243_etb_robar_e_indesterrable(self):
        g = partida_titanes(seed=1317)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        a1 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        a2 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        mano_antes = len(g.state.jugadores[0].mano)
        oro = colocar_titanes(g, 0, 4243, Zone.MANO)
        poner_oro_titanes(g, oro)
        responder_titanes(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)
        self.assertTrue(any(ef.clave == "keywords" and ef.expiracion == "permanente" for ef in a1.efectos_temporales))
        self.assertTrue(any(ef.clave == "keywords" and ef.expiracion == "permanente" for ef in a2.efectos_temporales))

    def test_c4243_peaje_disparar_coste_0_o_1_en_reserva(self):
        g = partida_titanes(seed=1318)
        colocar_titanes(g, 0, 4243, Zone.RESERVA_ORO)
        a_c1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        restrs = C.restricciones_sobre(g, a_c1, "disparar")
        self.assertTrue(len(restrs) >= 1)
        self.assertEqual(restrs[0].escape.get("accion"), "desterrar")
        a_c3 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=3)
        self.assertEqual(C.restricciones_sobre(g, a_c3, "disparar"), [])

    # =========================================================================
    # #4252 Pallax (3 cláusulas)
    # =========================================================================

    def test_c4252_etb_primera_y_ultima_castillo_a_mano(self):
        self.assert_entrada(4252, completo_carta=True)
        g = partida_titanes(seed=1319)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        cast = g.state.jugadores[0].castillo
        tope_uid = cast[0].uid
        fondo_uid = cast[-1].uid
        oro = colocar_titanes(g, 0, 4252, Zone.MANO)
        poner_oro_titanes(g, oro)
        responder_titanes(g)
        uids_mano = {c.uid for c in g.state.jugadores[0].mano}
        self.assertIn(tope_uid, uids_mano)
        self.assertIn(fondo_uid, uids_mano)

    def test_c4252_tasa_oros_rivales_a_aliados_con_arma(self):
        g = partida_titanes(seed=1320)
        colocar_titanes(g, 0, 4252, Zone.RESERVA_ORO)
        aliado = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        arma = colocar_titanes(g, 0, 4091, Zone.LINEA_DEFENSA)
        aliado.armas.append(arma.uid)
        oro_riv = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        self.assertTrue(len([r for r in C.restricciones_sobre(g, aliado, "tasa_afectar_oro") if C.fuente_bloqueada(g, r, oro_riv, aliado.controller)]) >= 1)
        aliado_sin = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        self.assertEqual([r for r in C.restricciones_sobre(g, aliado_sin, "tasa_afectar_oro") if C.fuente_bloqueada(g, r, oro_riv, aliado.controller)], [])

    def test_c4252_activada_cementerio_aliado_f2(self):
        g = partida_titanes(seed=1321)
        _en_vigilia(g, 0)
        pallax = colocar_titanes(g, 0, 4252, Zone.CEMENTERIO)
        c1 = _oro_inerte(g, 0, Zone.CEMENTERIO)
        c2 = _oro_inerte(g, 0, Zone.CEMENTERIO)
        activar_titanes(g, pallax, 0, elegir=[c1.uid, c2.uid])
        self.assertIs(pallax.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(pallax), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(pallax), 2)
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

    # =========================================================================
    # #4256 Corazón de Muerte (2 cláusulas)
    # =========================================================================

    def test_c4256_etb_desde_mano_tasa_afectar(self):
        self.assert_entrada(4256, completo_carta=True)
        g = partida_titanes(seed=1322)
        _en_vigilia(g, 0)
        aliado = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        corazon = colocar_titanes(g, 0, 4256, Zone.MANO)
        poner_oro_titanes(g, corazon)
        responder_titanes(g, elegir=[aliado.uid])
        self.assertTrue(any(ef.clave == "estado" and ef.datos.get("estado") == "tasa_afectar_oro" for ef in aliado.efectos_temporales))

    def test_c4256_activada_pagar_jugar_cementerio_menos_1(self):
        g = partida_titanes(seed=1323)
        _en_vigilia(g, 0)
        corazon = colocar_titanes(g, 0, 4256, Zone.RESERVA_ORO)
        aliado_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        activar_titanes(g, corazon, 0, elegir=[aliado_cem.uid])
        self.assertIs(corazon.zona, Zone.ORO_PAGADO)
        self.assertIs(aliado_cem.zona, Zone.LINEA_DEFENSA)

    # =========================================================================
    # #4281 Escarapela Nacional (2 cláusulas)
    # =========================================================================

    def test_c4281_poner_en_juego_vigilia_oponente(self):
        self.assert_entrada(4281, completo_carta=True)
        g = partida_titanes(seed=1324)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        esc = colocar_titanes(g, 0, 4281, Zone.MANO)
        # Pasar desde AGRUPAR de J1 a INICIO_DE_VIGILIA para disparar comienzo_vigilia
        g.state.turno_de = g.state.activo = 1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_titanes(g, opcion="robar")
        self.assertIs(esc.zona, Zone.RESERVA_ORO)

    def test_c4281_etb_robar_o_buscar(self):
        g = partida_titanes(seed=1325)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        mano_antes = len(g.state.jugadores[0].mano)
        esc = colocar_titanes(g, 0, 4281, Zone.MANO)
        poner_oro_titanes(g, esc)
        responder_titanes(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)


if __name__ == "__main__":
    unittest.main()
