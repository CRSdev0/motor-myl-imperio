"""Lote 93 de la edicion Dracula: #1081 DIABOLISTA DE EBANO.

Clausulas:
1. Puedes jugarla en Guerra de Talismanes o en la Fase Final oponente.
2. El portador gana 2 de Fuerza e Indesterrable.
3. Cuando entra en juego, tu oponente elige un Aliado que controla para que
   pierda su habilidad y sea Destruido.
4. Si es el turno oponente, ademas el oponente Bota cuatro cartas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import ActionType, GameError  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
DIABOLISTA = 1081
ALIADO_2 = 1152
ALIADO_1 = 1050
INDESTRUCTIBLE = 1066


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def resolver_orden_de_disparadas(g):
    """Completa la eleccion de orden de las dos ETB del mismo controlador."""
    if g.elecciones and g.elecciones[0].tipo.value == "orden":
        e = g.elecciones[0]
        for token in [c for c in e.candidatos
                      if c not in e.eleccion_uids]:
            g.aplicar(Action.elegir_orden(token))


def montar(seed):
    g = partida_dracula(seed)
    arma = colocar_dracula(g, P0, DIABOLISTA, Zone.MANO)
    g.registrar_habilidades_de(arma)
    return g, arma


class DiabolistaDeEbano1081(PlantillaDracula):
    def test_c1081_entrada_del_catalogo(self):
        e = self.assert_entrada(DIABOLISTA, completo_carta=True)
        self.assertEqual(e["momentos_jugar"],
                         ["guerra", "fase_final_oponente"])
        etb_objetivo, etb_botar = e["programa"]
        self.assertEqual(etb_objetivo["evento"], "etb")
        self.assertEqual(etb_objetivo["clave"],
                         "etb:diabolista_oponente_elige_aliado")
        (ranura,) = etb_objetivo["objetivos_declaracion"]
        self.assertEqual(ranura["clave"], "aliado")
        self.assertEqual(ranura["clase"], "carta")
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["quien_elige"], "rival")
        self.assertEqual(ranura["filtro"], "aliado")
        self.assertEqual((ranura["n"], ranura["minimo"]), (1, 1))
        pasos = etb_objetivo["pasos"]
        self.assertEqual([p.get("v") for p in pasos],
                         ["perder_habilidad", "destruir"])
        self.assertEqual(pasos[0]["params"]["carta"], {"ref": "aliado"})
        self.assertEqual(pasos[1]["params"]["carta"], {"ref": "aliado"})
        self.assertEqual(etb_botar["evento"], "etb")
        self.assertEqual(etb_botar["clave"],
                         "etb:diabolista_turno_oponente_bota_cuatro")
        (cond,) = etb_botar["pasos"]
        self.assertEqual(cond["op"], "si")
        self.assertEqual(cond["condicion"], {"tipo": "turno_propio"})
        (botar,) = cond["si_no"]
        self.assertEqual(botar["v"], "botar")
        self.assertEqual(botar["params"], {"n": 4, "a": "rival"})
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(
            [(f["tipo"], f.get("valor"), f.get("keyword"))
             for f in cont["efectos"]],
            [("fuerza", 2, None), ("keyword", None, "indesterrable")])

    def test_c1081_portador_gana_dos_de_fuerza_e_indesterrable(self):
        g, arma = montar(1081001)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(host)
        jugar_dracula(g, arma, host.uid)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(host), base + 2)
        self.assertTrue(C.keywords_con_auras(g, host) & KW_INDESTERRABLE)
        self.assertIs(host.zona, Zone.LINEA_DEFENSA)

    def test_c1081_el_rival_elige_entre_sus_propios_aliados(self):
        g, arma = montar(1081002)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        propio = poner(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        otro = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        jugar_dracula(g, arma, host.uid)
        # Dos disparadas del mismo controlador: primero se elige su orden.
        resolver_orden_de_disparadas(g)
        eleccion = next(e for e in g.elecciones
                        if e.parametro == "objetivo")
        self.assertEqual(eleccion.jugador, P1)
        self.assertIn(victima.uid, eleccion.candidatos)
        self.assertIn(otro.uid, eleccion.candidatos)
        self.assertNotIn(host.uid, eleccion.candidatos)
        self.assertNotIn(propio.uid, eleccion.candidatos)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(host.zona, Zone.LINEA_DEFENSA)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)

    def test_c1081_pierde_la_habilidad_antes_de_ser_destruido(self):
        g, arma = montar(1081003)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, INDESTRUCTIBLE, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, victima) & KW_INDESTRUCTIBLE)
        jugar_dracula(g, arma, host.uid)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertTrue(any(
            e.tipo == "perder_habilidad"
            and e.datos.get("carta") == victima.uid
            for e in g.st.log.events))

    def test_c1081_en_el_turno_oponente_el_oponente_bota_cuatro(self):
        g, arma = montar(1081004)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.primer_turno = False
        g.state.oro_de_prueba(P0)
        g.aplicar(Action(ActionType.CERRAR_FASE_FINAL))
        self.assertIs(g.state.tp, TP.FASE_FINAL_LIBRE)
        g.aplicar(Action.jugar(arma.uid, host.uid))
        resolver_orden_de_disparadas(g)
        eleccion = next(e for e in g.elecciones
                        if e.parametro == "objetivo")
        self.assertEqual(eleccion.jugador, P1)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c1081_en_tu_turno_no_hay_botar(self):
        g, arma = montar(1081005)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        jugar_dracula(g, arma, host.uid)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 6)

    def test_c1081_sin_aliados_rivales_el_botar_se_resuelve_igual(self):
        g, arma = montar(1081006)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        relleno_dracula(g, P1, Zone.CASTILLO, 6)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.primer_turno = False
        g.state.oro_de_prueba(P0)
        g.aplicar(Action(ActionType.CERRAR_FASE_FINAL))
        g.aplicar(Action.jugar(arma.uid, host.uid))
        responder_dracula(g)
        self.assertIs(host.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)

    def test_c1081_jugable_en_guerra_y_no_en_tu_fase_final(self):
        g, arma = montar(1081007)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(arma.uid, host.uid))
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

        g2, arma2 = montar(1081008)
        host2 = poner(g2, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        g2.state.turno_de = g2.state.activo = P0
        g2.state.inactivo = P1
        g2.state.tp = TP.FASE_FINAL_LIBRE
        g2.state.oro_de_prueba(P0)
        with self.assertRaises(GameError):
            g2.aplicar(Action.jugar(arma2.uid, host2.uid))

    def test_c1081_si_el_rival_solo_tiene_un_aliado_no_elige(self):
        g, arma = montar(1081009)
        host = poner(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, arma, host.uid)
        self.assertEqual([e for e in g.elecciones if e.parametro == "objetivo"],
                         [])
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
