"""F4 lote O: #262 Terminal P-12 (Oro).

Texto impreso (DB): «Oro Inicial. / Si está en tu Reserva, las cartas que
controles no pueden perder su habilidad por habilidades y efectos oponentes y
él no puede mirar tu mano ni tu Castillo. / En cada turno, los jugadores sólo
pueden buscar hasta dos cartas por efectos y utilizar hasta dos habilidades de
cartas fuera del juego.»

Decisiones conservadoras (AMB-190): los cupos son POR JUGADOR y POR TURNO
global (Glosario: sin sujeto, cada jugador por separado), se aplican mientras
Terminal esté en la Reserva de su controlador y solo alcanzan a efectos
OPONENTES en la protección de habilidades.

Un test por cláusula (``test_c262_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (
    TP,
    Action,
    CardType,
    PlantillaCartas,
    Zone,
    colocar,
    def_de,
    partida,
    relleno,
)
from test_talismanes_objetivos import def_limpia

from myl.engine import continuas as C
from myl.engine import efectos as E

P0, P1 = 0, 1
TERMINAL = 262


def montar(seed, *, turno_de=P0, castillos=(8, 8)):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    for jugador, n in zip((P0, P1), castillos):
        if n:
            relleno(g, jugador, Zone.CASTILLO, n)
    return g


def con_activada(g, jugador, zona, *, clave="fix:act"):
    c = colocar(g, jugador, def_limpia(g, CardType.ALIADO).numero, zona)
    g.habilidades[c.def_id] = {"activadas": [{
        "clave": clave, "una_vez_por_turno": False,
        "zona": zona.value.casefold() if not zona.en_juego else "en_juego",
        "programa": [{"v": "robar", "params": {"n": 0}}],
    }]}
    g.registrar_habilidades_de(c)
    return c


def acciones_de(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


class TerminalP12(PlantillaCartas):
    def test_c262_entrada_completa(self):
        e = self.assert_entrada(TERMINAL, completo_carta=True)
        self.assertEqual(e["texto"], def_de(TERMINAL).habilidad)
        self.assertEqual([r["prohibe"] for r in e["restricciones"]], [
            "perder_habilidad", "mirar", "limite_busquedas",
            "limite_habilidades_fuera_del_juego",
        ])
        self.assertTrue(def_de(TERMINAL).es_oro_inicial)

    def test_c262_no_pierde_habilidad_por_efecto_oponente(self):
        g = montar(26201)
        term = colocar(g, P0, TERMINAL, Zone.RESERVA_ORO)
        victima = colocar(g, P0, def_limpia(
            g, CardType.ALIADO, excluir=[term.def_id]).numero,
            Zone.LINEA_DEFENSA)
        fuente = colocar(g, P1, def_limpia(g, CardType.TALISMAN).numero,
                         Zone.LINEA_APOYO)
        E.perder_habilidad(g, P1, carta=victima.uid, fuente=fuente,
                           duracion="fin_de_turno")
        self.assertFalse([e for e in victima.efectos_temporales
                          if e.clave == "silencio"])
        # La misma fuente sobre una carta del RIVAL sí la silencia.
        ajena = colocar(g, P1, def_limpia(
            g, CardType.ALIADO, excluir=[term.def_id, victima.def_id]).numero,
            Zone.LINEA_DEFENSA)
        E.perder_habilidad(g, P0, carta=ajena.uid, fuente=fuente,
                           duracion="fin_de_turno")
        self.assertTrue([e for e in ajena.efectos_temporales
                         if e.clave == "silencio"])

    def test_c262_proteccion_solo_mientras_esta_en_la_reserva(self):
        g = montar(26202)
        term = colocar(g, P0, TERMINAL, Zone.RESERVA_ORO)
        victima = colocar(g, P0, def_limpia(
            g, CardType.ALIADO, excluir=[term.def_id]).numero,
            Zone.LINEA_DEFENSA)
        fuente = colocar(g, P1, def_limpia(g, CardType.TALISMAN).numero,
                         Zone.LINEA_APOYO)
        g.state.mover(term, Zone.CEMENTERIO, razon="prueba")
        E.perder_habilidad(g, P1, carta=victima.uid, fuente=fuente,
                           duracion="fin_de_turno")
        self.assertTrue([e for e in victima.efectos_temporales
                         if e.clave == "silencio"])

    def test_c262_el_oponente_no_puede_mirar_mano_ni_castillo(self):
        g = montar(26203)
        term = colocar(g, P0, TERMINAL, Zone.RESERVA_ORO)
        colocar(g, P0, def_limpia(g, CardType.ALIADO).numero, Zone.MANO)
        res = E.mirar(g, P1, n=1, zona="mano", de="rival", todas=True)
        self.assertTrue(res.get("bloqueado"))
        res = E.mirar(g, P1, n=1, zona="castillo", de="rival")
        self.assertTrue(res.get("bloqueado"))
        # El propio controlador sí puede mirar sus zonas.
        self.assertFalse(E.mirar(g, P0, n=1, zona="castillo",
                                 de="propio").get("bloqueado"))
        # Sin Terminal en la Reserva, el oponente vuelve a mirar.
        g.state.mover(term, Zone.CEMENTERIO, razon="prueba")
        self.assertFalse(E.mirar(g, P1, n=1, zona="castillo",
                                 de="rival").get("bloqueado"))

    def test_c262_limite_dos_cartas_buscadas_por_turno(self):
        g = montar(26204, castillos=(0, 8))
        colocar(g, P0, TERMINAL, Zone.RESERVA_ORO)
        for _ in range(4):
            colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                    Zone.CASTILLO)
        self.assertEqual(C.limite_busquedas_turno(g, P0), 2)
        self.assertEqual(C.limite_busquedas_turno(g, P1), 2)
        r = E.buscar_castillo(g, P0, n=2, destino="mano",
                              origen="castillo_propio")
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)[:2]))
        self.assertEqual(len(r["movidas"]), 0)          # aún pendiente
        self.assertEqual(g.busquedas_de_jugador(P0), 2)
        r = E.buscar_castillo(g, P0, n=1, destino="mano",
                              origen="castillo_propio")
        self.assertEqual(r["estado"], "bloqueada_limite_turno")
        self.assertEqual(g.busquedas_de_jugador(P0), 2)
        # El rival tiene su propio cupo.
        self.assertEqual(E.buscar_castillo(
            g, P1, n=1, destino="mano",
            origen="castillo_propio").get("estado"), "pendiente_de_seleccion")

    def test_c262_limite_dos_habilidades_de_cartas_fuera_del_juego(self):
        g = montar(26205)
        colocar(g, P0, TERMINAL, Zone.RESERVA_ORO)
        cartas = [con_activada(g, P0, Zone.MANO) for _ in range(3)]
        for i, c in enumerate(cartas):
            accs = acciones_de(g, P0, c.uid)
            if i < 2:
                self.assertEqual(len(accs), 1, f"paso {i}")
                g.aplicar(accs[0])
            else:
                self.assertEqual(accs, [])
        self.assertEqual(g.activaciones_de_jugador(
            P0, fuera_del_juego=True), 2)
        # Las habilidades de cartas EN JUEGO no consumen este cupo.
        en_juego = con_activada(g, P0, Zone.LINEA_DEFENSA)
        self.assertTrue(g.puede_activar_habilidad(en_juego, "fix:act")[0])

    def test_c262_sin_terminal_no_hay_cupos(self):
        g = montar(26206)
        self.assertIsNone(C.limite_busquedas_turno(g, P0))
        cartas = [con_activada(g, P0, Zone.MANO) for _ in range(3)]
        for c in cartas:
            self.assertEqual(len(acciones_de(g, P0, c.uid)), 1)



if __name__ == "__main__":
    unittest.main(verbosity=2)
