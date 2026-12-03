"""F4 D.REST/D.COSTE: #250 La Última Bestia.

Un test por cláusula:

* Exhumar (impresa);
* al entrar, si no se jugó desde la Mano, genera un Oro restringido a jugar
  Aliados;
* una vez por turno, por 1 Oro: Anular una carta (respuesta) o jugar un Aliado
  del Cementerio con −1 Oro (mínimo 1).

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

from myl.engine.cards import tiene_exhumar  # noqa: E402

P0, P1 = 0, 1
BESTIA = 250
ALIADO = 158        # coste 1
COSTE2 = 162        # Antipas, coste 2


def montar(seed=9200):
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
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


class LaUltimaBestia250(PlantillaCartas):
    def test_c250_entrada_del_catalogo(self):
        e = self.assert_entrada(BESTIA, completo_carta=True)
        etb = e["programa"][0]
        cond = etb["pasos"][0]["condicion"]
        self.assertEqual(cond["tipo"], "fuente_entro_desde")
        self.assertEqual(cond["zonas"], ["mano"])
        self.assertTrue(cond["negar"])
        oro = etb["pasos"][0]["entonces"][0]
        self.assertEqual(oro["v"], "generar_oro")
        self.assertEqual(oro["params"]["restriccion"]["tipo"], "Aliados")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        ids = [o["id"] for o in act["opciones"]]
        self.assertEqual(ids, ["anular", "jugar_cementerio"])
        for opcion in act["opciones"]:
            self.assertEqual(opcion["coste"], {"tipo": "oro", "n": 1})
        jugar = act["opciones"][1]
        self.assertEqual(jugar["objetivos_declaracion"][0]["zonas"],
                         ["cementerio"])
        self.assertEqual(
            jugar["objetivos_declaracion"][0]["jugable"]["reduccion_coste"],
            {"cantidad": 1, "minimo": 1})

    def test_c250_tiene_exhumar(self):
        g = montar(9201)
        inst = colocar(g, P0, BESTIA, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c250_jugado_del_cementerio_genera_un_oro_para_aliados(self):
        g = montar(9202)
        inst = colocar(g, P0, BESTIA, Zone.CEMENTERIO)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        ofrecidas = [a for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA" and a.uid == inst.uid]
        self.assertTrue(ofrecidas)
        g.aplicar(ofrecidas[0])
        resolver(g)
        self.assertTrue(inst.zona.en_juego)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c250_jugado_de_la_mano_no_genera_oro(self):
        g = montar(9203)
        inst = colocar(g, P0, BESTIA, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(inst.uid))
        resolver(g)
        self.assertTrue(inst.zona.en_juego)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c250_activa_juega_un_aliado_del_cementerio_con_descuento(self):
        g = montar(9204)
        bestia = colocar(g, P0, BESTIA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(bestia)
        aliado = colocar(g, P0, COSTE2, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        acts = [a for a in activaciones(g, bestia, P0) if a.objetivo == 1]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        resolver(g)
        self.assertTrue(aliado.zona.en_juego)
        pagos = [e for e in g.state.log.events
                 if e.tipo == "coste_pagado" and e.datos.get("carta") == aliado.uid]
        self.assertTrue(pagos)
        self.assertEqual(pagos[-1].datos["coste"], 1)   # 2 - 1

    def test_c250_es_una_vez_por_turno(self):
        g = montar(9205)
        bestia = colocar(g, P0, BESTIA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(bestia)
        colocar(g, P0, ALIADO, Zone.CEMENTERIO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        acts = [a for a in activaciones(g, bestia, P0) if a.objetivo == 1]
        g.aplicar(acts[0])
        resolver(g)
        self.assertEqual([a for a in activaciones(g, bestia, P0)
                          if a.objetivo in (0, 1)], [])


if __name__ == "__main__":
    unittest.main()
