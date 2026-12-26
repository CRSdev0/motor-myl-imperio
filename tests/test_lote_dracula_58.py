"""Lote 58 de la edicion Dracula: #1234 NIEBLA DE MUERTE.

Clausulas:
1. Las cartas puestas en el Cementerio este turno pierden su habilidad por
   el turno.
2. Destruye hasta una carta de coste 3 o menos.
3. Tu oponente Bota siete cartas de su Castillo.
4. Si es Descartada por un efecto oponente, puedes pagar un Oro para jugarla
   sin pagar su coste.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, colocar_dracula, def_de_dracula, eventos_dracula,
    jugar_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine import Action, continuas as C  # noqa: E402
from myl.engine.marcos import MarcoJugada  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
NIEBLA = 1234
COSTE_1 = 1050          # Lobos de los Carpatos
COSTE_2 = 1152          # Duque Godofredo
COSTE_3 = 1156          # Cathach
COSTE_4 = 1150          # Jaques de Molay


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    relleno_dracula(g, P0, Zone.CASTILLO, 15)
    relleno_dracula(g, P1, Zone.CASTILLO, 15)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


class NieblaDeMuerte1234(PlantillaDracula):
    def test_c1234_entrada_del_catalogo(self):
        e = self.assert_entrada(NIEBLA, completo_carta=True)
        (etb,) = e["programa"]
        self.assertEqual(etb["evento"], "descarte")
        self.assertTrue(etb["requiere_descartada"])
        self.assertEqual(etb["requiere_fuente_controlador"], "rival")
        self.assertTrue(etb["opcional"])
        self.assertEqual(etb["coste"], {"tipo": "oro", "n": 1})
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in programa],
                         ["sin_habilidad_en_cementerio", "destruir",
                          "botar"])
        # Up to one in A, not an E selector. The point verb only
        # carries the captured reference; scope lives in the slot.
        (ranura,) = e["resolucion_talisman"]["objetivos_declaracion"]
        self.assertEqual(ranura, {"clave": "niebla_objetivo", "clase": "carta",
            "zonas": ["en_juego"], "de": "cualquiera",
            "filtro": "coste_3_o_menos", "n": 1, "minimo": 0})
        self.assertEqual(programa[1]["params"], {"carta":{"ref":"niebla_objetivo"}})
        self.assertTrue(etb["pasos"][1]["params"]["permitir_objetivos"])
        self.assertEqual(programa[2]["params"], {"n": 7, "a": "rival"})

    def test_c1234_cartas_en_cementerio_pierden_habilidad(self):
        g = montar(1234001)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        silenciada = poner(g, P0, COSTE_3, Zone.CEMENTERIO)
        self.assertFalse(C.silenciada(g, silenciada))
        jugar_dracula(g, niebla)
        responder_dracula(g, vaciar=True)
        self.assertIs(niebla.zona, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, silenciada))
        self.assertTrue(eventos_dracula(g, "cementerio_sin_habilidad"))

    def test_c1234_la_regla_caduca_al_cambiar_de_turno(self):
        g = montar(1234002)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        silenciada = poner(g, P0, COSTE_3, Zone.CEMENTERIO)
        jugar_dracula(g, niebla)
        responder_dracula(g, vaciar=True)
        self.assertTrue(C.silenciada(g, silenciada))
        g.state.turno += 1
        self.assertFalse(C.silenciada(g, silenciada))

    def test_c1234_destruye_hasta_una_carta_de_coste_3(self):
        g = montar(1234003)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        victima = poner(g, P1, COSTE_3, Zone.LINEA_DEFENSA)
        alterna = poner(g, P1, COSTE_1, Zone.LINEA_DEFENSA)
        caro = poner(g, P1, COSTE_4, Zone.LINEA_DEFENSA)
        rival = len(g.state.jugadores[P1].castillo)
        g.modo_ventana_respuesta = "siempre"
        jugar_dracula(g, niebla)
        self.assertTrue(g.elecciones)
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "cartas")
        self.assertEqual(e.jugador, P0)
        self.assertEqual(g.quien_decide(), P0)
        self.assertEqual((e.minimo,e.maximo), (0,1))
        self.assertEqual(set(e.candidatos), {victima.uid,alterna.uid})
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        # Exact pre-D choice, not a resolver helper that could choose late.
        a = Action.elegir_cartas((victima.uid,))
        self.assertIn(a, g.acciones_legales(P0))
        g.aplicar(a)
        if g.elecciones and g.elecciones[0] is e:
            self.assertIn(a, g.acciones_legales(P0))
            g.aplicar(a)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        marco=g._marco_por_id(g.elecciones[0].marco)
        self.assertIsInstance(marco,MarcoJugada)
        self.assertEqual(marco.uid,niebla.uid)
        self.assertEqual(marco.controlador,P0)
        self.assertEqual(marco.coste_pagado,3)
        self.assertFalse(marco.en_e)
        self.assertEqual({o.get("uid") for o in marco.objetivos},{victima.uid})
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        # Neutral fixtures: no need to re-select any target at E.
        for _ in range(20):
            if not g.elecciones:break
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            g.aplicar(Action.no_responder())
        self.assertFalse(g.elecciones)
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(alterna.zona, Zone.LINEA_DEFENSA)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo),rival-7)

    def test_c1234_puede_destruir_una_carta_propia(self):
        g = montar(1234004)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        propia = poner(g, P0, COSTE_2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, niebla)
        responder_dracula(g, elegir=[propia.uid])
        self.assertIs(propia.zona, Zone.CEMENTERIO)

    def test_c1234_no_destruye_una_carta_de_coste_4(self):
        g = montar(1234005)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        cara = poner(g, P1, COSTE_4, Zone.LINEA_DEFENSA)
        rival = len(g.state.jugadores[P1].castillo)
        g.modo_ventana_respuesta = "siempre"
        jugar_dracula(g, niebla)
        self.assertTrue(g.elecciones)
        # A singleton mandatory zero may be automatically confirmed;
        # in either case no expensive target and no resolution selector.
        if g.elecciones[0].tipo.value=="cartas":
            e=g.elecciones[0]
            self.assertEqual(e.jugador,P0)
            self.assertEqual(e.minimo,0)
            self.assertFalse(e.candidatos)
            g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        marco=g._marco_por_id(g.elecciones[0].marco)
        self.assertIsInstance(marco,MarcoJugada)
        self.assertEqual(marco.uid,niebla.uid)
        self.assertEqual(marco.controlador,P0)
        self.assertEqual(marco.coste_pagado,3)
        self.assertFalse(marco.en_e)
        self.assertFalse(marco.objetivos)
        for _ in range(20):
            if not g.elecciones:break
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            g.aplicar(Action.no_responder())
        self.assertFalse(g.elecciones)
        self.assertIs(cara.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P1].castillo),rival-7)
        self.assertIs(niebla.zona,Zone.CEMENTERIO)

    def test_c1234_oponente_bota_siete_cartas(self):
        g = montar(1234006)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        yo = len(g.state.jugadores[P0].castillo)
        el = len(g.state.jugadores[P1].castillo)
        jugar_dracula(g, niebla)
        responder_dracula(g, vaciar=True)
        self.assertEqual(len(g.state.jugadores[P0].castillo), yo)
        self.assertEqual(len(g.state.jugadores[P1].castillo), el - 7)
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 7)

    def test_c1234_descartada_por_oponente_paga_un_oro_y_la_juega(self):
        g = montar(1234007)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        causa = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, COSTE_1, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        el = len(g.state.jugadores[P1].castillo)
        E.descartar(g, P0, 1, fuente=causa)
        responder_dracula(g, elegir=[victima.uid])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertTrue(eventos_dracula(g, "coste_pagado"))
        self.assertTrue(
            any(e.datos.get("coste") == 1
                for e in eventos_dracula(g, "coste_pagado")))
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].castillo), el - 7)
        self.assertEqual(
            [e.datos.get("coste") for e in eventos_dracula(g, "carta_jugada")],
            [0])

    def test_c1234_descarte_por_efecto_propio_no_dispara(self):
        g = montar(1234008)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        causa = poner(g, P0, COSTE_2, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        E.descartar(g, P0, 1, fuente=causa)
        responder_dracula(g)
        self.assertIs(niebla.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])

    def test_c1234_sin_oro_no_la_juega(self):
        g = montar(1234009)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        causa = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        E.descartar(g, P0, 1, fuente=causa)
        responder_dracula(g)
        self.assertIs(niebla.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])
        self.assertEqual(eventos_dracula(g, "carta_jugada"), [])

    def test_c1234_declinar_la_habilidad_no_paga(self):
        g = montar(1234010)
        niebla = colocar_dracula(g, P0, NIEBLA, Zone.MANO)
        causa = poner(g, P1, COSTE_2, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        E.descartar(g, P0, 1, fuente=causa)
        responder_dracula(g, aceptar=False)
        self.assertIs(niebla.zona, Zone.CEMENTERIO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)
        self.assertEqual(eventos_dracula(g, "coste_pagado"), [])


if __name__ == "__main__":
    unittest.main()
