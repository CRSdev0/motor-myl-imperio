"""F4 D.COSTE/D.FUERZA: #146 Cuerno de Titán.

Un test por cláusula:

* una vez por turno, puedes Descartar una carta de tu Mano para buscar una
  carta Titán en tu Castillo y ponerla en tu Mano;
* y aumentar o disminuir en un Oro el coste de hasta una carta en juego;
* tus Aliados Titán ganan 1 de Fuerza.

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
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

P0, P1 = 0, 1
CUERNO = 146
TITAN = 164
NO_TITAN = 32
BARATO = 158


def montar(seed=3400):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def activar(g, cuerno, opcion, objetivo, titan):
    acc = next(a for a in activaciones(g, cuerno) if a.objetivo == opcion)
    g.aplicar(acc)
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(
        () if objetivo is None else (objetivo.uid,)))
    if g.elecciones:
        g.aplicar(Action.elegir_cartas((titan.uid,)))


class CuernoDeTitan146(PlantillaCartas):
    def test_c146_entrada_del_catalogo(self):
        e = self.assert_entrada(CUERNO, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"]["accion"], "descartar")
        opciones = {o["id"]: o for o in act["opciones"]}
        self.assertEqual(set(opciones), {"aumentar", "disminuir"})
        for o in opciones.values():
            self.assertEqual(o["objetivos_declaracion"][0]["minimo"], 0)
            paso = o["programa"][1]
            self.assertEqual(paso["v"], "modificar_coste_en_juego")
            self.assertEqual(paso["params"]["duracion"], "permanente")
        self.assertEqual(opciones["aumentar"]["programa"][1]["params"]["signo"],
                         "aumentar")
        self.assertEqual(opciones["disminuir"]["programa"][1]["params"]["signo"],
                         "disminuir")
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["filtro"], {"nombre": "titan"})
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])

    def test_c146_descarta_busca_titan_y_sube_el_coste(self):
        g = montar(3401)
        c = colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        descarte = colocar(g, P0, NO_TITAN, Zone.MANO)
        titan = colocar(g, P0, TITAN, Zone.CASTILLO)
        objetivo = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        base = g.db.get(objetivo.def_id).coste_oro
        activar(g, c, 0, objetivo, titan)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(titan.zona, Zone.MANO)
        self.assertEqual(g.coste_en_juego(objetivo), base + 1)

    def test_c146_puede_disminuir_el_coste(self):
        g = montar(3402)
        c = colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, NO_TITAN, Zone.MANO)
        titan = colocar(g, P0, TITAN, Zone.CASTILLO)
        objetivo = colocar(g, P0, BARATO, Zone.LINEA_DEFENSA)
        activar(g, c, 1, objetivo, titan)
        self.assertEqual(g.coste_en_juego(objetivo), 0)

    def test_c146_puede_no_ajustar_ninguna_carta(self):
        g = montar(3403)
        c = colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, NO_TITAN, Zone.MANO)
        titan = colocar(g, P0, TITAN, Zone.CASTILLO)
        objetivo = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        base = g.db.get(objetivo.def_id).coste_oro
        activar(g, c, 0, None, titan)
        self.assertIs(titan.zona, Zone.MANO)
        self.assertEqual(g.coste_en_juego(objetivo), base)

    def test_c146_el_ajuste_es_indefinido(self):
        g = montar(3404)
        c = colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, NO_TITAN, Zone.MANO)
        titan = colocar(g, P0, TITAN, Zone.CASTILLO)
        objetivo = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        base = g.db.get(objetivo.def_id).coste_oro
        activar(g, c, 0, objetivo, titan)
        self.assertEqual(g.coste_en_juego(objetivo), base + 1)
        g.state.expirar_efectos_fin_turno()
        # DAR 07:79-81: sin duracion es indefinido (solo la Fuerza caduca).
        self.assertEqual(g.coste_en_juego(objetivo), base + 1)

    def test_c146_los_aliados_titan_ganan_1_de_fuerza(self):
        g = montar(3405)
        colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        base_t = g.db.get(titan.def_id).fuerza
        base_o = g.db.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(titan), base_t + 1)
        self.assertEqual(g.fuerza_efectiva(otro), base_o)

    def test_c146_una_vez_por_turno(self):
        g = montar(3406)
        c = colocar(g, P0, CUERNO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(c)
        colocar(g, P0, NO_TITAN, Zone.MANO)
        titan = colocar(g, P0, TITAN, Zone.CASTILLO)
        objetivo = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        activar(g, c, 0, objetivo, titan)
        self.assertEqual(activaciones(g, c), [])


if __name__ == "__main__":
    unittest.main()
