"""Imperio DAR 5.C: entrar a Batalla no es obligatorio."""
import unittest

from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from plantilla_dracula import colocar_dracula as D, responder_dracula
from test_cartera_compuestas import escena

DUQUE, ELIJAH = 1152, 1067


def paso_final(g):
    # No tomar una decisi\u00f3n adicional: esta prueba es la frontera Vigilia.
    assert g.state.tp is TP.INICIO_FASE_FINAL


class BatallaOpcional(unittest.TestCase):
    def mesa(self, *, inmaduro=False, obligacion=False, respuesta=True):
        g=escena()
        duque=D(g,0,DUQUE,Z.LINEA_DEFENSA)
        duque.turno_entrada_juego=g.state.turno if inmaduro else 1
        if obligacion:
            D(g,1,ELIJAH,Z.LINEA_DEFENSA)
        reactivo=D(g,1,ELIJAH,Z.MANO) if respuesta else None
        for _ in range(6):
            g.state.oro_de_prueba(1)
        return g,duque,reactivo

    def omitir(self):
        # La referencia roja carece del verbo: no confundirlo con su
        # OMITIR_BATALLA hist\u00f3rico, que cierra Vigilia y suele entrar a C.
        t = A.__members__.get("SALTAR_BATALLA")
        self.assertIsNotNone(t,"falta la opci\u00f3n DAR 5.C de no atacar")
        return Action(t)

    def test_puede_ir_a_final_sin_activar_ventanas_de_una_batalla(self):
        g,duque,elijah=self.mesa()
        opcion=self.omitir()
        self.assertIn(opcion,g.acciones_legales(0))
        self.assertEqual(g.acciones_legales(1),[])
        rival_antes=len(g.state.jugadores[1].castillo)
        g.aplicar(opcion)
        paso_final(g)
        self.assertIs(duque.zona,Z.LINEA_DEFENSA)
        self.assertFalse(g.state.jugadores[0].ataco_este_turno)
        self.assertFalse(g.elecciones)
        self.assertIsNone(g.state.ventana_fase)
        self.assertEqual(len(g.state.jugadores[1].castillo),rival_antes)
        self.assertIs(elijah.zona,Z.MANO)

    def test_elijah_hace_obligatorio_combatir_si_pero_solo_si_es_posible(self):
        g,duque,elijah=self.mesa(obligacion=True)
        self.assertEqual(g.atacantes_obligados(0), [])
        self.assertTrue(g.debe_iniciar_batalla(0))
        opcion=self.omitir()
        self.assertNotIn(opcion,g.acciones_legales())
        with self.assertRaisesRegex(GameError,"debe atacar"):
            g.aplicar(opcion)
        self.assertIs(g.state.tp,TP.VIGILIA_LIBRE)
        g.aplicar(Action(A.OMITIR_BATALLA))
        g.auto_avanzar()
        self.assertIn(Action.atacar([duque.uid]),g.acciones_legales())
        g,duque,elijah=self.mesa(obligacion=True,inmaduro=True)
        self.assertFalse(g.atacantes_obligados(0))
        self.assertIn(Action(A.OMITIR_BATALLA),g.acciones_legales())
        g.aplicar(Action(A.OMITIR_BATALLA))
        paso_final(g)

    def test_no_puede_declarar_ataque_fuera_de_c1_ni_enviar_seleccion_vacia(self):
        g,duque,elijah=self.mesa()
        buena=Action.atacar([duque.uid])
        with self.assertRaises(GameError):
            g.aplicar(buena)
        self.assertIs(g.state.tp,TP.VIGILIA_LIBRE)
        self.assertIs(duque.zona,Z.LINEA_DEFENSA)
        with self.assertRaises(GameError):
            g.aplicar(Action.bloquear([]))
        self.assertIs(g.state.tp,TP.VIGILIA_LIBRE)
        g.aplicar(Action(A.OMITIR_BATALLA))
        g.auto_avanzar()
        self.assertIs(g.state.tp,TP.DECLARAR_ATAQUE)
        with self.assertRaises(GameError):
            g.aplicar(Action(A.DECLARAR_ATAQUE))
        with self.assertRaises(GameError):
            g.aplicar(self.omitir())
        self.assertIn(buena,g.acciones_legales())
        g.aplicar(buena)
        self.assertIs(duque.zona,Z.LINEA_ATAQUE)
        g.auto_avanzar()
        self.assertIn(Action.jugar(elijah.uid),g.acciones_legales(1))
        g.aplicar(Action.jugar(elijah.uid))
        responder_dracula(g,aceptar=False)
        self.assertIs(elijah.zona,Z.LINEA_DEFENSA)

    def test_si_queda_sin_atacantes_una_batalla_iniciada_c2_aun_existe(self):
        g,duque,elijah=self.mesa()
        g.aplicar(Action(A.OMITIR_BATALLA))
        self.assertIs(g.state.tp,TP.INICIO_BATALLA)
        # Intervenimos el estado previo: la Batalla ya fue iniciada, pero su
        # \u00fanico atacante posible deja de estar en juego antes de C1.c.
        g.state.mover(duque,Z.MANO,razon="fixture_sale_antes_de_C1")
        if g.elecciones:
            responder_dracula(g,aceptar=False)
        self.assertIs(duque.zona,Z.MANO)
        g.auto_avanzar()
        self.assertEqual(g.state.ventana_fase,"bloqueo")
        self.assertIn(Action.jugar(elijah.uid),g.acciones_legales(1))
        g.aplicar(Action(A.CERRAR_VENTANA_FASE))
        g.auto_avanzar()
        self.assertIn(Action.bloquear([]),g.acciones_legales(1))
        g.aplicar(Action.bloquear([]))
        g.auto_avanzar()
        self.assertIs(g.state.tp,TP.GUERRA_TALISMANES)


if __name__ == "__main__":
    unittest.main(verbosity=2)

