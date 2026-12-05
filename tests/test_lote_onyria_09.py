"""Lote 09 de Onyria (F1): 8 disenos simples.

* 3140 / 3239 Abd-El-Kerim
* 3263 Felipe Augusto
* 3380 Pistola de dos Canones
* 3041 Mr. Hyde
* 3070 Catalepsia
* 3093 / 3192 Lurulu
* 3096 / 3195 Mr. Smee
* 3104 / 3203 Melmoth el Errabundo

Felipe Augusto, Lurulu y Melmoth quedan parciales: el portador restringido,
el control bajo el oponente al jugar y la reduccion de coste desterrando un
Aliado en juego no estan soportados por las primitivas actuales.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.efectos import botar as botar_efecto  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    eventos_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3052    # Aliado 2/2 sin programa (inerte de relleno)
ALIADO_C1 = 3261  # Aliado 1/3 inerte
CABALLERO = 3124  # Mycroft Holmes, Aliado Caballero


def _activo(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _equipada(g, jugador, numero_arma, portador=None):
    if portador is None:
        portador = colocar_onyria(g, jugador, ALIADO, Zone.LINEA_DEFENSA)
    arma = colocar_onyria(g, jugador, numero_arma, Zone.LINEA_DEFENSA)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    return portador, arma


class LoteOnyria09(unittest.TestCase):
    def assert_entrada(self, numero, *, completo_carta):
        d = def_de_onyria(numero)
        e = entrada_de_onyria(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        if any(e.get(k) for k in (
                "programa", "activadas", "continuas", "restricciones",
                "resolucion_talisman", "coste_propio", "modificadores_coste",
                "limites")):
            self.assertIn(d.id, partida_onyria().habilidades)
        return e

    # ----------------------------------------------------------- 3140/3239
    def _probar_abd_el_kerim(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertTrue(e["continuas"])
        self.assertTrue(e["programa"])

        g = partida_onyria(1)
        abd = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        self.assertTrue(C.obliga_atacar(g, abd))
        self.assertTrue(C.obliga_atacar(g, rival))
        _activo(g, P0)
        g._registrar_y_disparar_etb(abd)
        responder_onyria(g, elegir=[otro.uid])
        self.assertFalse(g.state.puede_salir_del_juego(abd))
        self.assertFalse(g.state.puede_salir_del_juego(otro))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(g.state.puede_salir_del_juego(abd))
        self.assertTrue(g.state.puede_salir_del_juego(otro))

    def test_c3140_debe_atacar_y_no_sale_hasta_proximo_turno(self):
        self._probar_abd_el_kerim(3140)

    def test_c3140_no_sale_hasta_proximo_turno(self):
        g = partida_onyria(1)
        abd = colocar_onyria(g, P0, 3140, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g._registrar_y_disparar_etb(abd)
        responder_onyria(g, elegir=[otro.uid])
        self.assertFalse(g.state.puede_salir_del_juego(abd))
        self.assertFalse(g.state.puede_salir_del_juego(otro))

    def test_c3239_debe_atacar_y_no_sale_hasta_proximo_turno(self):
        self._probar_abd_el_kerim(3239)

    def test_c3239_no_sale_hasta_proximo_turno(self):
        g = partida_onyria(1)
        abd = colocar_onyria(g, P0, 3239, Zone.LINEA_DEFENSA)
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g._registrar_y_disparar_etb(abd)
        responder_onyria(g, elegir=[otro.uid])
        self.assertFalse(g.state.puede_salir_del_juego(abd))
        self.assertFalse(g.state.puede_salir_del_juego(otro))

    # ------------------------------------------------------------- 3263
    def test_c3263_juega_arma_del_cementerio_en_caballero(self):
        e = self.assert_entrada(3263, completo_carta=True)
        self.assertIn("portador", e["pendiente"].lower())
        g = partida_onyria(1)
        felipe = colocar_onyria(g, P0, 3263, Zone.MANO)
        caballero = colocar_onyria(g, P0, CABALLERO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(CABALLERO))
        otro = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        arma = colocar_onyria(g, P0, 3380, Zone.CEMENTERIO)
        _activo(g, P0)
        jugar_onyria(g, felipe)
        eleccion_portador = g.elecciones[0]
        self.assertIn(caballero.uid, eleccion_portador.candidatos)
        self.assertNotIn(otro.uid, eleccion_portador.candidatos)
        g.aplicar(Action.elegir_cartas((caballero.uid,)))
        self.assertIs(arma.controller, P0)
        self.assertIn(arma.uid, caballero.armas)
        self.assertNotIn(arma.uid, otro.armas)

    # ------------------------------------------------------------- 3380
    def test_c3380_portador_gana_dos(self):
        self.assert_entrada(3380, completo_carta=True)
        g = partida_onyria(1)
        portador, arma = _equipada(g, P0, 3380)
        self.assertEqual(g.fuerza_efectiva(portador),
                         def_de_onyria(ALIADO).fuerza + 2)

    def test_c3380_dano_combate_baraja_coste_dos(self):
        g = partida_onyria(1)
        portador, arma = _equipada(g, P0, 3380)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g.disparar_evento_lote("dano_combate", g._con_armas([portador]))
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c3380_botada_por_dano_es_escudo(self):
        g = partida_onyria(1)
        arma = colocar_onyria(g, P0, 3380, Zone.CASTILLO)
        segunda = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        # ``colocar_onyria`` inserta con append: la Pistola quedo en el tope
        # (indice 0 del deque) y la segunda carta por debajo.
        self.assertIs(list(g.state.jugadores[P0].castillo)[0], arma)
        g.state.botar_castillo(P0, 2, es_dano=True)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertIs(segunda.zona, Zone.CASTILLO)
        self.assertTrue(eventos_onyria(g, "escudo_dano"))

    def test_c3380_barajarla_de_la_mano_para_robar(self):
        g = partida_onyria(1)
        arma = colocar_onyria(g, P0, 3380, Zone.MANO)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, arma, 0)
        self.assertTrue(any(e.tipo == "coste_accion" for e in
                            g.state.log.events))
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------- 3041
    def test_c3041_entradas_ganan_fuerza_hasta_tres(self):
        e = self.assert_entrada(3041, completo_carta=True)
        g = partida_onyria(1)
        hyde = colocar_onyria(g, P0, 3041, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        base = g.fuerza_efectiva(hyde)
        g._registrar_y_disparar_etb(hyde)
        responder_onyria(g)
        self.assertEqual(g.fuerza_efectiva(hyde), base + 1)
        for _ in range(3):
            aliado = colocar_onyria(g, P0, ALIADO, Zone.MANO)
            jugar_onyria(g, aliado)
            responder_onyria(g)
        # Solo tres disparos por turno, incluido el de su propia entrada.
        self.assertEqual(g.fuerza_efectiva(hyde), base + 3)

    def test_c3041_descartado_por_bestia_se_juega_sin_coste(self):
        from myl.engine import efectos as E
        g = partida_onyria(1)
        hyde = colocar_onyria(g, P0, 3041, Zone.MANO)
        bestia = colocar_onyria(g, P0, 3001, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        E.descartar(g, P0, n=1, solo_carta=hyde.uid, fuente=bestia)
        responder_onyria(g)
        self.assertIs(hyde.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(hyde.controller, P0)

    # ------------------------------------------------------------- 3070
    def test_c3070_no_se_juega_con_dos_o_menos_oros(self):
        self.assert_entrada(3070, completo_carta=True)
        g = partida_onyria(1)
        catalepsia = colocar_onyria(g, P0, 3070, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        _activo(g, P0)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(catalepsia.uid))

    def test_c3070_busca_dos_oros_sin_habilidad_y_roba(self):
        e = self.assert_entrada(3070, completo_carta=True)
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["v"], "buscar")
        self.assertEqual(paso["params"]["filtro"], "oro_sin_habilidad")
        g = partida_onyria(1)
        catalepsia = colocar_onyria(g, P0, 3070, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        for _ in range(5):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        jugar_onyria(g, catalepsia)
        responder_onyria(g)
        # El pool de Onyria no tiene Oros impresos sin habilidad: la busqueda
        # no encuentra candidatas y solo se Roba una carta.
        self.assertIs(catalepsia.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ----------------------------------------------------------- 3093/3192
    def _probar_lurulu(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        g = partida_onyria(1)
        lurulu = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        ajeno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g.disparar_evento_lote("fase_final", [lurulu])
        responder_onyria(g, elegir=[propio.uid])
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(ajeno.zona, Zone.LINEA_DEFENSA)

        g = partida_onyria(1)
        lurulu = colocar_onyria(g, P0, numero, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, lurulu, 0)
        self.assertIs(lurulu.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3093_fase_final_destruye_y_descarte_para_robar(self):
        self._probar_lurulu(3093)

    def test_c3192_fase_final_destruye_y_descarte_para_robar(self):
        self._probar_lurulu(3192)

    def _lurulu_botada_por_dano(self, numero):
        g = partida_onyria(1)
        p = g.state.jugadores[P0]
        p.castillo.clear()
        lurulu = colocar_onyria(g, P0, numero, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        descarte = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g, P0)
        botar_efecto(g, P0, n=1, a="propio")
        responder_onyria(g, aceptar=True)
        responder_onyria(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(lurulu.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(lurulu.controller, P1)

    def test_c3093_botada_por_dano_se_juega_bajo_control_rival(self):
        self._lurulu_botada_por_dano(3093)

    def test_c3192_botada_por_dano_se_juega_bajo_control_rival(self):
        self._lurulu_botada_por_dano(3192)

    def test_c3093_descartarlo_para_robar(self):
        g = partida_onyria(1)
        lurulu = colocar_onyria(g, P0, 3093, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, lurulu, 0)
        self.assertIs(lurulu.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3192_descartarlo_para_robar(self):
        g = partida_onyria(1)
        lurulu = colocar_onyria(g, P0, 3192, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        activar_onyria(g, lurulu, 0)
        self.assertIs(lurulu.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ----------------------------------------------------------- 3096/3195
    def _probar_smee(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        g = partida_onyria(1)
        smee = colocar_onyria(g, P0, numero, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        cem = [colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
               for _ in range(2)]
        _activo(g, P0)
        jugar_onyria(g, smee)
        responder_onyria(g)
        # Smee + dos Aliados = 3 cartas botadas.
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)
        self.assertIs(cem[0].zona, Zone.DESTIERRO)
        self.assertIs(cem[1].zona, Zone.DESTIERRO)

    def test_c3096_etb_bota_y_destierra(self):
        self._probar_smee(3096)

    def test_c3195_etb_bota_y_destierra(self):
        self._probar_smee(3195)

    def test_c3195_ataque_hace_perder_habilidad_coste_dos(self):
        g = partida_onyria(1)
        smee = colocar_onyria(g, P0, 3195, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g.disparar_evento_lote("ataque", [smee])
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c3096_ataque_hace_perder_habilidad_coste_dos(self):
        g = partida_onyria(1)
        smee = colocar_onyria(g, P0, 3096, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        g.disparar_evento_lote("ataque", [smee])
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertTrue(C.silenciada(g, objetivo))

    # ----------------------------------------------------------- 3104/3203
    def _probar_melmoth(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertIn("reduccion_por_desterrar", e["pendiente"])
        g = partida_onyria(1)
        melmoth = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        desterrada = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        _activo(g, P0)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, melmoth, 0, aliado.uid)
        self.assertIs(desterrada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertTrue(keywords_efectivas(aliado) & KW_IMBLOQUEABLE)
        indices = {a.objetivo for a in g.acciones_legales(P0)
                   if a.uid == melmoth.uid and a.tipo.name == "ACTIVAR_HABILIDAD"}
        self.assertNotIn(0, indices)

    def _probar_melmoth_reduccion(self, numero):
        g = partida_onyria(1)
        melmoth = colocar_onyria(g, P0, numero, Zone.MANO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        _activo(g, P0)
        jugar_onyria(g, melmoth)
        responder_onyria(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.DESTIERRO)
        self.assertIs(melmoth.zona, Zone.LINEA_DEFENSA)

    def test_c3104_fuerza_e_imbloqueable_por_el_turno(self):
        self._probar_melmoth(3104)

    def test_c3203_fuerza_e_imbloqueable_por_el_turno(self):
        self._probar_melmoth(3203)

    def test_c3104_reduce_desterrando_un_aliado_en_juego(self):
        self._probar_melmoth_reduccion(3104)

    def test_c3203_reduce_desterrando_un_aliado_en_juego(self):
        self._probar_melmoth_reduccion(3203)


if __name__ == "__main__":
    unittest.main()
