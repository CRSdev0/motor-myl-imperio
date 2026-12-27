"""F4 D.COSTE/D.KWTEMP: #178 Arturo de Bretaña.

Un test por cláusula:

* al entrar, puedes buscar hasta dos Armas en tu Castillo y/o Cementerio y
  jugarlas reduciendo su coste en un Oro (mínimo 1) o ponerlas en tu mano;
* una vez por turno, puedes hacer que un Arma en tu Cementerio gane Exhumar por
  el turno.

Interpretación de IA (EDE), no ruling oficial. AMB-109.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

P0, P1 = 0, 1
ARTURO = 178
ARMA = 264          # Lanza de Exorcista, Arma de coste 2


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=10, modo=None):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(modo or e.opciones[0]))
            modo = None
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.candidatos[:max(e.minimo, 1)])))


class ArturoDeBretana178(PlantillaCartas):
    def test_c178_entrada_del_catalogo(self):
        e = self.assert_entrada(ARTURO, completo_carta=True)
        etb = e["programa"][0]["pasos"][0]
        self.assertEqual(etb["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in etb["opciones"]],
                         ["jugar", "mano", "jugar_una_y_mano_otra"])
        modo_jugar = etb["opciones"][0]["pasos"][0]["params"]
        self.assertEqual(modo_jugar["destino"], "jugar")
        self.assertEqual(modo_jugar["reduccion_coste"],
                         {"cantidad": 1, "minimo": 1})
        act = e["activadas"][0]
        params = act["programa"][0]["params"]
        self.assertEqual(params["keyword"], "exhumar")
        self.assertEqual(act["objetivos_declaracion"][0]["zonas"], ["cementerio"])

    def test_c178_etb_pone_las_armas_en_la_mano(self):
        g = montar(2601)
        arturo = colocar(g, P0, ARTURO, Zone.MANO)
        arma = colocar(g, P0, ARMA, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(arturo.uid))
        resolver(g, modo="mano")
        self.assertIs(arma.zona, Zone.MANO)

    def test_c178_etb_juega_el_arma_con_descuento(self):
        g = montar(2602)
        arturo = colocar(g, P0, ARTURO, Zone.MANO)
        arma = colocar(g, P0, ARMA, Zone.CASTILLO)
        portador = colocar(g, P0, -1, Zone.LINEA_DEFENSA)
        # 1 (Arturo) + 1 (Arma de coste 2 con -1) = 2 Oros.
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(arturo.uid))
        resolver(g, modo="jugar")
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador.armas)

    def test_c178_activada_da_exhumar_a_un_arma_del_cementerio(self):
        g = montar(2603)
        arturo = colocar(g, P0, ARTURO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(arturo)
        arma = colocar(g, P0, ARMA, Zone.CEMENTERIO)
        acts = [a for a in g.acciones_legales(P0) if a.uid == arturo.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertTrue(g._tiene_exhumar(arma))

    def test_c178_la_activada_es_una_vez_por_turno(self):
        g = montar(2604)
        arturo = colocar(g, P0, ARTURO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(arturo)
        colocar(g, P0, ARMA, Zone.CEMENTERIO)
        g.aplicar([a for a in g.acciones_legales(P0)
                   if a.uid == arturo.uid][0])
        resolver(g)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == arturo.uid], [])

    def test_c178_sin_armas_en_el_cementerio_no_se_ofrece(self):
        g = montar(2605)
        arturo = colocar(g, P0, ARTURO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(arturo)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == arturo.uid], [])


if __name__ == "__main__":
    unittest.main()
