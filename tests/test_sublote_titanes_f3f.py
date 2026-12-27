"""Tests del Sublote F3-F de Kaiju vs Mecha: Titanes (Aliados).

Cartas cubiertas (12 diseños / 19 fichas):
- #4070 Karl Red
- #4071 Berserker Z
- #4073 Almirante Gorm
- #4076 Ignis Azotamundos
- #4077 Necro-Titán
- #4100 / #4160 Alfa Hembra
- #4102 / #4162 Hanta Cinco Anillos
- #4103 / #4163 Regan Liberator
- #4105 / #4165 Rogue Mecha
- #4107 / #4167 Sargento Orok
- #4108 / #4168 Breaker
- #4109 / #4169 Vaku Custodio
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine import efectos as E
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.keywords import KW_IMBLOQUEABLE
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    def_de_titanes,
    neutralizar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, fuerza: int | None = None, nombre: str | None = None, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.tipo is CardType.ALIADO and d.coste_oro == coste
        and (fuerza is None or d.fuerza == fuerza)
        and (nombre is None or nombre.casefold() in (d.nombre or "").casefold())
        and d.id not in g.habilidades
    ]
    if not cands:
        cands = [
            d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
            if d.tipo is CardType.ALIADO and d.coste_oro == coste
            and (fuerza is None or d.fuerza == fuerza)
            and (nombre is None or nombre.casefold() in (d.nombre or "").casefold())
        ]
        neutralizar_titanes(g, cands[idx % len(cands)])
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


class SubloteTitanesF3F(PlantillaTitanes):
    # =========================================================================
    # #4070 Karl Red
    # =========================================================================

    def test_c4070_mostrar_aliado_botar_3_y_oro(self):
        self.assert_entrada(4070, completo_carta=True)
        g = partida_titanes(seed=4070)
        _en_vigilia(g, 0)
        g.state.jugadores[1].castillo.clear()
        for _ in range(4):
            _oro_inerte(g, 1, Zone.CASTILLO)
        oro_cem = _oro_inerte(g, 1, Zone.CEMENTERIO)
        kr = colocar_titanes(g, 0, 4070, Zone.LINEA_DEFENSA)
        al_mano = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        activar_titanes(g, kr, 0, elegir=[al_mano.uid, oro_cem.uid])
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)
        self.assertEqual(oro_cem.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro_cem.controller, 0)

    # =========================================================================
    # #4071 Berserker Z
    # =========================================================================

    def test_c4071_etb_ultima_castillo_a_mano(self):
        self.assert_entrada(4071, completo_carta=True)
        g = partida_titanes(seed=4071)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        _oro_inerte(g, 0, Zone.CASTILLO)
        ultima = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        bz = colocar_titanes(g, 0, 4071, Zone.MANO)
        for _ in range(def_de_titanes(4071).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(bz.uid))
        self.assertEqual(ultima.zona, Zone.MANO)

    def test_c4071_movida_mano_rival_bota(self):
        self.assert_entrada(4071, completo_carta=True)
        g = partida_titanes(seed=4071)
        bz = colocar_titanes(g, 0, 4071, Zone.LINEA_DEFENSA)
        d1 = g.habilidades[bz.def_id]["programa"][1]
        self.assertEqual(d1["evento"], "mano_por_efecto")
        self.assertEqual(d1["veces_por_turno"], 3)

    # =========================================================================
    # #4073 Almirante Gorm
    # =========================================================================

    def test_c4073_prevenir_desde_mano_y_jugar(self):
        self.assert_entrada(4073, completo_carta=True)
        g = partida_titanes(seed=4073)
        ag = colocar_titanes(g, 0, 4073, Zone.MANO)
        act0 = g.habilidades[ag.def_id]["activadas"][0]
        self.assertEqual(act0["zona"], "mano")
        self.assertEqual(act0["respuesta"]["categoria"], "prevenir")

    def test_c4073_etb_silenciar_coste_2_o_menos(self):
        self.assert_entrada(4073, completo_carta=True)
        g = partida_titanes(seed=4073)
        _en_vigilia(g, 0)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        ag = colocar_titanes(g, 0, 4073, Zone.MANO)
        for _ in range(def_de_titanes(4073).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ag.uid))
        responder_titanes(g, elegir=[obj.uid])
        self.assertTrue(C.silenciada(g, obj))

    # =========================================================================
    # #4076 Ignis Azotamundos
    # =========================================================================

    def test_c4076_destruir_para_desterrar_y_robar(self):
        self.assert_entrada(4076, completo_carta=True)
        g = partida_titanes(seed=4076)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        ig = colocar_titanes(g, 0, 4076, Zone.LINEA_DEFENSA)
        sac = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        act = next(a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == ig.uid and a.uids == (sac.uid,))
        g.aplicar(act)
        responder_titanes(g, elegir=[obj.uid])
        self.assertEqual(sac.zona, Zone.CEMENTERIO)
        self.assertEqual(obj.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4076_desterrar_cementerio_poner_titan(self):
        self.assert_entrada(4076, completo_carta=True)
        g = partida_titanes(seed=4076)
        _en_vigilia(g, 0)
        ig = colocar_titanes(g, 0, 4076, Zone.CEMENTERIO)
        otro = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        activar_titanes(g, ig, 1, elegir=[otro.uid])
        self.assertEqual(ig.zona, Zone.DESTIERRO)
        self.assertTrue(otro.zona.en_juego)
        self.assertEqual(g.state.nombre_de(otro), "Titán")

    # =========================================================================
    # #4077 Necro-Titán
    # =========================================================================

    def test_c4077_etb_buscar_castillo_a_destierro_o_cementerio(self):
        self.assert_entrada(4077, completo_carta=True)
        g = partida_titanes(seed=4077)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        nt = colocar_titanes(g, 0, 4077, Zone.MANO)
        for _ in range(def_de_titanes(4077).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(nt.uid))
        g.aplicar(Action.elegir_opcion("destierro"))
        g.aplicar(Action.elegir_opcion("castillo_propio"))
        responder_titanes(g, elegir=g.elecciones[0].candidatos[:2])
        self.assertEqual(len(g.state.jugadores[0].destierro), 2)

    def test_c4077_barajar_prevenir(self):
        self.assert_entrada(4077, completo_carta=True)
        g = partida_titanes(seed=4077)
        nt = colocar_titanes(g, 0, 4077, Zone.LINEA_DEFENSA)
        act0 = g.habilidades[nt.def_id]["activadas"][0]
        self.assertEqual({o["id"]: o["respuesta"] for o in act0["opciones"]},
                         {"anular": {"categoria": "prevenir",
                                     "evento": "anular"},
                          "afectar": {"categoria": "prevenir"}})

    # =========================================================================
    # #4100 / #4160 Alfa Hembra
    # =========================================================================

    def _probar_alfa_hembra(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        alfa_cas = colocar_titanes(g, 0, cid, Zone.CASTILLO)
        ah = colocar_titanes(g, 0, cid, Zone.MANO)
        sac = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        coste_red = max(1, (def_de_titanes(cid).coste_oro or 0) - 2)
        oros = [_oro_inerte(g, 0, Zone.RESERVA_ORO) for _ in range(coste_red)]
        self.assertFalse(any(a.uid == ah.uid and a.tipo.name == "ACTIVAR_HABILIDAD"
                             for a in g.acciones_legales(0)))
        g.aplicar(Action.jugar(ah.uid))
        selector = g.elecciones[0]
        self.assertIn(sac.uid, selector.candidatos)
        self.assertEqual(selector.minimo, 1)
        g.aplicar(Action.elegir_cartas((sac.uid,)))
        responder_titanes(g,elegir=[alfa_cas.uid])
        self.assertEqual(sac.zona, Zone.CEMENTERIO)
        self.assertTrue(all(oro.zona is Zone.ORO_PAGADO for oro in oros))
        self.assertTrue(ah.zona.en_juego)
        self.assertEqual(alfa_cas.zona, Zone.MANO)
        cem_r_antes = len(g.state.jugadores[1].cementerio)
        g.disparar_ataque(ah)
        self.assertEqual(len(g.state.jugadores[1].cementerio), cem_r_antes + 3)

    def test_c4100_sacrificio_descuento(self):
        self._probar_alfa_hembra(4100)

    def test_c4100_etb_buscar_alfa(self):
        self._probar_alfa_hembra(4100)

    def test_c4100_ataque_botar_3(self):
        self._probar_alfa_hembra(4100)

    def test_c4160_sacrificio_descuento(self):
        self._probar_alfa_hembra(4160)

    def test_c4160_etb_buscar_alfa(self):
        self._probar_alfa_hembra(4160)

    def test_c4160_ataque_botar_3(self):
        self._probar_alfa_hembra(4160)

    # =========================================================================
    # #4102 / #4162 Hanta Cinco Anillos
    # =========================================================================

    def _probar_hanta_cinco_anillos(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        arma_des = colocar_titanes(g, 0, 4215, Zone.DESTIERRO)
        arma_j = colocar_titanes(g, 0, 4215, Zone.LINEA_APOYO)
        cem_r = _oro_inerte(g, 1, Zone.CEMENTERIO)
        hc = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(hc.uid))
        responder_titanes(g, elegir=[arma_des.uid])
        self.assertEqual(arma_des.zona, Zone.CASTILLO)
        g._disparar_ventana("fase_final")
        responder_titanes(g, opcion="rival", elegir=[cem_r.uid])
        self.assertEqual(cem_r.zona, Zone.DESTIERRO)
        self.assertIn("reduccion_por_mostrar", g.habilidades[hc.def_id])

    def test_c4102_etb_baraja_armas(self):
        self._probar_hanta_cinco_anillos(4102)

    def test_c4102_fase_final_destierra_cementerio(self):
        self._probar_hanta_cinco_anillos(4102)

    def test_c4162_etb_baraja_armas(self):
        self._probar_hanta_cinco_anillos(4162)

    def test_c4162_fase_final_destierra_cementerio(self):
        self._probar_hanta_cinco_anillos(4162)

    # =========================================================================
    # #4103 / #4163 Regan Liberator
    # =========================================================================

    def _probar_regan_liberator(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        propio_robado = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        E.ganar_control(g, 1, carta=propio_robado.uid)
        self.assertEqual(propio_robado.controller, 1)
        rl = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(rl.uid))
        self.assertEqual(propio_robado.controller, 0)
        self.assertTrue(bool(C.keywords_con_auras(g, rl) & KW_IMBLOQUEABLE))
        self.assertTrue(C.prohibido_por_verbo(g, rl, "ganar_control"))

    def test_c4103_etb_gana_control_propias(self):
        self._probar_regan_liberator(4103)

    def test_c4103_aliados_imbloqueables(self):
        self._probar_regan_liberator(4103)

    def test_c4103_no_cambiar_controlador(self):
        self._probar_regan_liberator(4103)

    def test_c4163_etb_gana_control_propias(self):
        self._probar_regan_liberator(4163)

    def test_c4163_aliados_imbloqueables(self):
        self._probar_regan_liberator(4163)

    def test_c4163_no_cambiar_controlador(self):
        self._probar_regan_liberator(4163)

    # =========================================================================
    # #4105 / #4165 Rogue Mecha
    # =========================================================================

    def _probar_rogue_mecha(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        colocar_titanes(g, 0, 4003, Zone.LINEA_APOYO)
        c1_mano = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        f_base = g.db.get(riv.def_id).fuerza or 0
        rm = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(rm.uid))
        responder_titanes(g, elegir=[c1_mano.uid])
        self.assertEqual(c1_mano.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(riv), max(0, f_base - 1))

    def test_c4105_etb_descarta_coste_1(self):
        self._probar_rogue_mecha(4105)

    def test_c4105_fuerza_menos_totem(self):
        self._probar_rogue_mecha(4105)

    def test_c4165_etb_descarta_coste_1(self):
        self._probar_rogue_mecha(4165)

    def test_c4165_fuerza_menos_totem(self):
        self._probar_rogue_mecha(4165)

    # =========================================================================
    # #4107 / #4167 Sargento Orok
    # =========================================================================

    def _probar_sargento_orok(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        colocar_titanes(g, 0, 4003, Zone.LINEA_APOYO)
        colocar_titanes(g, 0, 4003, Zone.LINEA_APOYO)
        riv_f1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1, fuerza=1)
        so = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(so.uid))
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(g.fuerza_efectiva(riv_f1), 0)
        activar_titanes(g, so, 0)
        self.assertEqual(riv_f1.zona, Zone.CEMENTERIO)
        # Con Talisman en Destierro, un aliado rival de fuerza 1 vuelve a >= 1
        colocar_titanes(g, 0, 4028, Zone.DESTIERRO)
        colocar_titanes(g, 0, 4028, Zone.DESTIERRO)
        riv_f1_b = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1, fuerza=1)
        self.assertEqual(g.fuerza_efectiva(riv_f1_b), 1)

    def test_c4107_etb_roba(self):
        self._probar_sargento_orok(4107)

    def test_c4107_fuerza_menos_totem(self):
        self._probar_sargento_orok(4107)

    def test_c4107_fuerza_mas_talisman_destierro(self):
        self._probar_sargento_orok(4107)

    def test_c4107_destruir_fuerza_0(self):
        self._probar_sargento_orok(4107)

    def test_c4167_etb_roba(self):
        self._probar_sargento_orok(4167)

    def test_c4167_fuerza_menos_totem(self):
        self._probar_sargento_orok(4167)

    def test_c4167_fuerza_mas_talisman_destierro(self):
        self._probar_sargento_orok(4167)

    def test_c4167_destruir_fuerza_0(self):
        self._probar_sargento_orok(4167)

    # =========================================================================
    # #4108 / #4168 Breaker
    # =========================================================================

    def _probar_breaker(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        a1 = _aliado_inerte(g, 0, Zone.MANO, coste=1, idx=0)
        a2 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1, idx=1)
        br = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(br.uid))
        responder_titanes(g, elegir=[a1.uid, a2.uid])
        responder_titanes(g, elegir=[a1.uid])
        self.assertTrue(a1.zona.en_juego)
        self.assertEqual(a2.zona, Zone.CASTILLO)

    def test_c4108_etb_mostrar_jugar_barajar(self):
        self._probar_breaker(4108)

    def test_c4168_etb_mostrar_jugar_barajar(self):
        self._probar_breaker(4168)

    # =========================================================================
    # #4109 / #4169 Vaku Custodio
    # =========================================================================

    def _probar_vaku_custodio(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        t1 = colocar_titanes(g, 1, 4003, Zone.LINEA_APOYO)
        a_propio = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f_base = g.db.get(a_propio.def_id).fuerza or 0
        vk = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(vk.uid))
        g.aplicar(Action.elegir_cartas((-1,)))
        responder_titanes(g, elegir=[t1.uid])
        self.assertEqual(t1.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(a_propio), f_base + 1)

    def test_c4109_etb_desterrar_totem_arma(self):
        self._probar_vaku_custodio(4109)

    def test_c4109_aliados_mas_1_fuerza(self):
        self._probar_vaku_custodio(4109)

    def test_c4169_etb_desterrar_totem_arma(self):
        self._probar_vaku_custodio(4169)

    def test_c4169_aliados_mas_1_fuerza(self):
        self._probar_vaku_custodio(4169)


if __name__ == "__main__":
    unittest.main()
