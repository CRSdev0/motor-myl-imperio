"""F4 lote H: #246 Arcanistas.

Un test por cláusula:

* Indestructible / Indesterrable (palabras clave impresas; no se prueba aquí);
* al entrar, opcional: buscar un Talismán o Tótem de coste 2 o menos en tu
  Castillo y jugarlo sin pagar su coste;
* una vez por turno, Descartar una carta para Barajar una carta que no sea Oro o
  buscar una carta en tu Castillo y ponerla en tu mano (cubierta en
  ``test_cartas_oleada1_costes.py``).

El filtro de tipo y coste es genérico (``talisman_o_totem_coste_2_o_menos``).
Interpretación de IA (EDE), no ruling oficial: AMB-161.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

P0, P1 = 0, 1
ARCANISTAS = 246
TALISMAN2 = 24      # Estirpe Maldita, Talismán de coste 2 (roba 2)
TOTEM2 = 64         # El Abismo, Tótem de coste 2 sin ETB
TALISMAN3 = 61      # Sexto Sello, Talismán de coste 3


def montar(seed, *cartas, con_castillo_extra=True):
    g = partida(seed)
    g.primer_turno = False
    if con_castillo_extra:
        relleno(g, P0, Zone.CASTILLO, 4, permitir_conectadas=True)
    puestas = [colocar(g, P0, c, Zone.CASTILLO) for c in cartas]
    arcanistas = colocar(g, P0, ARCANISTAS, Zone.MANO)
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    return g, arcanistas, puestas


def jugar_y_declarar(g, arcanistas, aceptar=True, elegir=()):
    g.aplicar(Action.jugar(arcanistas.uid))
    if g.elecciones and g.elecciones[0].clave.startswith(
            "entrada:declarar_entrada"):
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos) if aceptar else ()))
    responder(g, elegir=elegir)


class Arcanistas246(PlantillaCartas):
    def test_c246_entrada_del_catalogo(self):
        e = self.assert_entrada(ARCANISTAS, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        paso = etb["pasos"][0]
        self.assertEqual(paso["v"], "buscar")
        self.assertEqual(paso["params"]["destino"], "jugar")
        self.assertTrue(paso["params"]["autorizar_jugar_desde_origen"])
        self.assertTrue(paso["params"]["sin_pagar_coste_impreso"])
        self.assertEqual(paso["params"]["filtro"],
                         "talisman_o_totem_coste_2_o_menos")

    def test_c246_etb_juega_un_talisman_de_coste_2_sin_pagar(self):
        g, arcanistas, (talisman,) = montar(5301, TALISMAN2)
        jugar_y_declarar(g, arcanistas, elegir=(talisman.uid,))
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual([e.datos.get("coste") for e in g.state.log.events
                          if e.tipo == "coste_pagado"], [3])
        self.assertTrue([e for e in g.state.log.events
                         if e.tipo == "jugada_sin_coste"])

    def test_c246_etb_juega_un_totem_de_coste_2_sin_pagar(self):
        g, arcanistas, (totem,) = montar(5302, TOTEM2)
        jugar_y_declarar(g, arcanistas, elegir=(totem.uid,))
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_c246_etb_no_ofrece_cartas_de_coste_3(self):
        g, arcanistas, (talisman,) = montar(5303, TALISMAN3)
        jugar_y_declarar(g, arcanistas)
        self.assertIs(talisman.zona, Zone.CASTILLO)

    def test_c246_etb_es_opcional_y_se_puede_declinar(self):
        g, arcanistas, (talisman,) = montar(5304, TALISMAN2)
        jugar_y_declarar(g, arcanistas, aceptar=False)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertIs(arcanistas.zona, Zone.LINEA_DEFENSA)

    def test_c246_etb_sin_candidatas_no_mueve_nada(self):
        g, arcanistas, _ = montar(5305, con_castillo_extra=False)
        relleno(g, P0, Zone.CASTILLO, 2, permitir_conectadas=True)
        castillo = [c.uid for c in g.state.jugadores[P0].zona(Zone.CASTILLO)]
        jugar_y_declarar(g, arcanistas)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].zona(
            Zone.CASTILLO)], castillo)

    def test_c246_etb_elige_entre_varios_talismanes_o_totems(self):
        g, arcanistas, (talisman, totem, t3) = montar(
            5307, TALISMAN2, TOTEM2, TALISMAN3)
        g.aplicar(Action.jugar(arcanistas.uid))
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        eleccion = g.elecciones[0]
        self.assertEqual(set(eleccion.candidatos), {talisman.uid, totem.uid})
        g.aplicar(Action.elegir_cartas((totem.uid,)))
        responder(g)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertIs(t3.zona, Zone.CASTILLO)

    def test_c246_etb_deja_resolver_el_talisman_jugado(self):
        """El Talismán buscado resuelve su propio efecto (roba 2)."""
        g, arcanistas, (talisman,) = montar(5306, TALISMAN2)
        mano = len(g.state.jugadores[P0].mano)
        jugar_y_declarar(g, arcanistas, elegir=(talisman.uid,))
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertGreaterEqual(len(g.state.jugadores[P0].mano), mano)


if __name__ == "__main__":
    unittest.main()
