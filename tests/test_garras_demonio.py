"""F4 D.MOSTRAR/D.CANT: #172 Garras de Demonio (cláusulas nuevas).

* Al entrar, puedes mostrar un Arma de tu Mano para Robar tantas cartas como su
  coste (`mostrar` con `elegir_de_mano` + `deja_referencia`, cantidad
  `coste_mostrada`).
* En tu Fase Final, puedes Barajar hasta dos cartas de los Cementerios.
* Cuando salga del juego, tu oponente Bota dos cartas de su Castillo.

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
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
GARRAS = 172
ARMA_C2 = 264      # Lanza de Exorcista: coste 2
ALIADO = 88


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=8, elegir_uno=True):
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
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        n = max(e.minimo, 1) if elegir_uno else e.minimo
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:n])))


class GarrasDeDemonio172(PlantillaCartas):
    def test_c172_mostrar_arma_para_robar_su_coste(self):
        g = montar(1920)
        portador = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        garras = colocar(g, P0, GARRAS, Zone.MANO)
        arma = colocar(g, P0, ARMA_C2, Zone.MANO)
        g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[0].mano)
        g.aplicar(Action.jugar(garras.uid, objetivo=portador.uid))
        resolver(g)
        self.assertIs(garras.zona, Zone.LINEA_APOYO)
        self.assertIs(arma.zona, Zone.MANO)          # se muestra, no se mueve
        # -1 (Garras jugado) +2 (robar por coste 2 del Arma)
        self.assertEqual(len(g.state.jugadores[0].mano), mano + 1)

    def test_c172_es_opcional(self):
        g = montar(1921)
        portador = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        garras = colocar(g, P0, GARRAS, Zone.MANO)
        colocar(g, P0, ARMA_C2, Zone.MANO)
        g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[0].mano)
        g.aplicar(Action.jugar(garras.uid, objetivo=portador.uid))
        # Rechaza la disparada opcional.
        g.aplicar(Action.elegir_cartas(()))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[0].mano), mano - 1)

    def test_c172_fase_final_baraja_hasta_dos_de_los_cementerios(self):
        g = montar(1922)
        garras = colocar(g, P0, GARRAS, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(garras)
        for _ in range(3):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        if g.elecciones:
            g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        e = g.elecciones[0]
        self.assertEqual((e.minimo, e.maximo), (0, 2))
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:2])))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 2)

    def test_c172_al_salir_el_oponente_bota_dos(self):
        g = montar(1923)
        garras = colocar(g, P0, GARRAS, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(garras)
        castillo = len(g.state.jugadores[P1].castillo)
        # Barajar es salir del juego: es la via que despacha "salida".
        from myl.engine import efectos as E
        from myl.engine import filtros as F

        E.barajar(g, P0, 1, objetivo="en_juego", filtro=F.tipo("Arma"))
        resolver(g)
        self.assertEqual(len(g.state.jugadores[P1].castillo), castillo - 2)

    def test_c172_entry_del_catalogo(self):
        e = self.assert_entrada(GARRAS, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "fase_final", "salida"])
        mostrar = e["programa"][0]["pasos"][0]["params"]
        self.assertTrue(mostrar["elegir_de_mano"])
        self.assertTrue(mostrar["deja_referencia"])


if __name__ == "__main__":
    unittest.main()
