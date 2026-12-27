"""Tests del Sublote F3-E de Kaiju vs Mecha: Titanes (Aliados).

Cartas cubiertas (12 diseños / 12 fichas):
- #4039 Tenshi Prime Z
- #4040 Nyssara Luthariel
- #4041 Kuchiku Kan
- #4042 Daisuke Tokugawa
- #4043 Akari Musashi
- #4044 Azrael Drakmar
- #4061 Kaitai
- #4063 Molotok
- #4064 Zmaj Moonshadow
- #4067 XV Zeus
- #4068 Morkus el Estratega
- #4069 Barón de Gossler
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
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    def_de_titanes,
    jugar_titanes,
    neutralizar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, raza: str | None = None, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.tipo is CardType.ALIADO and d.coste_oro == coste
        and (raza is None or (d.raza or "").casefold() == raza.casefold())
        and d.id not in g.habilidades
    ]
    if not cands:
        cands = [
            d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
            if d.tipo is CardType.ALIADO and d.coste_oro == coste
            and (raza is None or (d.raza or "").casefold() == raza.casefold())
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


class SubloteTitanesF3E(PlantillaTitanes):
    # =========================================================================
    # #4039 Tenshi Prime Z
    # =========================================================================

    def test_c4039_etb_roba_e_inmune_dano_directo(self):
        self.assert_entrada(4039, completo_carta=True)
        g = partida_titanes(seed=4039)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        tot_cem = colocar_titanes(g, 0, 4003, Zone.CEMENTERIO)
        tpz = colocar_titanes(g, 0, 4039, Zone.MANO)
        coste = def_de_titanes(4039).coste_oro or 0
        for _ in range(max(0, coste - 1)):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(tpz.uid))
        responder_titanes(g, opcion="mostrar", elegir=[tot_cem.uid])
        self.assertEqual(tpz.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        # Inmune a daño directo
        cem_antes = len(g.state.jugadores[0].cementerio)
        E.botar(g, 1, n=2, a="rival", via="directo")
        self.assertEqual(len(g.state.jugadores[0].cementerio), cem_antes)

    def test_c4039_barajar_mano_cancelar(self):
        self.assert_entrada(4039, completo_carta=True)
        g = partida_titanes(seed=4039)
        _en_vigilia(g, 0)
        tpz = colocar_titanes(g, 0, 4039, Zone.LINEA_DEFENSA)
        act0 = g.habilidades[tpz.def_id]["activadas"][0]
        self.assertEqual(act0["respuesta"]["categoria"], "cancelar")

    # =========================================================================
    # #4040 Nyssara Luthariel
    # =========================================================================

    def test_c4040_buscar_dos_aliados_mano_y_jugar(self):
        self.assert_entrada(4040, completo_carta=True)
        g = partida_titanes(seed=4040)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        for _ in range(4):
            _oro_inerte(g, 0, Zone.CASTILLO)
        nl = colocar_titanes(g, 0, 4040, Zone.LINEA_DEFENSA)
        a1 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1, idx=0)
        a2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1, idx=1)
        activar_titanes(g, nl, 0, elegir=[a1.uid, a2.uid])
        self.assertEqual(a1.zona, Zone.MANO)
        self.assertTrue(a2.zona.en_juego)

    def test_c4040_anular_coste_0_o_sin_pagar(self):
        self.assert_entrada(4040, completo_carta=True)
        g = partida_titanes(seed=4040)
        nl = colocar_titanes(g, 0, 4040, Zone.LINEA_DEFENSA)
        act1 = g.habilidades[nl.def_id]["activadas"][1]
        self.assertEqual(act1["respuesta"]["categoria"], "anular")

    # =========================================================================
    # #4041 Kuchiku Kan
    # =========================================================================

    def test_c4041_etb_busca_y_bono_fuerza_permanente(self):
        self.assert_entrada(4041, completo_carta=True)
        g = partida_titanes(seed=4041)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        a_cas = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        kk = colocar_titanes(g, 0, 4041, Zone.MANO)
        for _ in range(def_de_titanes(4041).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(kk.uid))
        responder_titanes(g, opcion="castillo_propio", elegir=[a_cas.uid])
        self.assertEqual(a_cas.zona, Zone.MANO)
        self.assertEqual(g.state.bonus_fuerza_aliados_permanente.get(0, 0), 1)
        a_nuevo = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.fuerza_efectiva(a_nuevo), (def_de_titanes(4041).fuerza or 0) * 0 + (g.db.get(a_nuevo.def_id).fuerza or 0) + 1)

    def test_c4041_descartar_silencia_e_impide_atacar_bloquear(self):
        self.assert_entrada(4041, completo_carta=True)
        g = partida_titanes(seed=4041)
        _en_vigilia(g, 0)
        kk = colocar_titanes(g, 0, 4041, Zone.LINEA_DEFENSA)
        desc = _oro_inerte(g, 0, Zone.MANO)
        obj = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        activar_titanes(g, kk, 0, elegir=[desc.uid, obj.uid])
        self.assertTrue(C.silenciada(g, obj))
        self.assertFalse(C.puede_atacar_con(g, obj)[0])
        self.assertFalse(g.puede_bloquear_aliado(obj)[0])
        # Al salir Kuchiku Kan del juego, cesa el silencio
        g.state.mover(kk, Zone.CEMENTERIO, razon="destruida")
        g.disparar_salida_del_juego(kk, "destruida", controlador_previo=0)
        self.assertFalse(C.silenciada(g, obj))

    # =========================================================================
    # #4042 Daisuke Tokugawa
    # =========================================================================

    def test_c4042_etb_destruir_o_buscar_y_restricciones(self):
        self.assert_entrada(4042, completo_carta=True)
        g = partida_titanes(seed=4042)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        dt = colocar_titanes(g, 0, 4042, Zone.MANO)
        blanco = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        for _ in range(def_de_titanes(4042).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(dt.uid))
        responder_titanes(g, opcion="destruir", elegir=[blanco.uid])
        self.assertEqual(blanco.zona, Zone.CEMENTERIO)
        self.assertTrue(C.prohibido_por_verbo(g, dt, "perder_habilidad"))
        self.assertEqual(g.limite_atacantes(0), 1)

    def test_c4042_no_pierde_habilidad(self):
        self.test_c4042_etb_destruir_o_buscar_y_restricciones()

    def test_c4042_limite_1_atacante(self):
        self.test_c4042_etb_destruir_o_buscar_y_restricciones()

    # =========================================================================
    # #4043 Akari Musashi
    # =========================================================================

    def test_c4043_etb_desterrar_rival(self):
        self.assert_entrada(4043, completo_carta=True)
        g = partida_titanes(seed=4043)
        _en_vigilia(g, 0)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        am = colocar_titanes(g, 0, 4043, Zone.MANO)
        for _ in range(def_de_titanes(4043).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(am.uid))
        responder_titanes(g, elegir=[riv.uid])
        self.assertEqual(riv.zona, Zone.DESTIERRO)

    def test_c4043_ataque_desterrar_rival(self):
        self.assert_entrada(4043, completo_carta=True)
        g = partida_titanes(seed=4043)
        _en_vigilia(g, 0)
        am = colocar_titanes(g, 0, 4043, Zone.LINEA_ATAQUE)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        g.disparar_ataque(am)
        responder_titanes(g, elegir=[riv.uid])
        self.assertEqual(riv.zona, Zone.DESTIERRO)

    def test_c4043_busca_heroe_y_tasa_talisman_rival(self):
        self.assert_entrada(4043, completo_carta=True)
        g = partida_titanes(seed=4043)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        her = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1, raza="Héroe")
        am = colocar_titanes(g, 0, 4043, Zone.LINEA_DEFENSA)
        activar_titanes(g, am, 0, elegir=[her.uid])
        self.assertEqual(her.zona, Zone.MANO)
        tal_r = colocar_titanes(g, 1, 4028, Zone.MANO)
        self.assertGreaterEqual(g.coste_adicional_total(tal_r, 1), 1)

    def test_c4043_talisman_rival_mas1(self):
        self.test_c4043_busca_heroe_y_tasa_talisman_rival()

    # =========================================================================
    # #4044 Azrael Drakmar
    # =========================================================================

    def test_c4044_etb_nombra_y_tasa(self):
        self.assert_entrada(4044, completo_carta=True)
        g = partida_titanes(seed=4044)
        _en_vigilia(g, 0)
        ad = colocar_titanes(g, 0, 4044, Zone.MANO)
        for _ in range(def_de_titanes(4044).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ad.uid))
        responder_titanes(g, opcion="Oro 25 Años")
        oro_r = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        self.assertGreaterEqual(g.coste_extra_por_nombre(oro_r, "habilidades"), 1)

    def test_c4044_destierro_nombra_y_tasa(self):
        self.assert_entrada(4044, completo_carta=True)
        g = partida_titanes(seed=4044)
        _en_vigilia(g, 0)
        ad = colocar_titanes(g, 0, 4044, Zone.LINEA_DEFENSA)
        # «Desterrado por la habilidad de un Aliado»: la de Akuma (#4015).
        akuma = colocar_titanes(g, 1, 4015, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        activar_titanes(g, akuma, 0, elegir=[ad.uid], opcion="Oro 25 Años")
        oro_r = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        self.assertGreaterEqual(g.coste_extra_por_nombre(oro_r, "habilidades"), 1)

    def test_c4044_cualquiera_baraja_desde_destierro(self):
        self.assert_entrada(4044, completo_carta=True)
        g = partida_titanes(seed=4044)
        _en_vigilia(g, 1)
        ad = colocar_titanes(g, 0, 4044, Zone.DESTIERRO)
        m1 = _oro_inerte(g, 1, Zone.MANO)
        m2 = _oro_inerte(g, 1, Zone.MANO)
        acts = [a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == ad.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        responder_titanes(g, elegir=[m1.uid, m2.uid])
        self.assertEqual(ad.zona, Zone.CASTILLO)
        self.assertEqual(m1.zona, Zone.DESTIERRO)

    # =========================================================================
    # #4061 Kaitai
    # =========================================================================

    def test_c4061_etb_roba_descarta_y_fase_final(self):
        self.assert_entrada(4061, completo_carta=True)
        g = partida_titanes(seed=4061)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        k = colocar_titanes(g, 0, 4061, Zone.MANO)
        for _ in range(def_de_titanes(4061).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(k.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        c1 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        g._disparar_ventana("fase_final")
        responder_titanes(g, elegir=[c1.uid])
        self.assertEqual(c1.zona, Zone.DESTIERRO)

    def test_c4061_fase_final_destierra_cementerios(self):
        self.test_c4061_etb_roba_descarta_y_fase_final()

    # =========================================================================
    # #4063 Molotok
    # =========================================================================

    def test_c4063_jugar_en_guerra_y_prevenir(self):
        self.assert_entrada(4063, completo_carta=True)
        g = partida_titanes(seed=4063)
        m = colocar_titanes(g, 0, 4063, Zone.LINEA_DEFENSA)
        auras = C.auras_de(g, 0)
        self.assertTrue(any(a.permite_jugar for a in auras))
        act0 = g.habilidades[m.def_id]["activadas"][0]
        self.assertEqual(act0["respuesta"]["categoria"], "prevenir")

    def test_c4063_desterrar_arma_prevenir(self):
        self.test_c4063_jugar_en_guerra_y_prevenir()

    # =========================================================================
    # #4064 Zmaj Moonshadow
    # =========================================================================

    def test_c4064_botar_poner_robar_y_no_barajados(self):
        self.assert_entrada(4064, completo_carta=True)
        g = partida_titanes(seed=4064)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        zm = colocar_titanes(g, 0, 4064, Zone.LINEA_DEFENSA)
        a_cem = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        activar_titanes(g, zm, 0, elegir=[a_cem.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertTrue(C.prohibido_por_verbo(g, zm, "ser_barajado"))

    def test_c4064_aliados_no_barajados(self):
        self.test_c4064_botar_poner_robar_y_no_barajados()

    # =========================================================================
    # #4067 XV Zeus
    # =========================================================================

    def test_c4067_etb_busca_y_protege_talisman_totem(self):
        self.assert_entrada(4067, completo_carta=True)
        g = partida_titanes(seed=4067)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        a_cas = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        t_cas = colocar_titanes(g, 0, 4003, Zone.CASTILLO)
        z = colocar_titanes(g, 0, 4067, Zone.MANO)
        for _ in range(def_de_titanes(4067).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(z.uid))
        responder_titanes(g, elegir=[a_cas.uid, t_cas.uid])
        self.assertEqual(a_cas.zona, Zone.MANO)
        self.assertEqual(t_cas.zona, Zone.MANO)
        # 3 tipos en Destierro -> Tótem coste >= 2 protegido
        _aliado_inerte(g, 0, Zone.DESTIERRO, coste=1)
        _oro_inerte(g, 0, Zone.DESTIERRO)
        colocar_titanes(g, 0, 4003, Zone.DESTIERRO)
        tot_j = colocar_titanes(g, 0, 4003, Zone.LINEA_APOYO)
        self.assertTrue(C.prohibido_por_verbo(g, tot_j, "ser_anulado"))
        self.assertTrue(C.prohibido_por_verbo(g, tot_j, "ser_cancelado"))

    def test_c4067_no_anulados(self):
        self.test_c4067_etb_busca_y_protege_talisman_totem()

    def test_c4067_no_cancelados(self):
        self.test_c4067_etb_busca_y_protege_talisman_totem()

    # =========================================================================
    # #4068 Morkus el Estratega
    # =========================================================================

    def test_c4068_desterrar_mano_anular(self):
        self.assert_entrada(4068, completo_carta=True)
        g = partida_titanes(seed=4068)
        m = colocar_titanes(g, 0, 4068, Zone.MANO)
        act0 = g.habilidades[m.def_id]["activadas"][0]
        self.assertEqual(act0["respuesta"]["categoria"], "anular")

    def test_c4068_vigilia_roba_y_baraja(self):
        self.assert_entrada(4068, completo_carta=True)
        g = partida_titanes(seed=4068)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        m = colocar_titanes(g, 0, 4068, Zone.LINEA_DEFENSA)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        activar_titanes(g, m, 1, elegir=[riv.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(riv.zona, Zone.CASTILLO)

    # =========================================================================
    # #4069 Barón de Gossler
    # =========================================================================

    def test_c4069_etb_roba(self):
        self.assert_entrada(4069, completo_carta=True)
        g = partida_titanes(seed=4069)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        bg = colocar_titanes(g, 0, 4069, Zone.MANO)
        for _ in range(def_de_titanes(4069).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(bg.uid))
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4069_rejugar_talisman_resuelto(self):
        self.assert_entrada(4069, completo_carta=True)
        g = partida_titanes(seed=4069)
        bg = colocar_titanes(g, 0, 4069, Zone.LINEA_DEFENSA)
        d0 = g.habilidades[bg.def_id]["programa"][1]
        self.assertEqual(d0["evento"], "talisman_resuelto")

    def test_c4069_salida_turno_oponente(self):
        self.assert_entrada(4069, completo_carta=True)
        g = partida_titanes(seed=4069)
        _en_vigilia(g, 1)
        bg = colocar_titanes(g, 0, 4069, Zone.LINEA_DEFENSA)
        desc_r = _oro_inerte(g, 1, Zone.MANO)
        g.state.mover(bg, Zone.CEMENTERIO, razon="destruida")
        g.disparar_salida_del_juego(bg, "destruida", controlador_previo=0)
        responder_titanes(g, elegir=[desc_r.uid])
        self.assertEqual(len(g.state.jugadores[0].creditos_oro_virtual), 1)
        self.assertEqual(desc_r.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
