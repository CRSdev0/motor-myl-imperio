"""Tests del Sublote F2-E de Kaiju vs Mecha: Titanes (Talismanes Raza, Pecados y Modales).

Cartas cubiertas (12 diseños / 12 fichas — 19 cláusulas):
- #4088 Fuerza Estelar (1 cláusula modal)
- #4089 Ráfaga de Energía (1 cláusula modal)
- #4090 Rugido del Origen (1 cláusula modal)
- #4231 Identidad Secreta (2 cláusulas)
- #4294 Remate Mortal (1 cláusula modal + condición)
- #4295 Saltar la Defensa (1 cláusula modal + condición)
- #4296 Duelo Personal (1 cláusula modal + condición)
- #4303 Soberbia (2 cláusulas)
- #4304 Avaricia (2 cláusulas)
- #4306 Ira (2 cláusulas)
- #4307 Gula (3 cláusulas)
- #4308 Envidia (2 cláusulas)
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

from tests.titanes_reparto_api import elegir_busqueda_repartida

from tests.plantilla_titanes import (
    neutralizar_titanes,
    DB_TITANES,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    poner_oro_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_raza(g, jugador: int, zona: Zone, raza: str, *, fuerza: int | None = None) -> CardInst:
    rn = raza.strip().casefold()
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is CardType.ALIADO and (d.raza or "").strip().casefold() == rn:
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
    raise AssertionError(f"Sin Aliado de raza={raza}")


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
    # Fallback: cualquier Aliado del catálogo con ese coste
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is CardType.ALIADO and d.coste_oro == coste:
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
    raise AssertionError(f"Sin Aliado coste={coste}")


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _jugar_talisman(g, inst: CardInst, *, opcion=None, elegir=None) -> None:
    jugar_titanes(g, inst)
    responder_titanes(g, opcion=opcion, elegir=elegir)


class SubloteTitanesF2E(PlantillaTitanes):
    # =========================================================================
    # #4088 Fuerza Estelar (1 cláusula modal)
    # =========================================================================

    def test_c4088_modal_eterno_faerie_sacerdote(self):
        self.assert_entrada(4088, completo_carta=True)
        g = partida_titanes(seed=1401)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        _aliado_raza(g, 0, Zone.LINEA_DEFENSA, "Eterno", fuerza=2)
        _aliado_raza(g, 0, Zone.LINEA_DEFENSA, "Faerie", fuerza=2)
        a_riv1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=2)
        a_riv2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=2)
        t = colocar_titanes(g, 0, 4088, Zone.MANO)
        _jugar_talisman(g, t, opcion="eterno", elegir=[a_riv1.uid, a_riv2.uid])
        # Eterno: robó 3 y descartó 1 -> 2 en mano
        self.assertGreaterEqual(len(g.state.jugadores[0].mano), 2)

    # =========================================================================
    # #4089 Ráfaga de Energía (1 cláusula modal)
    # =========================================================================

    def test_c4089_modal_caballero_guerrero_heroe(self):
        self.assert_entrada(4089, completo_carta=True)
        g = partida_titanes(seed=1402)
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        _aliado_raza(g, 0, Zone.LINEA_DEFENSA, "Héroe", fuerza=2)
        t = colocar_titanes(g, 0, 4089, Zone.MANO)
        _jugar_talisman(g, t, opcion="heroe")
        self.assertTrue(len(g.state.recargos_afectar) >= 1)

    # =========================================================================
    # #4090 Rugido del Origen (1 cláusula modal)
    # =========================================================================

    def test_c4090_modal_bestia_dragon_sombra(self):
        self.assert_entrada(4090, completo_carta=True)
        g = partida_titanes(seed=1403)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        a_bes = _aliado_raza(g, 0, Zone.LINEA_DEFENSA, "Bestia", fuerza=2)
        f_antes = g.fuerza_efectiva(a_bes)
        t = colocar_titanes(g, 0, 4090, Zone.MANO)
        _jugar_talisman(g, t, opcion="bestia")
        self.assertEqual(g.fuerza_efectiva(a_bes), f_antes + 1)

    # =========================================================================
    # #4231 Identidad Secreta (2 cláusulas)
    # =========================================================================

    def test_c4231_desterrar_armas_en_juego(self):
        self.assert_entrada(4231, completo_carta=True)
        g = partida_titanes(seed=1404)
        port = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        arma = colocar_titanes(g, 1, 4091, Zone.LINEA_DEFENSA)
        port.armas.append(arma.uid)
        t = colocar_titanes(g, 0, 4231, Zone.MANO)
        _jugar_talisman(g, t, opcion="desterrar_armas")
        self.assertIs(arma.zona, Zone.DESTIERRO)

    def test_c4231_activada_cementerio_pagar_oro_subir_y_robar(self):
        g = partida_titanes(seed=1405)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, 4231, Zone.CEMENTERIO)
        activar_titanes(g, t, 0)
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # =========================================================================
    # #4294 Remate Mortal (1 cláusula modal)
    # =========================================================================

    def test_c4294_fuerza_permanente_y_jugar_cementerio(self):
        self.assert_entrada(4294, completo_carta=True)
        g = partida_titanes(seed=1406)
        a_prop = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=3)
        a_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=3)
        t = colocar_titanes(g, 0, 4294, Zone.MANO)
        _jugar_talisman(g, t, opcion="fuerza_permanente")
        self.assertEqual(g.fuerza_efectiva(a_prop), 4)
        self.assertEqual(g.fuerza_efectiva(a_riv), 2)

    # =========================================================================
    # #4295 Saltar la Defensa (1 cláusula modal)
    # =========================================================================

    def test_c4295_robar_y_no_cancelar_ataque(self):
        self.assert_entrada(4295, completo_carta=True)
        g = partida_titanes(seed=1407)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        a_prop = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        t = colocar_titanes(g, 0, 4295, Zone.MANO)
        _jugar_talisman(g, t, opcion="robar_y_no_cancelar_ataque")
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertTrue(any(ef.clave == "estado" and ef.datos.get("estado") == "no_cancelar_ataque" for ef in a_prop.efectos_temporales))

    # =========================================================================
    # #4296 Duelo Personal (1 cláusula modal)
    # =========================================================================

    def test_c4296_mayor_fuerza_roba_3_y_buscar_ambos(self):
        self.assert_entrada(4296, completo_carta=True)
        g = partida_titanes(seed=1408)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        m_riv = _oro_inerte(g, 1, Zone.MANO)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=6)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=2)
        t = colocar_titanes(g, 0, 4296, Zone.MANO)
        _jugar_talisman(g, t, opcion="mayor_fuerza_roba_3")
        self.assertEqual(len(g.state.jugadores[0].mano), 3)
        self.assertIs(m_riv.zona, Zone.CEMENTERIO)

        # Modo buscar_ambos
        g2 = partida_titanes(seed=1409)
        a_c0 = _aliado_inerte(g2, 0, Zone.CASTILLO)
        a_c1 = _aliado_inerte(g2, 1, Zone.CASTILLO)
        relleno_titanes(g2, 0, Zone.CASTILLO, 3)
        relleno_titanes(g2, 1, Zone.CASTILLO, 3)
        t2 = colocar_titanes(g2, 0, 4296, Zone.MANO)
        _jugar_talisman(g2, t2, opcion="buscar_ambos")
        self.assertIs(a_c1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a_c1.controller, 0)
        self.assertTrue(C.silenciada(g2, a_c1))
        self.assertIs(a_c0.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a_c0.controller, 1)

    # =========================================================================
    # #4303 Soberbia (2 cláusulas)
    # =========================================================================

    def test_c4303_concede_activada_barajar_menores(self):
        self.assert_entrada(4303, completo_carta=True)
        g = partida_titanes(seed=1410)
        grande = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=5)
        chico_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=2)
        grande_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, fuerza=5)
        t = colocar_titanes(g, 0, 4303, Zone.MANO)
        _jugar_talisman(g, t, elegir=[grande.uid])
        activar_titanes(g, grande, 0)
        self.assertIs(chico_riv.zona, Zone.CASTILLO)
        self.assertIs(grande_riv.zona, Zone.LINEA_DEFENSA)

    def test_c4303_cementerio_inmune_aliados_menor_coste(self):
        g = partida_titanes(seed=1411)
        colocar_titanes(g, 0, 4303, Zone.CEMENTERIO)
        caro = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=3)
        barato_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        caro_riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=3)
        self.assertFalse(g.puede_ser_afectado(caro, barato_riv)[0])
        self.assertTrue(g.puede_ser_afectado(caro, caro_riv)[0])

    # =========================================================================
    # #4304 Avaricia (2 cláusulas)
    # =========================================================================

    def test_c4304_buscar_3_oros_y_robar_con_7_oros(self):
        self.assert_entrada(4304, completo_carta=True)
        g = partida_titanes(seed=1412)
        o1 = _oro_inerte(g, 0, Zone.CASTILLO)
        o2 = _oro_inerte(g, 0, Zone.CASTILLO)
        o3 = _oro_inerte(g, 0, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        for _ in range(5):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        t = colocar_titanes(g, 0, 4304, Zone.MANO)
        jugar_titanes(g, t)
        elegir_busqueda_repartida(g, (o1, o2, o3), (o1, o2))
        responder_titanes(g)
        silenciados = [o for o in g.state.jugadores[0].oro_pagado if C.silenciada(g, o)]
        self.assertGreaterEqual(len(silenciados), 2)
        self.assertGreaterEqual(len(g.state.jugadores[0].mano), 3)
        self.assertIs(o1.zona, Zone.ORO_PAGADO)
        self.assertIs(o2.zona, Zone.ORO_PAGADO)
        self.assertIn(o1, silenciados)
        self.assertIn(o2, silenciados)
        self.assertIs(o3.zona, Zone.MANO)

    def test_c4304_subir_de_cementerio_al_poner_oro(self):
        g = partida_titanes(seed=1413)
        avaricia = colocar_titanes(g, 0, 4304, Zone.CEMENTERIO)
        oro = _oro_inerte(g, 0, Zone.MANO)
        poner_oro_titanes(g, oro)
        responder_titanes(g)
        self.assertIs(avaricia.zona, Zone.MANO)

    # =========================================================================
    # #4306 Ira (2 cláusulas)
    # =========================================================================

    def test_c4306_furia_imbloqueable_mas3_dano_destierro(self):
        self.assert_entrada(4306, completo_carta=True)
        g = partida_titanes(seed=1414)
        ali = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=2)
        t = colocar_titanes(g, 0, 4306, Zone.MANO)
        _jugar_talisman(g, t, elegir=[ali.uid])
        self.assertEqual(g.fuerza_efectiva(ali), 5)
        self.assertTrue(any(ef.clave == "destino_dano" for ef in ali.efectos_temporales))

    def test_c4306_activada_cementerio_desterrar_f1_no_cancelar(self):
        g = partida_titanes(seed=1415)
        _en_vigilia(g, 0)
        ali = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, fuerza=2)
        ira = colocar_titanes(g, 0, 4306, Zone.CEMENTERIO)
        activar_titanes(g, ira, 0, elegir=[ali.uid])
        self.assertIs(ira.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(ali), 3)
        self.assertTrue(any(ef.clave == "estado" and ef.datos.get("estado") == "no_cancelar_ataque" for ef in ali.efectos_temporales))

    # =========================================================================
    # #4307 Gula (3 cláusulas)
    # =========================================================================

    def test_c4307_roba_7_y_activa_temporal(self):
        self.assert_entrada(4307, completo_carta=True)
        g = partida_titanes(seed=1416)
        relleno_titanes(g, 0, Zone.CASTILLO, 12)
        t = colocar_titanes(g, 0, 4307, Zone.MANO)
        _jugar_talisman(g, t)
        self.assertEqual(len(g.state.jugadores[0].mano), 7)
        self.assertTrue(any(r.get("clave") == "oro_pagado:gula_baraja_y_roba" for r in g.state.disparadores_temporales))

    def test_c4307_disparador_temporal_al_pagar_oro(self):
        g = partida_titanes(seed=1417)
        relleno_titanes(g, 0, Zone.CASTILLO, 12)
        t = colocar_titanes(g, 0, 4307, Zone.MANO)
        _jugar_talisman(g, t)
        mano_tras_gula = len(g.state.jugadores[0].mano)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        a_jug = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        g.aplicar(Action.jugar(a_jug.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_tras_gula + 1)

    def test_c4307_comienzo_vigilia_cementerio_sin_reserva_roba(self):
        g = partida_titanes(seed=1418)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.state.jugadores[0].reserva_oro.clear()
        colocar_titanes(g, 0, 4307, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    # =========================================================================
    # #4308 Envidia (2 cláusulas)
    # =========================================================================

    def test_c4308_anular_coste_3_y_jugar_bajo_tu_control(self):
        self.assert_entrada(4308, completo_carta=True)
        g = partida_titanes(seed=1419)
        _en_vigilia(g, 1)
        a_riv = _aliado_inerte(g, 1, Zone.MANO, coste=2)
        for _ in range(2):
            _oro_inerte(g, 1, Zone.RESERVA_ORO)
        env = colocar_titanes(g, 0, 4308, Zone.MANO)
        for _ in range(DB_TITANES.get(env.def_id).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(a_riv.uid))
        if g.state.prioridad == 1:
            g.aplicar(Action.pasar())
        resps = [a for a in g.acciones_legales(0) if a.uid == env.uid]
        self.assertTrue(len(resps) >= 1)
        g.aplicar(resps[0])
        responder_titanes(g, elegir=[a_riv.uid])
        self.assertIs(a_riv.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a_riv.controller, 0)

    def test_c4308_activada_cementerio_menos_mano_desterrar_y_robar(self):
        g = partida_titanes(seed=1420)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        _oro_inerte(g, 1, Zone.MANO)
        _oro_inerte(g, 1, Zone.MANO)
        env = colocar_titanes(g, 0, 4308, Zone.CEMENTERIO)
        activar_titanes(g, env, 0)
        self.assertIs(env.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)


if __name__ == "__main__":
    unittest.main()
