"""Regresión para que los labels opacos nunca inviertan la decisión."""
import unittest
from myl.agentes.contrato import SesionAgente
from myl.engine import ActionType as A, TP, Zone as Z
from tests.test_contrato_agentes import llamada
from tests.plantilla_libertadores import partida_libertadores,colocar_libertadores as poner
from tools.laboratorio_ia_doble import vista_para_actor

class TestTransicionBatallaLAB(unittest.TestCase):
    def preparar(self,atacante):
        g=partida_libertadores(35)
        g.modo_ventana_respuesta="siempre"
        g.state.tp=TP.VIGILIA_LIBRE
        g.state.turno=3
        g.primer_turno=False
        if atacante:
            c=poner(g,0,2001,Z.LINEA_DEFENSA)
            assert c.uid in {x.uid if hasattr(x,"uid") else x for x in g.atacantes_posibles(0)}
        return g
    def actuar(self,g,quiere,frase):
        s=SesionAgente(g,0,sombra=False,laboratorio_doble=True)
        o=s.observar()
        v=vista_para_actor(o,1,"juego")
        x=next(a for a in v["opciones"] if a["tipo"]==quiere)
        self.assertEqual(x["descripcion"],frase)
        self.assertEqual(llamada(s,"elegir",o,id=x["id"])["tipo"],"aplicada")
    def test_cierre_abre_batalla_si_tiene_atacante(self):
        g=self.preparar(True)
        self.actuar(g,"cerrar_vigilia","Cerrar Vigilia e iniciar Batalla si se puede atacar")
        self.assertIs(g.state.tp,TP.INICIO_BATALLA)
        g.auto_avanzar()
        self.assertIs(g.state.tp,TP.DECLARAR_ATAQUE)
    def test_declinar_batalla_no_declara_ataque(self):
        g=self.preparar(True)
        self.actuar(g,"saltar_batalla","Ir a Fase Final sin iniciar Batalla")
        self.assertIs(g.state.tp,TP.INICIO_FASE_FINAL)
    def test_si_no_puede_atacar_el_cierre_llega_a_final_sin_oferta_falsa(self):
        g=self.preparar(False)
        self.assertNotIn(A.SALTAR_BATALLA,{a.tipo for a in g.acciones_legales()})
        self.actuar(g,"cerrar_vigilia","Cerrar Vigilia e iniciar Batalla si se puede atacar")
        self.assertIs(g.state.tp,TP.INICIO_FASE_FINAL)
