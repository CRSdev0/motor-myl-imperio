"""Control y combate: DAR fase C1c, DAR Glosario Furia y
https://blog.myl.cl/primeros-pasos-en-myl-manual-de-juego-basico/.
El fixture cambia control por el núcleo; el juego real con Jeremiel se
cubre adicionalmente en pruebas dirigidas fuera de esta clase.
"""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_dracula import Action, TP, Zone, colocar_dracula, partida_dracula
from myl.engine import GameError


def escena(j,n=1152):
    g=partida_dracula(118111+j)
    g.state.turno=6
    g.state.activo=j
    g.state.turno_de=j
    g.state.tp=TP.VIGILIA_LIBRE
    c=colocar_dracula(g,1-j,n,Zone.LINEA_DEFENSA)
    c.turno_entrada_juego=2
    old=colocar_dracula(g,j,1152,Zone.LINEA_DEFENSA)
    old.turno_entrada_juego=2
    return g,c,old


class AntiguedadDeControl(unittest.TestCase):
    def test_normal_no_ataca_al_cambiar_control_y_control_antiguo_si(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,c,old=escena(j)
                oldid=c.identidad_copia
                self.assertTrue(g._ganar_control(c,j,razon="fixture_control"))
                self.assertNotEqual(oldid,c.identidad_copia)
                self.assertEqual(c.turno_entrada_juego,2)
                self.assertNotIn(c,g.atacantes_posibles(j))
                self.assertIn(old,g.atacantes_posibles(j))
                g.state.tp=TP.DECLARAR_ATAQUE
                self.assertNotIn(Action.atacar([c.uid]),g.acciones_legales())
                state=g.state.snapshot(),g.rng.getstate(),len(g.log.events)
                with self.assertRaises(GameError):
                    g.aplicar(Action.atacar([c.uid]))
                self.assertEqual(state,(g.state.snapshot(),g.rng.getstate(),len(g.log.events)))
                self.assertIs(c.zona,Zone.LINEA_DEFENSA)

    def test_furia_puede_atacar_el_mismo_turno(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,c,_=escena(j,1050)
                self.assertTrue(g._ganar_control(c,j,razon="fixture_control"))
                g.state.tp=TP.DECLARAR_ATAQUE
                self.assertIn(Action.atacar([c.uid]),g.acciones_legales())
                g.aplicar(Action.atacar([c.uid]))
                self.assertIn(c.uid,g.atacantes)

    def test_solo_agrupacion_natural_lo_habilita_otra_vez(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,c,_=escena(j)
                self.assertTrue(g._ganar_control(c,j,razon="fixture_control"))
                g.state.mover(c,Zone.LINEA_ATAQUE,razon="fixture_linea")
                self.assertTrue(g.state.agrupar_carta(c,por_efecto=True))
                self.assertNotIn(c,g.atacantes_posibles(j))
                # La Agrupación del rival no hace madurar el control de j.
                g.state.agrupar(1-j)
                self.assertNotIn(c,g.atacantes_posibles(j))
                # Fase real de j por el mismo punto del motor que avanza turno.
                g.state.turno=8
                self.assertNotIn(c,g.atacantes_posibles(j))
                g.state.tp=TP.AGRUPACION
                g.auto_avanzar()
                self.assertIn(c,g.atacantes_posibles(j))

    def test_puede_atacar_al_entrar_no_equivale_a_furia_al_transferir(self):
        for j in (0,1):
            with self.subTest(j=j):
                g,c,_=escena(j,1153)
                self.assertTrue(g.es_ataque_al_entrar(c))
                self.assertFalse(g.es_con_furia(c))
                self.assertTrue(g._ganar_control(c,j,razon="fixture_control"))
                self.assertNotIn(c,g.atacantes_posibles(j))
