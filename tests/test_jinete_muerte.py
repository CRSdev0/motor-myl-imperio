"""F4 D.CANT/D.KWTEMP: #269 Jinete de la Muerte.

Un test por cláusula:

* Exhumar e Indesterrable (impresas);
* una vez por turno, si está en tu Destierro, puedes Barajarlo con hasta otro
  Jinete de ahí;
* una vez por turno, Destierra una carta que no sea Oro; si controlas cuatro
  Aliados Jinete, en vez de eso, las cartas que no sean Jinete ni Oro pierden
  su habilidad y son Destruidas.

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
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_INDESTERRABLE  # noqa: E402

P0, P1 = 0, 1
JINETE = 269
OTRO_JINETE = 266
JINETES = (266, 268, 267)
NO_ORO = 33          # Aliado de coste 3
ORO = 227
INDESTRUCTIBLE = 77  # Aliado Indestructible


def montar(seed=3200):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class JineteDeLaMuerte269(PlantillaCartas):
    def test_c269_entrada_del_catalogo(self):
        e = self.assert_entrada(JINETE, completo_carta=True)
        act = {a["clave"]: a for a in e["activadas"]}
        self.assertEqual(len(act), 2)
        barajar = act["activada:jinete_muerte_baraja_desde_destierro"]
        self.assertEqual(barajar["zona"], "destierro")
        self.assertTrue(barajar["una_vez_por_turno"])
        self.assertEqual(barajar["programa"][0]["params"]["carta"], "fuente")
        self.assertEqual(barajar["programa"][0]["params"]["objetivo"],
                         "destierro")
        segundo = barajar["programa"][1]["params"]
        self.assertEqual(segundo["objetivo"], "destierro")
        self.assertEqual(segundo["filtro"], "jinete")
        self.assertTrue(segundo["hasta"])
        barrido = act["activada:jinete_muerte_destierra_o_barre_jinetes"]
        self.assertTrue(barrido["una_vez_por_turno"])
        paso = barrido["programa"][0]
        self.assertEqual(paso["op"], "si")
        self.assertEqual(paso["condicion"]["filtro"], {"nombre": "jinete"})
        self.assertEqual(paso["si_no"][0]["v"], "desterrar")
        self.assertEqual(paso["si_no"][0]["params"]["filtro"], "no_oro")
        self.assertEqual([p["v"] for p in paso["entonces"]],
                         ["perder_habilidad", "destruir"])
        for p in paso["entonces"]:
            self.assertTrue(p["params"]["todas"])
            self.assertEqual(p["params"]["filtro"], "no_jinete_ni_oro")

    def test_c269_tiene_exhumar_e_indesterrable(self):
        g = montar(3201)
        inst = colocar(g, P0, JINETE, Zone.MANO)
        self.assertTrue(keywords_efectivas(inst) & KW_EXHUMAR)
        self.assertTrue(keywords_efectivas(inst) & KW_INDESTERRABLE)

    def test_c269_desde_el_destierro_se_baraja_con_otro_jinete(self):
        g = montar(3202)
        j = colocar(g, P0, JINETE, Zone.DESTIERRO)
        g.registrar_habilidades_de(j)
        otro = colocar(g, P0, OTRO_JINETE, Zone.DESTIERRO)
        colocar(g, P0, NO_ORO, Zone.DESTIERRO)   # no es Jinete
        acc = activaciones(g, j)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        self.assertIs(j.zona, Zone.CASTILLO)
        self.assertEqual(g.elecciones[0].candidatos, (otro.uid,))
        g.aplicar(Action.elegir_cartas((otro.uid,)))
        self.assertIs(otro.zona, Zone.CASTILLO)

    def test_c269_desde_el_destierro_puede_barajar_solo_el_mismo(self):
        g = montar(3203)
        j = colocar(g, P0, JINETE, Zone.DESTIERRO)
        g.registrar_habilidades_de(j)
        g.aplicar(activaciones(g, j)[0])
        self.assertIs(j.zona, Zone.CASTILLO)
        # Sin otro Jinete en el Destierro, la segunda barajada ("hasta") no
        # abre eleccion: se resolvio solo el propio.
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)

    def test_c269_sin_cuatro_jinetes_destierra_una_carta_no_oro(self):
        g = montar(3204)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        victima = colocar(g, P1, NO_ORO, Zone.LINEA_DEFENSA)
        oro = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        g.aplicar(activaciones(g, j)[0])
        self.assertTrue(g.elecciones)
        self.assertNotIn(oro.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c269_con_cuatro_jinetes_barre_no_jinetes_ni_oros(self):
        g = montar(3205)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        for numero in JINETES:
            x = colocar(g, P0, numero, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(x)
        propio = colocar(g, P0, NO_ORO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, NO_ORO, Zone.LINEA_DEFENSA)
        oro = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        g.aplicar(activaciones(g, j)[0])
        self.assertFalse(g.elecciones)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        for numero in JINETES:
            self.assertTrue(any(
                c.def_id == next(d for d in g.db.all()
                                 if d.numero == f"{numero:03d}").id
                and c.zona is Zone.LINEA_DEFENSA
                for c in g.state.jugadores[P0].linea_defensa))

    def test_c269_el_barrido_silencia_antes_de_destruir(self):
        g = montar(3206)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        for numero in JINETES:
            x = colocar(g, P0, numero, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(x)
        blindado = colocar(g, P1, INDESTRUCTIBLE, Zone.LINEA_DEFENSA)
        # Moloch es Indestructible: solo muere si el barrido le quita antes la
        # habilidad (el orden del texto es "pierden su habilidad Y son
        # Destruidas").
        self.assertFalse(C.silenciada(g, blindado))
        g.aplicar(activaciones(g, j)[0])
        self.assertIs(blindado.zona, Zone.CEMENTERIO)

    def test_c269_una_vez_por_turno(self):
        g = montar(3207)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        colocar(g, P1, NO_ORO, Zone.LINEA_DEFENSA)
        g.aplicar(activaciones(g, j)[0])
        self.assertEqual(activaciones(g, j), [])


if __name__ == "__main__":
    unittest.main()
