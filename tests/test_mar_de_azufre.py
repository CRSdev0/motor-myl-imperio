"""#174 Mar de Azufre: ventana de Fase, prohibiciones e inmunidad paraguas.

Clausulas:
  * «Puedes jugarlo al comienzo de cualquier Fase».
  * «No se puede generar Oros».
  * «No se puede reducir el coste de cartas».
  * «No se puede jugar cartas sin pagar su coste».
  * «No puede ser afectado por Oros ni cartas oponentes de coste 1 o menos».
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import colocar, partida  # noqa: E402
from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.efectos import generar_oro, perder_habilidad  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


class MarVentana(unittest.TestCase):
    def test_c174_se_ofrece_al_comienzo_de_cualquier_fase(self):
        g = partida(301)
        g.state.tp = TP.VIGILIA_LIBRE
        mar = colocar(g, 0, 174, Zone.MANO)
        for _ in range(3):
            g.state.oro_de_prueba(0)
        esperado = Action.jugar(mar.uid)
        for clave in ("agrupacion_propia", "bloqueo", "batalla_inicio",
                      "fase_final_inicio"):
            g.state.ventana_fase = clave
            g.state.ventana_fase_jugador = 0
            self.assertIn(esperado, g.acciones_legales(0),
                          f"no se ofrece en {clave}")
        # La ventana automatica solo se abre si hay una oferta real.
        g.state.ventana_fase = None
        g.state.ventana_fase_jugador = None
        self.assertTrue(g._abrir_ventana_fase("agrupacion_propia"))
        self.assertEqual(g.state.ventana_fase, "agrupacion_propia")


class MarProhibiciones(unittest.TestCase):
    def test_c174_no_se_puede_generar_oro(self):
        g = partida(302)
        colocar(g, 0, 174, Zone.LINEA_APOYO)
        p = g.state.jugadores[0]
        antes = p.oro_virtual
        generar_oro(g, 0, 3)
        self.assertEqual(p.oro_virtual, antes)
        self.assertTrue(any(e.tipo == "generar_oro_prohibido"
                            for e in g.state.log.events))

    def test_c174_no_se_puede_reducir_el_coste(self):
        g = partida(303)
        caos = colocar(g, 0, 74, Zone.MANO)
        caos.coste_mod = -1
        self.assertEqual(g.coste_efectivo(caos), 2)
        colocar(g, 0, 174, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(caos), 3)
        self.assertTrue(g.prohibe_reducir_costes(0)[0])
        self.assertTrue(g.prohibe_reducir_costes(1)[0])

    def test_c174_no_se_puede_jugar_sin_pagar_el_coste(self):
        g = partida(304)
        colocar(g, 0, 174, Zone.LINEA_APOYO)
        self.assertTrue(g.prohibe_jugar_sin_coste(0)[0])
        self.assertTrue(g.prohibe_jugar_sin_coste(1)[0])


class MarInmunidad(unittest.TestCase):
    def test_c174_inmunidad_frente_a_oro_y_oponente_de_coste_1(self):
        g = partida(305)
        mar = colocar(g, 0, 174, Zone.LINEA_APOYO)
        rival_1 = colocar(g, 1, 199, Zone.MANO)       # oponente, coste 1
        propio_1 = colocar(g, 0, 287, Zone.MANO)      # propio, coste 1
        oro = colocar(g, 1, 25, Zone.RESERVA_ORO)     # un Oro, de quien sea
        self.assertFalse(g.puede_ser_afectado(mar, rival_1)[0])
        self.assertFalse(g.puede_ser_afectado(mar, oro)[0])
        self.assertTrue(g.puede_ser_afectado(mar, propio_1)[0])
        # Fuera de juego no hay inmunidad activa (08:14-15).
        g.state.mover(mar, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(g.puede_ser_afectado(mar, rival_1)[0])

    def test_c174_paraguas_sobre_modificar_habilidades(self):
        g = partida(306)
        mar = colocar(g, 0, 174, Zone.LINEA_APOYO)
        rival_1 = colocar(g, 1, 199, Zone.MANO)
        perder_habilidad(g, 1, carta=mar.uid, fuente=rival_1)
        self.assertFalse(C.silenciada(g, mar))
        self.assertTrue(any(
            e.tipo == "perder_habilidad_omitida"
            and e.datos.get("motivo") == "inmunidad"
            for e in g.state.log.events))
        # Una carta PROPIA de coste 1 si puede afectarlo.
        g2 = partida(307)
        mar2 = colocar(g2, 0, 174, Zone.LINEA_APOYO)
        propio_1 = colocar(g2, 0, 287, Zone.MANO)
        perder_habilidad(g2, 0, carta=mar2.uid, fuente=propio_1)
        self.assertTrue(C.silenciada(g2, mar2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
