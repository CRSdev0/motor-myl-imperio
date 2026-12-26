"""Garfio Pirata #3031: cronología de la continua, FAQ oficial Imperio."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_onyria import (
    activaciones_onyria, colocar_onyria, def_de_onyria, jugar_onyria,
    neutralizar_onyria, partida_onyria, relleno_onyria, responder_onyria,
)
from myl.engine import Zone
from myl.engine import continuas as C
from myl.engine.timing import TP


class PrioridadGarfio(unittest.TestCase):
    def preparar(self, orden):
        g = partida_onyria(43)
        armas, portadores = {}, {}
        # Los UID de la Mano son siempre P0 antes de P1; no son timestamps.
        for j in (0, 1):
            relleno_onyria(g, j, Zone.CASTILLO, 8, excluir=(3031, 3052, 3261))
            portadores[j] = colocar_onyria(g, j, 3052, Zone.LINEA_DEFENSA)
            neutralizar_onyria(g, def_de_onyria(3052))
            armas[j] = colocar_onyria(g, j, 3031, Zone.MANO)
        for j in orden:
            jugar_onyria(g, armas[j], portadores[j].uid)
            responder_onyria(g)
            self.assertIn(armas[j].uid, portadores[j].armas)
            self.assertIsNotNone(armas[j].orden_entrada)
        return g, armas, portadores

    def prioridad(self, g, atacante):
        st = g.state
        st.turno_de = st.activo = st.prioridad = atacante
        st.inactivo = 1 - atacante
        st.tp = TP.INICIO_GUERRA_TALISMANES
        g.auto_avanzar()
        self.assertIs(st.tp, TP.GUERRA_TALISMANES)
        self.assertEqual(st.turno_de, atacante)
        self.assertEqual(g.quien_decide(), st.prioridad)
        return st.prioridad

    def test_sin_garfio_empieza_defensor(self):
        g, _, _ = self.preparar(())
        self.assertEqual(self.prioridad(g, 0), 1)
        self.assertEqual(self.prioridad(g, 1), 0)

    def test_garfio_unico_puede_dar_prioridad_al_atacante(self):
        g, _, _ = self.preparar((0,))
        self.assertEqual(self.prioridad(g, 0), 0)

    def test_dos_garfios_usan_orden_de_entrada_en_ambas_direcciones(self):
        for primero, segundo in ((0, 1), (1, 0)):
            with self.subTest(primero=primero):
                g, armas, _ = self.preparar((primero, segundo))
                self.assertLess(armas[primero].orden_entrada,
                                armas[segundo].orden_entrada)
                for atacante in (0, 1):
                    self.assertEqual(self.prioridad(g, atacante), primero)

    def test_cerbero_real_silencia_y_turno_restaura_pero_no_antiguedad(self):
        g, armas, _ = self.preparar((0, 1))
        self.assertEqual(self.prioridad(g, 0), 0)
        cerbero = colocar_onyria(g, 1, 3261, Zone.CEMENTERIO)
        st = g.state
        st.turno_de = st.activo = st.prioridad = 1
        st.inactivo = 0
        st.tp = TP.VIGILIA_LIBRE
        g.aplicar(activaciones_onyria(g, cerbero, 1)[0])
        responder_onyria(g, elegir=(armas[0].uid,))
        self.assertIs(cerbero.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(g, armas[0]))
        self.assertEqual(self.prioridad(g, 1), 1)
        st.tp = TP.FIN_DE_TURNO
        g.auto_avanzar()
        self.assertFalse(C.silenciada(g, armas[0]))
        self.assertTrue(C.prioridad_guerra_de(g, 0))
        self.assertTrue(C.prioridad_guerra_de(g, 1))
        self.assertEqual(self.prioridad(g, 0), 1)


if __name__ == "__main__":
    unittest.main()

