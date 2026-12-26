"""Contrato y Paso C. Cartas reales, snapshots artificiales antes de las acciones."""
import copy, sys, unittest
from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D, responder_dracula
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as O
import test_lote_dracula_132 as ped
import test_estaca_chilpilla as ech
from test_fision_chestnut_diferida import preparar, aplicar, avanzar, opciones_prevencion
from test_cartera_compuestas import escena

def vista(g):
    return (g.state.turno,int(g.state.tp),g.quien_decide(),
            tuple((p.indice,z.value,tuple((c.uid,c.def_id,c.controller,c.identidad_copia,tuple(c.armas))
             for c in p.zona(z))) for p in g.state.jugadores for z in Z),
            tuple((q.clave,q.jugador,tuple(q.candidatos)) for q in g.elecciones),
            g.rng._r.getstate())

class Contrato(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ech.EstacaChilpilla.setUpClass()
    def test_estaca_candidato_protegido_ausente_y_api_no_lo_aplica(self):
        for n in (3012,3172):
            with self.subTest(impresion=n):
                base=ech.EstacaChilpilla()
                g,chilpilla,protegido,libres,mano=base.escenario(n,2)
                antes=vista(g)
                oferta=g.acciones_legales()
                self.assertEqual(oferta,g.acciones_legales())
                self.assertEqual(antes,vista(g))
                ilegal=Action.elegir_cartas((protegido.uid,))
                self.assertNotIn(ilegal,oferta)
                with self.assertRaises((GameError, ValueError)):
                    g.aplicar(ilegal)
                self.assertEqual(antes,vista(g))
                a=Action.elegir_cartas((libres[0].uid,))
                self.assertIn(a,oferta)
                g.aplicar(a)
                self.assertIs(libres[0].zona,Z.CASTILLO)
                self.assertIs(chilpilla.zona,Z.LINEA_DEFENSA)
                self.assertEqual((g.elecciones[0].minimo,g.elecciones[0].maximo),(1,1))

    def test_pedrenyal_ocupado_no_ofrece_ni_descarta_y_un_libre_si(self):
        for ocupado in (False,True):
            with self.subTest(ocupado=ocupado):
                g,arma,portador,otro,descartable,abraham=ped.Pedrenyal1104()._montar(964210)
                if ocupado:
                    otra=D(g,0,1104,Z.LINEA_APOYO)
                    otro.armas.append(otra.uid)
                ped.efecto_rival_sobre(g,portador)
                ops=[x for x in g.acciones_legales() if x.uid==arma.uid]
                self.assertEqual(len(ops),not ocupado)
                if ocupado:
                    p=g.state.jugadores[0]
                    self.assertFalse(any(e.tipo=="carta_descartada" for e in g.state.log.events))
                    self.assertIn(descartable,p.mano)
                    self.assertIn(arma.uid,portador.armas)
                else:
                    aplicar(g,ops[0])
                    responder_dracula(g,aceptar=False)
                    self.assertIs(descartable.zona,Z.CEMENTERIO)
                    self.assertIn(arma.uid,otro.armas)
                    self.assertNotIn(arma.uid,portador.armas)


    def test_pedrenyal_declara_el_nuevo_portador_antes_del_coste_y_rafael(self):
        g=escena()
        ar=D(g,0,1104,Z.MANO)
        portador=D(g,0,1152,Z.LINEA_DEFENSA)
        alternativos=(D(g,0,1039,Z.LINEA_DEFENSA),D(g,0,1152,Z.LINEA_DEFENSA))
        descartable=D(g,0,1039,Z.MANO)
        abraham=D(g,1,1041,Z.LINEA_DEFENSA)
        rafael=V(g,1,3,Z.LINEA_DEFENSA)
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        for j in (0,1):
            for i in range(5):g.state.oro_de_prueba(j)
        aplicar(g,Action.jugar(ar.uid,objetivo=portador.uid))
        responder_dracula(g,aceptar=False)
        ped.efecto_rival_sobre(g,portador)
        (act,)=tuple(a for a in g.acciones_legales() if a.uid==ar.uid)
        aplicar(g,act)
        e=g.elecciones[0]
        self.assertEqual(set(e.candidatos),{c.uid for c in alternativos},
                         (e.clave,e.tipo.value,descartable.zona))
        self.assertIs(descartable.zona,Z.MANO,"el descarte de B precedio al objetivo de A")
        aplicar(g,Action.elegir_cartas((alternativos[1].uid,)))
        self.assertIs(descartable.zona,Z.CEMENTERIO)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.value=="respuesta")
        self.assertIn(rafael.uid,{a.uid for a in g.acciones_legales()})
        aplicar(g,Action.no_responder())
        responder_dracula(g,aceptar=False)
        self.assertIn(ar.uid,alternativos[1].armas)
        self.assertNotIn(ar.uid,alternativos[0].armas)



    def test_pedrenyal_hattori_se_retirar_en_respuesta_no_cambia_objetivo(self):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        ar=D(g,0,1104,Z.MANO)
        portador=D(g,0,1152,Z.LINEA_DEFENSA)
        hanzo=O(g,0,3374,Z.LINEA_DEFENSA)
        alternativo=D(g,0,1039,Z.LINEA_DEFENSA)
        costo=D(g,0,1039,Z.MANO)
        D(g,1,1041,Z.LINEA_DEFENSA)
        for j in (0,1):
            for i in range(5):g.state.oro_de_prueba(j)
        aplicar(g,Action.jugar(ar.uid,objetivo=portador.uid))
        responder_dracula(g,aceptar=False)
        ped.efecto_rival_sobre(g,portador)
        aplicar(g,next(a for a in g.acciones_legales() if a.uid==ar.uid))
        inv=Action.elegir_cartas((portador.uid,))
        anterior=vista(g)
        self.assertNotIn(inv,g.acciones_legales())
        with self.assertRaises((GameError,ValueError)):
            g.aplicar(inv)
        self.assertEqual(anterior,vista(g))
        aplicar(g,Action.elegir_cartas((hanzo.uid,)))
        for _ in range(5):
            opciones=[a for a in g.acciones_legales()
                      if a.uid==hanzo.uid and a.tipo is A.ACTIVAR_HABILIDAD]
            if opciones:
                break
            if Action.no_responder() not in g.acciones_legales():
                break
            aplicar(g,Action.no_responder())
        self.assertEqual(len(opciones),1,
                         (g.state.tp, g.quien_decide(),[(q.clave,q.opciones) for q in g.elecciones]))
        aplicar(g,opciones[0])
        responder_dracula(g,aceptar=False)
        self.assertIs(costo.zona,Z.CEMENTERIO,"el descarte valido no se devuelve")
        self.assertIs(hanzo.zona,Z.MANO)
        self.assertIn(ar.uid,portador.armas)
        self.assertNotIn(ar.uid,alternativo.armas,"no se sustituye el objetivo")
        self.assertFalse([e for e in g.state.log.events if e.tipo=="cambio_portador"])



    def test_pedrenyal_estaca_rival_previene_sin_perder_descartar_ni_robo(self):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        ar=D(g,0,1104,Z.MANO)
        portador=D(g,0,1152,Z.LINEA_DEFENSA)
        elegido=D(g,0,1039,Z.LINEA_DEFENSA)
        alternativo=D(g,0,1152,Z.LINEA_DEFENSA)
        costo=D(g,0,1039,Z.MANO)
        abraham=D(g,1,1041,Z.LINEA_DEFENSA)
        est=O(g,1,3012,Z.LINEA_DEFENSA)
        abraham.armas.append(est.uid)
        for j in (0,1):
            for i in range(5):g.state.oro_de_prueba(j)
        aplicar(g,Action.jugar(ar.uid,objetivo=portador.uid))
        responder_dracula(g,aceptar=False)
        ped.efecto_rival_sobre(g,portador)
        aplicar(g,next(a for a in g.acciones_legales() if a.uid==ar.uid))
        aplicar(g,Action.elegir_cartas((elegido.uid,)))
        self.assertIs(costo.zona,Z.CEMENTERIO)
        (act,)=tuple(a for a in g.acciones_legales() if
                     a.uid==est.uid and a.tipo is A.ACTIVAR_HABILIDAD)
        aplicar(g,act)
        responder_dracula(g,aceptar=False,elegir=(elegido.uid,))
        self.assertIs(est.zona,Z.DESTIERRO)
        self.assertIs(costo.zona,Z.CEMENTERIO)
        self.assertIn(ar.uid,portador.armas)
        self.assertNotIn(ar.uid,elegido.armas)
        self.assertNotIn(ar.uid,alternativo.armas)
        self.assertEqual(len(g.state.jugadores[0].mano),1)


