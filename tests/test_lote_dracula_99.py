"""Lote 99 de la edicion Dracula: #1066 QUINCERY MORRIS.

Clausulas:
1. Indestructible (palabra clave impresa).
2. Puedes jugarlo al comienzo del bloqueo.
3. No puedes controlar mas copias de este Aliado.
4. Cuando entra en juego, genera un Oro para jugar o utilizar habilidades de
   Aliados por el turno, Roba una carta y Descarta una carta.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.game import _declaraciones_restricciones  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
QUINCERY = 1066
ALIADO = 1152
ALIADO_1 = 1039
ARMA = 1123


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def declarar_ataque(g, atacante, defensor_es=P0):
    g.state.turno_de = g.state.activo = 1 - defensor_es
    g.state.inactivo = defensor_es
    g.state.tp = TP.DECLARAR_ATAQUE
    atacante.turno_entrada_juego = 0
    g._declarar_ataque([atacante.uid])
    g.auto_avanzar()


def fixture_activada(g, jugador, numero, zona, coste, pasos):
    d = def_de_dracula(numero)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "t:act", "texto": "prueba", "coste": coste,
        "programa": pasos,
    }]}
    inst = colocar_dracula(g, jugador, numero, zona)
    g.registrar_habilidades_de(inst)
    return inst


def montar(seed):
    g = partida_dracula(seed)
    quincery = colocar_dracula(g, P0, QUINCERY, Zone.MANO)
    g.registrar_habilidades_de(quincery)
    return g, quincery


class QuinceryMorris1066(PlantillaDracula):
    def test_c1066_entrada_del_catalogo(self):
        e = self.assert_entrada(QUINCERY, completo_carta=True)
        self.assertTrue(def_de_dracula(QUINCERY).texto_flags
                        & KW_INDESTRUCTIBLE)
        self.assertEqual(e["momentos_jugar"], ["bloqueo_defensor"])
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        generar, robar, descartar = etb["pasos"]
        self.assertEqual(generar["v"], "generar_oro")
        self.assertEqual(generar["params"]["n"], 1)
        self.assertEqual(generar["params"]["restriccion"],
                         {"accion": "jugar_o_activar", "tipos": ["Aliados"]})
        self.assertEqual(robar["v"], "robar")
        self.assertEqual(robar["params"]["n"], 1)
        self.assertEqual(descartar["v"], "descartar")
        self.assertEqual(descartar["params"]["n"], 1)

    def test_c1066_es_indestructible(self):
        g = partida_dracula(1066001)
        quincery = colocar_dracula(g, P0, QUINCERY, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(quincery)
        self.assertTrue(C.keywords_con_auras(g, quincery)
                        & KW_INDESTRUCTIBLE)

    def test_c1066_se_juega_al_comienzo_del_bloqueo(self):
        g = partida_dracula(1066002)
        atacante = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        quincery = colocar_dracula(g, P0, QUINCERY, Zone.MANO)
        g.registrar_habilidades_de(quincery)
        g.state.oro_de_prueba(P0)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        declarar_ataque(g, atacante)
        self.assertEqual(g.state.ventana_fase, "bloqueo")
        self.assertEqual(g.state.ventana_fase_jugador, P0)
        ofertas = [a for a in g.acciones_legales(P0)
                   if a.uid == quincery.uid]
        self.assertTrue(ofertas)
        g.aplicar(ofertas[0])
        responder_dracula(g)
        self.assertIs(quincery.zona, Zone.LINEA_DEFENSA)

    def test_c1066_fuera_de_la_ventana_no_se_ofrece(self):
        g = partida_dracula(1066003)
        atacante = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        quincery = colocar_dracula(g, P0, QUINCERY, Zone.MANO)
        g.registrar_habilidades_de(quincery)
        g.state.oro_de_prueba(P0)
        relleno_dracula(g, P0, Zone.CASTILLO, 6)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        declarar_ataque(g, atacante)
        g.state.ventana_fase = None
        g.state.tp = TP.DECLARAR_BLOQUEO
        self.assertFalse([a for a in g.acciones_legales(P0)
                          if a.uid == quincery.uid])

    def test_c1066_no_puedes_controlar_mas_copias(self):
        g = partida_dracula(1066004)
        colocar_dracula(g, P0, QUINCERY, Zone.LINEA_DEFENSA)
        otra = colocar_dracula(g, P0, QUINCERY, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(g.puede_entrar_en_juego(otra, P0, via="jugar")[0])
        self.assertNotIn(Action.jugar(otra.uid), g.acciones_legales(P0))

    def test_c1066_etb_genera_oro_roba_y_descarta(self):
        g, quincery = montar(1066005)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        spare = poner(g, P0, ALIADO_1, Zone.MANO)
        jugar_dracula(g, quincery)
        creditos = g.state.jugadores[P0].creditos_oro_virtual
        self.assertEqual(
            [(c.restriccion.accion, c.restriccion.tipos) for c in creditos],
            [("jugar_o_activar", ("Aliados",))])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        responder_dracula(g, elegir=[spare.uid])
        self.assertIs(spare.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1066_etb_con_mano_vacia_tras_robar(self):
        g, quincery = montar(1066006)
        relleno_dracula(g, P0, Zone.CASTILLO, 2)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].mano, [])

    def test_c1066_el_oro_paga_jugar_un_aliado(self):
        g, quincery = montar(1066007)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        aliado = colocar_dracula(g, P0, ALIADO_1, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(aliado.uid))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].creditos_oro_virtual, [])

    def test_c1066_el_oro_paga_activar_un_aliado(self):
        g, quincery = montar(1066008)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        aliado = fixture_activada(
            g, P0, ALIADO, Zone.LINEA_DEFENSA,
            {"tipo": "oro", "n": 1},
            [{"v": "robar", "params": {"n": 1}}])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        mano = len(g.state.jugadores[P0].mano)
        self.assertEqual(len(activaciones_dracula(g, aliado)), 1)
        activar_dracula(g, aliado)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)
        self.assertEqual(g.state.jugadores[P0].creditos_oro_virtual, [])

    def test_c1066_el_oro_no_paga_activar_un_arma(self):
        g, quincery = montar(1066009)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        arma = fixture_activada(
            g, P0, ARMA, Zone.LINEA_APOYO,
            {"tipo": "oro", "n": 1},
            [{"v": "robar", "params": {"n": 1}}])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(activaciones_dracula(g, arma), [])

    def test_c1066_la_activacion_del_arma_si_se_ofrece_con_oro_fisico(self):
        g, quincery = montar(1066010)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        arma = fixture_activada(
            g, P0, ARMA, Zone.LINEA_APOYO,
            {"tipo": "oro", "n": 1},
            [{"v": "robar", "params": {"n": 1}}])
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(len(activaciones_dracula(g, arma)), 1)

    def test_c1066_indestructible_funcional(self):
        g = partida_dracula(1066011)
        quincery = colocar_dracula(g, P0, QUINCERY, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(quincery)
        self.assertEqual(E.destruir(g, P1, carta=quincery.uid), [])
        self.assertIs(quincery.zona, Zone.LINEA_DEFENSA)
        E.perder_habilidad(g, P1, carta=quincery.uid)
        self.assertEqual(E.destruir(g, P1, carta=quincery.uid),
                         [quincery.uid])
        self.assertIs(quincery.zona, Zone.CEMENTERIO)

    def test_c1066_etb_sin_carta_que_descartar(self):
        g, quincery = montar(1066012)
        fixture = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        d = def_de_dracula(ALIADO)
        g.restricciones_declaradas[d.id] = _declaraciones_restricciones({
            "restricciones": [{
                "clave": "t:no_robar", "texto": "no robar",
                "objetivo": "jugador", "prohibe": "poner_en_mano",
                "alcance": "controlador", "condiciones": [],
            }]})
        relleno_dracula(g, P0, Zone.CASTILLO, 5)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertIs(quincery.zona, Zone.LINEA_DEFENSA)
        self.assertIn("descarte_sin_cartas",
                      [e.tipo for e in g.st.log.events])

    def test_c1066_el_oro_es_uno_y_dura_el_turno(self):
        g, quincery = montar(1066013)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        creditos = g.state.jugadores[P0].creditos_oro_virtual
        self.assertEqual(len(creditos), 1)
        credito = creditos[0]
        self.assertEqual(credito.cantidad, 1)
        self.assertEqual(credito.duracion, "fin_turno")
        self.assertEqual(credito.restriccion.accion, "jugar_o_activar")
        self.assertEqual(credito.restriccion.tipos, ("Aliados",))
        g.state.limpiar_oro_virtual()
        self.assertEqual(g.state.jugadores[P0].creditos_oro_virtual, [])

    def test_c1066_el_descarte_es_obligatorio(self):
        g, quincery = montar(1066014)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        poner(g, P0, ALIADO_1, Zone.MANO)
        poner(g, P0, ALIADO_1, Zone.MANO)
        jugar_dracula(g, quincery)
        (eleccion,) = [e for e in g.elecciones
                       if e.parametro == "seleccion"]
        self.assertEqual((eleccion.minimo, eleccion.maximo), (1, 1))
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas(()))
        responder_dracula(g)

    def test_c1066_el_oro_no_paga_jugar_un_arma(self):
        g, quincery = montar(1066015)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        portador = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P0, 1080, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        with self.assertRaises(Exception):
            g.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertIs(arma.zona, Zone.MANO)
        self.assertFalse(g.estado_pago_oro(
            P0, 1, "Armas", accion_oro="jugar_carta")[0])

    def test_c1066_el_credito_no_lo_usa_el_rival(self):
        g, quincery = montar(1066016)
        relleno_dracula(g, P0, Zone.CASTILLO, 10)
        jugar_dracula(g, quincery)
        responder_dracula(g)
        self.assertFalse(g.estado_pago_oro(
            P1, 1, "Aliados", accion_oro="activar")[0])

    def test_c1066_se_ofrece_en_vigilia(self):
        g, quincery = montar(1066017)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertIn(Action.jugar(quincery.uid), g.acciones_legales(P0))


if __name__ == "__main__":
    unittest.main()
