"""F4 D.CONVERTIR/D.COSTE: #147 Marchosias.

Un test por cláusula:

* En tu Vigilia, puedes Botar dos cartas para jugarlo desde tu Cementerio
  pagando su coste (activada desde el Cementerio con `jugar: fuente`);
* cuando entra en juego, puedes convertir HASTA una carta de los Cementerios en
  un Aliado Bestia de Fuerza 2 con Furia y ponerlo en juego bajo tu control.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine.cards import CardType, keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
MARCHOSIAS = 147
ALIADO = 88          # Aliado sin entrada
ALIADO_ETB = 118     # Furfur: Aliado con ETB
CEM_ALIADO = 158     # coste 1
ORO = 212


def montar(seed=9900):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def aceptar_disparada(g):
    """Acepta la disparada opcional (tarea) y devuelve la siguiente eleccion."""
    if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
    return g.elecciones[0] if g.elecciones else None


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


class Marchosias147(PlantillaCartas):
    def test_c147_entrada_del_catalogo(self):
        e = self.assert_entrada(MARCHOSIAS, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        # ECL-009 D2 + CP-101: Exhumar con coste adicional de Botar dos.
        coste = e["exhumar_con_coste"]
        self.assertEqual((coste["accion"], coste["n"]), ("botar", 2))
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertTrue(etb["opcional"])
        params = etb["pasos"][0]["params"]
        self.assertTrue(params["hasta"])
        self.assertEqual(params["conversion"]["fuerza"], 2)
        self.assertEqual(params["conversion"]["habilidad"]["keywords"], ["furia"])

    # ------------------------------------------------------------------
    # Cláusula 1: se juega del Cementerio botando dos
    # ------------------------------------------------------------------
    def test_c147_se_juega_desde_el_cementerio_botando_dos(self):
        g = montar(9901)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        castillo = len(g.state.jugadores[P0].castillo)
        acts = [a for a in g.acciones_legales(P0) if a.uid == m.uid]
        self.assertTrue(acts)
        # ECL-009 D2: es la via de Exhumar (jugar desde el Cementerio con
        # coste adicional de Botar), no una activada.
        self.assertTrue(all(a.tipo.name == "JUGAR_CARTA" and a.via_exhumar
                            for a in acts))
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(m.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 2)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c147_sin_dos_cartas_en_el_castillo_no_se_ofrece(self):
        g = montar(9902)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        while g.state.jugadores[P0].castillo:
            g.state.jugadores[P0].castillo.pop()
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == m.uid],
                         [])

    def test_c147_sin_oro_no_paga_el_coste_impreso(self):
        g = montar(9903)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        # Sin Oro: el verbo no puede pagar su coste; la activada no se ofrece.
        self.assertEqual([a for a in g.acciones_legales(P0) if a.uid == m.uid],
                         [])

    # ------------------------------------------------------------------
    # Cláusula 2: ETB convierte hasta una carta de un Cementerio
    # ------------------------------------------------------------------
    def test_c147_etb_pone_un_aliado_bestia_de_fuerza_2_con_furia(self):
        g = montar(9904)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        objetivo = colocar(g, P1, CEM_ALIADO, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == m.uid][0])
        e = aceptar_disparada(g)
        self.assertIn(objetivo.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        resolver(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(objetivo), 2)
        self.assertTrue(keywords_efectivas(objetivo) & KW_FURIA)

    def test_c147_etb_puede_elegir_cero(self):
        g = montar(9905)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        objetivo = colocar(g, P1, CEM_ALIADO, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == m.uid][0])
        e = aceptar_disparada(g)
        self.assertEqual((e.minimo, e.maximo), (0, 1))
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_c147_la_carta_puesta_entra_sin_disparar_su_etb(self):
        g = montar(9906)
        m = colocar(g, P0, MARCHOSIAS, Zone.CEMENTERIO)
        objetivo = colocar(g, P1, ALIADO_ETB, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == m.uid][0])
        aceptar_disparada(g)
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        resolver(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        etb = [ev for ev in g.state.log.events
               if ev.tipo == "etb_dispara"
               and ev.datos.get("carta") == objetivo.uid]
        self.assertEqual(etb, [])


if __name__ == "__main__":
    unittest.main()
