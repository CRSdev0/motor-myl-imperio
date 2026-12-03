"""F4 lote K: #019 El Gran Descenso y su reimpresion #038 (Talisman).

Texto impreso (DB): «No puede ser Anulado. Destierra una carta que no sea
Oro. Si la carta Desterrada es de coste 2 o mas, puedes jugar una carta de
coste 1 de tu mano o Cementerio sin pagar su coste. De lo contrario, puedes
jugar una carta de coste 2 en vez de coste 1.»

Decision conservadora (AMB-171): «en vez de coste 1» sustituye la CARTA
permitida, no el coste (E.JUGAR2). La rama del Cementerio es una ranura
`jugable` opcional (coste 1 o 2) y la de la Mano se resuelve en el Paso E,
porque la zona privada no se declara como objetivo.

Un test por clausula (``test_c019_*`` / ``test_c038_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ayudas_lote_k import (  # noqa: E402
    P0,
    P1,
    aliado,
    jugar,
    montar,
    oro,
)
from plantilla_cartas import (  # noqa: E402
    Action,
    PlantillaCartas,
    Zone,
    colocar,
    entrada_de,
)

from myl.engine import GameError  # noqa: E402


def montar_019(seed, *, coste_exiliado=2):
    """Escena base: un Aliado de coste ``coste_exiliado`` del rival en juego."""
    g = montar(seed)
    return g, aliado(g, P1, coste_exiliado)


def sin_no_oro(g):
    """Deja el unico no-Oro en juego: el Talisman esta en la Mano."""
    for jugador in (P0, P1):
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                     Zone.LINEA_APOYO):
            g.state.jugadores[jugador].zona(zona).clear()


class GranDescenso019(PlantillaCartas):
    def test_c019_entrada_completa(self):
        e = self.assert_entrada(19, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        r = e["resolucion_talisman"]
        claves = [x["clave"] for x in r["objetivos_declaracion"]]
        self.assertEqual(claves, ["carta_no_oro", "jugable"])
        self.assertEqual(r["objetivos_declaracion"][0]["filtro"], "no_oro")
        self.assertEqual(r["objetivos_declaracion"][1]["zonas"], ["cementerio"])
        self.assertEqual(r["objetivos_declaracion"][1]["minimo"], 0)
        self.assertEqual(r["objetivos_declaracion"][1]["filtro"], "coste_1_o_2")

    def test_c019_destierra_una_carta_que_no_sea_oro(self):
        g, objetivo = montar_019(30001)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        razones = [e.datos["razon"] for e in g.state.log.of_type("mover")
                   if e.datos.get("carta") == objetivo.uid]
        self.assertEqual(razones, ["desterrada"])

    def test_c019_oro_no_es_candidato(self):
        g = montar(30002)
        sin_no_oro(g)
        unico_oro = oro(g, P1)
        # El unico Oro de la mesa no es objetivo: no hay no-Oro.
        t = colocar(g, P0, 19, Zone.MANO)
        self.assertNotIn(Action.jugar(t.uid), g.acciones_legales(P0))
        antes = (len(g.state.log.events), t.zona)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(t.uid))
        self.assertEqual((len(g.state.log.events), t.zona), antes)
        self.assertIs(unico_oro.zona, Zone.RESERVA_ORO)

    def test_c019_coste_2_juega_coste_1_de_la_mano(self):
        g, objetivo = montar_019(30003)
        en_mano = aliado(g, P0, 1, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_mano.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    def test_c019_coste_2_juega_coste_1_del_cementerio(self):
        g, objetivo = montar_019(30004)
        en_cementerio = aliado(g, P0, 1, Zone.CEMENTERIO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_cementerio.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_cementerio.zona, Zone.LINEA_DEFENSA)

    def test_c019_coste_2_no_juega_un_coste_2_del_cementerio(self):
        # Limite: con un Desterrado de coste 2 o mas solo vale la carta de
        # coste 1; la de coste 2 declarada no se juega (se resuelve en la
        # medida de lo posible, CP-041).
        g, objetivo = montar_019(30005)
        en_cementerio = aliado(g, P0, 2, Zone.CEMENTERIO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_cementerio.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_cementerio.zona, Zone.CEMENTERIO)

    def test_c019_coste_1_juega_coste_2_de_la_mano(self):
        # AMB-171: «De lo contrario, puedes jugar una carta de coste 2 en vez
        # de coste 1» = la carta permitida pasa a ser de coste 2, sin pagar.
        g, objetivo = montar_019(30006, coste_exiliado=1)
        en_mano = aliado(g, P0, 2, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_mano.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.LINEA_DEFENSA)

    def test_c019_coste_0_juega_coste_2(self):
        # Limite inferior: un Desterrado de coste 0 tambien cae en «lo
        # contrario».
        g, objetivo = montar_019(30007, coste_exiliado=0)
        en_mano = aliado(g, P0, 2, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_mano.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.LINEA_DEFENSA)

    def test_c019_coste_3_juega_coste_1(self):
        # Limite superior: «de coste 2 o mas» incluye 3.
        g, objetivo = montar_019(30008, coste_exiliado=3)
        en_mano = aliado(g, P0, 1, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[(en_mano.uid,)])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.LINEA_DEFENSA)

    def test_c019_no_ofrece_una_carta_de_coste_3(self):
        # Invalido: la carta permitida es de coste 1 (o 2 en la otra rama);
        # una de coste 3 no se ofrece ni se juega.
        g, objetivo = montar_019(30009)
        en_mano = aliado(g, P0, 3, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.MANO)

    def test_c019_jugar_es_opcional(self):
        g, objetivo = montar_019(30010)
        en_mano = aliado(g, P0, 1, Zone.MANO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t, respuestas=[()])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(en_mano.zona, Zone.MANO)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_c019_oro_del_cementerio_no_es_jugable_por_la_ranura(self):
        # Un Oro no tiene coste: no entra en «coste 1 o 2» aunque se pueda
        # jugar sin pagar.
        g, objetivo = montar_019(30011)
        el_oro = oro(g, P0, Zone.CEMENTERIO)
        t = colocar(g, P0, 19, Zone.MANO)
        jugar(g, t)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(el_oro.zona, Zone.CEMENTERIO)

    def test_c019_no_puede_ser_anulado(self):
        e = entrada_de(19)
        self.assertEqual(e["inmunidades"], ["anular"])

    def test_c038_reimpresion_comparte_el_diseno(self):
        diseno = entrada_de(19)
        reimpresion = entrada_de(38)
        self.assertEqual(diseno["nombre"], reimpresion["nombre"])
        for clave in ("texto", "resolucion_talisman", "inmunidades",
                      "completo", "completo_carta"):
            self.assertEqual(diseno[clave], reimpresion[clave], clave)


if __name__ == "__main__":
    unittest.main(verbosity=2)
