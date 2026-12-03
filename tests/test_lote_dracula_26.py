"""Lote 25 de la edicion Dracula: #1116 Monjas de Budapest.

Clausulas:
* al entrar, juega hasta dos Totems de tu Cementerio cuyos costes sumen 3 o
  menos, sin pagar su coste;
* en tu Vigilia, una vez por turno, Baraja y/o Destierra hasta tres cartas de
  los Cementerios.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
MONJAS = 1116
TOTEM1 = 1048        # Totem de coste 1
TOTEM2 = 1211        # Totem de coste 2
TOTEM2B = 1085       # Totem de coste 2, distinto nombre
TOTEM3 = 1126        # Totem de coste 3
TOTEM5 = 1125        # Totem de coste 5


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def jugar_monjas(g):
    monjas = colocar_dracula(g, P0, MONJAS, Zone.MANO)
    jugar_dracula(g, monjas)
    return monjas


class MonjasDeBudapest1116(PlantillaDracula):
    def test_c1116_entrada_del_catalogo(self):
        e = self.assert_entrada(1116, completo_carta=True)
        buscar = e["programa"][0]["pasos"][0]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["n"], 2)
        self.assertEqual(buscar["params"]["origen"], "cementerio_propio")
        self.assertEqual(buscar["params"]["destino"], "jugar")
        self.assertEqual(buscar["params"]["filtro"], "totem")
        self.assertEqual(buscar["params"]["suma_coste_max"], 3)
        self.assertTrue(buscar["params"]["hasta"])
        self.assertTrue(buscar["params"]["autorizar_jugar_desde_origen"])
        self.assertTrue(buscar["params"]["sin_pagar_coste_impreso"])

    def test_c1116_juega_dos_totems_suma_tres_sin_coste(self):
        g = partida_dracula(111601)
        t1 = poner(g, P0, TOTEM1, Zone.CEMENTERIO)
        t2 = poner(g, P0, TOTEM2, Zone.CEMENTERIO)
        monjas = jugar_monjas(g)
        responder_dracula(g, elegir=[t1.uid, t2.uid])
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertIs(t2.zona, Zone.LINEA_APOYO)
        self.assertIs(monjas.zona, Zone.LINEA_DEFENSA)
        pagos = [e.datos["coste"] for e in g.state.log.events
                 if e.tipo == "coste_pagado"]
        self.assertEqual(pagos, [4])

    def test_c1116_rechaza_dos_totems_de_coste_2(self):
        g = partida_dracula(111602)
        t1 = poner(g, P0, TOTEM1, Zone.CEMENTERIO)
        a = poner(g, P0, TOTEM2, Zone.CEMENTERIO)
        b = poner(g, P0, TOTEM2B, Zone.CEMENTERIO)
        jugar_monjas(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((a.uid, b.uid)))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        responder_dracula(g, elegir=[t1.uid, a.uid])
        self.assertIs(t1.zona, Zone.LINEA_APOYO)
        self.assertIs(a.zona, Zone.LINEA_APOYO)

    def test_c1116_puede_jugar_cero(self):
        g = partida_dracula(111603)
        t1 = poner(g, P0, TOTEM1, Zone.CEMENTERIO)
        monjas = jugar_monjas(g)
        responder_dracula(g, vaciar=True)
        self.assertIs(t1.zona, Zone.CEMENTERIO)
        self.assertIs(monjas.zona, Zone.LINEA_DEFENSA)

    def test_c1116_un_totem_de_coste_3_es_legal(self):
        g = partida_dracula(111604)
        t3 = poner(g, P0, TOTEM3, Zone.CEMENTERIO)
        jugar_monjas(g)
        responder_dracula(g, elegir=[t3.uid])
        self.assertIs(t3.zona, Zone.LINEA_APOYO)

    def test_c1116_un_totem_de_coste_5_no_es_legal(self):
        g = partida_dracula(111605)
        t5 = poner(g, P0, TOTEM5, Zone.CEMENTERIO)
        jugar_monjas(g)
        responder_dracula(g)
        self.assertIs(t5.zona, Zone.CEMENTERIO)

    def test_c1116_activada_baraja_y_desterra(self):
        g = partida_dracula(111606)
        monjas = colocar_dracula(g, P0, MONJAS, Zone.LINEA_DEFENSA)
        propios = [poner(g, P0, TOTEM1, Zone.CEMENTERIO)]
        rivales = [poner(g, P1, TOTEM2, Zone.CEMENTERIO)]
        from plantilla_dracula import activaciones_dracula

        acc = [x for x in activaciones_dracula(g, monjas, P0)
               if x.objetivo == 0 or x.objetivo is None]
        g.aplicar(acc[0])
        # Repartir: una barajada propia y una desterrada rival.
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if not e.clave.startswith("repartir"):
                break
            verbo = e.clave.rsplit(":", 1)[-1]
            quiero = ((propios[0].uid,) if verbo == "barajar"
                      else (rivales[0].uid,))
            g.aplicar(Action.elegir_cartas(quiero))
            if (g.elecciones and g.elecciones[0].clave == e.clave
                    and tuple(g.elecciones[0].eleccion_uids) == quiero):
                g.aplicar(Action.elegir_cartas(quiero))
        self.assertIs(propios[0].zona, Zone.CASTILLO)
        self.assertIs(rivales[0].zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
