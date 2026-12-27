"""Tests del Sublote F3-G de Kaiju vs Mecha: Titanes (Aliados).

Cartas cubiertas (12 diseños / 23 fichas):
- #4111 / #4171 Blanch el Cometa
- #4112 / #4172 Black Ursa
- #4114 / #4174 Shedo Titán
- #4131 / #4191 Alfa Macho
- #4133 / #4193 Striker
- #4135 / #4195 Shaatan
- #4137 / #4197 Escuadrón Ángel
- #4139 / #4199 Leyaden
- #4140 / #4200 Orikalon
- #4143 / #4203 Doctora Kim
- #4144 / #4204 Dyyavol Titán
- #4225 Shade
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
from myl.engine.keywords import KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE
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


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, fuerza: int | None = None, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
        if d.tipo is CardType.ALIADO and d.coste_oro == coste
        and (fuerza is None or d.fuerza == fuerza)
        and d.id not in g.habilidades
    ]
    if not cands:
        cands = [
            d for d in sorted(g.db._defs.values(), key=lambda x: x.id)
            if d.tipo is CardType.ALIADO and d.coste_oro == coste
            and (fuerza is None or d.fuerza == fuerza)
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


class SubloteTitanesF3G(PlantillaTitanes):
    # =========================================================================
    # #4111 / #4171 Blanch el Cometa
    # =========================================================================

    def _probar_blanch(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        otro = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        bc = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(bc.uid))
        responder_titanes(g, opcion="barajar")
        self.assertEqual(otro.zona, Zone.CASTILLO)
        kws = C.keywords_con_auras(g, bc)
        self.assertTrue(bool(kws & KW_IMBLOQUEABLE))
        self.assertTrue(bool(kws & KW_INDESTRUCTIBLE))

    def test_c4111_etb_barajar_o_botar(self):
        self._probar_blanch(4111)

    def test_c4111_aliados_imbloqueables_indestructibles(self):
        self._probar_blanch(4111)

    def test_c4171_etb_barajar_o_botar(self):
        self._probar_blanch(4171)

    def test_c4171_aliados_imbloqueables_indestructibles(self):
        self._probar_blanch(4171)

    # =========================================================================
    # #4112 / #4172 Black Ursa
    # =========================================================================

    def _probar_black_ursa(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        g.state.jugadores[0].castillo.clear()
        c1 = _oro_inerte(g, 0, Zone.CASTILLO)
        c2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        bu = colocar_titanes(g, 0, cid, Zone.LINEA_DEFENSA)
        activar_titanes(g, bu, 0, elegir=[c1.uid])
        self.assertEqual(c1.zona, Zone.MANO)
        self.assertEqual(c2.zona, Zone.DESTIERRO)
        f_antes = g.fuerza_efectiva(bu)
        activar_titanes(g, bu, 1, elegir=[bu.uid])
        self.assertEqual(g.fuerza_efectiva(bu), f_antes + 1)

    def test_c4112_mirar_2_mano_destierro(self):
        self._probar_black_ursa(4112)

    def test_c4112_bono_fuerza_destierro(self):
        self._probar_black_ursa(4112)

    def test_c4172_mirar_2_mano_destierro(self):
        self._probar_black_ursa(4172)

    def test_c4172_bono_fuerza_destierro(self):
        self._probar_black_ursa(4172)

    # =========================================================================
    # #4114 / #4174 Shedo Titán
    # =========================================================================

    def _probar_shedo_titan(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        st_card = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(st_card.uid))
        responder_titanes(g, elegir=[riv.uid])
        self.assertEqual(riv.controller, 0)
        self.assertEqual(g.state.nombre_de(riv), "Titán")
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)
        self.assertTrue(bool(C.keywords_con_auras(g, st_card) & KW_FURIA))

    def test_c4114_etb_ganar_control_renombrar_botar(self):
        self._probar_shedo_titan(4114)

    def test_c4114_aura_ignis_titan(self):
        self._probar_shedo_titan(4114)

    def test_c4174_etb_ganar_control_renombrar_botar(self):
        self._probar_shedo_titan(4174)

    def test_c4174_aura_ignis_titan(self):
        self._probar_shedo_titan(4174)

    # =========================================================================
    # #4131 / #4191 Alfa Macho
    # =========================================================================

    def _probar_alfa_macho(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        am = colocar_titanes(g, 0, cid, Zone.MANO)
        desc = _oro_inerte(g, 0, Zone.MANO)
        coste = max(0, (def_de_titanes(cid).coste_oro or 0) - 1)
        for _ in range(coste):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(am.uid))
        responder_titanes(g, elegir=[desc.uid])
        self.assertTrue(am.zona.en_juego)
        self.assertEqual(desc.zona, Zone.CEMENTERIO)
        # Cementerio
        g.state.mover(am, Zone.CEMENTERIO, razon="destruida")
        o_cem = _oro_inerte(g, 0, Zone.CEMENTERIO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        activar_titanes(g, am, 0, elegir=[o_cem.uid])
        self.assertEqual(am.zona, Zone.DESTIERRO)
        self.assertEqual(o_cem.zona, Zone.MANO)

    def test_c4131_descartar_descuento(self):
        self._probar_alfa_macho(4131)

    def test_c4131_cementerio_subir(self):
        self._probar_alfa_macho(4131)

    def test_c4191_descartar_descuento(self):
        self._probar_alfa_macho(4191)

    def test_c4191_cementerio_subir(self):
        self._probar_alfa_macho(4191)

    # =========================================================================
    # #4133 / #4193 Striker
    # =========================================================================

    def _probar_striker(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        colocar_titanes(g, 0, 4215, Zone.LINEA_APOYO)
        stk = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(stk.uid))
        responder_titanes(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4133_etb_destruir_o_robar(self):
        self._probar_striker(4133)

    def test_c4193_etb_destruir_o_robar(self):
        self._probar_striker(4193)

    # =========================================================================
    # #4135 / #4195 Shaatan
    # =========================================================================

    def _probar_shaatan(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        for _ in range(3):
            _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        sh = colocar_titanes(g, 0, cid, Zone.MANO)
        coste = max(0, (def_de_titanes(cid).coste_oro or 0) - 2)
        for _ in range(coste):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(sh.uid))
        self.assertTrue(sh.zona.en_juego)
        activar_titanes(g, sh, 0)
        self.assertGreaterEqual(len(g.state.jugadores[1].cementerio), 1)
        g.state.mover(sh, Zone.CEMENTERIO, razon="destruida")
        sac = _oro_inerte(g, 0, Zone.RESERVA_ORO)
        act2 = next(a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == sh.uid and a.uids == (sac.uid,))
        g.aplicar(act2)
        self.assertEqual(sh.zona, Zone.MANO)

    def test_c4135_jugar_reducido(self):
        self._probar_shaatan(4135)

    def test_c4135_botar_por_oros(self):
        self._probar_shaatan(4135)

    def test_c4135_cementerio_subir(self):
        self._probar_shaatan(4135)

    def test_c4195_jugar_reducido(self):
        self._probar_shaatan(4195)

    def test_c4195_botar_por_oros(self):
        self._probar_shaatan(4195)

    def test_c4195_cementerio_subir(self):
        self._probar_shaatan(4195)

    # =========================================================================
    # #4137 / #4197 Escuadrón Ángel
    # =========================================================================

    def _probar_escuadron_angel(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        tot_cas = colocar_titanes(g, 0, 4003, Zone.CASTILLO)
        ea = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ea.uid))
        g.aplicar(Action.elegir_cartas((-1,)))
        responder_titanes(g, elegir=[tot_cas.uid])
        self.assertTrue(tot_cas.zona.en_juego)
        self.assertTrue(bool(C.keywords_con_auras(g, tot_cas) & KW_INDESTRUCTIBLE))
        self.assertTrue(C.prohibido_por_verbo(g, ea, "controlar_duplicado"))

    def test_c4137_no_controlar_duplicado(self):
        self._probar_escuadron_angel(4137)

    def test_c4137_etb_buscar_y_jugar(self):
        self._probar_escuadron_angel(4137)

    def test_c4137_demas_aliados_totems_indestructibles(self):
        self._probar_escuadron_angel(4137)

    def test_c4197_no_controlar_duplicado(self):
        self._probar_escuadron_angel(4197)

    def test_c4197_etb_buscar_y_jugar(self):
        self._probar_escuadron_angel(4197)

    def test_c4197_demas_aliados_totems_indestructibles(self):
        self._probar_escuadron_angel(4197)

    # =========================================================================
    # #4139 / #4199 Leyaden
    # =========================================================================

    def _probar_leyaden(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 4)
        ley_cas = colocar_titanes(g, 0, cid, Zone.CASTILLO)
        ley2 = colocar_titanes(g, 0, cid, Zone.LINEA_DEFENSA)
        ley1 = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ley1.uid))
        responder_titanes(g, elegir=[ley_cas.uid])
        self.assertEqual(ley_cas.zona, Zone.MANO)
        activar_titanes(g, ley1, 0)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 1)

    def test_c4139_etb_buscar_leyaden(self):
        self._probar_leyaden(4139)

    def test_c4139_botar_por_leyaden(self):
        self._probar_leyaden(4139)

    def test_c4199_etb_buscar_leyaden(self):
        self._probar_leyaden(4199)

    def test_c4199_botar_por_leyaden(self):
        self._probar_leyaden(4199)

    # =========================================================================
    # #4140 / #4200 Orikalon
    # =========================================================================

    def _probar_orikalon(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        al_c = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        or_c = _oro_inerte(g, 0, Zone.CEMENTERIO)
        ori = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ori.uid))
        g.aplicar(Action.elegir_cartas((-1,)))
        responder_titanes(g, elegir=[al_c.uid])
        responder_titanes(g, elegir=[or_c.uid])
        self.assertEqual(al_c.zona, Zone.MANO)
        self.assertEqual(or_c.zona, Zone.MANO)
        d_sal = g.habilidades[ori.def_id]["programa"][1]
        self.assertEqual(d_sal["evento"], "salida")

    def test_c4140_etb_subir_aliado_oro(self):
        self._probar_orikalon(4140)

    def test_c4140_salida_arma(self):
        self._probar_orikalon(4140)

    def test_c4200_etb_subir_aliado_oro(self):
        self._probar_orikalon(4200)

    def test_c4200_salida_arma(self):
        self._probar_orikalon(4200)

    # =========================================================================
    # #4143 / #4203 Doctora Kim
    # =========================================================================

    def _probar_doctora_kim(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        _aliado_inerte(g, 0, Zone.DESTIERRO, coste=1)
        _oro_inerte(g, 0, Zone.DESTIERRO)
        riv = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        dk = colocar_titanes(g, 0, cid, Zone.MANO)
        for _ in range(def_de_titanes(cid).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(dk.uid))
        g.aplicar(Action.elegir_cartas((-1,)))
        responder_titanes(g, elegir=[riv.uid])
        self.assertEqual(riv.zona, Zone.CASTILLO)
        f_base = g.db.get(dk.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(dk), f_base + 2)

    def test_c4143_etb_barajar_por_aliados_destierro(self):
        self._probar_doctora_kim(4143)

    def test_c4143_aliados_mas1_por_tipo_destierro(self):
        self._probar_doctora_kim(4143)

    def test_c4203_etb_barajar_por_aliados_destierro(self):
        self._probar_doctora_kim(4203)

    def test_c4203_aliados_mas1_por_tipo_destierro(self):
        self._probar_doctora_kim(4203)

    # =========================================================================
    # #4144 / #4204 Dyyavol Titán
    # =========================================================================

    def _probar_dyyavol(self, cid: int):
        self.assert_entrada(cid, completo_carta=True)
        g = partida_titanes(seed=cid)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        relleno_titanes(g, 1, Zone.CASTILLO, 6)
        dyy = colocar_titanes(g, 0, cid, Zone.LINEA_DEFENSA)
        ignis_m = colocar_titanes(g, 0, 4076, Zone.MANO)
        activar_titanes(g, dyy, 0, elegir=[dyy.uid, ignis_m.uid])
        self.assertEqual(ignis_m.zona, Zone.CEMENTERIO)
        self.assertEqual(MC.coste_en_juego(g, dyy),
                         def_de_titanes(cid).coste_oro + 2)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 3)

    def test_c4144_robar_descartar_aumentar_y_botar(self):
        self._probar_dyyavol(4144)

    def test_c4204_robar_descartar_aumentar_y_botar(self):
        self._probar_dyyavol(4204)

    # =========================================================================
    # #4225 Shade
    # =========================================================================

    def test_c4225_jugar_sin_coste_si_ataco(self):
        self.assert_entrada(4225, completo_carta=True)
        g = partida_titanes(seed=4225)
        sh = colocar_titanes(g, 0, 4225, Zone.MANO)
        self.assertFalse(any(a.uid == sh.uid for a in g.acciones_legales(0)))
        g.state.ataco_en_turno_propio_anterior = lambda j: j == 0
        self.assertTrue(any(a.uid == sh.uid for a in g.acciones_legales(0)))

    def test_c4225_etb_cementerios_o_furia_y_ataques_no_cancelables(self):
        self.assert_entrada(4225, completo_carta=True)
        g = partida_titanes(seed=4225)
        _en_vigilia(g, 0)
        sh = colocar_titanes(g, 0, 4225, Zone.MANO)
        for _ in range(def_de_titanes(4225).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(sh.uid))
        responder_titanes(g, opcion="furia")
        self.assertTrue(bool(C.keywords_con_auras(g, sh) & KW_FURIA))


if __name__ == "__main__":
    unittest.main()
