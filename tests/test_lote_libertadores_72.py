"""Lote 72 de Libertadores: Tue Tue y ¡Aún tenemos patria!."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    def_de_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


def _en_juego(g, jugador):
    from myl.engine import Zone as Z

    return [c for z in (Z.LINEA_DEFENSA, Z.LINEA_ATAQUE, Z.LINEA_APOYO,
                        Z.RESERVA_ORO, Z.ORO_PAGADO)
            for c in g.state.jugadores[jugador].zona(z)]


def _anulable(g, inst, jugador=P0):
    """Juega ``inst`` y devuelve si su marco se puede anular en el Paso D."""
    visto = []
    orig = g._paso_d_y_e_jugada

    def espia(*a, **k):
        visto.append(g.puede_anular_marco(g.en_curso[-1]))
        return orig(*a, **k)

    g._paso_d_y_e_jugada = espia
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    for _ in range(g.coste_efectivo(inst, jugador=jugador)):
        g.state.oro_de_prueba(jugador)
    g.aplicar(Action.jugar(inst.uid))
    responder_libertadores(g)
    return visto[0]


class LoteLibertadores72(unittest.TestCase):
    # ------------------------------------------------------------ 2046
    def test_c2046_vigilia_cada_jugador_destruye_uno_propio(self):
        g = partida_libertadores(1)
        tue = colocar_libertadores(g, P0, 2046, Zone.LINEA_APOYO)
        mios = [colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
                for _ in range(2)]
        suyos = [colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
                 for _ in range(2)]
        activar_libertadores(g, tue)
        self.assertIs(mios[0].zona, Zone.CEMENTERIO)
        self.assertIs(suyos[0].zona, Zone.CEMENTERIO)
        self.assertIs(tue.zona, Zone.LINEA_APOYO)

    def test_c2046_vigilia_una_vez_por_turno(self):
        g = partida_libertadores(1)
        tue = colocar_libertadores(g, P0, 2046, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        self.assertTrue(activaciones_libertadores(g, tue))
        activar_libertadores(g, tue)
        vigilia = [a for a in activaciones_libertadores(g, tue)
                   if a.objetivo == 0]
        self.assertEqual(vigilia, [])

    def test_c2046_desde_cementerio_busca_una_copia(self):
        g = partida_libertadores(1)
        tue = colocar_libertadores(g, P0, 2046, Zone.CEMENTERIO)
        copia = colocar_libertadores(g, P0, 2046, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        activar_libertadores(g, tue, 1)
        self.assertIs(tue.zona, Zone.DESTIERRO)
        self.assertIs(copia.zona, Zone.MANO)

    def test_c2046_configuracion(self):
        e = entrada_de_libertadores(2046)
        self.assertTrue(e["completo_carta"])
        vigilia, cementerio = e["activadas"]
        self.assertEqual(vigilia["momentos"], ["vigilia_propia"])
        self.assertEqual(vigilia["programa"][0]["params"]["a"],
                         "cada_jugador")
        self.assertEqual(cementerio["zona"], "cementerio")
        self.assertEqual(cementerio["programa"][0]["params"]["filtro"],
                         "copia_de_tue_tue")

    # ------------------------------------------------------------ 2043
    def test_c2043_jugable_en_fase_final_bota_y_roba(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2043, Zone.MANO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        for _ in range(5):
            colocar_libertadores(g, P1, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        for _ in range(def_de_libertadores(2043).coste_oro or 0):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(patria.uid))
        responder_libertadores(g)
        self.assertIs(patria.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c2043_segundo_aliado_del_turno_no_es_anulable(self):
        g = partida_libertadores(1)
        patria = colocar_libertadores(g, P0, 2043, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g._disparar_ventana("comienzo_turno")
        responder_libertadores(g)
        self.assertTrue(g.state.jugadas_no_anulables)
        a1 = colocar_libertadores(g, P0, 2018, Zone.MANO)
        a2 = colocar_libertadores(g, P0, 2018, Zone.MANO)
        self.assertEqual(_anulable(g, a1), (True, ""))
        self.assertEqual(_anulable(g, a2), (False, "inmunidad"))

    def test_c2043_desde_la_mano_no_protege(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2043, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        a1 = colocar_libertadores(g, P0, 2018, Zone.MANO)
        a2 = colocar_libertadores(g, P0, 2018, Zone.MANO)
        self.assertEqual(_anulable(g, a1), (True, ""))
        self.assertEqual(_anulable(g, a2), (True, ""))

    def test_c2043_configuracion(self):
        e = entrada_de_libertadores(2043)
        self.assertTrue(e["completo_carta"])
        self.assertIn("fase_final_propia",
                      e["resolucion_talisman"]["momentos"])
        self.assertEqual(e["programa"][0]["evento"], "comienzo_turno")
        self.assertEqual(e["programa"][0]["desde_zonas"], ["Cementerio"])
        self.assertEqual(e["programa"][0]["params"]["indice"], 2)


if __name__ == "__main__":
    unittest.main()
