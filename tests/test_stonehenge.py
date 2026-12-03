"""F4 D.COSTE/D.CANT: #200 Stonehenge.

Un test por cláusula:

* no puedes controlar más de una copia (`limites: controlar_copias`);
* puedes Descartar una carta de la Mano para reducir su coste en 1 Oro
  (decisión opcional antes del pago) y, si no descartas, pagas el impreso;
* en tu Vigilia, una vez por turno, Botar dos cartas para subir una carta que
  no sea Talismán de tu Cementerio a tu mano.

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
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
STONEHENGE = 200


def montar(seed=1700):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def preparar_mano(g, oro=2):
    t = colocar(g, P0, STONEHENGE, Zone.MANO)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return t


class Stonehenge200(PlantillaCartas):
    def test_c200_entrada_del_catalogo(self):
        e = self.assert_entrada(STONEHENGE, completo_carta=True)
        self.assertEqual(e["limites"][0]["tipo"], "controlar_copias")
        self.assertEqual(e["limites"][0]["n"], 1)
        self.assertEqual(e["reduccion_por_descarte"]["n"], 1)
        act = e["activadas"][0]
        self.assertEqual(act["momentos"], ["vigilia_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"]["accion"], "botar")
        self.assertEqual(act["coste"]["n"], 2)
        subir = act["programa"][0]
        self.assertEqual(subir["v"], "subir")
        self.assertEqual(subir["params"]["filtro"], "no_talisman")

    def test_c200_descartar_reduce_el_coste_en_un_oro(self):
        g = montar(1701)
        t = preparar_mano(g)
        spare = colocar(g, P0, 24, Zone.MANO)
        oro_antes = g.state.jugadores[P0].n_oro_total("")
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].parametro, "seleccion")
        self.assertIn(spare.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((spare.uid,)))
        responder(g)
        self.assertIs(spare.zona, Zone.CEMENTERIO)
        self.assertTrue(t.zona.en_juego)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), oro_antes - 1)

    def test_c200_sin_descartar_paga_el_coste_impreso(self):
        g = montar(1702)
        t = preparar_mano(g)
        spare = colocar(g, P0, 24, Zone.MANO)
        oro_antes = g.state.jugadores[P0].n_oro_total("")
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas(()))
        responder(g)
        self.assertIs(spare.zona, Zone.MANO)
        self.assertTrue(t.zona.en_juego)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), oro_antes - 2)

    def test_c200_no_puedes_controlar_mas_de_una_copia(self):
        g = montar(1703)
        colocar(g, P0, STONEHENGE, Zone.LINEA_APOYO)
        segunda = colocar(g, P0, STONEHENGE, Zone.MANO)
        self.assertFalse(g.puede_entrar_en_juego(segunda, P0)[0])
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        ofrecidas = [a.uid for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertNotIn(segunda.uid, ofrecidas)

    def test_c200_activada_bota_dos_y_sube_una_no_talisman(self):
        g = montar(1704)
        pozo = colocar(g, P0, STONEHENGE, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(pozo)
        aliado = colocar(g, P0, 33, Zone.CEMENTERIO)
        talisman = colocar(g, P0, 24, Zone.CEMENTERIO)
        castillo = len(g.state.jugadores[P0].castillo)
        acc = [a for a in activaciones(g, pozo) if a.objetivo in (0, None)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        self.assertEqual(g.elecciones[0].parametro, "seleccion")
        self.assertIn(aliado.uid, g.elecciones[0].candidatos)
        self.assertNotIn(talisman.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        self.assertIn(aliado.uid, [c.uid for c in g.state.jugadores[P0].mano])
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo - 2)

    def test_c200_activada_una_vez_por_turno(self):
        g = montar(1705)
        pozo = colocar(g, P0, STONEHENGE, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(pozo)
        colocar(g, P0, 33, Zone.CEMENTERIO)
        acc = [a for a in activaciones(g, pozo) if a.objetivo in (0, None)]
        g.aplicar(acc[0])
        responder(g)
        self.assertEqual(
            [a for a in activaciones(g, pozo) if a.objetivo in (0, None)], [])


if __name__ == "__main__":
    unittest.main()
