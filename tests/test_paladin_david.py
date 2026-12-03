"""F4 D.FILTRO/D.TRIGMOV: #248 Paladín David (cláusulas nuevas).

* Una vez por turno, busca un Aliado, Arma u Oro del Castillo a la mano (modal).
* En CADA Fase Final, puedes repartir hasta dos cartas de los Cementerios entre
  Barajar y Desterrar.

Las continuas (Imbloqueable y daño al Destierro de los que portan Armas) ya
estaban conectadas. Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
DAVID = 248
ORO = 212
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


class PaladinDavid248(PlantillaCartas):
    def test_c248_busca_un_aliado_arma_u_oro(self):
        g = montar(1710)
        david = colocar(g, P0, DAVID, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(david)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        mano = len(g.state.jugadores[P0].mano)
        acts = [a for a in g.acciones_legales(P0) if a.uid == david.uid]
        self.assertEqual(sorted(a.objetivo for a in acts), [0, 1, 2])
        g.aplicar([a for a in acts if a.objetivo == 2][0])   # Oro
        # La busqueda permite no encontrar (minimo 0): se elige una.
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c248_es_una_vez_por_turno(self):
        g = montar(1711)
        david = colocar(g, P0, DAVID, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(david)
        colocar(g, P0, ORO, Zone.CASTILLO)
        g.aplicar([a for a in g.acciones_legales(P0)
                   if a.uid == david.uid][0])
        resolver(g)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == david.uid and a.tipo.name
                          == "ACTIVAR_HABILIDAD"], [])

    def test_c248_en_cada_fase_final_reparte_dos(self):
        g = montar(1712)
        david = colocar(g, P0, DAVID, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(david)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        # Acepta la disparada opcional.
        if g.elecciones:
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos)))
        e = g.elecciones[0]
        self.assertTrue(e.clave.startswith("repartir"))
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:2])))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 2)

    def test_c248_entry_del_catalogo(self):
        e = self.assert_entrada(DAVID, completo_carta=True)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["aliado", "arma", "oro"])
        fase = [p for p in e["programa"] if p["evento"] == "fase_final"]
        self.assertEqual(fase[0]["turno"], "ambos")


if __name__ == "__main__":
    unittest.main()
