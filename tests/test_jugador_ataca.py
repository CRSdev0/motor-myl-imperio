"""Lectura local: 'tu oponente debe atacar' no obliga a cada Aliado."""
import unittest
from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from myl.engine import efectos as E
from plantilla_dracula import colocar_dracula as D
from test_cartera_compuestas import escena


def mesa(imp,*,activo=0, posibilidad=True):
    g=escena(turno=activo)
    f=None
    if imp is not None:
        f=D(g,1-activo,imp,Z.RESERVA_ORO if imp==1127 else Z.LINEA_DEFENSA)
    atacantes=[D(g,activo,1152,Z.LINEA_DEFENSA) for _ in range(2)]
    for x in atacantes:
        x.turno_entrada_juego=1 if posibilidad else g.state.turno
    return g,f,atacantes


class QuienDebeAtacar(unittest.TestCase):
    def test_elijah_y_craneo_exigen_batalla_pero_no_que_ataquen_todos(self):
        for imp in (1067,1127):
            for lado in (0,1):
                with self.subTest(imp=imp,lado=lado):
                    g,fuente,(a,b)=mesa(imp,activo=lado)
                    saltar=Action(A.SALTAR_BATALLA)
                    self.assertNotIn(saltar,g.acciones_legales())
                    with self.assertRaises(GameError):
                        g.aplicar(saltar)
                    g.aplicar(Action(A.CERRAR_VIGILIA))
                    g.auto_avanzar()
                    self.assertSetEqual(set(g.acciones_legales()),{
                        Action.atacar([a.uid]),Action.atacar([b.uid]),
                        Action.atacar([a.uid,b.uid])})
                    g.aplicar(Action.atacar([a.uid]))
                    self.assertIs(a.zona,Z.LINEA_ATAQUE)
                    self.assertIs(b.zona,Z.LINEA_DEFENSA)

    def test_sanziana_si_obliga_a_las_dos_cartas(self):
        g,_,(a,b)=mesa(1060)
        self.assertNotIn(Action(A.SALTAR_BATALLA),g.acciones_legales())
        g.aplicar(Action(A.CERRAR_VIGILIA))
        g.auto_avanzar()
        self.assertEqual(g.acciones_legales(),[Action.atacar([a.uid,b.uid])])

    def test_elijah_silenciado_o_sin_candidatos_no_obliga(self):
        g,f,_=mesa(1067)
        E.perder_habilidad(g,0,carta=f.uid,duracion="turno")
        self.assertIn(Action(A.SALTAR_BATALLA),g.acciones_legales())
        g,f,_=mesa(1127,posibilidad=False)
        g.aplicar(Action(A.CERRAR_VIGILIA))
        self.assertIs(g.state.tp,TP.INICIO_FASE_FINAL)


if __name__ == "__main__":
    unittest.main(verbosity=2)

