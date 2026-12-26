"""FAQ Imperio 26-10-2026: Botar simultáneo y resultado de duelo nulo."""
from __future__ import annotations

import unittest
from plantilla_cartas import partida, colocar, Zone
from myl.engine import Action


class BotarSimultaneo(unittest.TestCase):
    def sextosello(self, cantidades, escudo=False, *, descarte=None):
        g = partida(12506)
        g.primer_turno = False
        for j, n in enumerate(cantidades):
            for _ in range(n):
                colocar(g, j, 0, Zone.CASTILLO)
        if escudo:
            # Prevención diferida de un solo golpe, montada sin cambiar
            # el programa de Sexto Sello ni el flujo de la jugada.
            g.state.jugadores[0].escudos_dano.append(
                {"hasta_turno": g.state.turno, "fuente": -1})
        if descarte is not None:
            g.state.jugadores[1].prevenciones_dano_por_descarte.append(
                {"hasta_turno": g.state.turno, "fuente": -1})
            c = colocar(g, 1, 0, Zone.MANO)
        t = colocar(g, 0, 61, Zone.MANO)
        for _ in range(g.db.get(t.def_id).coste_oro):
            g.state.oro_de_prueba(0)
        accion = Action.jugar(t.uid)
        self.assertIn(accion, g.acciones_legales(0))
        g.aplicar(accion)
        if descarte is not None:
            self.assertEqual(g.elecciones[0].jugador, 1)
            reaccion = Action.elegir_cartas((c.uid,) if descarte else ())
            self.assertIn(reaccion, g.acciones_legales(1))
            g.aplicar(reaccion)
        self.assertFalse(g.elecciones)
        return g

    def test_dos_castillos_vacios_producen_nulo_sin_ganador(self):
        g = self.sextosello((6, 6))
        self.assertTrue(g.terminada)
        self.assertTrue(g.state.duelo_nulo)
        self.assertIsNone(g.state.ganador)
        self.assertEqual([p.ha_perdido for p in g.state.jugadores], [True, True])
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [0, 0])
        finales = [e for e in g.log.events if e.tipo == "fin"]
        self.assertEqual(len(finales), 1)
        self.assertTrue(finales[0].datos["duelo_nulo"])
        self.assertEqual(g.acciones_legales(), [])
        antes = len(g.log.events)
        g.auto_avanzar()
        self.assertEqual(len(g.log.events), antes)

    def test_primera_ronda_decisiva_toca_los_dos_castillos(self):
        g = self.sextosello((1, 2))
        self.assertTrue(g.terminada)
        self.assertFalse(g.state.duelo_nulo)
        self.assertEqual(g.state.ganador, 1)
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [0, 1])

    def test_sin_derrota_los_dos_reciben_las_seis(self):
        g = self.sextosello((9, 9))
        self.assertFalse(g.terminada)
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [3, 3])

    def test_declinar_prevencion_del_ultimo_afectado_produce_nulo(self):
        g = self.sextosello((6, 6), descarte=False)
        self.assertTrue(g.state.duelo_nulo)
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [0, 0])

    def test_prevenir_por_descarte_el_ultimo_afectado_no_protege_al_primero(self):
        g = self.sextosello((6, 6), descarte=True)
        self.assertFalse(g.state.duelo_nulo)
        self.assertEqual(g.state.ganador, 1)
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [0, 6])

    def test_prevencion_protege_solo_su_castillo_y_todo_su_tramo(self):
        g = self.sextosello((6, 6), escudo=True)
        self.assertEqual([len(p.castillo) for p in g.state.jugadores], [6, 0])
        self.assertTrue(g.terminada)
        self.assertFalse(g.state.duelo_nulo)
        self.assertEqual(g.state.ganador, 0)


if __name__ == "__main__":
    unittest.main()
