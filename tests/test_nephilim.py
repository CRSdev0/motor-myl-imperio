"""F4 D.CANT/D.KWTEMP: #163 Nephilim Titánico.

Un test por cláusula:

* Exhumar (impresa);
* una vez en tu turno, Destierra del FONDO del Castillo oponente tantas cartas
  como Aliados Titán controles y Roba dos;
* tus DEMÁS Aliados Titán ganan Indesterrable y aumentan su coste en un Oro en
  juego.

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
from myl.engine.cards import tiene_exhumar  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

P0, P1 = 0, 1
NEPHILIM = 163
TITAN = 164       # Titán Abismal
NO_TITAN = 77     # Aliado que no es Titán


def montar(seed=2700):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class NephilimTitanico163(PlantillaCartas):
    def test_c163_entrada_del_catalogo(self):
        e = self.assert_entrada(NEPHILIM, completo_carta=True)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        desterrar = act["programa"][0]
        self.assertEqual(desterrar["v"], "desterrar")
        self.assertEqual(desterrar["params"]["n"],
                         {"tipo": "conteo", "filtro": "nombre_titan",
                          "a": "propio"})
        self.assertEqual(desterrar["params"]["zonas"], ["fondo_castillo"])
        self.assertEqual(desterrar["params"]["a"], "rival")
        self.assertEqual(act["programa"][1]["params"]["n"], 2)
        cont = e["continuas"][0]
        self.assertTrue(cont["excluye_fuente"])
        self.assertEqual(cont["filtro"], {"nombre": "titan"})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "keyword", "keyword": "indesterrable"}])
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "en_juego")
        self.assertTrue(mod["objetivo"]["excluir_fuente"])

    def test_c163_tiene_exhumar(self):
        g = montar(2701)
        inst = colocar(g, P0, NEPHILIM, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))

    def test_c163_destierra_del_fondo_tantas_como_titanes_y_roba_dos(self):
        g = montar(2702)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nephilim)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(titan)
        otro_titan = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(otro_titan)
        fondo = list(g.state.jugadores[P1].castillo)[-3:]
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(activaciones(g, nephilim)[0])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 3)
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                         [c.uid for c in fondo])
        self.assertEqual(len(g.state.jugadores[P1].castillo), 9)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c163_sin_otros_titanes_cuenta_la_fuente(self):
        g = montar(2703)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nephilim)
        g.aplicar(activaciones(g, nephilim)[0])
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)

    def test_c163_otros_titanes_ganan_indesterrable_y_cuestan_mas(self):
        g = montar(2704)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nephilim)
        titan = colocar(g, P0, TITAN, Zone.LINEA_DEFENSA)
        otro = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, titan, registrar=False)
            & KW_INDESTERRABLE)
        self.assertFalse(
            C.keywords_con_auras(g, otro, registrar=False)
            & KW_INDESTERRABLE)
        self.assertFalse(
            C.keywords_con_auras(g, nephilim, registrar=False)
            & KW_INDESTERRABLE)
        self.assertEqual(g.coste_en_juego(titan),
                         g.db.get(titan.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(otro),
                         g.db.get(otro.def_id).coste_oro)
        # #164 Titan Abismal tambien es un Titan Aliado y aplica su propio
        # recargo a los DEMAS Titanes: el Nephilim recibe +1 de el, no de si
        # mismo.
        self.assertEqual(g.coste_en_juego(nephilim),
                         g.db.get(nephilim.def_id).coste_oro + 1)
        g.state.mover(nephilim, Zone.CEMENTERIO, razon="test_c163")
        self.assertFalse(
            C.keywords_con_auras(g, titan, registrar=False)
            & KW_INDESTERRABLE)
        self.assertEqual(g.coste_en_juego(titan),
                         g.db.get(titan.def_id).coste_oro)

    def test_c163_la_fuente_no_se_aplica_su_propia_aura(self):
        g = montar(2706)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nephilim)
        otro = colocar(g, P0, NO_TITAN, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(nephilim),
                         g.db.get(nephilim.def_id).coste_oro)
        self.assertEqual(g.coste_en_juego(otro),
                         g.db.get(otro.def_id).coste_oro)
        self.assertFalse(
            C.keywords_con_auras(g, nephilim, registrar=False)
            & KW_INDESTERRABLE)

    def test_c163_una_vez_por_turno(self):
        g = montar(2705)
        nephilim = colocar(g, P0, NEPHILIM, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(nephilim)
        g.aplicar(activaciones(g, nephilim)[0])
        self.assertEqual(activaciones(g, nephilim), [])


if __name__ == "__main__":
    unittest.main()
