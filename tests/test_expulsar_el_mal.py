"""#096 Expulsar el Mal: Anular una carta con Exhumar y buscar en cada Castillo.

La cláusula condicional («Si tenía coste 2 o menos…») se resuelve en el Paso E
con la copia capturada en el Paso A: ``carta_capturada_cumple`` la consulta
incluso después de que ``anular`` la haya marcado. Los destinos posibles se
eligen en el Paso A con ``modos_declaracion`` (CP-081: un Talismán no abre un
``elegir_entre`` propio).
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de, eventos,
    relleno,
)
from test_cartas_F3_agrupar_exhumar import A, oros  # noqa: E402


def _preparar(seed, anulada="068", coste=2, con_aliados=True):
    """Escena: P0 juega una carta con Exhumar y P1 responde con #096.

    Los Castillos conservan cartas de relleno (una búsqueda que vaciara el
    Castillo haría perder al jugador y cortaría el resto del programa).
    """
    g = A.preparar(seed, 0, "siempre")
    p0, p1 = g.st.jugadores
    p0.castillo.clear()
    p1.castillo.clear()
    exp = colocar(g, 1, 96, Zone.MANO)
    oros(g, 1, 1)
    b = colocar(g, 0, anulada, Zone.MANO)
    oros(g, 0, coste)
    for j in (0, 1):
        relleno(g, j, Zone.CASTILLO, 4, tipo=CardType.ORO)
    a0 = a1 = None
    if con_aliados:
        a0 = colocar(g, 0, "033", Zone.CASTILLO)   # Enoc, Aliado inerte
        a1 = colocar(g, 1, "033", Zone.CASTILLO)
    g.aplicar(Action.jugar(b.uid))
    g.aplicar(Action.jugar(exp.uid))
    return g, exp, b, a0, a1


def _resolver(g, modo, *objetivos):
    """Elige el modo del Paso A y resuelve las búsquedas por Castillo."""
    if (g.elecciones and g.elecciones[0].tipo.value == "opcion"
            and g.elecciones[0].clave.startswith("talisman_modo")):
        g.aplicar(Action.elegir_opcion(modo))
    uids = {c.uid for c in objetivos if c is not None}
    for _ in range(12):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.clave.startswith("buscar:"):
            elegidos = tuple(u for u in e.candidatos if u in uids)
            g.aplicar(Action.elegir_cartas(elegidos))
        else:
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.n])))
    raise AssertionError("quedaron elecciones sin resolver")


class ExpulsarElMal096(PlantillaCartas):
    def test_c096_si_coste_2_o_menos_mano_de_cada_dueno(self):
        g, exp, b, a0, a1 = _preparar(201)
        _resolver(g, "mano", a0, a1)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(exp.zona, Zone.CEMENTERIO)
        self.assertIs(a0.zona, Zone.MANO)
        self.assertIs(a1.zona, Zone.MANO)
        self.assertEqual(a0.owner, 0)
        self.assertEqual(a1.owner, 1)
        self.assertIn(a0, g.st.jugadores[0].mano)
        self.assertIn(a1, g.st.jugadores[1].mano)
        self.assertEqual(len(eventos(g, "buscar_resuelto")), 2)

    def test_c096_si_coste_2_o_menos_destierro_de_cada_dueno(self):
        g, exp, b, a0, a1 = _preparar(202)
        _resolver(g, "destierro", a0, a1)
        self.assertIs(a0.zona, Zone.DESTIERRO)
        self.assertIs(a1.zona, Zone.DESTIERRO)
        self.assertIn(a0, g.st.jugadores[0].destierro)
        self.assertIn(a1, g.st.jugadores[1].destierro)

    def test_c096_no_buscar_no_mueve_los_castillos(self):
        g, exp, b, a0, a1 = _preparar(203)
        castillos = (tuple(c.uid for c in g.st.jugadores[0].castillo),
                     tuple(c.uid for c in g.st.jugadores[1].castillo))
        _resolver(g, "no_buscar")
        self.assertEqual(
            (tuple(c.uid for c in g.st.jugadores[0].castillo),
             tuple(c.uid for c in g.st.jugadores[1].castillo)), castillos)
        self.assertEqual(eventos(g, "buscar_resuelto"), [])

    def test_c096_coste_mayor_de_2_no_busca(self):
        # #247 Nefandos: Aliado con Exhumar impreso y coste 3.
        g, exp, b, a0, a1 = _preparar(204, anulada="247", coste=3)
        _resolver(g, "mano", a0, a1)
        self.assertIs(b.zona, Zone.DESTIERRO)
        self.assertIs(a0.zona, Zone.CASTILLO)
        self.assertIs(a1.zona, Zone.CASTILLO)
        self.assertEqual(eventos(g, "buscar_resuelto"), [])

    def test_c096_sin_aliados_en_los_castillos_no_busca(self):
        g, exp, b, a0, a1 = _preparar(205, con_aliados=False)
        # Si no hay Aliados, «mano» y «destierro» no tienen candidatas y solo
        # queda «no_buscar»; el motor no debe abrir una búsqueda vacía.
        if g.elecciones and g.elecciones[0].tipo.value == "opcion":
            _resolver(g, "mano")
        else:
            _resolver(g, "no_buscar")
        # La búsqueda puede registrarse como «sin candidatas»; lo que no puede
        # ocurrir es que mueva una carta.
        self.assertTrue(all(not e.datos.get("movidas")
                            for e in eventos(g, "buscar_resuelto")))

    def test_c096_solo_se_ofrece_contra_una_carta_con_exhumar(self):
        # Con Exhumar, la respuesta se ofrece (la partida de _preparar ya la
        # declaró); sin Exhumar, la ranura del Paso A no tiene candidatas.
        g, exp, b, _a0, _a1 = _preparar(206)
        self.assertTrue(g.elecciones)
        # Escena negativa: #124 Castiel no tiene Exhumar.
        from test_buscar_jugar_talismanes import oros as dar_oro

        g2 = A.preparar(207, 0, "siempre")
        exp2 = colocar(g2, 1, 96, Zone.MANO)
        dar_oro(g2, 1, 1)
        c = colocar(g2, 0, 124, Zone.MANO)
        dar_oro(g2, 0, 4)
        g2.aplicar(Action.jugar(c.uid))
        self.assertNotIn(Action.jugar(exp2.uid), g2.acciones_legales(1))


if __name__ == "__main__":
    unittest.main()
