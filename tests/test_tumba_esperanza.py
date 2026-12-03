"""F4 lote H: #206 Tumba de la Esperanza.

Un test por cláusula:

* una vez por turno, Destruir o Anular una carta de coste 0 (dos modos de una
  misma activada, ECL-004 Q3: el modo de respuesta solo se ofrece en el Paso D
  de una jugada de coste 0 aplicable; el modo libre, en la Vigilia propia);
* una vez por turno, Descartar una carta para Robar dos (ya cubierta en
  ``test_cartas_F3_agrupar_exhumar.py``);
* en tu Fase Final, Desterrar una carta de tu mano para agrupar un Oro (idem).

El «coste 0» se mide con el coste de referencia en juego (E.COSTE0: un Oro no
tiene coste). Interpretación de IA (EDE), no ruling oficial: AMB-159.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
TUMBA = 206
TURIEL = 125        # Aliado de coste 0 (sin palabras clave)
COSTE1 = 158        # Cush, Aliado de coste 1
COSTE2 = 162        # Antipas, Aliado de coste 2


def montar(seed, *, turno=P0):
    g = partida(seed)
    g.primer_turno = False
    relleno(g, P0, Zone.CASTILLO, 8, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 8, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = turno
    g.state.inactivo = 1 - turno
    tumba = colocar(g, P0, TUMBA, Zone.LINEA_APOYO)
    return g, tumba


def modo(g, tumba, indice):
    return [a for a in activaciones(g, tumba) if a.objetivo == indice]


class TumbaDeLaEsperanza206(PlantillaCartas):
    def test_c206_entrada_del_catalogo(self):
        e = self.assert_entrada(TUMBA, completo_carta=True)
        activada = e["activadas"][1]
        self.assertTrue(activada["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in activada["opciones"]],
                         ["destruir", "anular"])
        self.assertNotIn("respuesta", activada["opciones"][0])
        self.assertEqual(activada["opciones"][1]["respuesta"],
                         {"categoria": "anular"})
        for opcion in activada["opciones"]:
            self.assertEqual(opcion["objetivos_declaracion"][0]["filtro"],
                             "coste_0")

    # -- modo Destruir ---------------------------------------------------
    def test_c206_destruye_una_carta_de_coste_0(self):
        g, tumba = montar(5101)
        victima = colocar(g, P1, TURIEL, Zone.LINEA_DEFENSA)
        g.aplicar(modo(g, tumba, 1)[0])
        responder(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c206_destruir_no_ofrece_cartas_de_coste_mayor(self):
        g, tumba = montar(5102)
        colocar(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        self.assertEqual(modo(g, tumba, 1), [])

    def test_c206_destruye_una_carta_propia_de_coste_0(self):
        g, tumba = montar(5103)
        propia = colocar(g, P0, TURIEL, Zone.LINEA_DEFENSA)
        g.aplicar(modo(g, tumba, 1)[0])
        responder(g)
        self.assertIs(propia.zona, Zone.CEMENTERIO)

    # -- modo Anular -----------------------------------------------------
    def test_c206_anula_una_carta_de_coste_0_en_respuesta(self):
        g, tumba = montar(5104, turno=P1)
        carta = colocar(g, P1, TURIEL, Zone.MANO)
        g.aplicar(Action.jugar(carta.uid))
        respuestas = [a for a in g.acciones_legales(P0)
                      if a.uid == tumba.uid]
        self.assertTrue(respuestas, "la Tumba no se ofreció como respuesta")
        g.aplicar(respuestas[0])
        responder(g)
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        self.assertTrue([e for e in g.state.log.events
                         if e.tipo == "jugada_anulada"])

    def test_c206_anular_no_se_ofrece_contra_una_carta_de_coste_1(self):
        g, tumba = montar(5105, turno=P1)
        carta = colocar(g, P1, COSTE1, Zone.MANO)
        g.state.oro_de_prueba(P1)
        g.aplicar(Action.jugar(carta.uid))
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == tumba.uid], [])

    def test_c206_anular_no_se_ofrece_fuera_de_una_respuesta(self):
        g, tumba = montar(5106)
        self.assertEqual(modo(g, tumba, 2), [])

    def test_c206_el_modo_destruir_no_vale_como_respuesta(self):
        """ECL-004 Q3: en el Paso D solo se ofrece el modo `anular`; intentar
        el modo libre en esa ventana se rechaza sin mover nada."""
        from myl.engine import GameError

        g, tumba = montar(5109, turno=P1)
        victima = colocar(g, P1, TURIEL, Zone.LINEA_DEFENSA)
        carta = colocar(g, P1, TURIEL, Zone.MANO)
        g.aplicar(Action.jugar(carta.uid))
        self.assertEqual([a.objetivo for a in g.acciones_legales(P0)
                          if a.uid == tumba.uid], [2])
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(tumba.uid, objetivo=1))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    # -- límite compartido ----------------------------------------------
    def test_c206_los_dos_modos_comparten_el_limite_por_turno(self):
        g, tumba = montar(5107)
        victima = colocar(g, P1, TURIEL, Zone.LINEA_DEFENSA)
        g.aplicar(modo(g, tumba, 1)[0])
        responder(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(modo(g, tumba, 1), [])
        # Tampoco queda el modo de respuesta en el mismo turno.
        propia = colocar(g, P0, TURIEL, Zone.MANO)
        g.aplicar(Action.jugar(propia.uid))
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == tumba.uid], [])

    def test_c206_el_limite_no_alcanza_a_la_otra_clausula(self):
        g, tumba = montar(5108)
        victima = colocar(g, P1, TURIEL, Zone.LINEA_DEFENSA)
        g.aplicar(modo(g, tumba, 1)[0])
        responder(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        mano = relleno(g, P0, Zone.MANO, 1)
        self.assertTrue([a for a in activaciones(g, tumba)
                         if a.objetivo == 0], "Descartar para Robar 2 "
                        "debe seguir disponible")
        g.aplicar([a for a in activaciones(g, tumba) if a.objetivo == 0][0])
        responder(g, elegir=(mano[0].uid,))
        self.assertIs(mano[0].zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
