"""F4 D.CANT/D.AURA2: #175 Escamas de Azi (Oro).

Un test por cláusula:

* al entrar en juego, elige entre Descarta una carta o Bota tres cartas para
  buscar un Oro o un Azi en tu Castillo y ponerlo en tu Mano;
* en tu Fase Final, Destierra y/o Baraja hasta dos cartas de los Cementerios;
* los Oros en juego ganan Indesterrable.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, partida,
    poner_oro_en_reserva, relleno,
)

from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ESCAMAS = 175
AZI = 151             # Azi Demoniaco (Aliado de nombre Azi)
NO_AZI = 24           # Talismán cualquiera
ORO = 227
RELLENO = 158


def montar(seed=4100):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def entrar(g):
    """Pone Escamas de Azi en juego por el camino real (dispara su ETB)."""
    oros = colocar(g, P0, ESCAMAS, Zone.MANO)
    g.state.oro_puesto_este_turno = False
    poner_oro_en_reserva(g, oros)
    return oros


class EscamasDeAzi175(PlantillaCartas):
    def test_c175_entrada_del_catalogo(self):
        e = self.assert_entrada(ESCAMAS, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "fase_final"])
        eleccion = e["programa"][0]["pasos"][0]
        self.assertEqual(eleccion["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in eleccion["opciones"]],
                         ["descartar", "botar"])
        descartar = eleccion["opciones"][0]["pasos"][0]
        self.assertEqual(descartar["op"], "si")
        self.assertEqual(descartar["condicion"]["tipo"], "cartas_en_mano")
        buscar = descartar["entonces"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["filtro"], "oro_o_azi")
        self.assertEqual(buscar["params"]["destino"], "mano")
        botar = eleccion["opciones"][1]["pasos"]
        self.assertEqual(botar[0]["v"], "botar")
        self.assertEqual(botar[0]["params"]["n"], 3)
        self.assertEqual(botar[1]["v"], "buscar")
        reparto = e["programa"][1]["pasos"][0]
        self.assertEqual(reparto["op"], "repartir")
        self.assertEqual(reparto["n"], 2)
        self.assertEqual(reparto["zonas"], ["cementerio"])
        self.assertEqual([v["v"] for v in reparto["verbos"]],
                         ["barajar", "desterrar"])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "oros_todos")
        self.assertEqual(cont["efectos"],
                         [{"tipo": "keyword", "keyword": "indesterrable"}])

    def test_c175_descarta_una_carta_y_busca_un_oro_o_azi(self):
        g = montar(4101)
        en_mano = colocar(g, P0, NO_AZI, Zone.MANO)
        azi = colocar(g, P0, AZI, Zone.CASTILLO)
        escamas = entrar(g)
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_opcion("descartar"))
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].clave, "buscar:0:castillo_propio")
        self.assertIn(azi.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((azi.uid,)))
        self.assertIs(en_mano.zona, Zone.CEMENTERIO)
        self.assertIs(azi.zona, Zone.MANO)
        self.assertIs(escamas.zona, Zone.RESERVA_ORO)

    def test_c175_bota_tres_cartas_y_busca(self):
        g = montar(4102)
        azi = colocar(g, P0, AZI, Zone.CASTILLO)
        castillo = len(g.state.jugadores[P0].castillo)
        entrar(g)
        g.aplicar(Action.elegir_opcion("botar"))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((azi.uid,)))
        self.assertIs(azi.zona, Zone.MANO)
        # Bota 3 y la búsqueda baraja el Castillo: solo comprobamos que bajó.
        self.assertLess(len(g.state.jugadores[P0].castillo), castillo)

    def test_c175_sin_mano_la_rama_de_descarte_no_busca(self):
        g = montar(4103)
        azi = colocar(g, P0, AZI, Zone.CASTILLO)
        entrar(g)
        g.aplicar(Action.elegir_opcion("descartar"))
        self.assertFalse(g.elecciones)
        self.assertIs(azi.zona, Zone.CASTILLO)

    def test_c175_la_busqueda_solo_acepta_oros_o_azi(self):
        g = montar(4104)
        otro = colocar(g, P0, RELLENO, Zone.CASTILLO)
        azi = colocar(g, P0, AZI, Zone.CASTILLO)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        entrar(g)
        g.aplicar(Action.elegir_opcion("botar"))
        candidatos = set(g.elecciones[0].candidatos)
        self.assertIn(azi.uid, candidatos)
        self.assertIn(oro.uid, candidatos)
        self.assertNotIn(otro.uid, candidatos)
        for uid in candidatos:
            inst = next(c for c in g.state.jugadores[P0].castillo
                        if c.uid == uid)
            d = g.db.get(inst.def_id)
            self.assertTrue(
                d.tipo is CardType.ORO or "azi" in d.nombre.casefold(),
                d.nombre)

    def test_c175_fase_final_destierra_y_baraja_hasta_dos(self):
        g = montar(4105)
        entrar(g)
        if g.elecciones:
            g.aplicar(Action.elegir_opcion("botar"))
            if g.elecciones:
                g.aplicar(Action.elegir_cartas(()))
        barajada = colocar(g, P0, RELLENO, Zone.CEMENTERIO)
        desterrada = colocar(g, P1, RELLENO, Zone.CEMENTERIO)
        g.state.tp = TP.INICIO_FASE_FINAL
        g._resolver_no_decision(TP.INICIO_FASE_FINAL)
        self.assertTrue(g.elecciones)
        self.assertTrue(g.elecciones[0].clave.startswith("repartir"))
        # Barajar la primera y luego desterrar la segunda.
        g.aplicar(Action.elegir_cartas((barajada.uid,)))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((barajada.uid,)))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((desterrada.uid,)))
            if g.elecciones:
                g.aplicar(Action.elegir_cartas((desterrada.uid,)))
        self.assertIs(barajada.zona, Zone.CASTILLO)
        self.assertIs(desterrada.zona, Zone.DESTIERRO)

    def test_c175_los_oros_en_juego_ganan_indesterrable(self):
        g = montar(4106)
        escamas = entrar(g)
        if g.elecciones:
            g.aplicar(Action.elegir_opcion("botar"))
            if g.elecciones:
                g.aplicar(Action.elegir_cartas(()))
        propio = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        rival = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        for oro in (escamas, propio, rival):
            self.assertTrue(
                C.keywords_con_auras(g, oro, registrar=False)
                & KW_INDESTERRABLE)
        # Un Aliado no recibe el aura.
        aliado = colocar(g, P0, RELLENO, Zone.LINEA_DEFENSA)
        self.assertFalse(
            C.keywords_con_auras(g, aliado, registrar=False)
            & KW_INDESTERRABLE)


if __name__ == "__main__":
    unittest.main()
