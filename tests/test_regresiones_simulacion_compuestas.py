"""Regresiones descubiertas por la simulacion de cartas compuestas (400).

1. Hacha Danesa activada desde el Cementerio por #1030 sin Aliado rival legal:
   la accion se ofrecia y luego se rechazaba al abrir el objetivo obligatorio.
2. Guardia Real ('Puede atacar cuando entra en juego'): la accion de ataque se
   ofrecia pero `_declarar_ataque` solo admitia Furia.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import Zone, colocar_dracula  # noqa: E402
from plantilla_nucleo import (  # noqa: E402
    P0, P1, partida_nucleo, poner,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

HACHA = 1174
GUARDIA_REAL = 1153
TOTEM = 1048


def _castillos(g, n=8):
    for _ in range(n):
        poner(g, P0, TOTEM, Zone.CASTILLO)
        poner(g, P1, TOTEM, Zone.CASTILLO)


class RegresionesSimulacion(unittest.TestCase):
    def test_hacha_sin_objetivo_no_se_ofrece(self):
        g = partida_nucleo(103001)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        hacha = colocar_dracula(g, P1, HACHA, Zone.CEMENTERIO)
        _castillos(g)
        g.state.permisos_activar_fuera.append({
            "jugador": P1, "zonas": ("Cementerio", "Destierro"),
            "coste_max": 2, "n": 1, "usadas": 0,
            "hasta_turno": g.state.turno + 1, "fuente": None,
        })
        acciones = [a for a in g.acciones_legales(P1)
                    if a.tipo.name == "ACTIVAR_HABILIDAD"
                    and a.uid == hacha.uid]
        self.assertEqual(acciones, [])

    def test_dos_observadores_de_ataque_declarado_no_rompen(self):
        g = partida_nucleo(103004)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        colocar_dracula(g, P1, 1007, Zone.LINEA_DEFENSA)
        colocar_dracula(g, P1, 1007, Zone.LINEA_DEFENSA)
        atacante = colocar_dracula(g, P1, GUARDIA_REAL,
                                   Zone.LINEA_DEFENSA)
        atacante.turno_entrada_juego = g.state.turno - 1
        _castillos(g)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])

    def test_varios_obligados_bloquean_a_varios_atacantes(self):
        g = partida_nucleo(103005)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        a1 = colocar_dracula(g, P1, GUARDIA_REAL, Zone.LINEA_DEFENSA)
        a2 = colocar_dracula(g, P1, 1007, Zone.LINEA_DEFENSA)
        for a in (a1, a2):
            a.turno_entrada_juego = g.state.turno - 1
        b1 = colocar_dracula(g, P0, 1072, Zone.LINEA_DEFENSA)
        b2 = colocar_dracula(g, P0, 1152, Zone.LINEA_DEFENSA)
        for b in (b1, b2):
            E.conceder_estado(g, P0, estado="debe_bloquear",
                              carta=b.uid, duracion="turno")
        _castillos(g)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([a1.uid, a2.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "DECLARAR_BLOQUEO"]
        self.assertTrue(any(len(a.pares) >= 2 for a in acciones))

    def test_debe_bloquear_no_obliga_si_no_puede_bloquear(self):
        g = partida_nucleo(103003)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        atacante = colocar_dracula(g, P1, GUARDIA_REAL,
                                   Zone.LINEA_DEFENSA)
        bloqueador = colocar_dracula(g, P0, 1072, Zone.LINEA_DEFENSA)
        _castillos(g)
        atacante.turno_entrada_juego = g.state.turno - 1
        E.conceder_estado(g, P0, estado="debe_bloquear",
                          carta=bloqueador.uid, duracion="turno")
        E.conceder_estado(g, P0, estado="no_bloquea",
                          carta=bloqueador.uid, duracion="turno")
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([atacante.uid])
        g.state.tp = TP.DECLARAR_BLOQUEO
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "DECLARAR_BLOQUEO"]
        self.assertEqual(len(acciones), 1)
        self.assertEqual(acciones[0].pares, ())
        g.aplicar(acciones[0])

    def test_guardia_real_puede_atacar_al_entrar(self):
        g = partida_nucleo(103002)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        guardia = colocar_dracula(g, P1, GUARDIA_REAL,
                                  Zone.LINEA_DEFENSA)
        guardia.turno_entrada_juego = g.state.turno
        _castillos(g)
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([guardia.uid])
        self.assertIs(guardia.zona, Zone.LINEA_ATAQUE)


if __name__ == "__main__":
    unittest.main()
