"""Sondas de identidad y control; estado inicial posicionado y jugadas por API pública."""
from __future__ import annotations
import unittest
from myl.engine import Action,ActionType as A,TP,Zone as Z,GameError
from myl.engine import continuas as C
from myl.engine.keywords import KW_FURIA
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D,responder_dracula
from plantilla_onyria import colocar_onyria as O
from test_cartera_compuestas import escena
from test_fision_chestnut_diferida import aplicar,avanzar

def dinero(g,j,n=5):
    for _ in range(n):g.state.oro_de_prueba(j)

def concluye_turno(g,j):
    avanzar(g,lambda: not g.elecciones and g.state.turno_de==1-j
            and g.state.tp is TP.PONER_ORO)

def empezar_prestamo(j=0,ajeno=7):
    g=escena(turno=j)
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    a=V(g,j,33,Z.LINEA_DEFENSA)
    b=V(g,1-j,ajeno,Z.LINEA_DEFENSA)
    cor=V(g,j,137,Z.MANO)
    dinero(g,j)
    aplicar(g,Action.jugar(cor.uid))
    responder_dracula(g,elegir=(a.uid,b.uid),aceptar=False)
    assert b.owner==1-j and b.controller==j and b.zona is Z.LINEA_DEFENSA
    assert C.keywords_con_auras(g,b)&KW_FURIA
    return g,a,b

class ControlTemporario(unittest.TestCase):
    def test_corromper_devuelve_aunque_furia_haya_cambiado_zona(self):
        for j in (0,1):
            with self.subTest(jugador=j):
                g,propio,presa=empezar_prestamo(j)
                ident=g.state.identidad_copia(presa)
                aplicar(g,Action(A.CERRAR_VIGILIA))
                avanzar(g,lambda: not g.elecciones and g.state.tp is TP.DECLARAR_ATAQUE)
                aplicar(g,Action.atacar((presa.uid,)))
                self.assertIs(presa.zona,Z.LINEA_ATAQUE)
                self.assertNotEqual(presa.identidad_copia,ident)
                self.assertEqual((presa.owner,presa.controller),(1-j,j))
                # El control debe persistir durante la batalla, no para siempre.
                concluye_turno(g,j)
                self.assertEqual(presa.controller,1-j,[
                    (e.tipo,e.datos) for e in g.state.log.events
                    if e.datos.get("carta")==presa.uid and e.tipo in (
                        "mover","control_temporal","control_devuelto","control_cambiado")])
                self.assertEqual(presa.owner,1-j)
                self.assertTrue(C.keywords_con_auras(g,presa)&KW_FURIA)
                self.assertTrue(any(e.tipo=="control_devuelto" and e.datos["carta"]==presa.uid
                                    for e in g.state.log.events))

    def test_corromper_devuelve_control_sin_ataque(self):
        g,_,presa=empezar_prestamo()
        aplicar(g,Action(A.SALTAR_BATALLA))
        concluye_turno(g,0)
        self.assertEqual((presa.owner,presa.controller),(1,1))
        self.assertIs(presa.zona,Z.LINEA_DEFENSA)

    def test_corromper_no_recaptura_la_copia_resucitada_por_behemot(self):
        g,_,presa=empezar_prestamo()
        token=presa.identidad_copia
        b=V(g,0,67,Z.MANO)
        aplicar(g,Action.jugar(b.uid))
        if g.elecciones and g.elecciones[0].clave.startswith("entrada:declarar_entrada"):
            aplicar(g,Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))
        aplicar(g,Action.elegir_opcion("destruir_y_robar"))
        responder_dracula(g,elegir=(presa.uid,),aceptar=False)
        self.assertIs(presa.zona,Z.CEMENTERIO)
        self.assertEqual((presa.owner,presa.controller),(1,None))
        accion=next(a for a in g.acciones_legales()
                    if a.uid==b.uid and a.tipo is A.ACTIVAR_HABILIDAD)
        aplicar(g,accion)
        responder_dracula(g,elegir=(presa.uid,),aceptar=False)
        self.assertEqual((presa.owner,presa.controller),(1,0))
        self.assertIs(presa.zona,Z.LINEA_DEFENSA)
        self.assertNotEqual(presa.identidad_copia,token)
        aplicar(g,Action(A.SALTAR_BATALLA))
        concluye_turno(g,0)
        self.assertEqual((presa.owner,presa.controller),(1,0),
                         "la devolución antigua no se aplica al UID resucitado")
        self.assertFalse(any(e.tipo=="control_devuelto" and e.datos["carta"]==presa.uid
                             for e in g.state.log.events))

