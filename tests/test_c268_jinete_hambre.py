"""F4 lote O: #268 Jinete del Hambre — cláusula de límite de habilidades.

Texto impreso (DB): «Exhumar. Indestructible. / Una vez por turno, puedes
Desterrar una carta de tu mano para prevenir que un Jinete salga del juego o
Robar una carta. Si controlas otro Jinete, además tu oponente Descarta una
carta. / Si controlas cuatro Aliados Jinete, tu oponente puede utilizar hasta
tres habilidades por turno.»

Las dos primeras cláusulas ya están probadas en
``test_cartas_F3_prevenir.JineteHambre268``; aquí se añade la continua de
límite (AMB-193) y la comprobación de carta completa. El cupo es del OPONENTE y
cuenta solo ACTIVACIONES (AMB-129), no las disparadas.

Un test por cláusula nueva (``test_c268_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (
    TP,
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

P0, P1 = 0, 1
HAMBRE = 268


def montar(seed, *, turno_de=P1):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    relleno(g, P0, Zone.CASTILLO, 8)
    relleno(g, P1, Zone.CASTILLO, 8)
    return g


def activada_fixture(g, jugador, def_id_excluir=()):
    c = colocar(g, jugador, def_limpia(
        g, CardType.ORO, excluir=def_id_excluir).numero, Zone.RESERVA_ORO)
    g.habilidades[c.def_id] = {"activadas": [{
        "clave": "fix:act", "una_vez_por_turno": False,
        "programa": [{"v": "robar", "params": {"n": 0}}],
    }]}
    g.registrar_habilidades_de(c)
    return c


def acciones_de(g, jugador, uid):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == uid]


class JineteHambre268Limite(PlantillaCartas):
    def test_c268_entrada_completa(self):
        e = self.assert_entrada(HAMBRE, completo_carta=True)
        self.assertEqual(e["texto"], def_de(HAMBRE).habilidad)
        self.assertEqual([r["prohibe"] for r in e["restricciones"]],
                         ["limite_habilidades"])

    def test_c268_con_cuatro_jinetes_el_oponente_solo_usa_tres_habilidades(self):
        g = montar(26801, turno_de=P1)
        for _ in range(4):
            colocar(g, P0, HAMBRE, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [r.n for r in C.restricciones_sobre_jugador(
                g, P1, "limite_habilidades")], [3, 3, 3, 3])
        cartas = [activada_fixture(g, P1) for _ in range(4)]
        for i, c in enumerate(cartas):
            accs = acciones_de(g, P1, c.uid)
            if i < 3:
                self.assertEqual(len(accs), 1, f"paso {i}")
                g.aplicar(accs[0])
            else:
                self.assertEqual(accs, [])
                self.assertFalse(g.puede_activar_habilidad(c, "fix:act")[0])
        self.assertEqual(g.activaciones_de_jugador(P1), 3)

    def test_c268_con_tres_jinetes_no_hay_limite(self):
        g = montar(26802, turno_de=P1)
        for _ in range(3):
            colocar(g, P0, HAMBRE, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [r for r in C.restricciones_sobre_jugador(
                g, P1, "limite_habilidades")], [])
        cartas = [activada_fixture(g, P1) for _ in range(4)]
        for c in cartas:
            self.assertEqual(len(acciones_de(g, P1, c.uid)), 1)

    def test_c268_el_limite_no_alcanza_al_controlador(self):
        g = montar(26803, turno_de=P0)
        for _ in range(4):
            colocar(g, P0, HAMBRE, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [r for r in C.restricciones_sobre_jugador(
                g, P0, "limite_habilidades")], [])
        cartas = [activada_fixture(g, P0) for _ in range(4)]
        for c in cartas:
            self.assertEqual(len(acciones_de(g, P0, c.uid)), 1)

    def test_c268_las_disparadas_no_consumen_el_cupo(self):
        g = montar(26804, turno_de=P1)
        for _ in range(4):
            colocar(g, P0, HAMBRE, Zone.LINEA_DEFENSA)
        c = activada_fixture(g, P1)
        for _ in range(3):
            accs = acciones_de(g, P1, c.uid)
            if not accs:
                break
            g.aplicar(accs[0])
        self.assertEqual(g.activaciones_de_jugador(P1), 3)
        # Una disparada del mismo jugador no suma al contador de activaciones.
        from myl.engine import efectos as E
        E.robar(g, P1, 1)
        self.assertEqual(g.activaciones_de_jugador(P1), 3)



if __name__ == "__main__":
    unittest.main(verbosity=2)