class PasoC(unittest.TestCase):
    def test_fision_chilpilla_no_ofrece_chestnut_ante_salida_imposible(self):
        for n in (254,292):
            with self.subTest(impresion=n):
                g,f,propio,rival,fuent=preparar(n)
                chil=L(g,1,2008,Z.LINEA_DEFENSA)
                dados=[]
                def tirar(*a):
                    dados.append(3)
                    return 3
                g.rng._r.randint=tirar
                mano=len(g.state.jugadores[0].mano)
                aplicar(g,Action.elegir_opcion("barajar"))
                antes_rival=rival.zona
                antes_chil=chil.zona
                destierro_antes=len(g.state.jugadores[0].destierro)
                aplicar(g,Action.elegir_cartas((rival.uid,)))
                ops=opciones_prevencion(g)
                # En el rojo se ejecuta la oferta real: un impar destierra dos,
                # aunque el Aliado oponente no podía ser Barajado en absoluto.
                if ops:
                    aplicar(g,ops[0])
                    opc=Action.elegir_opcion("terminar_declaraciones")
                    if opc in g.acciones_legales():
                        aplicar(g,opc)
                responder_dracula(g,aceptar=False)
                self.assertIs(rival.zona,antes_rival)
                self.assertIs(chil.zona,antes_chil)
                self.assertEqual(len(g.state.jugadores[0].mano),mano)
                self.assertFalse(ops,(len(ops),dados,len(g.state.jugadores[0].destierro)-destierro_antes,[e.tipo for e in g.state.log.events[-12:]]))
                self.assertEqual(dados,[])

    def test_fision_peaje_no_se_cobra_si_chilpilla_impide_el_barajar(self):
        g,f,propio,rival,fuentes=preparar(254,doble_fision=True,con_chestnut=False)
        L(g,1,2008,Z.LINEA_DEFENSA)
        pago=D(g,0,1152,Z.MANO)
        antes=rival.zona
        aplicar(g,Action.elegir_opcion("barajar"))
        aplicar(g,Action.elegir_cartas((rival.uid,)))
        peaje=[e for e in g.elecciones if e.clave.startswith("fision_peaje:")]
        if peaje:
            aplicar(g,Action.elegir_cartas((pago.uid,)))
        responder_dracula(g,aceptar=False)
        self.assertIs(rival.zona,antes)
        self.assertEqual((len(peaje),pago.zona),(0,Z.MANO))


    def test_estaca_no_puede_desterrarse_para_prevenir_barajar_ya_imposible(self):
        for protegida in (False,True):
            with self.subTest(protegida=protegida):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                rival=D(g,1,1152,Z.LINEA_DEFENSA)
                est=O(g,1,3012,rival.zona)
                rival.armas.append(est.uid)
                if protegida:
                    L(g,1,2008,Z.LINEA_DEFENSA)
                h=O(g,0,3067,Z.MANO)
                for _ in range(4):
                    g.state.oro_de_prueba(0)
                aplicar(g,Action.jugar(h.uid))
                aplicar(g,Action.elegir_cartas((rival.uid,)))
                ofertada=[a for a in g.acciones_legales()
                          if a.uid==est.uid and a.tipo is A.ACTIVAR_HABILIDAD]
                if ofertada:
                    aplicar(g,ofertada[0])
                    responder_dracula(g,elegir=(rival.uid,),aceptar=False)
                responder_dracula(g,aceptar=False)
                self.assertTrue(rival.zona.en_juego)
                self.assertEqual((len(ofertada),est.zona is Z.DESTIERRO),
                                 (0,False) if protegida else (1,True))

    def test_matusalen_salida_capturada_que_ya_no_existe_no_abre_chestnut(self):
        for quitado in (False, True):
            with self.subTest(quitado=quitado):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                victima=V(g,1,7,Z.LINEA_DEFENSA)
                ch=D(g,1,1233,Z.LINEA_APOYO)
                g.rng._r.randint=lambda a,b:4
                for _ in range(12):
                    g.state.oro_de_prueba(0)
                m=V(g,0,88,Z.MANO)
                aplicar(g,Action.jugar(m.uid))
                aplicar(g,Action.elegir_opcion("al_comienzo_del_siguiente_turno"))
                self.assertTrue(g.retardados)
                tardio=V(g,1,7,Z.LINEA_DEFENSA)
                if quitado:
                    danza=O(g,0,3111,Z.MANO)
                    aplicar(g,Action.jugar(danza.uid))
                    # Primero declarar el objetivo real de Danza. Después se
                    # declina la protección de la salida de Danza, no la
                    # ventana que se examinará el turno siguiente.
                    aplicar(g,Action.elegir_cartas((victima.uid,)))
                    fin=Action.elegir_opcion("terminar_declaraciones")
                    self.assertIn(fin,g.acciones_legales())
                    aplicar(g,fin)
                    responder_dracula(g,aceptar=False)
                    self.assertIs(victima.zona,Z.CEMENTERIO)
                avanzar(g,lambda:bool(opciones_prevencion(g)) or
                        (not g.elecciones and g.state.turno_de==1 and g.state.tp is TP.PONER_ORO))
                ops=opciones_prevencion(g)
                if quitado:
                    self.assertFalse(ops)
                    self.assertIs(victima.zona,Z.CEMENTERIO)
                else:
                    self.assertEqual(len(ops),1)
                    aplicar(g,ops[0])
                    responder_dracula(g,aceptar=False)
                    self.assertIs(victima.zona,Z.LINEA_DEFENSA)
                self.assertIs(tardio.zona,Z.LINEA_DEFENSA)

