"""F4 D.CANT/D.COSTE: #013 Asmodeo y su reimpresión #093.

Un test por cláusula:

* al entrar en juego, el oponente pone sus cartas en juego de coste 2 o menos
  en el fondo de su Castillo y tú generas un Oro por el turno;
* una vez en tu turno, Destierra hasta dos cartas del fondo de un Castillo
  (el propio o el rival);
* tus cartas en juego aumentan su coste en un Oro.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, def_de, entrada_de,
    jugar_desde_mano, neutralizar, partida, relleno,
)
from test_cartas_oleada3_fuerza import activaciones  # noqa: E402

P0, P1 = 0, 1
ASMO = 13
ASMO_REIMPRESION = 93
BARATO2 = 9          # Satanás, Aliado de coste 2
BARATO1 = 67         # Behemot Colosal, Aliado de coste 1
CARO = 1             # Miguel, Aliado de coste 3
TOTEM2 = 64          # El Abismo, Tótem de coste 2
ORO0 = 190           # Laboratorio Maldito, Oro de coste 0
ORO_SIN_COSTE = 25   # Trono del Cielo, Oro sin coste impreso


def montar(seed=6200, con_castillos=True):
    g = partida(seed)
    if con_castillos:
        relleno(g, P0, Zone.CASTILLO, 12)
        relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    for numero in (BARATO2, BARATO1, CARO, TOTEM2, ORO0, ORO_SIN_COSTE):
        neutralizar(g, def_de(numero))
    return g


def asmodeus_en_juego(g, zona=Zone.LINEA_DEFENSA):
    a = colocar(g, P0, ASMO, zona)
    g.registrar_habilidades_de(a)
    return a


def activacion_de(g, a, opcion):
    return next((x for x in activaciones(g, a, P0) if x.objetivo == opcion),
                None)


def fondo(g, jugador, n=2):
    return [c.uid for c in list(g.state.jugadores[jugador].castillo)[-n:]]


class Asmodeo013(PlantillaCartas):
    def test_c013_entrada_del_catalogo(self):
        e = self.assert_entrada(ASMO, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        poner = etb["pasos"][0]
        self.assertEqual(poner["v"], "poner_en_castillo")
        self.assertEqual(poner["params"]["posicion"], "fondo")
        self.assertEqual(poner["params"]["a"], "rival")
        self.assertEqual(poner["params"]["origen"], "en_juego")
        self.assertEqual(poner["params"]["filtro"], {"coste_max": 2})
        self.assertTrue(poner["params"]["todas"])
        self.assertEqual(poner["params"]["ordena"], "dueno")
        self.assertEqual(etb["pasos"][1]["v"], "generar_oro")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]], ["propio", "rival"])
        mod = e["modificadores_coste"][0]
        self.assertEqual(mod["aplica"], "en_juego")
        self.assertEqual(mod["efecto"], "aumentar")
        self.assertEqual(mod["objetivo"], {"quien": "propias"})

    def test_c093_es_la_misma_carta_que_013(self):
        self.assertEqual(entrada_de(ASMO_REIMPRESION), entrada_de(ASMO))
        self.assertEqual(def_de(ASMO_REIMPRESION).habilidad,
                         def_de(ASMO).habilidad)

    def test_c013_etb_manda_al_fondo_las_cartas_baratas_y_genera_oro(self):
        g = montar(6201)
        a = colocar(g, P0, ASMO, Zone.MANO)
        barato2 = colocar(g, P1, BARATO2, Zone.LINEA_DEFENSA)
        barato1 = colocar(g, P1, BARATO1, Zone.LINEA_DEFENSA)
        totem = colocar(g, P1, TOTEM2, Zone.LINEA_APOYO)
        oro0 = colocar(g, P1, ORO0, Zone.RESERVA_ORO)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        propio = colocar(g, P0, BARATO1, Zone.LINEA_DEFENSA)
        sin_coste = colocar(g, P1, ORO_SIN_COSTE, Zone.RESERVA_ORO)
        jugar_desde_mano(g, a)
        self.assertTrue(g.elecciones)          # el oponente ordena el bloque
        g.aplicar(Action.elegir_orden(barato2.uid))
        g.aplicar(Action.elegir_orden(barato1.uid))
        g.aplicar(Action.elegir_orden(totem.uid))
        g.aplicar(Action.elegir_orden(oro0.uid))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        for carta in (barato2, barato1, totem, oro0):
            self.assertIs(carta.zona, Zone.CASTILLO)
            self.assertEqual(carta.owner, P1)
        # El orden elegido por el oponente es el del bloque en el fondo.
        self.assertEqual(fondo(g, P1, 4),
                         [barato2.uid, barato1.uid, totem.uid, oro0.uid])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertIs(propio.zona, Zone.LINEA_DEFENSA)
        # Un Oro SIN coste impreso no es «de coste 2 o menos».
        self.assertIs(sin_coste.zona, Zone.RESERVA_ORO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c013_etb_el_oponente_ordena_el_bloque(self):
        g = montar(6202)
        a = colocar(g, P0, ASMO, Zone.MANO)
        uno = colocar(g, P1, BARATO2, Zone.LINEA_DEFENSA)
        otro = colocar(g, P1, BARATO1, Zone.LINEA_DEFENSA)
        jugar_desde_mano(g, a)
        e = g.elecciones[0]
        self.assertEqual(e.tipo.value, "orden")
        self.assertEqual(e.jugador, P1)
        g.aplicar(Action.elegir_orden(otro.uid))
        g.aplicar(Action.elegir_orden(uno.uid))
        self.assertEqual(fondo(g, P1, 2), [otro.uid, uno.uid])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c013_etb_sin_cartas_baratas_no_mueve_ni_pide_orden(self):
        g = montar(6203)
        a = colocar(g, P0, ASMO, Zone.MANO)
        caro = colocar(g, P1, CARO, Zone.LINEA_DEFENSA)
        jugar_desde_mano(g, a)
        self.assertFalse([e for e in g.elecciones if e.tipo.value == "orden"])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c013_activa_destierra_dos_del_fondo_rival(self):
        g = montar(6204)
        a = asmodeus_en_juego(g)
        elegidas = fondo(g, P1, 2)
        act = activacion_de(g, a, 1)
        self.assertIsNotNone(act)
        g.aplicar(act)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        self.assertEqual(g.elecciones[0].opciones, ("2", "1", "0"))
        g.aplicar(Action.elegir_opcion("2"))
        self.assertEqual([c.uid for c in g.state.jugadores[P1].destierro],
                         elegidas)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 10)
        self.assertEqual(g.state.jugadores[P0].destierro, [])

    def test_c013_activa_destierra_del_fondo_propio_y_elige_cantidad(self):
        g = montar(6205)
        a = asmodeus_en_juego(g)
        elegida = fondo(g, P0, 1)[0]
        act = activacion_de(g, a, 0)
        self.assertIsNotNone(act)
        g.aplicar(act)
        self.assertEqual(g.elecciones[0].tipo.value, "opcion")
        g.aplicar(Action.elegir_opcion("1"))
        self.assertEqual([c.uid for c in g.state.jugadores[P0].destierro],
                         [elegida])
        self.assertEqual(len(g.state.jugadores[P0].castillo), 11)
        self.assertEqual(g.state.jugadores[P1].destierro, [])

    def test_c013_activa_cero_no_destierra_nada(self):
        g = montar(6206)
        a = asmodeus_en_juego(g)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        act = activacion_de(g, a, 1)
        g.aplicar(act)
        g.aplicar(Action.elegir_opcion("0"))
        self.assertEqual(g.state.jugadores[P1].destierro, [])
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo_rival)

    def test_c013_es_una_vez_por_turno(self):
        g = montar(6207)
        a = asmodeus_en_juego(g)
        act = activacion_de(g, a, 1)
        g.aplicar(act)
        g.aplicar(Action.elegir_opcion("0"))
        self.assertIsNone(activacion_de(g, a, 0))
        self.assertIsNone(activacion_de(g, a, 1))
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P0
        self.assertIsNotNone(activacion_de(g, a, 1))

    def test_c013_continua_aumenta_el_coste_en_juego_de_las_propias(self):
        g = montar(6208)
        a = asmodeus_en_juego(g)
        propio = colocar(g, P0, BARATO2, Zone.LINEA_DEFENSA)
        totem = colocar(g, P0, TOTEM2, Zone.LINEA_APOYO)
        rival = colocar(g, P1, BARATO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_en_juego(a),
                         g.db.get(a.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(propio),
                         g.db.get(propio.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(totem),
                         g.db.get(totem.def_id).coste_oro + 1)
        self.assertEqual(g.coste_en_juego(rival),
                         g.db.get(rival.def_id).coste_oro)
        g.state.mover(a, Zone.CEMENTERIO, razon="test_c013")
        self.assertEqual(g.coste_en_juego(propio),
                         g.db.get(propio.def_id).coste_oro)


if __name__ == "__main__":
    unittest.main()
