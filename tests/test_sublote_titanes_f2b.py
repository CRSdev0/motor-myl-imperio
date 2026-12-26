"""Sublote F2-B de Kaiju vs Mecha: Titanes (Tótems completos — 8 diseños / 10 fichas).

Cartas cubiertas:
  - #4128 / #4188 Estela Sagrada (+ Foil)
  - #4158 / #4218 Metropolitan (+ Foil)
  - #4222 Monumento Heroico
  - #4228 Ciudadela Furia
  - #4233 Hangar de la Ciudadela
  - #4251 Ojo Antiguo
  - #4264 Campus de Muerte
  - #4280 Monumento Inmortal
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
    neutralizar_titanes,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1,
                   min_f: int | None = None, max_f: int | None = None) -> CardInst:
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        f = d.fuerza or 0
        if min_f is not None and f < min_f:
            continue
        if max_f is not None and f > max_f:
            continue
        neutralizar_titanes(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError(f"Sin Aliado inerte coste={coste} min_f={min_f} max_f={max_f}")


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


class SubloteTitanesF2B(PlantillaTitanes):

    # ---- #4128 / #4188 Estela Sagrada ------------------------------------
    def _test_estela_activada(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        estela = colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        c_cas = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, estela, 0, opcion="buscar", elegir=[c_cas.uid])
        self.assertIs(c_cas.zona, Zone.MANO)

    def _test_estela_reduce_dano(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        colocar_titanes(g, 0, 4222, Zone.LINEA_APOYO)  # Tótem coste 1
        colocar_titanes(g, 0, 4251, Zone.LINEA_APOYO)  # Tótem coste 2
        self.assertEqual(C.reduccion_dano_castillo(g, 0), 2)

    def test_c4128_activada_buscar_o_barajar(self):
        self._test_estela_activada(4128, 1101)

    def test_c4128_reduce_dano_por_totem_coste_1_o_mas(self):
        self._test_estela_reduce_dano(4128, 1102)

    def test_c4188_activada_buscar_o_barajar(self):
        self._test_estela_activada(4188, 1103)

    def test_c4188_reduce_dano_por_totem_coste_1_o_mas(self):
        self._test_estela_reduce_dano(4188, 1104)

    # ---- #4158 / #4218 Metropolitan --------------------------------------
    def _test_metro_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        metro = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        jugar_titanes(g, metro)
        responder_titanes(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def _test_metro_vigilia_y_ataque(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        metro = colocar_titanes(g, 0, numero, Zone.LINEA_APOYO)
        otro = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, metro, 0)
        self.assertIs(g.state.tipo_efectivo(metro), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(metro), 3)
        g.disparar_ataque(metro)
        responder_titanes(g, elegir=[otro.uid])
        self.assertEqual(g.fuerza_efectiva(otro), 5)
        self.assertEqual(g.state.definicion_efectiva(otro).coste_oro, 5)

    def test_c4158_etb_oro_o_robar_dos(self):
        self._test_metro_etb(4158, 1105)

    def test_c4158_vigilia_convierte_en_aliado_f3(self):
        self._test_metro_vigilia_y_ataque(4158, 1106)

    def test_c4158_ataque_convierte_otro_aliado_f5_coste5(self):
        self._test_metro_vigilia_y_ataque(4158, 1107)

    def test_c4218_etb_oro_o_robar_dos(self):
        self._test_metro_etb(4218, 1108)

    def test_c4218_vigilia_convierte_en_aliado_f3(self):
        self._test_metro_vigilia_y_ataque(4218, 1109)

    def test_c4218_ataque_convierte_otro_aliado_f5_coste5(self):
        self._test_metro_vigilia_y_ataque(4218, 1110)

    # ---- #4222 Monumento Heroico -----------------------------------------
    def test_c4222_etb_baraja_cementerios_y_roba_tres(self):
        self.assert_entrada(4222, completo_carta=True)
        g = partida_titanes(seed=1111)
        mon = colocar_titanes(g, 0, 4222, Zone.MANO)
        c1 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        jugar_titanes(g, mon)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((c1.uid,)))
        responder_titanes(g)
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 3)

    def test_c4222_aliados_ganan_mas1_fuerza(self):
        g = partida_titanes(seed=1112)
        colocar_titanes(g, 0, 4222, Zone.LINEA_APOYO)
        ali = colocar_titanes(g, 0, 4110, Zone.LINEA_DEFENSA)  # F2 base -> 3
        self.assertEqual(g.fuerza_efectiva(ali), 3)

    def test_c4222_aliados_y_totems_no_pierden_habilidad(self):
        g = partida_titanes(seed=1129)
        colocar_titanes(g, 0, 4222, Zone.LINEA_APOYO)
        ali = colocar_titanes(g, 0, 4110, Zone.LINEA_DEFENSA)
        E.perder_habilidad(g, 1, carta=ali.uid)
        self.assertFalse(C.silenciada(g, ali))

    def test_c4222_oponente_pierde_indestructible_e_indesterrable(self):
        g = partida_titanes(seed=1113)
        colocar_titanes(g, 0, 4222, Zone.LINEA_APOYO)
        mecha_r = colocar_titanes(g, 1, 4008, Zone.LINEA_DEFENSA)  # Indestr + Indesterr
        self.assertFalse(g.es_indestructible(mecha_r))
        self.assertFalse(g.es_indesterrable(mecha_r))

    # ---- #4228 Ciudadela Furia -------------------------------------------
    def test_c4228_activada_baraja_rival_y_descarta_por_coste(self):
        self.assert_entrada(4228, completo_carta=True)
        g = partida_titanes(seed=1114)
        ciud = colocar_titanes(g, 0, 4228, Zone.LINEA_APOYO)
        rival = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        m1 = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        m2 = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, ciud, 0, elegir=[rival.uid, m1.uid, m2.uid])
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertIs(m1.zona, Zone.CEMENTERIO)
        self.assertIs(m2.zona, Zone.CEMENTERIO)

    def test_c4228_comienzo_vigilia_oponente_agrupa_oro_sin_reserva(self):
        g = partida_titanes(seed=1115)
        colocar_titanes(g, 0, 4228, Zone.LINEA_APOYO)
        oro_p = _oro_inerte(g, 0, Zone.ORO_PAGADO)
        g.state.turno_de = g.state.activo = 1
        g._disparar_ventana("comienzo_vigilia")
        responder_titanes(g, opcion="si")
        self.assertIs(oro_p.zona, Zone.RESERVA_ORO)

    def test_c4228_no_puede_ser_barajado(self):
        g = partida_titanes(seed=1116)
        ciud = colocar_titanes(g, 0, 4228, Zone.LINEA_APOYO)
        E.barajar(g, 1, carta=ciud.uid)
        self.assertIs(ciud.zona, Zone.LINEA_APOYO)

    # ---- #4233 Hangar de la Ciudadela ------------------------------------
    def test_c4233_etb_rival_baraja_mano_y_robas_dos(self):
        self.assert_entrada(4233, completo_carta=True)
        g = partida_titanes(seed=1117)
        hangar = colocar_titanes(g, 0, 4233, Zone.MANO)
        m_r = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        jugar_titanes(g, hangar)
        responder_titanes(g, elegir=[m_r.uid])
        self.assertIs(m_r.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4233_aliados_coste_o_fuerza_0_no_atacan_ni_disparan(self):
        g = partida_titanes(seed=1118)
        colocar_titanes(g, 0, 4233, Zone.LINEA_APOYO)
        ali_f1 = colocar_titanes(g, 1, 4138, Zone.LINEA_DEFENSA)  # F1
        E.modificar_fuerza(g, 0, carta=ali_f1.uid, n=1, signo="pierde", duracion="turno")
        self.assertEqual(g.fuerza_efectiva(ali_f1), 0)
        self.assertFalse(C.puede_atacar_con(g, ali_f1)[0])
        self.assertFalse(C.puede_disparar_habilidades(g, ali_f1, "etb")[0])

    def test_c4233_escudo_de_dano_interrumpe_botar(self):
        g = partida_titanes(seed=1119)
        hangar = colocar_titanes(g, 0, 4233, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        E.botar(g, 1, n=3, a="rival", es_dano=True)
        self.assertIs(hangar.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)

    # ---- #4251 Ojo Antiguo -----------------------------------------------
    def test_c4251_activada_destruye_coste1_y_roba(self):
        self.assert_entrada(4251, completo_carta=True)
        g = partida_titanes(seed=1120)
        ojo = colocar_titanes(g, 0, 4251, Zone.LINEA_APOYO)
        r_c1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        r_c3 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=3)
        oro_r = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, ojo, 1)
        self.assertIs(r_c1.zona, Zone.CEMENTERIO)
        self.assertIs(r_c3.zona, Zone.LINEA_DEFENSA)
        self.assertIs(oro_r.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4251_cartas_coste2_no_pierden_habilidad(self):
        g = partida_titanes(seed=1121)
        colocar_titanes(g, 0, 4251, Zone.LINEA_APOYO)
        c2 = colocar_titanes(g, 0, 4010, Zone.LINEA_DEFENSA)  # coste 2
        E.perder_habilidad(g, 1, carta=c2.uid)
        self.assertFalse(C.silenciada(g, c2))

    def test_c4251_aliados_ganan_indestructible_e_indesterrable(self):
        g = partida_titanes(seed=1122)
        colocar_titanes(g, 0, 4251, Zone.LINEA_APOYO)
        ali = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        self.assertTrue(g.es_indestructible(ali))
        self.assertTrue(g.es_indesterrable(ali))

    # ---- #4264 Campus de Muerte ------------------------------------------
    def test_c4264_reduce_coste_si_max_1_aliado_y_no_anulable(self):
        self.assert_entrada(4264, completo_carta=True)
        g = partida_titanes(seed=1123)
        campus = colocar_titanes(g, 0, 4264, Zone.MANO)
        self.assertEqual(g.coste_efectivo(campus, jugador=0), 1)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.coste_efectivo(campus, jugador=0), 2)

    def test_c4264_activada_busca_arma_o_totem(self):
        g = partida_titanes(seed=1124)
        campus = colocar_titanes(g, 0, 4264, Zone.LINEA_APOYO)
        arma = colocar_titanes(g, 0, 4032, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, campus, 0, elegir=[arma.uid])
        self.assertIs(arma.zona, Zone.MANO)

    def test_c4264_aliados_pierden_fuerza_por_otros_aliados_del_controlador(self):
        g = partida_titanes(seed=1125)
        a1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2, min_f=3)
        f0 = g.fuerza_efectiva(a1)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        colocar_titanes(g, 0, 4264, Zone.LINEA_APOYO)
        # P1 controla 3 Aliados -> cada uno tiene 2 otros Aliados -> -2 Fuerza
        self.assertEqual(g.fuerza_efectiva(a1), max(0, f0 - 2))

    # ---- #4280 Monumento Inmortal ----------------------------------------
    def test_c4280_destierra_para_anular_aliado_coste0_o_sin_pagar(self):
        self.assert_entrada(4280, completo_carta=True)
        g = partida_titanes(seed=1126)
        mon = colocar_titanes(g, 1, 4280, Zone.MANO)
        acts = g._activadas_de(mon)
        self.assertEqual(len(acts), 1)
        self.assertEqual(acts[0]["respuesta"]["categoria"], "anular")

    def test_c4280_primera_carta_coste1_cuesta_mas1(self):
        g = partida_titanes(seed=1127)
        colocar_titanes(g, 0, 4280, Zone.LINEA_APOYO)
        c1 = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        c2 = _aliado_inerte(g, 1, Zone.MANO, coste=2)
        self.assertEqual(g.coste_efectivo(c1, jugador=1), 2)
        self.assertEqual(g.coste_efectivo(c2, jugador=1), 2)

    def test_c4280_salida_roba_dos(self):
        g = partida_titanes(seed=1128)
        mon = colocar_titanes(g, 0, 4280, Zone.LINEA_APOYO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.destruir(mon)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)


if __name__ == "__main__":
    unittest.main()
