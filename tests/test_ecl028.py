"""ECL-028 (D.HIST y aplicacion de ECL-027): H7 (#129/#089, CP-091), H3 (#161,
CP-091), H1 (#120 Raguel, CP-092), S2 (#259 Golpe Solar, revision de CP-069)
y S1 (Satanas #009/#027, verificacion).

Criterio: F4_adopciones.md (Adopciones de ECL-028) y el dictamen
ECL-028_hist_y_ecl027.md. Registro: F4_ecl028.md.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    def_de, definicion_libre, entrada_de, eventos, partida, relleno, uids,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import EFECTO_SILENCIO  # noqa: E402
from myl.engine.costes import Coste, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.state import ErrorDeInvariante  # noqa: E402
from test_cartas_oleada3_cant import (  # noqa: E402
    base, def_aliado, poner_def, castillo_rival,
)
from test_cartas_oleada3_hist import (  # noqa: E402
    a_fase_final, hist, nueva, responder,
)
from test_jugar_verbo import foto  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def cantidad(g, jugador, evento):
    return sum(r.cantidad for r in hist(g, jugador, evento))


def escena(seed, castillos=14):
    g = nueva(seed)
    for j in (P0, P1):
        relleno(g, j, Zone.CASTILLO, castillos)
    return g


# ======================================================================
# H7 - "hizo dano" abarca el Botar de efectos (CP-091)
# ======================================================================
class H7DanoPorBotar(unittest.TestCase):
    def test_h7_botar_por_efecto_al_rival_registra_dano_hecho_del_controlador(self):
        g = escena(7001)
        E.botar(g, P0, n=2, a="rival")
        r = hist(g, P0, "dano_hecho")
        self.assertEqual(sum(x.cantidad for x in r), 2)
        self.assertEqual(hist(g, P1, "dano_hecho"), [])

    def test_h7_el_actor_es_quien_controla_el_efecto_no_el_castillo_danado(self):
        g = escena(7002)
        E.botar(g, P1, n=3, a="rival")          # P1 hace dano al Castillo de P0
        self.assertEqual(cantidad(g, P1, "dano_hecho"), 3)
        self.assertEqual(cantidad(g, P0, "dano_hecho"), 0)

    def test_h7_botar_tu_propio_castillo_no_cuenta(self):
        g = escena(7003)
        E.botar(g, P0, n=2, a="propio")
        self.assertEqual(hist(g, P0, "dano_hecho"), [])

    def test_h7_cada_jugador_bota_solo_cuenta_el_castillo_ajeno(self):
        g = escena(7004)
        E.botar(g, P0, n=3, a="cada_jugador")
        self.assertEqual(cantidad(g, P0, "dano_hecho"), 3)   # solo el de P1
        self.assertEqual(cantidad(g, P1, "dano_hecho"), 0)

    def test_h7_la_cantidad_es_la_realmente_botada(self):
        g = escena(7005, castillos=14)
        j1 = g.state.jugadores[P1]
        while len(j1.castillo) > 2:
            j1.castillo.pop()
        E.botar(g, P0, n=5, a="rival")
        self.assertEqual(cantidad(g, P0, "dano_hecho"), 2)

    def test_h7_botar_cero_no_es_dano(self):
        g = escena(7006)
        E.botar(g, P0, n=0, a="rival")
        self.assertEqual(hist(g, P0, "dano_hecho"), [])

    def test_h7_botar_como_coste_no_cuenta(self):
        g = escena(7007)
        c = Coste(accion="botar", n=2, texto="Bota dos cartas")
        self.assertTrue(puede_pagar_accion(g, P0, c)[0])
        pagar_accion(g, P0, c)
        self.assertEqual(hist(g, P0, "dano_hecho"), [])

    def test_h7_el_dano_enviado_al_destierro_tambien_cuenta(self):
        g = escena(7008)
        E.botar(g, P0, n=2, a="rival", destino="destierro")
        self.assertEqual(cantidad(g, P0, "dano_hecho"), 2)

    def test_h7_la_fuente_es_la_carta_que_origina_el_efecto(self):
        g = escena(7009)
        se = colocar(g, P0, 129, Zone.LINEA_DEFENSA)
        E.botar(g, P0, n=1, a="rival", fuente=se)
        r = hist(g, P0, "dano_hecho")
        self.assertEqual((r[0].uid, r[0].token), (se.uid, se.orden_entrada))

    def test_h7_el_combate_sigue_registrando_su_dano(self):
        g = escena(7010)
        se = colocar(g, P0, 129, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(se)
        se.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g.aplicar(Action.atacar([se.uid]))
        g._asignar_dano()
        self.assertEqual(hist(g, P0, "dano_hecho")[0].uid, se.uid)

    def test_h7_aviso_cp091_solo_auditoria_una_vez_por_botar_efectivo(self):
        g = escena(7011)
        colocar(g, P1, 129, Zone.MANO)           # una carta que lee dano_hecho
        E.botar(g, P0, n=2, a="rival")
        av = cp(g, "CP-091")
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos["solo_auditoria"])
        self.assertEqual(av[0].datos["destinatarios"], [])

    def test_h7_sin_carta_que_lea_el_historial_no_hay_aviso(self):
        g = escena(7014)
        E.botar(g, P0, n=2, a="rival")
        self.assertEqual(cantidad(g, P0, "dano_hecho"), 2)
        self.assertEqual(cp(g, "CP-091"), [])

    def test_h7_sin_aviso_si_no_hay_dano_ajeno(self):
        g = escena(7012)
        colocar(g, P1, 129, Zone.MANO)
        E.botar(g, P0, n=2, a="propio")
        E.botar(g, P0, n=0, a="rival")
        self.assertEqual(cp(g, "CP-091"), [])

    def test_h7_las_consultas_no_registran_ni_avisan(self):
        g = escena(7013)
        relleno(g, P0, Zone.LINEA_DEFENSA, 1)
        antes = foto(g)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp(g, "CP-091"), [])


class H7Cartas(unittest.TestCase):
    # -- #089 Abraham --------------------------------------------------
    def _abraham(self, seed):
        g = escena(seed)
        abr = colocar(g, P0, 89, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(abr)
        cartas = relleno(g, P0, Zone.MANO, 2)
        return g, abr, cartas

    def test_c089_botar_al_rival_con_un_efecto_cuenta_como_dano_hecho(self):
        g, abr, cartas = self._abraham(7020)
        E.botar(g, P0, n=2, a="rival")          # en el turno de P0
        antes = len(g.state.jugadores[P0].mano)
        a_fase_final(g)
        responder(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.MANO)          # no se declara
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_c089_botar_tu_propio_castillo_no_cuenta_y_se_declara(self):
        g, abr, cartas = self._abraham(7021)
        E.botar(g, P0, n=2, a="propio")
        a_fase_final(g)
        responder(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)

    def test_c089_solo_el_botar_como_coste_no_cuenta_y_se_declara(self):
        g, abr, cartas = self._abraham(7022)
        pagar_accion(g, P0, Coste(accion="botar", n=2, texto="Bota dos"))
        a_fase_final(g)
        responder(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)

    def test_c089_el_botar_del_rival_no_cuenta_como_dano_tuyo(self):
        g, abr, cartas = self._abraham(7023)
        E.botar(g, P1, n=2, a="rival")           # el rival te hace dano a ti
        a_fase_final(g)
        responder(g, elegir=[cartas[0].uid])
        self.assertIs(cartas[0].zona, Zone.DESTIERRO)

    # -- #129 Los Senalados -------------------------------------------
    def _senalados(self, seed):
        g = escena(seed)
        se = colocar(g, P0, 129, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(se)
        return g, se

    def test_c129_el_dano_directo_de_esta_misma_carta_cuenta(self):
        g, se = self._senalados(7030)
        base_f = g.db.get(se.def_id).fuerza
        E.botar(g, P0, n=2, a="rival", fuente=se)
        a_fase_final(g)
        self.assertEqual(g.fuerza_efectiva(se), base_f + 2)

    def test_c129_el_dano_directo_de_otra_carta_no_cuenta(self):
        g, se = self._senalados(7031)
        otro = relleno(g, P0, Zone.LINEA_DEFENSA, 1)[0]
        base_f = g.db.get(se.def_id).fuerza
        E.botar(g, P0, n=2, a="rival", fuente=otro)
        a_fase_final(g)
        self.assertEqual(g.fuerza_efectiva(se), base_f)

    def test_c129_el_dano_a_tu_propio_castillo_no_cuenta(self):
        g, se = self._senalados(7032)
        base_f = g.db.get(se.def_id).fuerza
        E.botar(g, P0, n=2, a="propio", fuente=se)
        a_fase_final(g)
        self.assertEqual(g.fuerza_efectiva(se), base_f)


# ======================================================================
# H3 - "Barajaste cartas" (#161, CP-091)
# ======================================================================
class H3Barajaste(unittest.TestCase):
    def test_h3_barajalo_al_resolverse_un_talisman_cuenta(self):
        from tests import test_anular as A
        g = A.preparar(2801, P0, "solo_si_hay_respuesta")
        colocar(g, P1, 161, Zone.MANO)           # una carta que lee barajo
        t = A.talisman_a(g, P0, destino_final="barajar_castillo")
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CASTILLO)
        self.assertEqual(cantidad(g, P0, "barajo"), 1)
        self.assertEqual(len(cp(g, "CP-091")), 1)

    def test_h3_un_talisman_que_va_al_cementerio_no_cuenta(self):
        from tests import test_anular as A
        g = A.preparar(2802, P0, "solo_si_hay_respuesta")
        t = A.talisman_a(g, P0, destino_final="cementerio")
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(cantidad(g, P0, "barajo"), 0)

    def test_h3_el_resto_de_mirar_cuenta_si_vuelve_al_castillo(self):
        g = escena(2803)
        colocar(g, P1, 161, Zone.MANO)
        E.aplicar_programa(g, [{"v": "mirar", "params": {
            "n": 3, "zona": "castillo", "de": "propio", "destinos": ["mano"],
            "barajar_resto": True}}], P0)
        responder(g)
        self.assertEqual(cantidad(g, P0, "barajo"), 2)      # 3 miradas - 1
        self.assertEqual(len(cp(g, "CP-091")), 1)

    def test_h3_mirar_sin_resto_no_cuenta(self):
        g = escena(2804)
        colocar(g, P1, 161, Zone.MANO)
        E.aplicar_programa(g, [{"v": "mirar", "params": {
            "n": 1, "zona": "castillo", "de": "propio", "destinos": ["mano"],
            "barajar_resto": True}}], P0)
        responder(g)
        self.assertEqual(cantidad(g, P0, "barajo"), 0)
        self.assertEqual(cp(g, "CP-091"), [])

    def test_h3_mirar_sin_barajar_resto_no_cuenta(self):
        g = escena(2805)
        E.aplicar_programa(g, [{"v": "mirar", "params": {
            "n": 3, "zona": "castillo", "de": "propio", "destinos": ["mano"]}}],
            P0)
        responder(g)
        self.assertEqual(cantidad(g, P0, "barajo"), 0)

    def test_h3_el_resto_de_mostrar_cuenta_las_reveladas_que_vuelven(self):
        g = escena(2806)
        j = g.state.jugadores[P0]
        aliados = relleno(g, P0, Zone.CASTILLO, 2)
        oro = relleno(g, P0, Zone.CASTILLO, 1, CardType.ORO)[0]
        j.castillo.clear()
        j.castillo.extend([aliados[0], aliados[1], oro])
        E.aplicar_programa(g, [{"op": "mostrar", "params": {
            "n": 1, "filtro": "oro", "destino": "mano",
            "barajar_resto": True, "motivo": "prueba"}}], P0)
        responder(g)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(cantidad(g, P0, "barajo"), 2)

    def test_h3_mostrar_sin_resto_no_cuenta(self):
        g = escena(2807)
        j = g.state.jugadores[P0]
        oro = relleno(g, P0, Zone.CASTILLO, 1, CardType.ORO)[0]
        j.castillo.remove(oro)
        j.castillo.appendleft(oro)
        E.aplicar_programa(g, [{"op": "mostrar", "params": {
            "n": 1, "filtro": "oro", "destino": "mano",
            "barajar_resto": True, "motivo": "prueba"}}], P0)
        responder(g)
        self.assertEqual(cantidad(g, P0, "barajo"), 0)

    def test_h3_revolver_el_castillo_sigue_sin_contar(self):
        g = escena(2808)
        g.state.barajar_castillo(P0, g.rng, razon="buscar")
        self.assertEqual(cantidad(g, P0, "barajo"), 0)

    def test_c161_el_barajalo_de_un_talisman_evita_el_botar_de_la_fase_final(self):
        from tests import test_anular as A
        g = A.preparar(2809, P0, "solo_si_hay_respuesta")
        esp = colocar(g, P0, 161, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(esp)
        t = A.talisman_a(g, P0, destino_final="barajar_castillo")
        g.aplicar(Action.jugar(t.uid))
        antes = len(g.state.jugadores[P1].castillo)
        a_fase_final(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes)


# ======================================================================
# H1 - #120 Raguel: un Oro por turno, por cualquier via, y solo en el turno
# propio (CP-092)
# ======================================================================
def raguel(g, jugador=P0):
    r = colocar(g, jugador, 120, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(r)
    return r


def oros_mano(g, jugador, n=2):
    return relleno(g, jugador, Zone.MANO, n, CardType.ORO)


def oro_de_turno(g, oro):
    g.state.tp = TP.PONER_ORO
    g.aplicar(Action.oro(oro.uid))


class H1Raguel(unittest.TestCase):
    def test_h1_oro_de_turno_y_luego_un_oro_por_efecto_no_entra(self):
        g = escena(1001)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        oro_de_turno(g, o1)
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "entrada_oro_vetada")), 1)

    def test_h1_un_oro_por_efecto_y_luego_el_oro_de_turno_no_entra(self):
        g = escena(1002)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        g.state.tp = TP.PONER_ORO
        self.assertNotIn(Action.oro(o2.uid), g.acciones_legales(P0))
        zonas = foto(g)[0]
        with self.assertRaises(GameError):
            g.aplicar(Action.oro(o2.uid))
        self.assertEqual(foto(g)[0], zonas)          # nada se movio
        self.assertIs(o2.zona, Zone.MANO)
        self.assertEqual(cp(g, "CP-092"), [])       # un rechazo no avisa

    def test_h1_sin_raguel_dos_oros_por_efecto_entran(self):
        g = escena(1003)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(g, "entrada_oro_vetada"), [])

    def test_h1_el_primer_oro_por_efecto_entra_y_el_segundo_no(self):
        g = escena(1004)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.MANO)

    def test_h1_fuera_del_turno_propio_ningun_oro_entra(self):
        g = escena(1005)
        raguel(g)
        (o_rival,) = oros_mano(g, P1, 1)
        E.poner_en_juego(g, P1, carta=o_rival.uid, desde="mano")
        self.assertIs(o_rival.zona, Zone.MANO)

    def test_h1_sin_raguel_el_rival_si_puede_poner_un_oro_en_turno_ajeno(self):
        g = escena(1006)
        (o_rival,) = oros_mano(g, P1, 1)
        E.poner_en_juego(g, P1, carta=o_rival.uid, desde="mano")
        self.assertIs(o_rival.zona, Zone.RESERVA_ORO)

    def test_h1_en_su_propio_turno_el_rival_tambien_tiene_un_oro(self):
        g = escena(1007)
        raguel(g)                                  # Raguel es de P0
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        o1, o2 = oros_mano(g, P1)
        E.poner_en_juego(g, P1, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P1, carta=o2.uid, desde="mano")
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.MANO)

    def test_h1_cuentan_las_entradas_anteriores_a_raguel(self):
        g = escena(1008)
        o1, o2 = oros_mano(g, P0)
        oro_de_turno(g, o1)
        raguel(g)
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.MANO)

    def test_h1_el_limite_se_renueva_cada_turno(self):
        g = escena(1009)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        g._avanzar_turno()
        g._avanzar_turno()
        self.assertEqual(g.state.turno_de, P0)
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_h1_poner_en_oro_pagado_tambien_esta_sujeto(self):
        g = escena(1010)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        oro_de_turno(g, o1)
        E.poner_en_oro_pagado(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.MANO)

    def test_h1_buscar_un_oro_hacia_el_oro_pagado_esta_sujeto(self):
        g = escena(1011)
        raguel(g)
        (o1,) = oros_mano(g, P0, 1)
        oro_de_turno(g, o1)
        oro = relleno(g, P0, Zone.CASTILLO, 1, CardType.ORO)[0]
        E.buscar_castillo(g, P0, n=1, destino="oro_pagado", filtro="oro",
                          seleccion=(oro.uid,))
        self.assertIs(oro.zona, Zone.CASTILLO)

    def test_h1_buscar_un_oro_hacia_el_oro_pagado_entra_si_no_hay_otro(self):
        g = escena(1012)
        raguel(g)
        oro = relleno(g, P0, Zone.CASTILLO, 1, CardType.ORO)[0]
        E.buscar_castillo(g, P0, n=1, destino="oro_pagado", filtro="oro",
                          seleccion=(oro.uid,))
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_h1_un_talisman_que_se_convertiria_en_oro_no_se_convierte(self):
        from tests import test_anular as A
        from tests.test_convertir_al_resolver import A_ORO_PAGADO, talisman
        g = A.preparar(1014, P0, "solo_si_hay_respuesta")
        raguel(g)
        g.state.registrar_historial(P0, "entrada", tipo_carta="oro")
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "entrada_oro_vetada")), 1)

    def test_h1_un_talisman_que_se_convierte_en_oro_entra_si_cabe(self):
        from tests import test_anular as A
        from tests.test_convertir_al_resolver import A_ORO_PAGADO, talisman
        g = A.preparar(1015, P0, "solo_si_hay_respuesta")
        raguel(g)
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)

    def test_h1_raguel_sin_habilidad_no_limita(self):
        g = escena(1016)
        r = raguel(g)
        g.state.agregar_efecto_temporal(r, EFECTO_SILENCIO, fuente=None)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_h1_raguel_fuera_del_juego_no_limita(self):
        g = escena(1017)
        r = raguel(g)
        g.state.mover(r, Zone.CEMENTERIO, razon="prueba")
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        self.assertIs(o2.zona, Zone.RESERVA_ORO)

    def test_h1_la_consulta_del_veto_es_pura(self):
        g = escena(1018)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        oro_de_turno(g, o1)
        antes = foto(g)
        self.assertIsNotNone(g.veto_entrada_oro(P0))
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)
        self.assertEqual(cp(g, "CP-092"), [])

    def test_h1_aviso_cp092_solo_auditoria_al_vetar_un_efecto(self):
        g = escena(1020)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        oro_de_turno(g, o1)
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        av = cp(g, "CP-092")
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos["solo_auditoria"])
        self.assertEqual(av[0].datos["destinatarios"], [])

    def test_h1_sin_aviso_si_el_criterio_no_cambia_el_resultado(self):
        g = escena(1021)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        self.assertEqual(cp(g, "CP-092"), [])

    def test_h1_el_rechazo_de_la_accion_no_deja_rastro(self):
        g = escena(1022)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        g.state.tp = TP.PONER_ORO
        n_log = len(g.state.log.events)
        with self.assertRaises(GameError):
            g._poner_oro(P0, o2.uid)
        self.assertEqual(len(g.state.log.events), n_log)

    def _fixture_oro_activable(self, g):
        d = definicion_libre(g, CardType.ORO)
        fx = poner_def(g, P0, d, Zone.MANO)
        g.habilidades[d.id] = {"activadas": [{
            "clave": "fixture:poner_oro", "zona": "mano",
            "momentos": ["vigilia_propia"],
            "programa": [{"v": "poner_en_juego", "params": {
                "carta": "fuente", "desde": "mano"}}]}]}
        g.state.tp = TP.VIGILIA_LIBRE
        return fx

    def _activaciones(self, g, fx):
        return [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fx.uid]

    def test_h1_umbral_activada_que_solo_pone_un_oro_vetado_no_se_ofrece(self):
        g = escena(1023)
        raguel(g)
        g.state.registrar_historial(P0, "entrada", tipo_carta="oro")
        fx = self._fixture_oro_activable(g)
        self.assertEqual(self._activaciones(g, fx), [])

    def test_h1_umbral_la_misma_activada_se_ofrece_si_el_oro_cabe(self):
        g = escena(1024)
        raguel(g)
        fx = self._fixture_oro_activable(g)
        self.assertTrue(self._activaciones(g, fx))

    # -- #120 por cartas ------------------------------------------------
    def test_c120_entrada_del_catalogo_completa(self):
        e = entrada_de(120)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(
            sorted(r["prohibe"] for r in e["restricciones"]),
            ["limite_oros_por_turno", "poner_oro_fuera_de_turno"])
        self.assertEqual(len(e["modificadores_coste"]), 1)
        self.assertEqual([p["evento"] for p in e["programa"]], ["etb"])

    def test_c120_los_jugadores_solo_pueden_poner_un_oro_en_juego_en_su_turno(self):
        g = escena(1030)
        raguel(g)
        o1, o2 = oros_mano(g, P0)
        (o_rival,) = oros_mano(g, P1, 1)
        E.poner_en_juego(g, P0, carta=o1.uid, desde="mano")
        E.poner_en_juego(g, P0, carta=o2.uid, desde="mano")
        E.poner_en_juego(g, P1, carta=o_rival.uid, desde="mano")
        self.assertIs(o1.zona, Zone.RESERVA_ORO)
        self.assertIs(o2.zona, Zone.MANO)
        self.assertIs(o_rival.zona, Zone.MANO)


# ======================================================================
# S1 - Satanas #009/#027: la ranura del Aliado es obligatoria si hay candidata
# ======================================================================
class S1Satanas(unittest.TestCase):
    def _montar(self, num, seed, aliados=2):
        from test_ecl027 import aliado_fuerza
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 14)
        sat = colocar(g, P0, num, Zone.LINEA_DEFENSA)
        al = [aliado_fuerza(g, 4 - i, Zone.CEMENTERIO) for i in range(aliados)]
        acc = [a for a in g.acciones_legales(P0)
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == sat.uid
               and a.objetivo == 0]
        return g, sat, al, acc

    def _no_se_puede_declarar_vacia(self, num, seed):
        g, sat, al, acc = self._montar(num, seed, 2)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 1))
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(foto(g), antes)
        self.assertTrue(all(a.zona is Zone.CEMENTERIO for a in al))

    def test_c009_con_aliados_en_el_cementerio_no_se_puede_declarar_la_ranura_vacia(self):
        self._no_se_puede_declarar_vacia(9, 2901)

    def test_c027_con_aliados_en_el_cementerio_no_se_puede_declarar_la_ranura_vacia(self):
        self._no_se_puede_declarar_vacia(27, 2902)

    def test_c009_con_un_unico_aliado_se_declara_solo_y_se_sube(self):
        g, sat, al, acc = self._montar(9, 2903, 1)
        g.aplicar(acc[0])
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertIs(al[0].zona, Zone.MANO)

    def test_c027_con_un_unico_aliado_se_declara_solo_y_se_sube(self):
        g, sat, al, acc = self._montar(27, 2904, 1)
        g.aplicar(acc[0])
        while g.elecciones:
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertIs(al[0].zona, Zone.MANO)


# ======================================================================
# S2 - #259 Golpe Solar: el modo Cementerio solo se ofrece con candidata
# ======================================================================
class S2GolpeSolar(unittest.TestCase):
    def _escena(self, seed, oro, rellenos=2, aliado_cem=None, rivales=()):
        g = partida(seed)
        relleno(g, P0, Zone.CASTILLO, 12)
        castillo_rival(g, 12)
        gs = colocar(g, P0, 259, Zone.MANO)
        relleno(g, P0, Zone.MANO, rellenos, CardType.ARMA)
        ac = (poner_def(g, P0, def_aliado(base(), coste=aliado_cem),
                        Zone.CEMENTERIO) if aliado_cem is not None else None)
        for c in rivales:
            poner_def(g, P1, def_aliado(base(), coste=c), Zone.LINEA_DEFENSA)
        for _ in range(oro):
            g.state.oro_de_prueba(P0)
        return g, gs, ac

    @staticmethod
    def _modos(g):
        for e in g.elecciones:
            if e.clave.startswith("talisman_modo"):
                return tuple(e.opciones)
        return None

    def test_c259_sin_aliado_en_el_cementerio_solo_se_ofrece_el_modo_mano(self):
        g, gs, ac = self._escena(2501, oro=1)
        g.aplicar(Action.jugar(gs.uid))
        self.assertIsNone(self._modos(g))          # un unico modo: no se pregunta
        self.assertNotIn("talisman_modo", " ".join(e.clave for e in g.elecciones))

    def test_c259_aliado_que_no_cumple_la_cota_no_habilita_el_modo_cementerio(self):
        # Coste 3 con 1 Oro disponible y sin cartas que descartar: la cota
        # del Paso A es 0 y el Aliado no es jugable.
        g, gs, ac = self._escena(2502, oro=1, rellenos=0, aliado_cem=3)
        g.aplicar(Action.jugar(gs.uid))
        self.assertIsNone(self._modos(g))

    def test_c259_con_candidata_se_ofrecen_los_dos_modos(self):
        g, gs, ac = self._escena(2503, oro=2, rellenos=2, aliado_cem=3)
        g.aplicar(Action.jugar(gs.uid))
        self.assertEqual(self._modos(g), ("mano", "cementerio"))

    def test_c259_con_candidata_el_objetivo_del_modo_cementerio_es_obligatorio(self):
        g, gs, ac = self._escena(2504, oro=2, rellenos=2, aliado_cem=3)
        otro = poner_def(g, P0, def_aliado(base(), coste=1), Zone.CEMENTERIO)
        g.aplicar(Action.jugar(gs.uid))
        g.aplicar(Action.elegir_opcion("cementerio"))
        e = next(x for x in g.elecciones
                 if x.clave.startswith("talisman_objetivo")
                 and "aliado_cementerio" in x.clave)
        self.assertGreaterEqual(e.minimo, 1)
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(foto(g), antes)

    def test_c259_la_consulta_de_jugadas_sigue_siendo_pura(self):
        g, gs, ac = self._escena(2505, oro=2, rellenos=2, aliado_cem=3)
        antes = foto(g)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)


if __name__ == "__main__":
    unittest.main()
