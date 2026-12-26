"""Rojo/reverde CLI de pruebas para la redirección, por jugadas públicas."""
import unittest
from myl.engine import Action,ActionType as A,Zone as Z
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D,responder_dracula
from plantilla_onyria import colocar_onyria as O
from test_cartera_compuestas import escena
from test_fision_chestnut_diferida import aplicar

def ventana(con_ira=True,con_sustituta=True,tercera=False):
    g=escena()
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    uno=O(g,0,3374,Z.LINEA_DEFENSA)
    dos=O(g,0,3374,Z.LINEA_DEFENSA) if con_sustituta else None
    tres=O(g,0,3374,Z.LINEA_DEFENSA) if tercera else None
    h=O(g,0,3067,Z.MANO)
    ira=V(g,1,251,Z.MANO) if con_ira else None
    pago=D(g,0,1152,Z.MANO)
    for j in (0,1):
        for _ in range(6):g.state.oro_de_prueba(j)
    aplicar(g,Action.jugar(h.uid))
    objetivo=Action.elegir_cartas((uno.uid,))
    if objetivo in g.acciones_legales():
        aplicar(g,objetivo)
    return g,uno,dos,ira,pago,h,tres

def declarar(g,ira,objetivos,pago,hundir):
    aplicar(g,Action.jugar(ira.uid))
    for _ in range(18):
        if not g.elecciones:
            break
        e=g.elecciones[0]
        if e.tipo.value=="respuesta" and e.jugador==0 and any(
                getattr(m,"uid",None)==hundir.uid and m.id==e.marco
                for m in g.en_curso):
            break
        if e.tipo.value=="respuesta":
            aplicar(g,Action.no_responder())
        elif e.tipo.value=="opcion":
            aplicar(g,Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value=="cartas":
            elegido=next((c.uid for c in (*objetivos,pago)
                          if c is not None and c.uid in e.candidatos),None)
            aplicar(g,Action.elegir_cartas(
                (elegido,) if elegido is not None else tuple(e.candidatos[:e.minimo])))

def hattoris(g,*lista):
    return [a for a in g.acciones_legales() if a.tipo is A.ACTIVAR_HABILIDAD
            and a.uid in [c.uid for c in lista]]

class ObjetivoEfectivo(unittest.TestCase):
    def test_solo_reacciona_la_copia_sustituta_o_recibe_el_efecto(self):
        for reacciona in (False,True):
            with self.subTest(reacciona=reacciona):
                g,uno,dos,ira,pago,h,_=ventana()
                declarar(g,ira,(dos,uno),pago,h)
                self.assertTrue(any(e.tipo=="redireccion_declarada"
                                    and e.datos["objeto"]==uno.uid
                                    and e.datos["nuevo"]==dos.uid
                                    for e in g.state.log.events))
                acciones=hattoris(g,uno,dos)
                self.assertEqual([a.uid for a in acciones],[dos.uid],
                                 "tras redirigir, el original ya no es objetivo")
                if reacciona:aplicar(g,acciones[0])
                responder_dracula(g,aceptar=False)
                self.assertIs(uno.zona,Z.LINEA_DEFENSA)
                self.assertIs(dos.zona,Z.MANO if reacciona else Z.CASTILLO)

    def test_sin_alternativa_legal_no_hay_ira(self):
        g,uno,_,ira,_,_,_=ventana(con_sustituta=False)
        self.assertNotIn(Action.jugar(ira.uid),g.acciones_legales())
        self.assertEqual([a.uid for a in hattoris(g,uno)],[uno.uid])
        responder_dracula(g,aceptar=False)
        self.assertIs(uno.zona,Z.CASTILLO)

    def test_original_no_revive_cuando_caduca_sustituta(self):
        g,uno,dos,ira,pago,h,_=ventana()
        declarar(g,ira,(dos,uno),pago,h)
        # Control de borde deliberado: cambio de zona entre D/E sin activar
        # Hattori (su propia reacción también cancela el paso y no lo aislaría).
        identidad=dos.identidad_copia
        g.state.mover(dos,Z.MANO,razon="fixture_caduca_sustituta")
        g.state.mover(dos,Z.LINEA_DEFENSA,razon="fixture_recopia")
        self.assertNotEqual(dos.identidad_copia,identidad)
        # Atravesamos la ventana real de respuesta y dejamos resolver.
        responder_dracula(g,aceptar=False)
        self.assertIs(uno.zona,Z.LINEA_DEFENSA)
        self.assertIs(dos.zona,Z.LINEA_DEFENSA)

    def test_caducar_original_no_deshace_una_ira_resuelta(self):
        g,uno,dos,ira,pago,h,_=ventana()
        declarar(g,ira,(dos,uno),pago,h)
        g.state.mover(uno,Z.MANO,razon="fixture_caduca_original")
        responder_dracula(g,aceptar=False)
        self.assertIs(uno.zona,Z.MANO)
        self.assertIs(dos.zona,Z.CASTILLO)

    def test_dos_redirecciones_siguen_la_copia_final(self):
        g,uno,dos,ira,pago,h,tres=ventana(tercera=True)
        segunda=V(g,0,251,Z.MANO)
        # La Ira además obliga al oponente a desterrar una carta: aseguremos
        # un objeto para ambos efectos; no confundamos pago/objeto con turno.
        pago2=D(g,1,1152,Z.MANO)
        # Pasada la primera Ira, el jugador 0 recibe la ventana del efecto
        # original y redirige otra vez, a una tercera copia legal.
        declarar(g,ira,(dos,uno),pago,h)
        self.assertIn(Action.jugar(segunda.uid),g.acciones_legales())
        declarar(g,segunda,(tres,dos),pago2,h)
        self.assertEqual([(e.datos["objeto"],e.datos["nuevo"])
                          for e in g.state.log.events
                          if e.tipo=="redireccion_declarada"],
                         [(uno.uid,dos.uid),(dos.uid,tres.uid)])
        # Ambos jugadores ya usaron su respuesta a Hundir: no se abre
        # un tercer turno de Paso D para Hattori. Se aplica al tercer objeto.
        self.assertFalse(any(e.tipo.value=="respuesta" and any(
            getattr(m,"uid",None)==h.uid and e.marco==m.id for m in g.en_curso)
            for e in g.elecciones))
        responder_dracula(g,aceptar=False)
        self.assertEqual((uno.zona,dos.zona,tres.zona),
                         (Z.LINEA_DEFENSA,Z.LINEA_DEFENSA,Z.CASTILLO))

    def test_acabar_la_esperanza_muestra_el_tipo_del_objetivo_efectivo(self):
        for caso in ("sin_ira","redirige","sustituta_caduca"):
            with self.subTest(caso=caso):
                redirige=caso!="sin_ira"
                g=escena()
                g.modo_ventana_respuesta=("siempre" if caso=="sustituta_caduca"
                                          else "solo_si_hay_respuesta")
                g.state.jugadores[0].castillo.clear()
                a=V(g,0,7,Z.LINEA_DEFENSA)
                oro=D(g,0,1086,Z.RESERVA_ORO)
                af=V(g,0,7,Z.CASTILLO)
                of=D(g,0,1086,Z.CASTILLO)
                # Dos de cada tipo para que el efecto pueda hacer el máximo.
                V(g,0,7,Z.CASTILLO)
                D(g,0,1086,Z.CASTILLO)
                acabar=D(g,0,1224,Z.MANO)
                ira=V(g,1,251,Z.MANO) if redirige else None
                pago=D(g,0,1152,Z.MANO)
                for j in (0,1):g.state.generar_oro_virtual(j,6)
                aplicar(g,Action.jugar(acabar.uid))
                aplicar(g,Action.elegir_cartas((a.uid,)))
                if redirige:
                    declarar(g,ira,(oro,a),pago,acabar)
                    self.assertTrue(any(e.tipo=="redireccion_declarada"
                                        and e.datos["nuevo"]==oro.uid
                                        for e in g.state.log.events))
                if caso=="sustituta_caduca":
                    self.assertTrue(g.elecciones and g.elecciones[0].tipo.value=="respuesta")
                    g.state.mover(oro,Z.MANO,razon="fixture_caduca_oro_redirigido")
                responder_dracula(g,aceptar=False)
                mano = {c.uid for c in g.state.jugadores[0].mano}
                if caso=="sustituta_caduca":
                    self.assertTrue({of.uid,af.uid}.isdisjoint(mano))
                    self.assertTrue(any(e.tipo=="mostrar_omitido_sin_tipo_redirigido"
                                        for e in g.state.log.events))
                    continue
                self.assertIn(of.uid if redirige else af.uid,mano,
                              "Mostrar debe usar el tipo del objetivo real")
                self.assertNotIn(af.uid if redirige else of.uid,mano)

if __name__=="__main__":
    unittest.main(verbosity=2)

