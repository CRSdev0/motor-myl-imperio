"""F4 D.CANT/D.COSTE: #164 Titán Abismal.

Un test por cláusula:

* Furia (impresa);
* al entrar en juego, juega una carta Titán de tu Cementerio reduciendo su
  coste en un Oro, hasta un mínimo de 1;
* tus DEMÁS Aliados Titán ganan 1 de Fuerza y aumentan su coste en un Oro en
  juego (y cesa al salir la fuente).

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
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402

P0, P1 = 0, 1
TITAN = 164
NEPHILIM = 163       # Aliado Titán de coste 2
NO_TITAN = 77        # Aliado que no es Titán


def montar(seed=2200):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class TitanAbismal164(PlantillaCartas):
    def test_c164_entrada_del_catalogo(self):
        e = self.assert_entrada(TITAN, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        buscar = etb["pasos"][0]
        self.assertEqual(buscar["v"], "buscar")
        p = buscar["params"]
        self.assertEqual(p["origen"], "cementerio_propio")
        self.assertEqual(p["destino"], "jugar")
        self.assertEqual(p["filtro"], "nombre_titan")
        self.assertTrue(p["autorizar_jugar_desde_origen"])
        self.assertEqual(p["reduccion_coste"], {"cantidad": 1, "minimo": 1})
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertTrue(cont["excluye_fuente"])
        self.assertEqual(cont["efectos"][0], {"tipo": "fuerza", "valor": 1})
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "en_juego")
        self.assertEqual(mod["objetivo"]["filtro"], "nombre_titan")
        self.assertTrue(mod["objetivo"]["excluir_fuente"])

    def test_c164_tiene_furia(self):
        g = montar(2201)
        inst = colocar(g, P0, TITAN, Zone.MANO)
        self.assertTrue(keywords_efectivas(inst) & KW_FURIA)

    def test_c164_juega_un_titan_del_cementerio_con_un_oro_menos(self):
        g = montar(2202)
        t = colocar(g, P0, TITAN, Zone.MANO)
        nephilim = colocar(g, P0, NEPHILIM, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].candidatos, (nephilim.uid,))
        g.aplicar(Action.elegir_cartas((nephilim.uid,)))
        responder(g)
        self.assertTrue(t.zona.en_juego)
        self.assertTrue(nephilim.zona.en_juego)
        # Nephilim cuesta 2: con el descuento se pagan 1.
        pagado = [e for e in g.state.log.events
                  if e.tipo == "coste_pagado"
                  and e.datos.get("carta") == nephilim.uid]
        self.assertEqual(pagado[-1].datos["coste"], 1)

    def test_c164_el_descuento_no_baja_de_uno(self):
        g = montar(2203)
        t = colocar(g, P0, TITAN, Zone.MANO)
        # Otra copia de Titán Abismal (coste 1) en el Cementerio: 1-1 = 1.
        otro = colocar(g, P0, TITAN, Zone.CEMENTERIO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        responder(g)
        self.assertTrue(otro.zona.en_juego)
        pagado = [e for e in g.state.log.events
                  if e.tipo == "coste_pagado"
                  and e.datos.get("carta") == otro.uid]
        self.assertEqual(pagado[-1].datos["coste"], 1)

    def test_c164_sin_titan_en_el_cementerio_no_hace_nada(self):
        g = montar(2204)
        t = colocar(g, P0, TITAN, Zone.MANO)
        colocar(g, P0, NO_TITAN, Zone.CEMENTERIO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        self.assertFalse(g.elecciones)
        self.assertTrue(t.zona.en_juego)

    def test_c164_los_demas_titanes_ganan_fuerza_y_cuestan_mas(self):
        g = montar(2205)
        t = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(t)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        base_n = g.db.get(nephilim.def_id).fuerza
        base_o = g.db.get(otro.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(nephilim), base_n + 1)
        self.assertEqual(g.fuerza_efectiva(otro), base_o)
        # La propia fuente no se alcanza ("tus DEMÁS Aliados Titán").
        self.assertEqual(g.fuerza_efectiva(t), g.db.get(t.def_id).fuerza)
        self.assertEqual(g.coste_en_juego(nephilim),
                         g.db.get(nephilim.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(otro),
                         g.db.get(otro.def_id).coste_oro)
        # #163 Nephilim Titanico tambien es un Titan Aliado conectado y su
        # aura recarga a los DEMAS Titanes: #164 recibe su +1 (no el suyo).
        self.assertEqual(g.coste_en_juego(t),
                         g.db.get(t.def_id).coste_oro + 1)
        # Al salir la fuente cesa el aura.
        g.state.mover(t, Zone.CEMENTERIO, razon="test_c164")
        self.assertEqual(g.fuerza_efectiva(nephilim), base_n)
        self.assertEqual(g.coste_en_juego(nephilim),
                         g.db.get(nephilim.def_id).coste_oro)


if __name__ == "__main__":
    unittest.main()