class Capturas(unittest.TestCase):
    def test_matusalen_no_sigue_al_conejo_que_entra_de_nuevo(self):
        for caso in ("sigue_en_mesa","sale","sale_y_regresa"):
            with self.subTest(caso=caso):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                conejo=O(g,1,3095,Z.LINEA_DEFENSA)
                m=V(g,0,88,Z.MANO)
                dinero(g,0)
                for _ in range(4):D(g,1,1086,Z.RESERVA_ORO)
                copia=g.state.identidad_copia(conejo)
                aplicar(g,Action.jugar(m.uid))
                aplicar(g,Action.elegir_opcion("al_comienzo_del_siguiente_turno"))
                responder_dracula(g,aceptar=False)
                self.assertTrue(any(r["instancia"].uid==conejo.uid and r["identidad"]==copia
                                    for r in g.retardados))
                if caso!="sigue_en_mesa":
                    rebote=O(g,0,3151,Z.MANO)
                    aplicar(g,Action.jugar(rebote.uid))
                    responder_dracula(g,elegir=(conejo.uid,),aceptar=False)
                    self.assertIs(conejo.zona,Z.MANO)
                    self.assertIsNone(conejo.controller)
                if caso=="sale_y_regresa":
                    # Fixture deliberado: nueva copia con mismo propietario y
                    # tipo antes de resolver el retardado. No afirma que la
                    # propia carta se pueda volver a jugar en el turno rival.
                    g.state.mover(conejo,Z.LINEA_DEFENSA,razon="fixture_recopia_matusalen")
                    self.assertEqual(conejo.controller,1)
                    self.assertNotEqual(conejo.identidad_copia,copia)
                concluye_turno(g,0)
                esperada={"sigue_en_mesa":Z.CASTILLO,"sale":Z.MANO,
                          "sale_y_regresa":Z.LINEA_DEFENSA}[caso]
                self.assertIs(conejo.zona,esperada)
                self.assertEqual(conejo.owner,1)

    def test_arma_arrastrada_ataque_a_defensa_renueva_igual_que_portador(self):
        # Snapshot legítimo: las Armas que cambian de portador pueden estar
        # en la misma línea que su portador (Pedrenyal / cambiar_portador).
        # La transferencia de ambos se produce por una jugada de Guerra real.
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        g.state.tp=TP.GUERRA_TALISMANES
        g.state.prioridad=0
        a=D(g,0,1152,Z.LINEA_ATAQUE)
        arma=O(g,0,3012,Z.LINEA_ATAQUE)
        a.armas.append(arma.uid)
        g.atacantes.append(a.uid)
        otra=D(g,0,1039,Z.LINEA_ATAQUE)
        g.atacantes.append(otra.uid)
        neutra=D(g,1,1039,Z.LINEA_DEFENSA)
        anzuelo=D(g,1,1039,Z.LINEA_DEFENSA)
        contrato=D(g,1,1217,Z.MANO)
        dinero(g,1)
        antes_a=g.state.identidad_copia(a)
        antes_w=g.state.identidad_copia(arma)
        clave="activada:estaca_roba_baraja_rival_y_mano"
        primer=next(q for q in g.acciones_legales() if
                    q.uid==arma.uid and q.tipo is A.ACTIVAR_HABILIDAD)
        aplicar(g,primer)
        responder_dracula(g,elegir=(anzuelo.uid,),aceptar=False)
        self.assertIn(clave,arma.habilidades_usadas)
        self.assertIs(anzuelo.zona,Z.CASTILLO)
        avanzar(g,lambda:timing_carta(g,contrato,1))
        aplicar(g,Action.jugar(contrato.uid))
        responder_dracula(g,elegir=(neutra.uid,a.uid),aceptar=False)
        self.assertEqual((a.owner,a.controller),(0,1))
        self.assertEqual((arma.owner,arma.controller),(0,1))
        self.assertIs(a.zona,Z.LINEA_DEFENSA)
        self.assertIs(arma.zona,Z.LINEA_DEFENSA)
        self.assertEqual(a.armas,[arma.uid])
        self.assertNotEqual(a.identidad_copia,antes_a)
        self.assertNotEqual(arma.identidad_copia,antes_w,
                            "el arma quedó con el ID de su copia de Ataque")
        self.assertNotIn(a.uid,g.atacantes)
        self.assertNotIn(clave,arma.habilidades_usadas)
        avanzar(g,lambda: g.state.tp is TP.GUERRA_TALISMANES and
                g.quien_decide()==1 and any(q.uid==arma.uid and
                q.tipo is A.ACTIVAR_HABILIDAD for q in g.acciones_legales()))
        aplicar(g,next(q for q in g.acciones_legales() if
                       q.uid==arma.uid and q.tipo is A.ACTIVAR_HABILIDAD))
        responder_dracula(g,aceptar=False)
        self.assertIn(clave,arma.habilidades_usadas)

def timing_carta(g,inst,jugador):
    return (g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==jugador
            and Action.jugar(inst.uid) in g.acciones_legales())

if __name__=="__main__":
    unittest.main(verbosity=2)

