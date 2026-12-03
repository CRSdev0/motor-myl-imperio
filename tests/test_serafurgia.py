"""F4 D.REST/D.CONTCEM: #263 Serafurgia.

Un test por cláusula:

* Destierra un Oro que controles; si lo haces, convierte una carta oponente de
  coste 3 o menos en un Oro sin habilidad y la mueve a tu Oro Pagado;
* puedes Desterrarlo de tu Cementerio para que una carta pierda su habilidad
  por el turno.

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

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402

P0, P1 = 0, 1
SERAFURGIA = 263
ORO = 227
BARATO = 158         # Aliado de coste 1
CARO = 122           # Aliado de coste 4


def montar(seed=8100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class Serafurgia263(PlantillaCartas):
    def test_c263_entrada_del_catalogo(self):
        e = self.assert_entrada(SERAFURGIA, completo_carta=True)
        res = e["resolucion_talisman"]
        ranura = res["objetivos_declaracion"][0]
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["filtro"], "coste_3_o_menos")
        desterrar, cond = res["programa"]
        self.assertEqual(desterrar["v"], "desterrar")
        self.assertEqual(desterrar["params"]["filtro"], "oro")
        self.assertEqual(cond["op"], "si")
        self.assertEqual(cond["condicion"],
                         {"tipo": "hecho_previo", "verbo": "desterrar",
                          "n": 1})
        convertir = cond["entonces"][0]
        self.assertEqual(convertir["v"], "convertir")
        self.assertEqual(convertir["params"]["a"], "oro")
        self.assertTrue(convertir["params"]["sin_habilidad"])
        self.assertEqual(convertir["params"]["zona"], "oro_pagado")
        act = e["activadas"][0]
        self.assertEqual(act["zona"], "cementerio")
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["programa"][0]["v"], "perder_habilidad")
        self.assertEqual(act["programa"][0]["params"]["duracion"],
                         "fin_de_turno")

    def test_c263_destierra_un_oro_y_convierte_la_carta_oponente(self):
        g = montar(8101)
        t = colocar(g, P0, SERAFURGIA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        oro = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        victima = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        # Con un unico candidato el Paso A lo autocaptura.
        if g.elecciones:
            self.assertEqual(g.elecciones[0].candidatos, (victima.uid,))
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertIs(oro.zona, Zone.DESTIERRO)
        self.assertIs(victima.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ORO)
        self.assertFalse(g.db.get(victima.def_id).habilidad.strip() == "")

    def test_c263_no_puede_elegir_una_carta_de_coste_4(self):
        g = montar(8102)
        t = colocar(g, P0, SERAFURGIA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        colocar(g, P0, ORO, Zone.RESERVA_ORO)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        otro = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        self.assertTrue(g.elecciones)
        candidatos = g.elecciones[0].candidatos
        self.assertIn(barato.uid, candidatos)
        self.assertIn(otro.uid, candidatos)
        self.assertNotIn(caro.uid, candidatos)

    def test_c263_sin_oro_que_desterrar_no_convierte(self):
        g = montar(8103)
        t = colocar(g, P0, SERAFURGIA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        victima = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ALIADO)

    def test_c263_desde_el_cementerio_silencia_por_el_turno(self):
        g = montar(8104)
        t = colocar(g, P0, SERAFURGIA, Zone.CEMENTERIO)
        g.registrar_habilidades_de(t)
        victima = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        acts = activaciones(g, t, P0)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, victima))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, victima))

    def test_c263_en_la_mano_no_activa_la_version_del_cementerio(self):
        g = montar(8105)
        t = colocar(g, P0, SERAFURGIA, Zone.MANO)
        g.registrar_habilidades_de(t)
        colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones(g, t, P0), [])


if __name__ == "__main__":
    unittest.main()
