"""F4 D.MOMENTOS/D.RESP: #106 Cuarto Sello.

Un test por cláusula:

* Puedes jugarlo al comienzo de cualquier Fase (`momentos: cualquier_fase`);
* al resolver, Busca un Sello en tu Castillo y ponlo en tu mano;
* Destruye hasta una carta de coste 4 o menos;
* desde la Mano, por 1 Oro y descartándolo, un Aliado pierde su habilidad y 4
  de Fuerza por el turno, y Robas dos cartas.

Interpretación de IA (EDE), no ruling oficial: la última línea es una vía
alternativa de la carta (AMB-094).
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
CUARTO = 106
SELLO = 169         # Primer Sello
ALIADO = 88         # Aliado normal (Sacerdote sin entrada)
FORTACHO = 1        # Miguel: Fuerza alta, para ver el −4 sin tocar el suelo
MUY_CARO = 76       # Metatrón, coste 5 (>4)


def montar(seed=9600):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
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
        elegidas = (tuple(e.eleccion_uids) if e.eleccion_uids
                    else tuple(e.candidatos[:e.minimo]))
        g.aplicar(Action.elegir_cartas(elegidas))


def hasta(g, clave=None, limite=8):
    """Avanza hasta la proxima eleccion (pasando Paso D y busquedas vacias)."""
    for _ in range(limite):
        if not g.elecciones:
            return None
        e = g.elecciones[0]
        if clave is not None and e.tipo.value == clave:
            return e
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        g.aplicar(Action.elegir_cartas(tuple(e.eleccion_uids)
                                       or tuple(e.candidatos[:e.minimo])))
    return g.elecciones[0] if g.elecciones else None


class CuartoSello106(PlantillaCartas):
    def test_c106_entrada_del_catalogo(self):
        e = self.assert_entrada(CUARTO, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["momentos"], ["cualquier_fase"])
        self.assertEqual([p["v"] for p in res["programa"]],
                         ["buscar", "destruir"])
        self.assertTrue(res["programa"][1]["params"]["hasta"])
        activada = e["activadas"][0]
        self.assertEqual(activada["zona"], "mano")
        self.assertEqual(activada["coste"],
                         {"tipo": "accion", "accion": "descartar",
                          "fuente": True, "oro": 1})
        self.assertEqual([p["v"] for p in activada["programa"]],
                         ["perder_habilidad", "modificar_fuerza", "robar"])

    # ------------------------------------------------------------------
    # Cláusula 1: se juega al comienzo de cualquier Fase
    # ------------------------------------------------------------------
    def test_c106_se_juega_en_la_guerra_de_talismanes(self):
        g = montar(9601)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.oro_de_prueba(P0)
        self.assertTrue([a for a in g.acciones_legales(P0) if a.uid == t.uid])

    def test_c106_se_juega_en_la_vigilia_libre(self):
        g = montar(9602)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        self.assertTrue([a for a in g.acciones_legales(P0) if a.uid == t.uid])

    # ------------------------------------------------------------------
    # Cláusula 2: busca un Sello
    # ------------------------------------------------------------------
    def test_c106_busca_un_sello_del_castillo_a_la_mano(self):
        g = montar(9603)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        sello = colocar(g, P0, SELLO, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        e = hasta(g, "cartas")
        self.assertIsNotNone(e)
        self.assertIn(sello.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((sello.uid,)))
        resolver(g)
        self.assertIs(sello.zona, Zone.MANO)

    # ------------------------------------------------------------------
    # Cláusula 3: destruye hasta una de coste 4 o menos
    # ------------------------------------------------------------------
    def test_c106_destruye_una_carta_de_coste_4_o_menos(self):
        g = montar(9604)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        e = hasta(g, "cartas")
        self.assertIn(victima.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        resolver(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c106_puede_destruir_cero(self):
        g = montar(9605)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        e = hasta(g, "cartas")
        self.assertEqual(e.minimo, 0)             # "hasta una"
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    def test_c106_no_destruye_una_carta_de_coste_5_o_mas(self):
        g = montar(9606)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        barata = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        cara = colocar(g, P1, MUY_CARO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        e = hasta(g, "cartas")
        self.assertIn(barata.uid, e.candidatos)
        self.assertNotIn(cara.uid, e.candidatos)
        resolver(g)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Cláusula 4: vía alternativa desde la Mano
    # ------------------------------------------------------------------
    def test_c106_activada_un_aliado_pierde_habilidad_y_4_de_fuerza(self):
        g = montar(9607)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        victima = colocar(g, P1, FORTACHO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == t.uid]
        self.assertTrue(acts)
        base = g.fuerza_efectiva(victima)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        resolver(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)        # se descartó
        self.assertEqual(g.fuerza_efectiva(victima), base - 4)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1 + 2)

    def test_c106_activada_sin_oro_no_se_ofrece(self):
        g = montar(9608)
        t = colocar(g, P0, CUARTO, Zone.MANO)
        colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == t.uid], [])


if __name__ == "__main__":
    unittest.main()
