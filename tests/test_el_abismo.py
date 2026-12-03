"""F4 D.CANT/D.REST: #064 El Abismo (cláusulas nuevas).

* Una vez por turno, el oponente Destierra del tope de su Castillo una carta por
  cada Tótem que controles y tú Robas dos.
* Tus Tótems no pueden perder su habilidad.

La activada de Mirar la mano y Barajar ya estaba. Interpretación de IA (EDE).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
ABISMO = 64
TOTEM = 200       # Stonehenge (Tótem)
ALIADO = 158


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=8):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 0)])))


class ElAbismo064(PlantillaCartas):
    def test_c064_desterrar_por_cada_totem_y_robar_dos(self):
        g = montar(1820)
        abismo = colocar(g, P0, ABISMO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(abismo)
        colocar(g, P0, TOTEM, Zone.LINEA_APOYO)
        colocar(g, P0, TOTEM, Zone.LINEA_APOYO)      # 3 Tótems con el Abismo
        castillo = len(g.state.jugadores[P1].castillo)
        mano = len(g.state.jugadores[P0].mano)
        acts = [a for a in g.acciones_legales(P0) if a.uid == abismo.uid]
        self.assertTrue(acts)
        g.aplicar(acts[-1])
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c064_es_una_vez_por_turno(self):
        g = montar(1821)
        abismo = colocar(g, P0, ABISMO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(abismo)
        g.aplicar([a for a in g.acciones_legales(P0)
                   if a.uid == abismo.uid][-1])
        resolver(g)
        claves = [a for a in g.acciones_legales(P0) if a.uid == abismo.uid]
        # La otra activada (mirar y barajar) sigue disponible; la de desterrar no.
        self.assertEqual(len(claves), 1)

    def test_c064_los_totems_no_pierden_habilidad(self):
        g = montar(1822)
        abismo = colocar(g, P0, ABISMO, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(abismo)
        totem = colocar(g, P0, TOTEM, Zone.LINEA_APOYO)
        entrada = g.habilidades[abismo.def_id]
        restriccion = entrada["restricciones"][0]
        self.assertEqual(restriccion["prohibe"], "perder_habilidad")
        self.assertEqual(restriccion["objetivo"], "totem")
        resultado = E.perder_habilidad(g, P1, carta=totem.uid)
        self.assertEqual(resultado, [])       # denegado por la restricción

    def test_c064_entry_del_catalogo(self):
        e = self.assert_entrada(ABISMO, completo_carta=True)
        claves = [a["clave"] for a in e["activadas"]]
        self.assertIn("activada:abismo_desterrar_por_totem", claves)
        self.assertEqual(e["restricciones"][0]["prohibe"], "perder_habilidad")


if __name__ == "__main__":
    unittest.main()