class Contrastes(unittest.TestCase):
    def test_rafael_cancela_pedrenyal_y_no_devuelve_el_descarte_legitimo(self):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        ar=D(g,0,1104,Z.MANO)
        portador=D(g,0,1152,Z.LINEA_DEFENSA)
        candidato=D(g,0,1039,Z.LINEA_DEFENSA)
        D(g,0,1152,Z.LINEA_DEFENSA)
        pago=D(g,0,1039,Z.MANO)
        D(g,1,1041,Z.LINEA_DEFENSA)
        rafael=V(g,1,3,Z.LINEA_DEFENSA)
        for j in (0,1):
            for _ in range(5):g.state.oro_de_prueba(j)
        aplicar(g,Action.jugar(ar.uid,objetivo=portador.uid))
        responder_dracula(g,aceptar=False)
        ped.efecto_rival_sobre(g,portador)
        aplicar(g,next(a for a in g.acciones_legales() if a.uid==ar.uid))
        aplicar(g,Action.elegir_cartas((candidato.uid,)))
        self.assertIs(pago.zona,Z.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano),0)
        (cancelar,)=tuple(a for a in g.acciones_legales() if a.uid==rafael.uid)
        aplicar(g,cancelar)
        responder_dracula(g,opcion="cancelar",aceptar=False)
        self.assertIs(rafael.zona,Z.CASTILLO)
        self.assertIs(pago.zona,Z.CEMENTERIO)
        self.assertIn(ar.uid,portador.armas)
        self.assertNotIn(ar.uid,candidato.armas)
        self.assertEqual(len(g.state.jugadores[0].mano),0,"se robó pese a cancelar")

    def test_cruz_borgona_con_peaje_pagable_conserva_chestnut(self):
        for prevenir in (True,False):
            with self.subTest(prevenir=prevenir):
                g,f,propio,rival,ch=preparar(254)
                L(g,1,2205,Z.RESERVA_ORO)
                pago=D(g,0,1152,Z.MANO)
                g.rng._r.randint=lambda a,b:4
                aplicar(g,Action.elegir_opcion("barajar"))
                aplicar(g,Action.elegir_cartas((rival.uid,)))
                self.assertEqual(len(opciones_prevencion(g)),2)
                if prevenir:
                    aplicar(g,opciones_prevencion(g)[0])
                aplicar(g,Action.elegir_opcion("terminar_declaraciones"))
                responder_dracula(g,aceptar=False)
                ultimo=[(e.tipo,e.datos) for e in g.state.log.events[-12:]]
                self.assertIs(pago.zona,Z.MANO if prevenir else Z.CASTILLO,(rival.zona,ultimo))
                self.assertEqual(rival.zona.en_juego,prevenir)
                pagados=[e for e in g.state.log.events if e.tipo=="peaje_barajar"]
                self.assertEqual(len(pagados),0 if prevenir else 1)

    def test_cruz_borgona_no_impide_barajar_un_aliado_propio_por_uid(self):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        L(g,0,2205,Z.RESERVA_ORO)
        a=D(g,0,1152,Z.LINEA_DEFENSA)
        # Hundir Barcos es objetivo fijo y puede seleccionar carta propia.
        from plantilla_onyria import colocar_onyria
        h=colocar_onyria(g,0,3067,Z.MANO)
        for _ in range(5):g.state.oro_de_prueba(0)
        aplicar(g,Action.jugar(h.uid))
        a_elegir=Action.elegir_cartas((a.uid,))
        if a_elegir in g.acciones_legales():
            aplicar(g,a_elegir)
        else:
            self.assertFalse(g.elecciones,"un único objetivo puede capturarse sin preguntar")
        responder_dracula(g,aceptar=False)
        self.assertIs(a.zona,Z.CASTILLO,
                      [(e.tipo,e.datos) for e in g.state.log.events[-9:]])
        self.assertFalse([e for e in g.state.log.events if e.tipo=="peaje_barajar"])


if __name__=="__main__": unittest.main(verbosity=2)

