"""Lote 106 de Libertadores: Cancha Rayada (2029)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import cards  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    colocar_libertadores, jugar_libertadores, partida_libertadores,
    relleno_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _partida_cancha(armas):
    """Cancha Rayada en Mano, dos Aliados propios y relleno de Castillo."""
    g = partida_libertadores(1)
    relleno_libertadores(g, P0, Zone.CASTILLO, 8)
    relleno_libertadores(g, P1, Zone.CASTILLO, 4)
    tal = colocar_libertadores(g, P0, 2029, Zone.MANO)
    aliados = [
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA),
        colocar_libertadores(g, P0, 2001, Zone.LINEA_DEFENSA),
    ]
    cartas = [colocar_libertadores(g, P0, num, zona)
              for num, zona in armas]
    return g, tal, aliados, cartas


class LoteLibertadores106(unittest.TestCase):
    def test_c2029_prohibe_talismanes_y_habilidades_al_resolver(self):
        g, tal, _aliados, _armas = _partida_cancha([
            (2159, Zone.CASTILLO),
            (2160, Zone.CEMENTERIO),
        ])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(tal.uid))
        # La busqueda queda pendiente: la regla global ya esta vigente.
        self.assertTrue(g.elecciones)
        otro = colocar_libertadores(g, P1, 2011, Zone.MANO)
        self.assertTrue(C.prohibicion_global(g, P1, "jugar", otro))
        self.assertTrue(C.prohibicion_global(g, P0, "activar"))

    def test_c2029_busca_dos_armas_y_las_juega_sin_coste(self):
        g, tal, aliados, armas = _partida_cancha([
            (2159, Zone.CASTILLO),
            (2160, Zone.CEMENTERIO),
        ])
        w1, w2 = armas
        oro_antes = g.state.jugadores[P0].oro_virtual
        jugar_libertadores(g, tal)
        responder_libertadores(g, elegir=[w1.uid, w2.uid])
        self.assertIs(w1.zona, Zone.LINEA_APOYO)
        self.assertIs(w2.zona, Zone.LINEA_APOYO)
        # Se jugaron sin pagar su coste impreso.
        self.assertEqual(g.state.jugadores[P0].oro_virtual, oro_antes)
        equipadas = {uid for a in aliados for uid in a.armas}
        self.assertEqual(equipadas, {w1.uid, w2.uid})

    def test_c2029_la_suma_de_costes_limita_la_busqueda(self):
        g, tal, _aliados, armas = _partida_cancha([
            (2160, Zone.CASTILLO),   # coste 2
            (2160, Zone.CEMENTERIO),  # coste 2
        ])
        w1, w2 = armas
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(tal.uid))
        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.maximo, 1)
        # La validacion exacta rechaza la pareja que supera la suma.
        self.assertFalse(eleccion.validador_eleccion((w1.uid, w2.uid)))
        self.assertTrue(eleccion.validador_eleccion((w1.uid,)))
        responder_libertadores(g, elegir=[w1.uid])
        en_juego = [c for c in (w1, w2) if c.zona is Zone.LINEA_APOYO]
        self.assertEqual(len(en_juego), 1)

    def test_c2029_aliados_no_pueden_salir(self):
        g, tal, aliados, armas = _partida_cancha([
            (2159, Zone.CASTILLO),
            (2160, Zone.CEMENTERIO),
        ])
        jugar_libertadores(g, tal)
        responder_libertadores(g, elegir=[armas[0].uid, armas[1].uid])
        for aliado in aliados:
            self.assertTrue(cards.estado_temporal(aliado, "no_sale"))
            self.assertFalse(g.state.puede_salir_del_juego(aliado))

    def test_c2029_configuracion(self):
        from plantilla_libertadores import entrada_de_libertadores
        e = entrada_de_libertadores(2029)
        self.assertTrue(e["completo_carta"])
        buscar = e["resolucion_talisman"]["programa"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["origen"],
                         "castillo_y_cementerio_propio")
        self.assertEqual(buscar["params"]["suma_coste_max"], 3)
        self.assertTrue(buscar["params"]["sin_pagar_coste_impreso"])


if __name__ == "__main__":
    unittest.main()
