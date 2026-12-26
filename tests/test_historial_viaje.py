"""Trono del Cielo: el turno anterior del rival sobrevive a Viaje Temporal."""
import unittest
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine import continuas as C
from plantilla_cartas import colocar
from plantilla_dracula import responder_dracula, activar_dracula
from plantilla_onyria import colocar_onyria
from test_cartera_compuestas import escena
from test_terminal_lider import ir_a_oro


def sigue_en_oro(g, quien, turno):
    for _ in range(125):
        if g.elecciones:
            responder_dracula(g,aceptar=False)
            continue
        g.auto_avanzar()
        if g.elecciones:
            continue
        if (g.state.turno_de == quien and g.state.turno == turno
                and g.state.tp is TP.PONER_ORO):
            return
        acts=g.acciones_legales()
        g.aplicar(next((a for a in acts if a.tipo in (
            A.OMITIR_BATALLA,A.CERRAR_VENTANA_ORO,A.CERRAR_VENTANA_FASE,
            A.PASAR_PRIORIDAD,A.CERRAR_FASE_FINAL)
            or (a.tipo is A.DECLARAR_BLOQUEO and not a.pares)),acts[0]))
    raise AssertionError((g.state.turno,g.state.tp))


class HistorialViajeTemporal(unittest.TestCase):
    def test_viaje_y_trono_consultan_quien_cerro_realmente(self):
        for lado in (0,1):
            with self.subTest(lado=lado):
                rival=1-lado
                g=escena(turno=rival)
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                trono=colocar(g,lado,25,Z.RESERVA_ORO)
                viaje=colocar_onyria(g,lado,3108,Z.MANO)
                for _ in range(8):
                    g.state.oro_de_prueba(lado)
                for _ in range(2):
                    sariel=colocar(g,rival,51,Z.LINEA_DEFENSA)
                    activar_dracula(g,sariel)
                ir_a_oro(g,lado)
                self.assertEqual(g.state.turno,5)
                self.assertEqual(C.unidades_oro(g,trono),2)
                g.aplicar(Action(A.CERRAR_VENTANA_ORO))
                jugada=Action.jugar(viaje.uid)
                self.assertIn(jugada,g.acciones_legales())
                g.aplicar(jugada)
                responder_dracula(g,aceptar=False)
                self.assertIs(viaje.zona,Z.DESTIERRO)
                sigue_en_oro(g,lado,6)
                self.assertEqual(g.state.turno_historial(rival,"anterior_propio"),4)
                self.assertEqual(C.unidades_oro(g,trono),2)
                sigue_en_oro(g,rival,7)
                # Al estar en su turno, el anterior del rival sigue siendo
                # T4 aunque ya ocurri\u00f3 hace tres turnos ordinales.
                self.assertEqual(g.state.contar_historial(
                    rival,"anterior_propio","genero",tipos=("oro",)),2)
                self.assertEqual(C.unidades_oro(g,trono),2)
                sigue_en_oro(g,lado,8)
                self.assertEqual(g.state.turno_historial(rival,"anterior_propio"),7)
                self.assertEqual(C.unidades_oro(g,trono),1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

