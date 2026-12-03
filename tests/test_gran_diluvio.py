"""F4 D.COSTE + D.ELIGERIVAL: #021 Gran Diluvio (#040 es su reimpresion).

Texto (BD, `CardDb`):
«Descarta hasta dos cartas para reducir su coste en esa misma cantidad de Oros.
Elige un efecto:
 - Anula una carta que no sea Aliado, Destierra esa carta y tres cartas del tope
   de un Castillo.
 - Tu oponente Descarta dos cartas de su mano.
 - Cada jugador elige uno de sus Aliados y Baraja el resto.»

Un test por clausula:

* entrada del catalogo (y de la reimpresion #040) con el texto impreso;
* el descarte de coste admite 0, 1 o 2 cartas y cada carta descartada reduce un
  Oro (`reduccion_por_descarte` generico `{"n": 2, "hasta": true}`);
* el descarte es COSTE: se paga antes de declarar y no se devuelve si la carta
  acaba Anulada;
* si sin descartar no se puede pagar, el descarte deja de ser opcional (limite);
* cada uno de los tres efectos elegidos en el Paso A (`modos_declaracion`,
  CP-081): Anular una carta que no sea Aliado + Desterrarla + tres del tope de
  un Castillo; el oponente Descarta dos; cada jugador elige un Aliado y se
  Baraja el resto.

Interpretacion de IA (EDE), no ruling oficial. La lectura conservadora del
modo 1 esta registrada en `AMBIGUEDADES_Y_DEFAULTS.md` (AMB-118).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    partida, relleno,
)
from myl.engine import GameError  # noqa: E402
from test_anular import pasar_ventanas  # noqa: E402
from test_cartas_oleada3_fuerza import responder  # noqa: E402

P0, P1 = 0, 1
GRAN_DILUVIO = 21
REIMPRESION = 40
TALISMAN = 24          # Talisman sin programa: no es Aliado
ALIADO = 77            # Aliado sin programa

MODO_ANULAR = "anular_y_desterrar"
MODO_DESCARTE = "oponente_descarta_dos"
MODO_CADA_UNO = "cada_jugador_elige_un_aliado"


def montar(seed=2100):
    """Partida real con Castillo en los dos lados y turno de P0."""
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 14)
    relleno(g, P1, Zone.CASTILLO, 14)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def preparar(g, *, oro=3, mano=2):
    """Gran Diluvio en la Mano de P0, relleno y Oro de prueba."""
    t = colocar(g, P0, GRAN_DILUVIO, Zone.MANO)
    extras = [colocar(g, P0, TALISMAN, Zone.MANO) for _ in range(mano)]
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return t, extras


def oro_de(g, jugador=P0):
    return g.state.jugadores[jugador].n_oro_total("")


def anulador(g, dueno=P1):
    """Talisman de respuesta `anular` (fixture sobre una definicion real)."""
    d = def_de(41)
    t = colocar(g, dueno, d.numero, Zone.MANO)
    g.habilidades[d.id] = {
        "nombre": "Fixture anulador",
        "texto": "Anula una carta.",
        "resolucion_talisman": {
            "objetivos_declaracion": [{
                "clave": "a", "clase": "jugada_en_curso", "de": "rival",
                "n": 1, "minimo": 1}],
            "respuesta": {"categoria": "anular"},
            "programa": [{"v": "anular", "params": {"carta": {"ref": "a"}}}],
        },
    }
    return t


class GranDiluvio021(PlantillaCartas):
    # ------------------------------------------------------------------
    # Catalogo
    # ------------------------------------------------------------------
    def test_c021_entrada_del_catalogo(self):
        # Pendiente de decisión del usuario (AMB-118 sin canonizar): el modo
        # «Anula» se aproxima con Destierro; no se marca completa.
        e = self.assert_entrada(GRAN_DILUVIO, completo_carta=False)
        self.assertTrue(e.get("pendiente"))
        self.assertEqual(e["texto"], def_de(GRAN_DILUVIO).habilidad)
        self.assertEqual(e["reduccion_por_descarte"], {"n": 2, "hasta": True})
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        modos = res["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         [MODO_ANULAR, MODO_DESCARTE, MODO_CADA_UNO])
        por_id = {m["id"]: m for m in modos}
        ranura = por_id[MODO_ANULAR]["objetivos_declaracion"][0]
        self.assertEqual(ranura["zonas"], ["en_juego"])
        self.assertEqual(ranura["filtro"], "no_aliado")
        self.assertEqual(ranura["minimo"], 1)
        programa = por_id[MODO_ANULAR]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["desterrar", "desterrar"])
        self.assertEqual(programa[0]["params"]["carta"], {"ref": "carta"})
        self.assertEqual(programa[1]["params"],
                         {"n": 3, "zonas": ["tope_castillo"], "a": "rival"})
        descarte = por_id[MODO_DESCARTE]["programa"][0]
        self.assertEqual(descarte["v"], "descartar")
        self.assertEqual(descarte["params"], {"n": 2, "a": "rival"})
        cada_uno = por_id[MODO_CADA_UNO]["programa"][0]
        self.assertEqual(cada_uno["op"], "elegir_cada_jugador")
        self.assertFalse(cada_uno["por_coste"])

    def test_c040_reimpresion_reutiliza_el_diseno_del_021(self):
        e21 = entrada_de(GRAN_DILUVIO)
        e40 = entrada_de(REIMPRESION)
        self.assertEqual(e40["nombre"], "Gran Diluvio")
        self.assertEqual(e40["texto"], e21["texto"])
        self.assertEqual(e40["texto"], def_de(REIMPRESION).habilidad)
        self.assertEqual(e40["reduccion_por_descarte"],
                         e21["reduccion_por_descarte"])
        self.assertEqual(e40["resolucion_talisman"], e21["resolucion_talisman"])
        self.assertIs(e40["completo_carta"], False)

    # ------------------------------------------------------------------
    # Descarte de coste (B1): 0, 1 y 2 cartas
    # ------------------------------------------------------------------
    def test_c021_descarte_de_dos_cartas_reduce_dos_oros(self):
        g = montar(2101)
        t, extras = preparar(g)
        antes = oro_de(g)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].clave, f"jugar_descarte:{t.uid}")
        self.assertEqual((g.elecciones[0].minimo, g.elecciones[0].maximo),
                         (0, 2))
        g.aplicar(Action.elegir_cartas((extras[0].uid, extras[1].uid)))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        g.aplicar(Action.elegir_opcion(MODO_CADA_UNO))
        responder(g, opcion=MODO_CADA_UNO)
        self.assertIs(extras[0].zona, Zone.CEMENTERIO)
        self.assertIs(extras[1].zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CEMENTERIO)      # Talisman resuelto
        self.assertEqual(oro_de(g), antes - 1)      # 3 - 2 descartes = 1

    def test_c021_descarte_de_una_carta_reduce_un_oro(self):
        g = montar(2102)
        t, extras = preparar(g)
        antes = oro_de(g)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion=MODO_CADA_UNO, elegir=[extras[0].uid])
        self.assertIs(extras[0].zona, Zone.CEMENTERIO)
        self.assertIs(extras[1].zona, Zone.MANO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(oro_de(g), antes - 2)      # 3 - 1 descarte

    def test_c021_sin_descartar_paga_el_coste_impreso(self):
        g = montar(2103)
        t, extras = preparar(g)
        antes = oro_de(g)
        g.aplicar(Action.jugar(t.uid))
        responder(g, opcion=MODO_CADA_UNO)
        self.assertIs(extras[0].zona, Zone.MANO)
        self.assertIs(extras[1].zona, Zone.MANO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(oro_de(g), antes - 3)      # coste impreso

    def test_c021_descarte_es_coste_no_se_devuelve_si_se_anula(self):
        g = montar(2104)
        g.modo_ventana_respuesta = "siempre"
        for _ in range(2):
            colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        t, extras = preparar(g)
        a = anulador(g, P1)
        for _ in range(def_de(41).coste_oro or 0):
            g.state.oro_de_prueba(P1)
        antes = oro_de(g)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((extras[0].uid, extras[1].uid)))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        g.aplicar(Action.elegir_opcion(MODO_CADA_UNO))
        self.assertEqual(oro_de(g), antes - 1)
        g.aplicar(Action.jugar(a.uid))
        pasar_ventanas(g)
        responder(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)      # anulada
        # El descarte YA estaba pagado: no se devuelve a la Mano.
        self.assertIs(extras[0].zona, Zone.CEMENTERIO)
        self.assertIs(extras[1].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 2)
        self.assertFalse(g.state.jugadores[P0].destierro)   # sin efecto

    def test_c021_descarte_minimo_para_poder_pagar(self):
        # Con 2 Oros no se puede pagar el impreso (3): el descarte deja de ser
        # opcional y la eleccion exige al menos una carta.
        g = montar(2105)
        t, extras = preparar(g, oro=2)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (1, 2))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(g.elecciones[0].clave, f"jugar_descarte:{t.uid}")
        responder(g, opcion=MODO_CADA_UNO, elegir=[extras[0].uid])
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(oro_de(g), 0)

    # ------------------------------------------------------------------
    # Los tres efectos del Paso A
    # ------------------------------------------------------------------
    def test_c021_modo_anular_desterrar(self):
        g = montar(2106)
        victima = colocar(g, P0, TALISMAN, Zone.LINEA_APOYO)
        otro = colocar(g, P1, TALISMAN, Zone.LINEA_APOYO)
        aliado = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        castillo_antes = [c.uid for c in g.state.jugadores[P1].castillo]
        topes = castillo_antes[:3]
        t, extras = preparar(g, oro=3, mano=2)
        antes = oro_de(g)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((extras[0].uid, extras[1].uid)))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        self.assertIn(MODO_ANULAR, g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion(MODO_ANULAR))
        # El objetivo se declara en el Paso A, antes de pagar: el descarte ya
        # esta hecho pero el Oro sigue intacto.
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        self.assertEqual(sorted(g.elecciones[0].candidatos),
                         sorted((victima.uid, otro.uid)))
        self.assertNotIn(aliado.uid, g.elecciones[0].candidatos)
        self.assertEqual(oro_de(g), antes)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        responder(g, opcion=MODO_ANULAR)
        self.assertIs(victima.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.LINEA_APOYO)
        self.assertTrue(aliado.zona.en_juego)
        self.assertEqual(oro_de(g), antes - 1)      # 3 - 2 descartes = 1
        castillo1 = list(g.state.jugadores[P1].castillo)
        self.assertEqual([c.uid for c in castillo1[:3]], castillo_antes[3:6])
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro][-3:],
                         topes)
        self.assertEqual(len(castillo1), 11)

    def test_c021_modo_oponente_descarta_dos(self):
        g = montar(2107)
        mano_rival = [colocar(g, P1, TALISMAN, Zone.MANO) for _ in range(3)]
        t, _ = preparar(g, oro=3, mano=0)
        g.aplicar(Action.jugar(t.uid))
        self.assertIn(MODO_DESCARTE, g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion(MODO_DESCARTE))
        # El oponente elige cuales descarta (eleccion suya, 2 exactas).
        self.assertEqual(g.elecciones[0].jugador, P1)
        self.assertEqual((g.elecciones[0].minimo, g.elecciones[0].maximo),
                         (2, 2))
        g.aplicar(Action.elegir_cartas(
            (mano_rival[0].uid, mano_rival[1].uid)))
        responder(g, opcion=MODO_DESCARTE)
        self.assertEqual([c.uid for c in g.state.jugadores[P1].cementerio],
                         [mano_rival[0].uid, mano_rival[1].uid])
        self.assertIs(mano_rival[2].zona, Zone.MANO)

    def test_c021_modo_cada_jugador_elige_un_aliado_y_baraja_el_resto(self):
        g = montar(2108)
        mios = [colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA) for _ in range(3)]
        suyos = [colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA) for _ in range(3)]
        t, _ = preparar(g, oro=3, mano=0)
        castillo0 = len(g.state.jugadores[P0].castillo)
        g.aplicar(Action.jugar(t.uid))
        self.assertIn(MODO_CADA_UNO, g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion(MODO_CADA_UNO))
        # Elige primero el jugador del turno (APNAP) y luego el rival.
        self.assertEqual(g.elecciones[0].jugador, P0)
        g.aplicar(Action.elegir_cartas((mios[1].uid,)))
        self.assertEqual(g.elecciones[0].jugador, P1)
        g.aplicar(Action.elegir_cartas((suyos[2].uid,)))
        responder(g, opcion=MODO_CADA_UNO)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].linea_defensa],
                         [mios[1].uid])
        self.assertEqual([c.uid for c in g.state.jugadores[P1].linea_defensa],
                         [suyos[2].uid])
        # El resto va al Castillo de su duenno.
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo0 + 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 14 + 2)

    def test_c021_modo_anular_solo_ofrece_cartas_que_no_son_aliados(self):
        # Sin ninguna carta que no sea Aliado en juego, el modo no se ofrece.
        g = montar(2109)
        colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        t, _ = preparar(g, oro=3, mano=0)
        g.aplicar(Action.jugar(t.uid))
        self.assertNotIn(MODO_ANULAR, g.elecciones[0].opciones)
        self.assertIn(MODO_DESCARTE, g.elecciones[0].opciones)


if __name__ == "__main__":
    unittest.main()
