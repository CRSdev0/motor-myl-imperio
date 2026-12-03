"""F4 D.KWTEMP/D.CANT: #085 Cam.

Un test por cláusula:

* Puedes jugarlo al comienzo del Bloqueo (`momentos_jugar`);
* al entrar, elige: un Aliado no puede salir del juego hasta tu próximo turno,
  o hasta dos Aliados cuyos costes sumen 3 o menos cambian su habilidad por
  «Indestructible» y tienen Fuerza 0 por el turno.

AMB-090 resuelta con el default conservador (b): «cambia su habilidad por
Indestructible» se modela en C.5A como sustitucion atomica con
`convertir(sin_habilidad=True, habilidad={keywords:[Indestructible]})`; la
keyword de conversion **no** la apaga el silencio de la propia carta.
Interpretacion de IA (EDE).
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
from myl.engine.cards import estado_temporal  # noqa: E402

P0, P1 = 0, 1
CAM = 85
ALIADO = -1        # relleno inerte coste 1
ALIADO2 = 88        # coste 2


def montar(seed=2010):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.ventana_fase = "bloqueo"
    return g


def jugar(g, modo):
    cam = colocar(g, P0, CAM, Zone.MANO)
    g.state.oro_de_prueba(P0)
    g.aplicar(Action.jugar(cam.uid))
    e = g.elecciones[0]
    assert e.tipo.value == "opcion", e.clave
    g.aplicar(Action.elegir_opcion(modo))
    return cam


class Cam085(PlantillaCartas):
    def test_c085_entrada_del_catalogo(self):
        e = self.assert_entrada(CAM, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["bloqueo"])
        modos = e["programa"][0]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["no_sale", "indestructible"])
        self.assertEqual(
            modos[1]["objetivos_declaracion"][0]["suma_coste_max"], 3)

    def test_c085_se_juega_al_comienzo_del_bloqueo(self):
        g = montar(2011)
        cam = colocar(g, P0, CAM, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertTrue([a for a in g.acciones_legales(P0)
                         if a.uid == cam.uid])

    def test_c085_tambien_se_juega_en_la_vigilia_normal(self):
        # "Puedes jugarlo al comienzo del Bloqueo" ANADE una ventana; no quita
        # la normal de los Aliados (Vigilia).
        g = montar(2012)
        g.state.ventana_fase = None
        cam = colocar(g, P0, CAM, Zone.MANO)
        g.state.oro_de_prueba(P0)
        self.assertTrue([a for a in g.acciones_legales(P0)
                         if a.uid == cam.uid])

    # ------------------------------------------------------------------
    # Modo 1: no puede salir del juego
    # ------------------------------------------------------------------
    def test_c085_un_aliado_no_puede_salir_hasta_tu_proximo_turno(self):
        g = montar(2013)
        victima = colocar(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        jugar(g, "no_sale")
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertTrue(estado_temporal(victima, "no_sale"))
        self.assertFalse(g.state.puede_salir_del_juego(victima))

    # ------------------------------------------------------------------
    # Modo 2: cambia su habilidad por Indestructible y Fuerza 0
    # ------------------------------------------------------------------
    def test_c085_dos_aliados_pierden_habilidad_son_indestructibles_y_fuerza_0(self):
        g = montar(2014)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)     # coste 1
        b = colocar(g, P1, ALIADO2, Zone.LINEA_DEFENSA)    # coste 2 → suma 3
        jugar(g, "indestructible")
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas((a.uid, b.uid)))
        for inst in (a, b):
            self.assertTrue(C.silenciada(g, inst))
            self.assertTrue(g.es_indestructible(inst))
            self.assertEqual(g.fuerza_efectiva(inst), 0)

    def test_c085_la_indestructibilidad_sobrevive_al_silencio(self):
        # Clave de AMB-090: la keyword concedida por la CONVERSION sobrevive
        # al silencio que la propia conversion aplica (`reemplaza_texto`).
        g = montar(2015)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        cam = jugar(g, "indestructible")
        # Dos objetivos (suma 1+1 <= 3): la eleccion "hasta dos" se confirma.
        g.aplicar(Action.elegir_cartas((a.uid, cam.uid)))
        self.assertTrue(C.silenciada(g, a))
        self.assertTrue(g.es_indestructible(a))

    def test_c085_la_suma_de_costes_no_pasa_de_3(self):
        g = montar(2016)
        caro1 = colocar(g, P0, ALIADO2, Zone.LINEA_DEFENSA)   # coste 2
        caro2 = colocar(g, P1, ALIADO2, Zone.LINEA_DEFENSA)   # coste 2
        jugar(g, "indestructible")
        e = g.elecciones[0]
        with self.assertRaises(Exception):
            g.aplicar(Action.elegir_cartas((caro1.uid, caro2.uid)))

    def test_c085_al_fin_del_turno_se_apaga(self):
        g = montar(2017)
        a = colocar(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        cam = jugar(g, "indestructible")
        g.aplicar(Action.elegir_cartas((a.uid, cam.uid)))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(g.es_indestructible(a))
        self.assertFalse(C.silenciada(g, a))


if __name__ == "__main__":
    unittest.main()
