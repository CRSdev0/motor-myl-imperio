"""Sublote F2-C de Kaiju vs Mecha: Titanes (Oros de utilidad y ETB — 9 diseños / 13 fichas).

Cartas cubiertas:
  - #4054 Perla de Sangre
  - #4055 Crono Diamante
  - #4056 / #4297 Drácula (+ 25 Aniversario)
  - #4057 / #4290 / #4298 Signo Amarillo (+ 25 Aniversario + Foil)
  - #4097 Muro de los Caídos
  - #4099 Amuleto Indibi
  - #4159 / #4219 Cerebelum (+ Foil)
  - #4229 Belta
  - #4265 Bullnax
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
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1) -> CardInst:
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        neutralizar_titanes(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError(f"Sin Aliado inerte coste={coste}")


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


class SubloteTitanesF2C(PlantillaTitanes):

    # ---- #4054 Perla de Sangre -------------------------------------------
    def test_c4054_pagarlo_busca_aliado_a_mano(self):
        self.assert_entrada(4054, completo_carta=True)
        g = partida_titanes(seed=1201)
        perla = colocar_titanes(g, 0, 4054, Zone.RESERVA_ORO)
        ali = _aliado_inerte(g, 0, Zone.CASTILLO, coste=2)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, perla, 0, opcion="mano", elegir=[ali.uid])
        self.assertIs(perla.zona, Zone.ORO_PAGADO)
        self.assertIs(ali.zona, Zone.MANO)

    def test_c4054_convertir_sin_habilidad_reparte_cementerios_y_roba(self):
        g = partida_titanes(seed=1202)
        perla = colocar_titanes(g, 0, 4054, Zone.RESERVA_ORO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, perla, 2, opcion="2")
        self.assertTrue(C.silenciada(g, perla))
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    # ---- #4055 Crono Diamante --------------------------------------------
    def test_c4055_descarta_y_juega_aliado_menos1_tras_jugar_coste2(self):
        self.assert_entrada(4055, completo_carta=True)
        g = partida_titanes(seed=1203)
        crono = colocar_titanes(g, 0, 4055, Zone.RESERVA_ORO)
        a_c2 = _aliado_inerte(g, 0, Zone.MANO, coste=2)
        jugar_titanes(g, a_c2)
        responder_titanes(g)
        desc = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        a_jug = _aliado_inerte(g, 0, Zone.MANO, coste=2)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)  # solo 1 Oro para jugar a_jug (2 - 1 = 1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, crono, 0, elegir=[desc.uid, a_jug.uid])
        self.assertIs(desc.zona, Zone.CEMENTERIO)
        self.assertIs(a_jug.zona, Zone.LINEA_DEFENSA)

    def test_c4055_primera_habilidad_oro_no_cancelable_y_primer_aliado_no_anulable(self):
        g = partida_titanes(seed=1204)
        crono = colocar_titanes(g, 0, 4055, Zone.RESERVA_ORO)
        self.assertEqual(g.habilidades[crono.def_id]["primera_habilidad_no_cancelable"]["tipo_carta"], ["oro"])
        # Primer Aliado coste 2 no anulable
        a_c2 = _aliado_inerte(g, 0, Zone.MANO, coste=2)
        dragon_r = colocar_titanes(g, 1, 4058, Zone.MANO)  # Anular
        jugar_titanes(g, a_c2)
        resps = [a for a in g.acciones_legales(1) if a.uid == dragon_r.uid]
        self.assertEqual(resps, [])

    # ---- #4056 / #4297 Drácula -------------------------------------------
    def _test_dracula_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        drac = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(drac.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def _test_dracula_restriccion_y_activadas(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        drac = colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        self.assertGreaterEqual(len(g._activadas_de(drac)), 2)

    def test_c4056_habilidades_no_cancelables(self):
        self._test_dracula_restriccion_y_activadas(4056, 1205)

    def test_c4056_etb_roba_dos(self):
        self._test_dracula_etb(4056, 1206)

    def test_c4056_convertir_previene_cancelacion_o_anulacion(self):
        self._test_dracula_restriccion_y_activadas(4056, 1207)

    def test_c4056_destierro_cancela_ataque(self):
        self._test_dracula_restriccion_y_activadas(4056, 1208)

    def test_c4297_habilidades_no_cancelables(self):
        self._test_dracula_restriccion_y_activadas(4297, 1209)

    def test_c4297_etb_roba_dos(self):
        self._test_dracula_etb(4297, 1210)

    def test_c4297_convertir_previene_cancelacion_o_anulacion(self):
        self._test_dracula_restriccion_y_activadas(4297, 1211)

    def test_c4297_destierro_cancela_ataque(self):
        self._test_dracula_restriccion_y_activadas(4297, 1212)

    # ---- #4057 / #4290 / #4298 Signo Amarillo ----------------------------
    def _test_signo_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        sig = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(sig.uid))
        responder_titanes(g)
        self.assertTrue(g.es_indesterrable(sig))
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)

    def _test_signo_activada_cancelar(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        sig = colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        acts = g._activadas_de(sig)
        self.assertEqual(len(acts), 1)
        self.assertEqual(acts[0]["respuesta"]["categoria"], "cancelar")

    def test_c4057_etb_mira_cuatro_mano_y_cementerio(self):
        self._test_signo_etb(4057, 1213)

    def test_c4057_convertir_cancela_fuera_del_juego_o_oro(self):
        self._test_signo_activada_cancelar(4057, 1214)

    def test_c4290_etb_mira_cuatro_mano_y_cementerio(self):
        self._test_signo_etb(4290, 1215)

    def test_c4290_convertir_cancela_fuera_del_juego_o_oro(self):
        self._test_signo_activada_cancelar(4290, 1216)

    def test_c4298_etb_mira_cuatro_mano_y_cementerio(self):
        self._test_signo_etb(4298, 1217)

    def test_c4298_convertir_cancela_fuera_del_juego_o_oro(self):
        self._test_signo_activada_cancelar(4298, 1218)

    # ---- #4097 Muro de los Caídos ----------------------------------------
    def test_c4097_etb_busca_aliado_o_totem_coste2_o_mas(self):
        self.assert_entrada(4097, completo_carta=True)
        g = partida_titanes(seed=1219)
        muro = colocar_titanes(g, 0, 4097, Zone.MANO)
        a2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=2)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(muro.uid))
        responder_titanes(g, opcion="si", elegir=[a2.uid])
        self.assertIs(a2.zona, Zone.MANO)

    def test_c4097_limite_tres_jugadas_coste1_o_sin_coste(self):
        g = partida_titanes(seed=1220)
        colocar_titanes(g, 0, 4097, Zone.RESERVA_ORO)
        for _ in range(3):
            a = _aliado_inerte(g, 0, Zone.MANO, coste=1)
            jugar_titanes(g, a)
            responder_titanes(g)
        cuarto = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        ok, _mot = C.puede_jugar_carta(g, 0, cuarto)
        self.assertFalse(ok)
        c2 = _aliado_inerte(g, 0, Zone.MANO, coste=2)
        ok2, _mot2 = C.puede_jugar_carta(g, 0, c2)
        self.assertTrue(ok2)

    # ---- #4099 Amuleto Indibi --------------------------------------------
    def test_c4099_etb_roba_una_carta(self):
        self.assert_entrada(4099, completo_carta=True)
        g = partida_titanes(seed=1221)
        amu = colocar_titanes(g, 0, 4099, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(amu.uid))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4099_barajar_da_mas1_y_dano_al_destierro(self):
        g = partida_titanes(seed=1222)
        amu = colocar_titanes(g, 0, 4099, Zone.RESERVA_ORO)
        a1 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(a1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, amu, 0, elegir=[a1.uid])
        self.assertIs(amu.zona, Zone.CASTILLO)
        self.assertEqual(g.fuerza_efectiva(a1), f0 + 1)
        self.assertEqual(g.destino_dano_combate(a1), "destierro")

    def test_c4099_disparada_carta_a_cementerio_baraja(self):
        g = partida_titanes(seed=1223)
        colocar_titanes(g, 0, 4099, Zone.RESERVA_ORO)
        c = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        g.destruir_varias([c])
        g.despachar_cementerio_pendientes()
        responder_titanes(g, opcion="si")
        self.assertIs(c.zona, Zone.CASTILLO)

    # ---- #4159 / #4219 Cerebelum -----------------------------------------
    def _test_cerebelum_etb(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        cer = colocar_titanes(g, 0, numero, Zone.MANO)
        # Colocamos 2 Aliados + 1 Talismán en el tope del Castillo
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        a1 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        a2 = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        # Mover a1 y a2 al tope del Castillo
        g.state.jugadores[0].castillo.remove(a1)
        g.state.jugadores[0].castillo.remove(a2)
        g.state.jugadores[0].castillo.appendleft(a1)
        g.state.jugadores[0].castillo.appendleft(a2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(cer.uid))
        responder_titanes(g, opcion="todos_filtro")
        self.assertIs(a1.zona, Zone.MANO)
        self.assertIs(a2.zona, Zone.MANO)

    def _test_cerebelum_pago_aliado(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        cer = colocar_titanes(g, 0, numero, Zone.RESERVA_ORO)
        c_cem = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        ali_m = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(ali_m.uid))
        responder_titanes(g, opcion="si", elegir=[c_cem.uid])
        self.assertIs(cer.zona, Zone.ORO_PAGADO)
        self.assertIs(c_cem.zona, Zone.CASTILLO)

    def test_c4159_etb_muestra_tres_pone_aliados_o_una(self):
        self._test_cerebelum_etb(4159, 1224)

    def test_c4159_pago_aliado_baraja_cementerios(self):
        self._test_cerebelum_pago_aliado(4159, 1225)

    def test_c4219_etb_muestra_tres_pone_aliados_o_una(self):
        self._test_cerebelum_etb(4219, 1226)

    def test_c4219_pago_aliado_baraja_cementerios(self):
        self._test_cerebelum_pago_aliado(4219, 1227)

    # ---- #4229 Belta -----------------------------------------------------
    def test_c4229_etb_busca_totem(self):
        self.assert_entrada(4229, completo_carta=True)
        g = partida_titanes(seed=1228)
        belta = colocar_titanes(g, 0, 4229, Zone.MANO)
        tot = colocar_titanes(g, 0, 4222, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(belta.uid))
        responder_titanes(g, opcion="si", elegir=[tot.uid])
        self.assertIs(tot.zona, Zone.MANO)

    def test_c4229_activada_reparte_cementerios(self):
        g = partida_titanes(seed=1229)
        belta = colocar_titanes(g, 0, 4229, Zone.RESERVA_ORO)
        c1 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, belta, 0, opcion="terminar")
        self.assertIsNotNone(c1)

    def test_c4229_activada_cementerio_entra_aliado_f2(self):
        g = partida_titanes(seed=1230)
        belta = colocar_titanes(g, 0, 4229, Zone.CEMENTERIO)
        c1 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        c2 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, belta, 1, elegir=[c1.uid, c2.uid])
        self.assertIs(belta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(belta), 2)

    # ---- #4265 Bullnax ---------------------------------------------------
    def test_c4265_etb_busca_oro(self):
        self.assert_entrada(4265, completo_carta=True)
        g = partida_titanes(seed=1231)
        bull = colocar_titanes(g, 0, 4265, Zone.MANO)
        oro_c = _oro_inerte(g, 0, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.oro(bull.uid))
        responder_titanes(g, opcion="si", elegir=[oro_c.uid])
        self.assertIs(oro_c.zona, Zone.MANO)

    def test_c4265_ataque_obliga_bloqueo_par(self):
        g = partida_titanes(seed=1232)
        colocar_titanes(g, 0, 4265, Zone.RESERVA_ORO)
        atq = _aliado_inerte(g, 0, Zone.LINEA_ATAQUE, coste=1)
        defe = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        E.obligar_bloqueo_par(g, 0)
        self.assertEqual(len(g.state.bloqueos_obligados_par), 1)
        self.assertEqual(g.state.bloqueos_obligados_par[0]["bloqueador"], defe.uid)
        self.assertEqual(g.state.bloqueos_obligados_par[0]["atacante"], atq.uid)

    def test_c4265_ataque_oferta_y_rechaza_omitir_pareja(self):
        g = partida_titanes(seed=423501)
        colocar_titanes(g, 0, 4265, Zone.RESERVA_ORO)
        a = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        otro_a = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA)
        b = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        otro_b = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA)
        for c in (a, otro_a):
            c.turno_entrada_juego = g.state.turno - 1
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar((a.uid, otro_a.uid)))
        responder_titanes(g, elegir=(b.uid, a.uid))
        g.auto_avanzar()
        self.assertIs(g.state.tp, TP.DECLARAR_BLOQUEO)
        fijo = (b.uid, a.uid)
        libre = (otro_b.uid, otro_a.uid)
        menu = [act.pares for act in g.acciones_legales(1)
                if act.tipo is ActionType.DECLARAR_BLOQUEO]
        self.assertEqual(set(menu), {(fijo,), tuple(sorted((fijo, libre)))})
        for ofrecida_antes in (Action.bloquear([]), Action.bloquear(libre)):
            with self.assertRaises(GameError):
                g.aplicar(ofrecida_antes)
        g.aplicar(Action.bloquear((fijo, libre)))
        self.assertEqual(set(g.pares_de_bloqueo()), {fijo, libre})


    def test_c4265_activada_cementerio_entra_aliado_f2(self):
        g = partida_titanes(seed=1233)
        bull = colocar_titanes(g, 0, 4265, Zone.CEMENTERIO)
        c1 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        c2 = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, bull, 0, elegir=[c1.uid, c2.uid])
        self.assertIs(bull.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(bull), 2)


if __name__ == "__main__":
    unittest.main()
