"""F4 D.REST/D.CANT: #061 Sexto Sello.

Un test por cláusula:

* si es Anulado, agrupa dos Oros (`al_ser_anulado`);
* al resolver, Busca un Sello en tu Castillo y ponlo en tu Mano;
* Destruye TODAS las cartas que no sean Oro (de ambos jugadores);
* cada jugador Bota seis cartas;
* por cada OTRO Sello jugado este turno, tu oponente Bota una carta adicional.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, partida, poner_oro_en_reserva,
    relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402
from test_anular import (  # noqa: E402
    P0, P1, anulador, oros, pasar_ventanas, poner, preparar,
)

SELLO = 61
PRIMER_SELLO = 169
ALIADO = 32        # Caín: no es Indestructible
ALIADO_RIVAL = 158
ORO = 227


def montar(seed=2800, cartas=20):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, cartas, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, cartas, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def jugar_sello(g):
    t = colocar(g, P0, SELLO, Zone.MANO)
    for _ in range(3):
        g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(t.uid))
    if g.elecciones and g.elecciones[0].parametro == "seleccion":
        g.aplicar(Action.elegir_cartas(
            tuple(g.elecciones[0].candidatos[:1])))
    responder(g)
    return t


class SextoSello061(PlantillaCartas):
    def test_c061_entrada_del_catalogo(self):
        e = self.assert_entrada(SELLO, completo_carta=True)
        self.assertEqual(e["al_ser_anulado"],
                         [{"v": "agrupar", "params": {"n": 2, "tipo": "oro"}}])
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["buscar", "destruir", "botar", "botar"])
        self.assertEqual(programa[0]["params"]["filtro"], "nombre_sello")
        self.assertEqual(programa[1]["params"]["filtro"], "no_oro")
        self.assertEqual(programa[1]["params"]["a"], "todos")
        self.assertTrue(programa[1]["params"]["todas"])
        self.assertEqual(programa[2]["params"]["n"], 6)
        self.assertEqual(programa[2]["params"]["a"], "cada_jugador")
        extra = programa[3]["params"]["n"]
        self.assertEqual(extra["tipo"], "historial")
        self.assertEqual(extra["restar"], 1)

    def test_c061_busca_un_sello_y_lo_pone_en_la_mano(self):
        g = montar(2801)
        t = colocar(g, P0, SELLO, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        sello = colocar(g, P0, PRIMER_SELLO, Zone.CASTILLO)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].candidatos, (sello.uid,))
        g.aplicar(Action.elegir_cartas((sello.uid,)))
        responder(g)
        self.assertIs(sello.zona, Zone.MANO)

    def test_c061_destruye_todas_las_cartas_que_no_sean_oro(self):
        g = montar(2802)
        propio = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar(g, P1, ALIADO_RIVAL, Zone.LINEA_DEFENSA)
        oro = colocar(g, P0, ORO, Zone.RESERVA_ORO)
        jugar_sello(g)
        self.assertIs(propio.zona, Zone.CEMENTERIO)
        self.assertIs(rival.zona, Zone.CEMENTERIO)
        # El Oro no es objetivo de la destruccion (puede haber pagado el
        # coste y estar en el Oro Pagado: sigue EN JUEGO).
        self.assertTrue(oro.zona.en_juego)

    def test_c061_cada_jugador_bota_seis_cartas(self):
        g = montar(2803)
        c0 = len(g.state.jugadores[P0].castillo)
        c1 = len(g.state.jugadores[P1].castillo)
        jugar_sello(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0 - 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1 - 6)

    def test_c061_duelo_nulo_no_resuelve_vision_de_enoc(self):
        g = montar(2806, cartas=5)
        vision = colocar(g, P1, 41, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 1, permitir_conectadas=True)
        marca = colocar(g, P1, ORO, Zone.CEMENTERIO)
        jugar_sello(g)
        self.assertTrue(g.state.duelo_nulo)
        self.assertIsNone(g.state.ganador)
        self.assertIs(vision.zona, Zone.CEMENTERIO)
        self.assertIs(marca.zona, Zone.CEMENTERIO)
        self.assertFalse(g.elecciones)

    def test_c061_cada_otro_sello_hace_botar_una_extra_al_oponente(self):
        g = montar(2804)
        # Sello jugado ANTES este turno (historial real del motor).
        previo = colocar(g, P0, PRIMER_SELLO, Zone.CEMENTERIO)
        g.state.registrar_historial(P0, "jugada", inst=previo,
                                    tipo_carta="talisman")
        c0 = len(g.state.jugadores[P0].castillo)
        c1 = len(g.state.jugadores[P1].castillo)
        jugar_sello(g)
        self.assertEqual(len(g.state.jugadores[P0].castillo), c0 - 6)
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1 - 7)

    def test_c061_sin_otros_sellos_no_hay_bote_extra(self):
        g = montar(2805)
        c1 = len(g.state.jugadores[P1].castillo)
        jugar_sello(g)
        # El propio Sexto Sello no cuenta como "otro".
        self.assertEqual(len(g.state.jugadores[P1].castillo), c1 - 6)

    def test_c061_si_es_anulado_agrupa_dos_oros(self):
        g = preparar(2806)
        t = poner(g, def_de(SELLO), P0, Zone.MANO)
        oros(g, P0, 3)
        a = anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        pasar_ventanas(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertTrue(any(e.tipo == "jugada_anulada"
                            for e in g.state.log.events))
        # `agrupar 2`: elige dos de los Oros del Oro Pagado.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 3)
        self.assertTrue(g.elecciones)
        elegir = tuple(c for c in g.elecciones[0].candidatos
                       if c in [x.uid for x in g.state.jugadores[P0].oro_pagado])
        g.aplicar(Action.elegir_cartas(elegir[:2]))
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 2)
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), 1)

    def test_c061_al_ser_anulado_es_una_disparada_con_paso_d(self):
        # E.ANULADO: el efecto ?Si es Anulado? es una disparada con su propio
        # Paso D, no un programa aplicado en el acto.
        g = preparar(2808)
        g.modo_ventana_respuesta = "siempre"
        t = poner(g, def_de(SELLO), P0, Zone.MANO)
        oros(g, P0, 3)
        a = anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        # Ventana propia de la disparada antes de resolver ?agrupa dos Oros?.
        respuestas = [e for e in g.elecciones if e.tipo.value == "respuesta"]
        self.assertTrue(respuestas)
        for e in list(respuestas):
            if e in g.elecciones and e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
        self.assertTrue(any(e.parametro in ("seleccion", "objetivo")
                            for e in g.elecciones))

    def test_c061_anulado_no_ejecuta_su_programa_normal(self):
        g = preparar(2807)
        t = poner(g, def_de(SELLO), P0, Zone.MANO)
        oros(g, P0, 3)
        a = anulador(g, P1)
        victima = poner(g, def_de(ALIADO), P0, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        pasar_ventanas(g)
        # La destruccion masiva del programa normal NO ocurre al ser Anulado.
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(any(
            e.tipo == "destruir_todas" for e in g.state.log.events))


if __name__ == "__main__":
    unittest.main()
