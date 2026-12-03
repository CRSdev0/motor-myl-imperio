"""Remates del lote 2 (cuarta tanda): #205 Laboratorio siniestro y #267 Jinete de la Guerra.

Un test por cláusula nueva. Interpretación de IA (EDE), no ruling oficial.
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
ORO = 212
ALIADO = 158
JINETE = 269      # Jinete de la Muerte (otro Jinete)


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=10):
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
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


class LaboratorioSiniestro205(PlantillaCartas):
    def test_c205_busca_un_aliado_y_un_oro(self):
        g = montar(1450)
        lab = colocar(g, P0, 205, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(lab)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        acts = [a for a in g.acciones_legales(P0) if a.uid == lab.uid]
        # La segunda activada es la de buscar (la primera es la de Furia).
        buscar = [a for a in acts if a.objetivo is None]
        self.assertTrue(acts)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(acts[-1])
        # Primera busqueda: un Aliado. Segunda: un Oro.
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
                continue
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:1])))
        self.assertGreater(len(g.state.jugadores[P0].mano), mano - 1)
        self.assertIs(oro.zona, Zone.MANO)

    def test_c205_entry_del_catalogo(self):
        e = self.assert_entrada(205, completo_carta=True)
        claves = [a["clave"] for a in e["activadas"]]
        self.assertIn("activada:laboratorio_buscar_aliado_y_oro", claves)


class JineteDeLaGuerra267(PlantillaCartas):
    def test_c267_destruye_hasta_una_de_coste_1_y_busca_si_hay_otro_jinete(self):
        g = montar(1451)
        jinete = colocar(g, P0, 267, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(jinete)
        otro = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(otro)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)   # coste 1
        acts = [a for a in g.acciones_legales(P0) if a.uid == jinete.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        e = g.elecciones[0]
        self.assertEqual(e.clave, "destruir:0")
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        # Con otro Jinete, ademas busca un Jinete.
        buscar = [ev for ev in g.state.log.events
                  if ev.tipo == "condicion" and ev.datos.get("cumple")]
        self.assertTrue(buscar)
        resolver(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c267_sin_otro_jinete_no_busca(self):
        g = montar(1452)
        jinete = colocar(g, P0, 267, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(jinete)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        acts = [a for a in g.acciones_legales(P0) if a.uid == jinete.uid]
        g.aplicar(acts[0])
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        resolver(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        buscar = [ev for ev in g.state.log.events
                  if ev.tipo == "busqueda_eleccion_jugador"]
        self.assertEqual(buscar, [])

    def test_c267_entry_del_catalogo(self):
        e = self.assert_entrada(267, completo_carta=True)
        act = e["activadas"][0]
        self.assertEqual(act["programa"][0]["v"], "destruir")
        self.assertTrue(act["programa"][0]["params"]["hasta"])
        self.assertEqual(act["programa"][1]["op"], "si")


if __name__ == "__main__":
    unittest.main()
