"""F4 D.CANT/D.REST: #266 Jinete de la Peste.

Un test por cláusula:

* Exhumar e Imbloqueable (impresas);
* una vez por turno, busca en UN Castillo dos cartas de distinto nombre y las
  Destierra; si controlas otro Jinete, además Roba una carta;
* si controlas cuatro Aliados Jinete, tu oponente no puede poner cartas en su
  Mano por efectos.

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

from myl.engine import efectos as E  # noqa: E402
from myl.engine import GameError  # noqa: E402
from myl.engine.cards import keywords_efectivas, tiene_exhumar  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402

P0, P1 = 0, 1
JINETE = 266
OTRO_JINETE = 269     # Jinete de la Muerte
JINETES = (266, 269, 268, 267)


def montar(seed=2600):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def activar(g, jinete, origen="castillo_propio"):
    g.aplicar(activaciones(g, jinete)[0])
    if g.elecciones and g.elecciones[0].parametro == "origen":
        g.aplicar(Action.elegir_opcion(origen))
    return g.elecciones[0]


def dos_nombres_distintos(g, jugador, candidatos):
    nombres = {}
    for uid in candidatos:
        inst = next(c for c in g.state.jugadores[jugador].castillo
                    if c.uid == uid)
        nombres[uid] = g.state.nombre_de(inst)
    primero = candidatos[0]
    segundo = next(uid for uid in candidatos
                   if nombres[uid] != nombres[primero])
    return (primero, segundo)


class JineteDeLaPeste266(PlantillaCartas):
    def test_c266_entrada_del_catalogo(self):
        e = self.assert_entrada(JINETE, completo_carta=True)
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        buscar = act["programa"][0]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["n"], 2)
        self.assertEqual(buscar["params"]["destino"], "destierro")
        self.assertEqual(buscar["params"]["origenes"],
                         ["castillo_propio", "castillo_rival"])
        self.assertEqual(buscar["params"]["filtro"],
                         "distinto_nombre_entre_ellas")
        cond = act["programa"][1]
        self.assertEqual(cond["op"], "si")
        self.assertEqual(cond["condicion"]["tipo"], "controlas_otro")
        self.assertEqual(cond["entonces"][0]["v"], "robar")
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "poner_en_mano")
        self.assertEqual(restr["alcance"], "oponente")
        self.assertEqual(restr["condiciones"][0]["filtro"], "jinete")

    def test_c266_tiene_exhumar_e_imbloqueable(self):
        g = montar(2601)
        inst = colocar(g, P0, JINETE, Zone.MANO)
        self.assertTrue(tiene_exhumar(inst))
        self.assertTrue(keywords_efectivas(inst) & KW_IMBLOQUEABLE)

    def test_c266_destierra_dos_cartas_de_distinto_nombre(self):
        g = montar(2602)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        eleccion = activar(g, j)
        sel = dos_nombres_distintos(g, P0, eleccion.candidatos)
        g.aplicar(Action.elegir_cartas(sel))
        self.assertEqual(len(g.state.jugadores[P0].destierro), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 10)

    def test_c266_no_permite_dos_cartas_del_mismo_nombre(self):
        g = montar(2603)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        # El mazo aleatorio ya no garantiza dos copias del mismo nombre al
        # crecer el catalogo conectado: se meten dos copias a proposito.
        colocar(g, P0, JINETE, Zone.CASTILLO)
        colocar(g, P0, JINETE, Zone.CASTILLO)
        eleccion = activar(g, j)
        nombres = {}
        for uid in eleccion.candidatos:
            inst = next(c for c in g.state.jugadores[P0].castillo
                        if c.uid == uid)
            nombres.setdefault(g.state.nombre_de(inst), []).append(uid)
        repetido = next(v for v in nombres.values() if len(v) >= 2)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((repetido[0], repetido[1])))
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)

    def test_c266_con_otro_jinete_roba_una(self):
        g = montar(2604)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        otro = colocar(g, P0, OTRO_JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(otro)
        mano = len(g.state.jugadores[P0].mano)
        eleccion = activar(g, j)
        g.aplicar(Action.elegir_cartas(
            dos_nombres_distintos(g, P0, eleccion.candidatos)))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c266_sin_otro_jinete_no_roba(self):
        g = montar(2605)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        mano = len(g.state.jugadores[P0].mano)
        eleccion = activar(g, j)
        g.aplicar(Action.elegir_cartas(
            dos_nombres_distintos(g, P0, eleccion.candidatos)))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c266_puede_buscar_en_el_castillo_rival(self):
        g = montar(2606)
        j = colocar(g, P0, JINETE, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(j)
        eleccion = activar(g, j, origen="castillo_rival")
        g.aplicar(Action.elegir_cartas(
            dos_nombres_distintos(g, P1, eleccion.candidatos)))
        self.assertEqual(len(g.state.jugadores[P1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 0)

    def test_c266_cuatro_jinetes_vetan_el_robo_por_efectos_del_rival(self):
        g = montar(2607)
        for numero in JINETES:
            inst = colocar(g, P0, numero, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(inst)
        self.assertEqual(E.robar(g, P1, n=1), [])
        self.assertEqual(len(g.state.jugadores[P1].mano), 0)
        # El controlador de los Jinetes sigue pudiendo robar.
        self.assertEqual(len(E.robar(g, P0, n=1)), 1)

    def test_c266_con_tres_jinetes_no_hay_veto(self):
        g = montar(2608)
        for numero in JINETES[:3]:
            inst = colocar(g, P0, numero, Zone.LINEA_DEFENSA)
            g.registrar_habilidades_de(inst)
        self.assertEqual(len(E.robar(g, P1, n=1)), 1)


if __name__ == "__main__":
    unittest.main()
