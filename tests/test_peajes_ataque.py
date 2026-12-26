"""Dos Terremotos (#2249) y Sanziana (#1060): solo peajes pagables de C1."""
import unittest
from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from myl.engine import continuas as C
from plantilla_dracula import colocar_dracula as D, responder_dracula
from plantilla_libertadores import colocar_libertadores
from test_cartera_compuestas import escena
from test_terminal_lider import ir_a_oro


def escenario(n, obligatorio):
    g=escena()
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    if obligatorio:
        D(g,0,1060,Z.LINEA_DEFENSA).turno_entrada_juego=g.state.turno
    targets=[D(g,1,1152,Z.LINEA_DEFENSA) for _ in range(2)]
    for c in targets:
        c.turno_entrada_juego=1
    for j in (0,1):
        for _ in range(6):
            g.state.oro_de_prueba(j)
    g.state.jugadores[1].castillo.clear()
    for _ in range(n):
        colocar_libertadores(g,1,2018,Z.CASTILLO)
    def terremoto(j,objetivo):
        t=colocar_libertadores(g,j,2249,Z.MANO)
        a=Action.jugar(t.uid,objetivo=objetivo.uid)
        if a in g.acciones_legales():
            g.aplicar(a)
        else:
            assert Action.jugar(t.uid) in g.acciones_legales()
            g.aplicar(Action.jugar(t.uid))
        responder_dracula(g,elegir=(objetivo.uid,),aceptar=False)
        assert t.zona is Z.CEMENTERIO
    terremoto(0,targets[0])
    ir_a_oro(g,1)
    g.aplicar(Action(A.CERRAR_VENTANA_ORO))
    terremoto(1,targets[1])
    assert [C.peaje_atacar_botar(g,c) for c in targets]==[5,5]
    assert len(g.state.jugadores[1].castillo)==n
    return g,targets


class PeajesDeAtaque(unittest.TestCase):
    def test_dos_terremotos_no_ofrecen_una_agrupacion_que_no_puede_pagar(self):
        g,(a,b)=escenario(9,False)
        # Pasar prioridad fuera de Guerra no debe saltar directo a Daño.
        with self.assertRaises(GameError):
            g.aplicar(Action.pasar())
        self.assertIs(g.state.tp,TP.VIGILIA_LIBRE)
        g.aplicar(Action(A.OMITIR_BATALLA))
        g.auto_avanzar()
        self.assertIs(g.state.tp,TP.DECLARAR_ATAQUE)
        self.assertSetEqual(set(g.acciones_legales()),{
            Action.atacar((a.uid,)),Action.atacar((b.uid,))})
        with self.assertRaises(GameError):
            g.aplicar(Action.atacar((a.uid,b.uid)))
        self.assertEqual(len(g.state.jugadores[1].castillo),9)
        g.aplicar(Action.atacar((a.uid,)))
        self.assertEqual(len(g.state.jugadores[1].castillo),4)
        self.assertIs(a.zona,Z.LINEA_ATAQUE)

    def test_sanziana_no_exige_un_grupo_impagable_y_si_exige_ambos_si_puede(self):
        for n in (9,12):
            with self.subTest(n=n):
                g,(a,b)=escenario(n,True)
                g.aplicar(Action(A.OMITIR_BATALLA))
                g.auto_avanzar()
                doble=Action.atacar((a.uid,b.uid))
                opciones=g.acciones_legales()
                if n==9:
                    self.assertSetEqual(set(opciones),{
                        Action.atacar((a.uid,)),Action.atacar((b.uid,))})
                    g.aplicar(opciones[0])
                    self.assertEqual(len(g.state.jugadores[1].castillo),4)
                else:
                    self.assertEqual(opciones,[doble])
                    g.aplicar(doble)
                    self.assertEqual(len(g.state.jugadores[1].castillo),2)

    def test_sin_pago_individual_no_inicia_batalla_ni_engancha_sanziana(self):
        g,(a,b)=escenario(4,True)
        self.assertFalse(g.atacantes_posibles(1))
        self.assertFalse(g.atacantes_obligados(1))
        g.aplicar(Action(A.OMITIR_BATALLA))
        self.assertIs(g.state.tp,TP.INICIO_FASE_FINAL)
        self.assertEqual(len(g.state.jugadores[1].castillo),4)



    def test_c1_no_acepta_uid_repetido_como_dos_atacantes(self):
        g,(a,b)=escenario(12,False)
        g.aplicar(Action(A.OMITIR_BATALLA))
        g.auto_avanzar()
        repetido=Action.atacar((a.uid,a.uid))
        self.assertNotIn(repetido,g.acciones_legales())
        with self.assertRaisesRegex(GameError,"mismo atacante"):
            g.aplicar(repetido)
        self.assertEqual(len(g.state.jugadores[1].castillo),12)
        self.assertIs(a.zona,Z.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main(verbosity=2)

