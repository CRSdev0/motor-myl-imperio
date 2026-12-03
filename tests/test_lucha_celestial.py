"""F4 D.CONVERTIR/D.KWTEMP: #288 Lucha Celestial.

Un test por cláusula:

* Convierte hasta dos cartas que controles en Tótem y ganan la habilidad
  concedida «Indesterrable. Una vez por turno, Baraja una carta de tu Cementerio
  por cada Tótem que controles y tu oponente Bota una carta»;
* si está en tu Cementerio y controlas dos o más Tótem, los Aliados pierden 1
  de Fuerza.

Interpretación de IA (EDE), no ruling oficial: la habilidad concedida abarca
las dos frases entre comillas del texto impreso (Indesterrable + la activada),
y la última frase es una continua desde el Cementerio (AMB-092).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine.cards import CardType, keywords_efectivas  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

P0, P1 = 0, 1
LUCHA = 288
ALIADO_A = 88       # Aliado normal (Sacerdote sin entrada)
ALIADO_B = 34       # Aliado normal (sin entrada)
OTRO_ALIADO = 158   # coste 1, sigue siendo Aliado tras la conversión
TOTEM = 64          # Tótem real para la continua
RIVAL = 4           # Aliado oponente (coste 1)


def montar(seed=9500):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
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
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        elegidas = (tuple(e.eleccion_uids) if e.eleccion_uids
                    else tuple(e.candidatos[:e.minimo]))
        g.aplicar(Action.elegir_cartas(elegidas))


def cerrar_ventanas(g, limite=6):
    """Pasa las ventanas de respuesta (Paso D) sin gastar la elecci?n real."""
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())


def lanzar(g, elegidas=()):
    """Juega Lucha Celestial y declara las cartas a convertir."""
    t = colocar(g, P0, LUCHA, Zone.MANO)
    for _ in range(2):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(t.uid))
    e = g.elecciones[0]
    assert e.clave.endswith(":cartas"), e.clave
    g.aplicar(Action.elegir_cartas(tuple(c.uid for c in elegidas)))
    resolver(g)
    return t


class LuchaCelestial288(PlantillaCartas):
    def test_c288_entrada_del_catalogo(self):
        e = self.assert_entrada(LUCHA, completo_carta=True)
        ranura = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual((ranura["n"], ranura["minimo"]), (2, 0))
        self.assertEqual(ranura["de"], "propio")
        paso = e["resolucion_talisman"]["programa"][0]
        self.assertEqual(paso["v"], "convertir")
        self.assertEqual(paso["params"]["a"], "totem")
        self.assertEqual(paso["params"]["habilidad"], "lucha_indesterrable")
        concedida = e["concedidas"]["lucha_indesterrable"]
        self.assertEqual(concedida["keywords"], ["indesterrable"])
        self.assertTrue(concedida["activadas"][0]["una_vez_por_turno"])
        continua = e["continuas"][0]
        self.assertEqual(continua["zona"], "cementerio")
        self.assertEqual(continua["efectos"], [{"tipo": "fuerza", "valor": -1}])

    # ------------------------------------------------------------------
    # Cláusula 1: convierte hasta dos
    # ------------------------------------------------------------------
    def test_c288_convierte_dos_cartas_en_totem_con_indesterrable(self):
        g = montar(9501)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        b = colocar(g, P0, ALIADO_B, Zone.LINEA_DEFENSA)
        lanzar(g, (a, b))
        for inst in (a, b):
            self.assertIs(g.state.tipo_efectivo(inst), CardType.TOTEM)
            self.assertTrue(keywords_efectivas(inst) & KW_INDESTERRABLE)

    def test_c288_hasta_dos_permite_cero(self):
        g = montar(9502)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        lanzar(g, ())
        self.assertIs(g.state.tipo_efectivo(a), CardType.ALIADO)
        self.assertFalse(keywords_efectivas(a) & KW_INDESTERRABLE)

    def test_c288_puedes_elegir_menos_de_dos(self):
        # Los Oros con los que se paga tambien son "cartas que controlas",
        # asi que las candidatas incluyen Aliados y Oros; "hasta dos" permite
        # convertir UNA sola.
        g = montar(9503)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        b = colocar(g, P0, ALIADO_B, Zone.LINEA_DEFENSA)
        t = colocar(g, P0, LUCHA, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        g.aplicar(Action.elegir_cartas((a.uid,)))
        resolver(g)
        self.assertIs(g.state.tipo_efectivo(a), CardType.TOTEM)
        self.assertIs(g.state.tipo_efectivo(b), CardType.ALIADO)

    def test_c288_solo_ofrece_cartas_que_controlas(self):
        g = montar(9504)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, RIVAL, Zone.LINEA_DEFENSA)
        t = colocar(g, P0, LUCHA, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        self.assertIn(a.uid, g.elecciones[0].candidatos)
        self.assertNotIn(rival.uid, g.elecciones[0].candidatos)

    # ------------------------------------------------------------------
    # Cláusula 2: habilidad concedida
    # ------------------------------------------------------------------
    def test_c288_la_habilidad_concedida_baraja_por_cada_totem_y_bota_una(self):
        g = montar(9505)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        b = colocar(g, P0, ALIADO_B, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar(g, P0, OTRO_ALIADO, Zone.CEMENTERIO)
        lanzar(g, (a, b))
        acts = [x for x in g.acciones_legales(P0)
                if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == a.uid]
        self.assertEqual(len(acts), 1)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        g.aplicar(acts[0])
        cerrar_ventanas(g)
        e = g.elecciones[0]
        self.assertEqual(e.clave, "barajar:0:cementerio")
        self.assertEqual((e.minimo, e.maximo), (2, 2))   # un Tótem = 2
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:2])))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_rival - 1)

    def test_c288_la_activada_concedida_es_una_vez_por_turno_y_por_carta(self):
        g = montar(9506)
        a = colocar(g, P0, ALIADO_A, Zone.LINEA_DEFENSA)
        b = colocar(g, P0, ALIADO_B, Zone.LINEA_DEFENSA)
        colocar(g, P0, OTRO_ALIADO, Zone.CEMENTERIO)
        lanzar(g, (a, b))
        acts = [x for x in g.acciones_legales(P0)
                if x.tipo.name == "ACTIVAR_HABILIDAD" and x.uid == a.uid]
        g.aplicar(acts[0])
        resolver(g)
        self.assertEqual([x for x in g.acciones_legales(P0)
                          if x.tipo.name == "ACTIVAR_HABILIDAD"
                          and x.uid == a.uid], [])
        self.assertTrue([x for x in g.acciones_legales(P0)
                         if x.tipo.name == "ACTIVAR_HABILIDAD"
                         and x.uid == b.uid])

    # ------------------------------------------------------------------
    # Cláusula 3: continua desde el Cementerio
    # ------------------------------------------------------------------
    def test_c288_en_el_cementerio_con_dos_totems_los_aliados_pierden_1(self):
        g = montar(9507)
        lucha = colocar(g, P0, LUCHA, Zone.CEMENTERIO)
        colocar(g, P0, TOTEM, Zone.LINEA_DEFENSA)
        colocar(g, P0, TOTEM, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, RIVAL, Zone.LINEA_DEFENSA)
        # ?los Aliados? sin calificador: alcanza a los de los dos jugadores.
        con_lucha_propio = g.fuerza_efectiva(propio)
        con_lucha_rival = g.fuerza_efectiva(rival)
        # Control: al salir del Cementerio la continua deja de aplicarse.
        g.state.mover(lucha, Zone.MANO, razon="prueba")
        self.assertEqual(g.fuerza_efectiva(propio) - con_lucha_propio, 1)
        self.assertEqual(g.fuerza_efectiva(rival) - con_lucha_rival, 1)

    def test_c288_con_un_solo_totem_no_aplica(self):
        g = montar(9508)
        lucha = colocar(g, P0, LUCHA, Zone.CEMENTERIO)
        colocar(g, P0, TOTEM, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        con_lucha = g.fuerza_efectiva(propio)
        g.state.mover(lucha, Zone.MANO, razon="prueba")
        self.assertEqual(g.fuerza_efectiva(propio), con_lucha)

    def test_c288_fuera_del_cementerio_no_aplica(self):
        g = montar(9509)
        lucha = colocar(g, P0, LUCHA, Zone.MANO)
        colocar(g, P0, TOTEM, Zone.LINEA_DEFENSA)
        colocar(g, P0, TOTEM, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        en_mano = g.fuerza_efectiva(propio)
        g.state.mover(lucha, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(en_mano - g.fuerza_efectiva(propio), 1)


if __name__ == "__main__":
    unittest.main()
