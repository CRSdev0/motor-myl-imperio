"""F4 oleada 3 / D.RESP: #018 y #036 Guerra Celestial (Talismán).

Un test por cláusula:

* entrada del catálogo de las DOS impresiones (#018 Legendaria y #036 Ultra
  Real), con el texto literal de la BD y el mismo diseño;
* «Única» (una sola copia por nombre);
* solo se ofrece en el Paso D de la jugada de un Aliado o Tótem rival de
  coste B1 3 o menos (ni otras cartas, ni costes mayores, ni habilidades);
* la copia jugada no puede usar sus habilidades sin pagar el Oro de la tasa;
* al pagarla, el controlador de Guerra Celestial Roba una carta;
* si no se paga, no se Roba;
* la ventana y el pago no se repiten sin control (una jugada = una respuesta;
  un uso = un pago = un robo; sin Oro no hay segundo uso);
* la tasa solo alcanza a esa copia y caduca al fin del turno.

Interpretación de IA (EDE), no ruling oficial. AMB-129.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, entrada_de, eventos, neutralizar, partida,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import Game  # noqa: E402
from myl.engine.cards import Deck  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
GC18 = 18
GC36 = 36
MARCA_JUSTOS = 57


def _norm_texto(texto: str) -> str:
    """Minúsculas, sin puntuación y con espacios colapsados (misma regla que
    ``tools/generar_reimpresiones.py``). Las dos impresiones de la BD solo
    difieren en saltos de línea y el punto final."""
    import re

    plano = re.sub(r"[^\w\s]", " ", (texto or "").lower())
    return re.sub(r"\s+", " ", plano).strip()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def montar(seed: int) -> Game:
    """Partida limpia con P1 de jugador del turno y P0 como rival.

    ``siempre`` abre la ventana aunque el rival no tenga respuesta legal: así
    un negativo se comprueba con ``respuestas_legales`` vacío y no por la
    ausencia de ventana.
    """
    g = partida(seed)
    g.modo_ventana_respuesta = "siempre"
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    # P0 necesita 1 Oro para poder ofrecer/jugar Guerra Celestial (coste 1).
    g.state.oro_de_prueba(P0)
    return g


def fixture_aliado(g: Game, coste: int = 1):
    """Definición de Aliado inerte con una activada de fixture.

    La activada no mueve cartas ni altera marcadores: solo sube 1 la Fuerza de
    su propia fuente. Así el uso de la habilidad no confunde los robos que se
    miden en los tests.
    """
    d = definicion_libre(g, CardType.ALIADO, coste=coste)
    neutralizar(g, d)
    g.habilidades[d.id] = {"activadas": [{
        "clave": "fixture:guerra_celestial",
        "programa": [{
            "v": "modificar_fuerza",
            "params": {"carta": "fuente", "n": 1, "signo": "gana",
                       "duracion": "turno"},
        }],
    }]}
    return d


def aliado_en_mano(g: Game, coste: int = 1):
    d = fixture_aliado(g, coste)
    return colocar(g, P1, d.numero, Zone.MANO)


def jugar(g: Game, inst, jugador: int = P1):
    """Juega ``inst`` desde la Mano por la ruta real, con Oro de prueba."""
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    for _ in range(DB.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(jugador)
    g.aplicar(Action.jugar(inst.uid))


def con_guerra_celestial(g: Game, *, coste_aliado: int = 1):
    """P0 tiene Guerra Celestial en la Mano; P1 juega su Aliado."""
    gc = colocar(g, P0, GC18, Zone.MANO)
    aliado = aliado_en_mano(g, coste=coste_aliado)
    jugar(g, aliado)
    return aliado, gc


def meter_oro_en_castillo(g: Game, jugador: int = P0, n: int = 2):
    """Oros inertes en el Castillo para que un Robar no agote el mazo."""
    return [colocar(g, jugador, 227, Zone.CASTILLO) for _ in range(n)]


def jugar_guerra_celestial(g: Game, gc, jugador: int = P0):
    """Responde con Guerra Celestial y cierra todas las ventanas."""
    g.state.oro_de_prueba(jugador)
    marco = g.en_curso[-1]
    assert Action.jugar(gc.uid) in g.respuestas_legales(jugador, marco)
    g.aplicar(Action.jugar(gc.uid))
    responder(g)
    return marco


def activaciones(g: Game, aliado, jugador: int = P1):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    return [a for a in g.acciones_legales(jugador) if a.uid == aliado.uid]


def activar(g: Game, aliado, jugador: int = P1):
    acts = activaciones(g, aliado, jugador)
    assert acts, "la activada no se ofrece"
    g.aplicar(acts[0])
    responder(g)


# ---------------------------------------------------------------------------
# Cláusula 0: entrada del catálogo
# ---------------------------------------------------------------------------

class GuerraCelestialEntrada(PlantillaCartas):
    def test_c018_entrada_del_catalogo(self):
        e = self.assert_entrada(GC18, completo_carta=True)
        d = def_de(GC18)
        self.assertEqual(e["nombre"], "Guerra Celestial")
        self.assertEqual(e["texto"], d.habilidad)  # texto literal de la BD
        self.assertIs(d.tipo, CardType.TALISMAN)
        self.assertEqual(d.coste_oro, 1)
        r = e["resolucion_talisman"]
        self.assertEqual(r["respuesta"],
                         {"categoria": "en_respuesta", "evento": "jugar_carta",
                          "filtro": "aliado_o_totem_coste_3_o_menos"})
        self.assertEqual(len(r["objetivos_declaracion"]), 1)
        ranura = r["objetivos_declaracion"][0]
        self.assertEqual(ranura["clave"], "carta")
        self.assertEqual(ranura["clase"], "jugada_en_curso")
        self.assertEqual(ranura["de"], "rival")
        self.assertEqual(ranura["filtro"], "aliado_o_totem_coste_3_o_menos")
        self.assertEqual(r["programa"], [{
            "v": "tasa_habilidad",
            "params": {"carta": {"ref": "carta"}, "oro": 1,
                       "duracion": "turno", "roba": 1},
        }])

    def test_c036_entrada_del_catalogo(self):
        e = self.assert_entrada(GC36, completo_carta=True)
        d = def_de(GC36)
        self.assertEqual(e["nombre"], "Guerra Celestial")
        # Cada entrada lleva su TEXTO IMPRESO (pueden diferir en saltos de
        # línea y en el punto final); el generador de reimpresiones exige que
        # el diseño y su reimpresión coincidan con el texto normalizado.
        self.assertEqual(e["texto"], d.habilidad)
        self.assertEqual(_norm_texto(e["texto"]),
                         _norm_texto(entrada_de(GC18)["texto"]))
        self.assertIs(d.tipo, CardType.TALISMAN)
        self.assertEqual(d.coste_oro, 1)
        # Mismo diseño que #018 (dos entradas separadas en el catálogo).
        self.assertEqual(e["resolucion_talisman"],
                         entrada_de(GC18)["resolucion_talisman"])

    # -- «Única» ------------------------------------------------------
    def test_c018_unica(self):
        for numero in (GC18, GC36):
            with self.subTest(numero=numero):
                self.assertTrue(def_de(numero).es_unica)
        errores = Deck([def_de(GC18).id, def_de(GC18).id], DB).validar()
        self.assertTrue(any("'Guerra Celestial' tiene 2 copias (max 1)" in e
                            for e in errores), errores)


# ---------------------------------------------------------------------------
# Cláusula 1: ventana de respuesta
# ---------------------------------------------------------------------------

class GuerraCelestialVentana(PlantillaCartas):
    def test_c018_se_ofrece_por_aliado_de_coste_1(self):
        g = montar(1801)
        aliado, gc = con_guerra_celestial(g)
        marco = g.en_curso[-1]
        self.assertEqual(aliado.zona, Zone.MANO)   # aún en la Mano jugándose
        self.assertIn(Action.jugar(gc.uid), g.respuestas_legales(P0, marco))

    def test_c018_se_ofrece_por_aliado_de_coste_3_limite(self):
        g = montar(1802)
        _, gc = con_guerra_celestial(g, coste_aliado=3)
        self.assertIn(Action.jugar(gc.uid),
                      g.respuestas_legales(P0, g.en_curso[-1]))

    def test_c018_se_ofrece_por_totem_de_coste_3(self):
        g = montar(1803)
        d = definicion_libre(g, CardType.TOTEM, coste=3)
        totem = colocar(g, P1, d.numero, Zone.MANO)
        gc = colocar(g, P0, GC18, Zone.MANO)
        jugar(g, totem)
        self.assertIn(Action.jugar(gc.uid),
                      g.respuestas_legales(P0, g.en_curso[-1]))

    def test_c018_no_se_ofrece_por_aliado_de_coste_4(self):
        g = montar(1804)
        _, gc = con_guerra_celestial(g, coste_aliado=4)
        self.assertNotIn(Action.jugar(gc.uid),
                         g.respuestas_legales(P0, g.en_curso[-1]))

    def test_c018_no_se_ofrece_por_otras_cartas(self):
        g = montar(1805)
        marca = colocar(g, P1, MARCA_JUSTOS, Zone.MANO)
        gc = colocar(g, P0, GC18, Zone.MANO)
        jugar(g, marca)
        self.assertTrue(g.en_curso)
        self.assertNotIn(Action.jugar(gc.uid),
                         g.respuestas_legales(P0, g.en_curso[-1]))

    def test_c018_no_se_ofrece_al_activar_una_habilidad(self):
        g = montar(1806)
        fuente = colocar(g, P1, fixture_aliado(g).numero, Zone.LINEA_DEFENSA)
        gc = colocar(g, P0, GC18, Zone.MANO)
        acts = activaciones(g, fuente)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        self.assertTrue(g.en_curso)
        self.assertNotIn(Action.jugar(gc.uid),
                         g.respuestas_legales(P0, g.en_curso[-1]))


# ---------------------------------------------------------------------------
# Cláusula 2: sin pagar no puede usar las habilidades
# ---------------------------------------------------------------------------

class GuerraCelestialTasa(PlantillaCartas):
    def test_c018_sin_pagar_no_puede_usar_las_habilidades(self):
        g = montar(1811)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        # La carta conserva sus habilidades, pero no se ofrecen sin el Oro.
        self.assertTrue(g.habilidades[aliado.def_id]["activadas"])
        self.assertEqual(activaciones(g, aliado), [])

    def test_c018_al_pagar_roba_una_carta(self):
        g = montar(1812)
        meter_oro_en_castillo(g, P0, 2)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        antes = len(g.state.jugadores[P0].mano)
        g.state.oro_de_prueba(P1)          # un Oro para la tasa
        activar(g, aliado)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)
        pagos = eventos(g, "tasa_habilidad_pagada")
        self.assertEqual(len(pagos), 1)
        self.assertEqual(pagos[0].datos["beneficiario"], P0)
        self.assertEqual(pagos[0].datos["robo"], 1)
        self.assertEqual(pagos[0].datos["oro"], 1)

    def test_c018_si_no_paga_no_roba(self):
        g = montar(1813)
        meter_oro_en_castillo(g, P0, 2)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        antes = len(g.state.jugadores[P0].mano)
        # P1 gastó su único Oro en jugar el Aliado: no puede pagar la tasa.
        self.assertEqual(activaciones(g, aliado), [])
        self.assertEqual(len(g.state.jugadores[P0].mano), antes)
        self.assertEqual(eventos(g, "tasa_habilidad_pagada"), [])

    def test_c018_la_tasa_solo_alcanza_a_esa_copia(self):
        g = montar(1814)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        otro = colocar(g, P1, DB.get(aliado.def_id).numero,
                       Zone.LINEA_DEFENSA)
        # Ninguno de los dos tiene Oro; solo el NO gravado se ofrece.
        self.assertEqual(activaciones(g, aliado), [])
        acts = g.acciones_legales(P1)
        self.assertIn(otro.uid, [a.uid for a in acts])
        self.assertNotIn(aliado.uid, [a.uid for a in acts])

    def test_c018_la_tasa_caduca_al_fin_del_turno(self):
        g = montar(1815)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        self.assertTrue(aliado.efectos_temporales)
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(aliado.efectos_temporales)
        # Sin la tasa, la activada vuelve a ofrecerse sin Oro.
        self.assertTrue(activaciones(g, aliado))

    def test_c036_reimpresion_funciona_igual_que_018(self):
        g = montar(1836)
        meter_oro_en_castillo(g, P0, 2)
        gc = colocar(g, P0, GC36, Zone.MANO)
        aliado = aliado_en_mano(g, coste=1)
        jugar(g, aliado)
        self.assertIn(Action.jugar(gc.uid),
                      g.respuestas_legales(P0, g.en_curso[-1]))
        jugar_guerra_celestial(g, gc)
        self.assertTrue(aliado.efectos_temporales)
        antes = len(g.state.jugadores[P0].mano)
        g.state.oro_de_prueba(P1)
        activar(g, aliado)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_c018_ventana_y_pago_no_se_repiten_sin_control(self):
        g = montar(1816)
        meter_oro_en_castillo(g, P0, 3)
        aliado, gc = con_guerra_celestial(g)
        jugar_guerra_celestial(g, gc)
        # Guerra Celestial salió de la Mano: no se puede volver a jugar.
        self.assertIs(gc.zona, Zone.CEMENTERIO)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(gc.uid))
        # Un solo uso pagado con un único Oro: no hay segundo uso ni robo.
        g.state.oro_de_prueba(P1)
        activar(g, aliado)
        self.assertEqual(len(eventos(g, "tasa_habilidad_pagada")), 1)
        self.assertEqual(activaciones(g, aliado), [])
        self.assertEqual(len(eventos(g, "tasa_habilidad_pagada")), 1)


if __name__ == "__main__":
    unittest.main()
