"""F4 D.CONVERTIR/D.COSTE: #067 Behemot Colosal.

Un test por cláusula:

* al entrar, elige coste (Descartar o Destruir una de tus cartas) y efecto
  (Robar dos o Destruir una de coste 2 o menos), mediante modos con coste;
* una vez por turno, pone en juego un Aliado de cualquier Cementerio como un
  Aliado Bestia sin habilidad.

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
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType, conversion_de  # noqa: E402

P0, P1 = 0, 1
BEHEMOT = 67
ALIADO = 88          # sin entrada
ALIADO_ETB = 118     # Furfur (ETB)
CARO = 1             # Miguel, coste 3


def montar(seed=1460):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        el = (tuple(e.eleccion_uids) if e.eleccion_uids
              else tuple(e.candidatos[:max(e.minimo, 0)]))
        g.aplicar(Action.elegir_cartas(el))


def jugar(g, modo):
    b = colocar(g, P0, BEHEMOT, Zone.MANO)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(b.uid))
    e = g.elecciones[0]
    # El ETB es opcional: primero se declara que se usa.
    if e.clave.startswith("entrada:declarar_entrada"):
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        e = g.elecciones[0]
    assert e.tipo.value == "opcion", e.clave
    g.aplicar(Action.elegir_opcion(modo))
    return b


class BehemotColosal067(PlantillaCartas):
    def test_c067_entrada_del_catalogo(self):
        e = self.assert_entrada(BEHEMOT, completo_carta=True)
        etb = e["programa"][0]
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["descartar_y_robar", "descartar_y_destruir",
                          "destruir_y_robar", "destruir_y_destruir"])
        for m in modos:
            self.assertIn(m["coste"]["accion"], ("descartar", "destruir"))
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["programa"][0]["v"], "poner_en_juego")
        self.assertTrue(
            act["programa"][0]["params"]["conversion"]["sin_habilidad"])

    def test_c067_etb_es_opcional_y_se_puede_declinar(self):
        # Regresión (auditoría 4b7af04): el texto dice «puedes Descartar o
        # Destruir...»; el ETB debe poder declinarse sin pagar nada.
        g = montar(1466)
        b = colocar(g, P0, BEHEMOT, Zone.MANO)
        g.state.oro_de_prueba(P0)
        mano_antes = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(b.uid))
        if not g.elecciones:
            self.fail("el ETB no abrió una elección para poder declinar")
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        # Ni descarte ni robo: la Mano queda con Behemot ya jugado (-1).
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes - 1)

    # ------------------------------------------------------------------
    # ETB: coste + efecto
    # ------------------------------------------------------------------
    def test_c067_descartar_para_robar_dos(self):
        g = montar(1461)
        descartada = colocar(g, P0, ALIADO, Zone.MANO)
        mano = len(g.state.jugadores[P0].mano)
        jugar(g, "descartar_y_robar")
        resolver(g)
        self.assertIs(descartada.zona, Zone.CEMENTERIO)
        # +1 (Behemot a la mano) -1 (jugado) -1 (descarte) +2 (robo)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c067_destruir_para_robar_dos(self):
        g = montar(1462)
        propia = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        mano = len(g.state.jugadores[P0].mano)
        jugar(g, "destruir_y_robar")
        resolver(g)
        self.assertIs(propia.zona, Zone.CEMENTERIO)
        # +1 (Behemot a la mano) -1 (jugado) +2 (robo)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    def test_c067_descardar_para_destruir_una_de_coste_2_o_menos(self):
        g = montar(1463)
        colocar(g, P0, ALIADO, Zone.MANO)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        cara = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        jugar(g, "descartar_y_destruir")
        e = g.elecciones[0]
        self.assertIn(victima.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        resolver(g)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # Activada: Bestia sin habilidad
    # ------------------------------------------------------------------
    def test_c067_activada_pone_un_aliado_del_cementerio_como_bestia(self):
        g = montar(1464)
        b = colocar(g, P0, BEHEMOT, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
        objetivo = colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        acts = [a for a in g.acciones_legales(P0) if a.uid == b.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ALIADO)
        self.assertTrue(conversion_de(objetivo) is not None)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c067_la_carta_puesta_entra_sin_disparar_su_etb(self):
        g = montar(1465)
        b = colocar(g, P0, BEHEMOT, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
        objetivo = colocar(g, P1, ALIADO_ETB, Zone.CEMENTERIO)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == b.uid][0])
        resolver(g)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        etb = [ev for ev in g.state.log.events
               if ev.tipo == "etb_dispara"
               and ev.datos.get("carta") == objetivo.uid]
        self.assertEqual(etb, [])

    def test_c067_es_una_vez_por_turno(self):
        g = montar(1466)
        b = colocar(g, P0, BEHEMOT, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(b)
        colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        g.aplicar([a for a in g.acciones_legales(P0) if a.uid == b.uid][0])
        resolver(g)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == b.uid], [])


if __name__ == "__main__":
    unittest.main()
