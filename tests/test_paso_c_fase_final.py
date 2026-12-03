"""U2 / ECL-013 (CP-056): los efectos «hasta la Fase Final», «por el turno»
y el Oro virtual terminan en el paso c de la Fase Final (DAR 5.D.c), antes del
robo (d) y del descarte por límite (e-f)."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardType, Game, TP, Zone
from myl.engine.cards import (
    EFECTO_KEYWORDS, EXP_FIN_TURNO, EXP_PERMANENTE, EXP_PROXIMO_TURNO,
)
from myl.engine.keywords import KW_FURIA

DB = CardDb.load()
PROXIMO = "comienzo_proximo_turno"


def nueva(seed: int = 5611) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 7, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def aliado(g: Game, j: int):
    c = next(c for c in g.st.jugadores[j].castillo
             if DB.get(c.def_id).tipo is CardType.ALIADO)
    g.st.mover(c, Zone.LINEA_DEFENSA, razon="test", controlador=j)
    return c


class TestPasoC(unittest.TestCase):
    def test_efecto_fin_turno_vigente_hasta_el_paso_c_y_no_en_el_robo(self):
        g = nueva()
        j = g.st.turno_de
        c = aliado(g, j)
        g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO,
                                     flags=KW_FURIA)
        vistos = {}
        robar = g.st.robar

        def espia(jug, n, *a, **k):
            vistos["robo"] = len(c.efectos_temporales)
            return robar(jug, n, *a, **k)
        g.st.robar = espia
        g.st.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)  # paso a
        self.assertIs(g.st.tp, TP.FIN_DE_TURNO)
        self.assertEqual(len(c.efectos_temporales), 1)  # sigue vigente antes de c
        g._resolver_no_decision(TP.FIN_DE_TURNO)        # paso c
        self.assertIs(g.st.tp, TP.ROBAR_Y_LIMITE)
        self.assertEqual(c.efectos_temporales, [])
        g.primer_turno = False
        g.st.turno = 5
        g._resolver_no_decision(TP.ROBAR_Y_LIMITE)      # paso d
        self.assertEqual(vistos["robo"], 0)

    def test_efecto_ya_expirado_durante_el_descarte_por_limite(self):
        g = nueva()
        j = g.st.turno_de
        c = aliado(g, j)
        g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO,
                                     flags=KW_FURIA)
        g.st.tp = TP.FIN_DE_TURNO
        g._resolver_no_decision(TP.FIN_DE_TURNO)
        # Se fuerza exceso de mano: el descarte es un punto de decisión.
        p = g.st.jugadores[j]
        while g.st.exceso_mano(j) <= 0:
            g.st.mover(p.castillo[0], Zone.MANO, razon="test")
        g.st.tp = TP.DESCARTE_POR_LIMITE
        self.assertEqual(c.efectos_temporales, [])

    def test_oro_virtual_ordinario_ya_no_sirve_tras_paso_c(self):
        g = nueva()
        j = g.st.turno_de
        g.st.generar_oro_virtual(j, 2, filtro="Aliados")
        g.st.generar_oro_virtual(j, 1, filtro="Aliados", duracion=PROXIMO)
        g.st.tp = TP.FIN_DE_TURNO
        self.assertEqual(g.st.jugadores[j].oro_virtual, 3)
        g._resolver_no_decision(TP.FIN_DE_TURNO)
        self.assertIs(g.st.tp, TP.ROBAR_Y_LIMITE)
        self.assertEqual(g.st.jugadores[j].oro_virtual, 1)  # solo el de próximo turno
        self.assertEqual(
            sum(e.datos["perdidos"] for e in g.st.log.events
                if e.tipo == "oro_virtual_expira" and e.jugador == j), 2)

    def test_hasta_proximo_turno_y_permanente_sin_cambio(self):
        g = nueva()
        j = g.st.turno_de
        c = aliado(g, j)
        g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PROXIMO_TURNO,
                                     jugador=j, flags=KW_FURIA)
        g.st.agregar_efecto_temporal(c, EFECTO_KEYWORDS, expiracion=EXP_PERMANENTE,
                                     flags=KW_FURIA)
        g.st.tp = TP.FIN_DE_TURNO
        g._resolver_no_decision(TP.FIN_DE_TURNO)
        self.assertEqual(len(c.efectos_temporales), 2)
        g._fase_final()  # cambio de turno al rival
        self.assertEqual(len(c.efectos_temporales), 2)

    def test_fase_final_sigue_cerrando_el_turno(self):
        g = nueva()
        j = g.st.turno_de
        t = g.st.turno
        g.st.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        self.assertEqual(g.st.turno, t + 1)
        self.assertEqual(g.st.turno_de, g.rival(j))


if __name__ == "__main__":
    unittest.main()
