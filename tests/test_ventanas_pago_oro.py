"""Regresiones de pasos C/D/E. Cartas reales; estado inicial posicionado."""
from __future__ import annotations
import unittest
from myl.engine import Action,ActionType as A,Zone as Z,TP
from plantilla_libertadores import colocar_libertadores as L
from plantilla_dracula import colocar_dracula as D,responder_dracula
from plantilla_onyria import colocar_onyria as O
from test_cartera_compuestas import escena
from test_fision_chestnut_diferida import aplicar,avanzar

PADRE="etb:padre_patria_sube_arma_y_juega"

def inicio_padre(con_arma_en_mano=True, cancela=False):
    g=escena()
    g.modo_ventana_respuesta="solo_si_hay_respuesta"
    portador=D(g,0,1152,Z.LINEA_DEFENSA)
    arma=L(g,0,2078,Z.LINEA_APOYO)
    portador.armas.append(arma.uid)
    mano=L(g,0,2031,Z.MANO) if con_arma_en_mano else None
    padre=L(g,0,2017,Z.MANO)
    sheut=O(g,1,3382,Z.MANO) if cancela else None
    for j in (0,1):
        for _ in range(5):
            g.state.oro_de_prueba(j)
    aplicar(g,Action.jugar(padre.uid))
    # D de la carta Padre es distinto del D de su habilidad de entrada.
    while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
        m=g._marco_por_id(g.elecciones[0].marco)
        if getattr(m,"uid",None)!=padre.uid: break
        aplicar(g,Action.no_responder())
    return g,padre,arma,mano,portador,sheut

def a_respuesta_padre(g,padre,arma):
    for _ in range(24):
        if not g.elecciones:break
        e=g.elecciones[0]
        m=g._marco_por_id(e.marco)
        if (e.tipo.value=="respuesta" and e.jugador==1
                and getattr(m,"fuente",None)==padre.uid):
            return True
        if e.tipo.value=="respuesta":
            aplicar(g,Action.no_responder())
        elif e.tipo.value=="opcion":
            aplicar(g,Action.elegir_opcion(e.opciones[0]))
        elif arma.uid in e.candidatos:
            aplicar(g,Action.elegir_cartas((arma.uid,)))
        else:
            aplicar(g,Action.elegir_cartas(tuple(e.candidatos[:max(1,e.minimo)])))
    return False

class PadreDeLaPatria(unittest.TestCase):
    def test_no_declara_etb_sin_arma_en_mano_antes_del_coste(self):
        g,padre,arma,_,portador,_=inicio_padre(False)
        self.assertIs(padre.zona,Z.LINEA_DEFENSA)
        self.assertFalse(g.elecciones,
                         [(e.clave,e.candidatos) for e in g.elecciones])
        self.assertIs(arma.zona,Z.LINEA_APOYO)
        self.assertIn(arma.uid,portador.armas)

    def test_arma_pagada_antes_del_paso_d_y_no_devuelta_al_cancelar(self):
        g,padre,arma,mano,portador,sheut=inicio_padre(True,True)
        self.assertTrue(a_respuesta_padre(g,padre,arma))
        self.assertIn(Action.jugar(sheut.uid),g.acciones_legales())
        self.assertIs(arma.zona,Z.MANO)
        self.assertNotIn(arma.uid,portador.armas)
        aplicar(g,Action.jugar(sheut.uid))
        responder_dracula(g,opcion="cancelar",aceptar=False)
        self.assertIs(padre.zona,Z.LINEA_DEFENSA)
        self.assertIs(arma.zona,Z.MANO)
        self.assertIs(mano.zona,Z.MANO)
        self.assertIs(sheut.zona,Z.DESTIERRO)
        self.assertTrue(any(e.tipo=="habilidad_cancelada" for e in g.state.log.events))

    def test_puede_jugar_la_misma_arma_pagada_con_otra_arma_ya_en_mano(self):
        g,padre,arma,mano,portador,_=inicio_padre(True)
        responder_dracula(g,elegir=(arma.uid,),aceptar=True)
        self.assertTrue(arma.zona.en_juego)
        self.assertIs(mano.zona,Z.MANO)
        self.assertTrue(any(e.tipo=="carta_jugada" and e.datos.get("carta")==arma.uid
                            for e in g.state.log.events))

class ActoresDeBloqueo(unittest.TestCase):
    def test_registro_de_bloqueo_real_o_vacio_atribuido_al_defensor(self):
        for p in (0,1):
            for bloquea in (False,True):
                with self.subTest(atacante=p,bloquea=bloquea):
                    g=escena(turno=p)
                    atk=D(g,p,1152,Z.LINEA_DEFENSA)
                    blo=D(g,1-p,1039,Z.LINEA_DEFENSA)
                    atk.turno_entrada_juego=0
                    blo.turno_entrada_juego=0
                    aplicar(g,Action(A.CERRAR_VIGILIA))
                    avanzar(g,lambda:not g.elecciones and g.state.tp is TP.DECLARAR_ATAQUE)
                    aplicar(g,Action.atacar((atk.uid,)))
                    avanzar(g,lambda:not g.elecciones and g.state.tp is TP.DECLARAR_BLOQUEO)
                    self.assertEqual(g.quien_decide(),1-p)
                    self.assertEqual(g.state.activo,p)
                    accion=Action.bloquear(((blo.uid,atk.uid),) if bloquea else ())
                    aplicar(g,accion)
                    self.assertEqual(g.bloqueos,{blo.uid:atk.uid} if bloquea else {})
                    eventos=g.state.log.events
                    orig=[e for e in eventos if e.tipo=="accion"
                          and e.datos.get("acc","").split(" ",1)[0]=="declarar_bloqueo"]
                    esp=[e for e in eventos if e.tipo=="declarar_bloqueo"]
                    self.assertTrue(orig and esp)
                    self.assertEqual(esp[-1].jugador,1-p)
                    self.assertEqual(orig[-1].jugador,1-p)

class OroSimultaneo(unittest.TestCase):
    def test_viaje_y_la_isla_de_un_mismo_pago_permiten_elegir_ambos_ordenes(self):
        from plantilla_dracula import def_de_dracula
        for isla_primero in (False,True):
            with self.subTest(isla_primero=isla_primero):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                viaje=O(g,0,3038,Z.RESERVA_ORO)
                isla=O(g,0,3080,Z.RESERVA_ORO)
                victima=D(g,1,1077,Z.CEMENTERIO)
                coste_dos=next(n for n in (1152,1039,1050,1051,1018,1001)
                               if def_de_dracula(n).coste_oro==2)
                a=D(g,0,coste_dos,Z.MANO)
                antes=len(g.state.jugadores[0].mano)
                aplicar(g,Action.jugar(a.uid))
                self.assertIs(viaje.zona,Z.ORO_PAGADO)
                self.assertIs(isla.zona,Z.ORO_PAGADO)
                self.assertIs(a.zona,Z.MANO,
                    "la jugada entró antes de resolver el Paso C del pago")
                e=g.elecciones[0]
                self.assertEqual(e.parametro,"declaracion_disparadores")
                # El menú público compone la selección de disparadas
                # incrementalmente; incluir también la obligatoria.
                for _ in range(6):
                    if not g.elecciones or g.elecciones[0] is not e: break
                    ops=[x for x in g.acciones_legales() if x.tipo is A.ELEGIR_CARTAS]
                    aplicar(g,max(ops,key=lambda x:len(x.uids)))
                self.assertTrue(g.elecciones)
                e=g.elecciones[0]
                self.assertEqual(e.tipo.value,"orden",
                                 [(k.clave,k.tipo.value,k.candidatos) for k in g.elecciones])
                self.assertEqual(len(e.candidatos),2)
                orden=e.orden_etiquetas
                primero=next(k for k in e.candidatos if (
                    "isla_tesoro" in orden[k].casefold())==isla_primero)
                otro=next(k for k in e.candidatos if k!=primero)
                aplicar(g,Action.elegir_orden(primero))
                if g.elecciones and g.elecciones[0].tipo.value=="orden":
                    aplicar(g,Action.elegir_orden(otro))
                responder_dracula(g,elegir=(victima.uid,),aceptar=False)
                self.assertIs(victima.zona,Z.DESTIERRO)
                self.assertIs(a.zona,Z.LINEA_DEFENSA)
                self.assertGreaterEqual(len(g.state.jugadores[0].mano),antes)
                efectos=[e.datos["carta"] for e in g.state.log.events
                         if e.tipo=="pago_oro_efecto"
                         and e.datos.get("carta") in (viaje.uid,isla.uid)]
                esperados=[isla.uid,viaje.uid] if isla_primero else [viaje.uid,isla.uid]
                self.assertEqual(efectos,esperados)

    def test_viaje_consulta_B1_del_talisman_y_no_su_impreso(self):
        for reduce in (False,True):
            with self.subTest(reduce=reduce):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                if reduce:
                    rey=D(g,0,1039,Z.MANO)
                    for _ in range(g.db.get(rey.def_id).coste_oro):
                        g.state.oro_de_prueba(0)
                    aplicar(g,Action.jugar(rey.uid))
                    responder_dracula(g,aceptar=True)
                    self.assertIs(rey.zona,Z.LINEA_DEFENSA)
                else:
                    g.state.oro_de_prueba(0)
                viaje=O(g,0,3038,Z.RESERVA_ORO)
                t=D(g,0,1077,Z.MANO)
                self.assertEqual(g.db.get(t.def_id).coste_oro,2)
                self.assertEqual(g.coste_efectivo(t,jugador=0),1 if reduce else 2)
                aplicar(g,Action.jugar(t.uid))
                responder_dracula(g,aceptar=True)
                pago=next(e for e in g.state.log.events if e.tipo=="coste_pagado"
                          and e.datos.get("carta")==t.uid)
                self.assertIn(viaje.uid,pago.datos["oros"])
                res=[e for e in g.state.log.events if e.tipo=="pago_oro_efecto"
                     and e.datos.get("carta")==viaje.uid]
                self.assertEqual(bool(res),not reduce,[(e.tipo,e.datos) for e in
                    g.state.log.events if e.tipo.startswith("pago_oro")])
 
    def test_la_isla_mide_la_cantidad_del_B1_del_aliado_reducido(self):
        from plantilla_dracula import def_de_dracula
        from plantilla_onyria import def_de_onyria
        from plantilla_libertadores import def_de_libertadores
        for reduce in (False,True):
            with self.subTest(reduce=reduce):
                g=escena()
                g.modo_ventana_respuesta="solo_si_hay_respuesta"
                candidatos=((D,1054,def_de_dracula),(O,3043,def_de_onyria),
                            (L,2091,def_de_libertadores))
                col,num,_=next(t for t in candidatos if t[2](t[1]).coste_oro>=2)
                a=col(g,0,num,Z.MANO)
                impreso=g.db.get(a.def_id).coste_oro
                if reduce:
                    p=D(g,0,1152,Z.LINEA_DEFENSA)
                    arma=L(g,0,2031,Z.LINEA_APOYO)
                    p.armas.append(arma.uid)
                limite=impreso-int(reduce)
                self.assertEqual(g.coste_efectivo(a,jugador=0),limite)
                O(g,0,3080,Z.RESERVA_ORO)
                for _ in range(limite-1):g.state.oro_de_prueba(0)
                tumbas=[D(g,1,1077,Z.CEMENTERIO) for _ in range(impreso+1)]
                aplicar(g,Action.jugar(a.uid))
                # Acepta La Isla y elige todas las cartas permitidas por el
                # menú real, no por el coste que el test desea.
                for _ in range(18):
                    if not g.elecciones:break
                    e=g.elecciones[0]
                    if e.tipo.value=="respuesta":
                        aplicar(g,Action.no_responder())
                    elif e.tipo.value=="opcion":
                        aplicar(g,Action.elegir_opcion(e.opciones[0]))
                    else:
                        ops=[x for x in g.acciones_legales() if x.tipo is A.ELEGIR_CARTAS]
                        aplicar(g,max(ops,key=lambda x:len(x.uids)))
                self.assertEqual(sum(c.zona is Z.DESTIERRO for c in tumbas),limite)

class DonDeAmma(unittest.TestCase):
    def preparar(self, con_oro, contra):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        don=O(g,0,3379,Z.ORO_PAGADO)
        busca=D(g,0,1086,Z.CASTILLO)
        objetivo=D(g,0,1086,Z.RESERVA_ORO) if con_oro else None
        alterno=O(g,0,3038,Z.RESERVA_ORO) if contra else None
        sheut=O(g,1,3382,Z.MANO) if contra else None
        mal=D(g,0,1166,Z.MANO) if contra else None
        if contra:
            for _ in range(3):g.state.oro_de_prueba(1)
            self.assertEqual(g.coste_efectivo(mal,jugador=0),1)
        return g,don,busca,objetivo,alterno,sheut,mal

    def activar(self,g,don):
        a=next(x for x in g.acciones_legales()
               if x.uid==don.uid and x.tipo is A.ACTIVAR_HABILIDAD)
        aplicar(g,a)

    def test_sin_oro_con_habilidad_no_se_ofrece_y_no_se_busca(self):
        g,don,busca,*_=self.preparar(False,False)
        self.assertFalse([x for x in g.acciones_legales()
                         if x.uid==don.uid and x.tipo is A.ACTIVAR_HABILIDAD])
        self.assertIs(busca.zona,Z.CASTILLO)

    def test_con_oro_destierra_y_solo_entonces_busca(self):
        g,don,busca,objetivo,*_=self.preparar(True,False)
        self.activar(g,don)
        responder_dracula(g,elegir=(objetivo.uid,busca.uid),aceptar=False)
        self.assertIs(objetivo.zona,Z.DESTIERRO)
        self.assertIs(busca.zona,Z.RESERVA_ORO)

    def test_respuesta_paga_oro_fijado_y_no_lo_sustituye_por_otro(self):
        g,don,busca,obj,alterno,sheut,mal=self.preparar(True,True)
        self.activar(g,don)
        captura=g.elecciones[0]
        elegido_antes=(captura.tipo.value=="cartas" and obj.uid in captura.candidatos)
        if elegido_antes:
            self.assertIn(alterno.uid,captura.candidatos)
            aplicar(g,Action.elegir_cartas((obj.uid,)))
        # P1 intenta cancelar la habilidad; P0 protege su original con
        # Malocchio y paga precisamente el Oro que había fijado en Paso A.
        self.assertIn(Action.jugar(sheut.uid),g.acciones_legales())
        aplicar(g,Action.jugar(sheut.uid))
        while g.elecciones and g.elecciones[0].tipo.value!="respuesta":
            e=g.elecciones[0]
            if e.tipo.value=="opcion":
                aplicar(g,Action.elegir_opcion("cancelar" if "cancelar" in e.opciones else e.opciones[0]))
            else:
                aplicar(g,Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))
        self.assertIn(Action.jugar(mal.uid),g.acciones_legales())
        aplicar(g,Action.jugar(mal.uid))
        responder_dracula(g,elegir=(alterno.uid,busca.uid),aceptar=False)
        self.assertIs(obj.zona,Z.ORO_PAGADO)
        self.assertIs(alterno.zona,Z.RESERVA_ORO,
                      "un segundo Oro no reemplaza al objetivo caducado")
        self.assertIs(busca.zona,Z.CASTILLO)
        self.assertTrue(elegido_antes,"el Oro se fija antes de las respuestas")
        self.assertFalse(any(e.tipo=="habilidad_cancelada"
                             and e.datos.get("carta")==don.uid
                             for e in g.state.log.events))

    def test_solo_el_segundo_oro_y_no_el_tercero_abre_disparo(self):
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        espera=O(g,1,3379,Z.MANO)
        # Tres efectos legítimos de copias distintas. Los Oros sembrados
        # en Reserva no entraron este turno y no incrementan el historial.
        activos=[O(g,0,3379,Z.ORO_PAGADO) for _ in range(3)]
        pagos=[D(g,0,1086,Z.RESERVA_ORO) for _ in range(3)]
        nuevos=[O(g,0,3038,Z.CASTILLO) for _ in range(3)]
        vistos=[]
        for i,d in enumerate(activos):
            self.activar(g,d)
            ofrecio=0
            for _ in range(18):
                if not g.elecciones:break
                e=g.elecciones[0]
                if (e.jugador==1 and e.parametro=="declaracion_disparadores"
                        and any("don_de_amma_segundo" in s
                                for s in e.candidatos_etiquetas.values())):
                    ofrecio+=len(e.candidatos)
                    aplicar(g,Action.elegir_cartas(()))
                elif e.tipo.value=="respuesta":
                    aplicar(g,Action.no_responder())
                elif e.tipo.value=="opcion":
                    aplicar(g,Action.elegir_opcion(e.opciones[0]))
                else:
                    elegible=next((c.uid for c in (pagos[i],nuevos[i])
                                   if c.uid in e.candidatos),None)
                    aplicar(g,Action.elegir_cartas((elegible,) if elegible is not None
                                                  else e.candidatos[:e.minimo]))
            self.assertIs(nuevos[i].zona,Z.RESERVA_ORO)
            self.assertIs(espera.zona,Z.MANO)
            self.assertEqual(g.state.contar_historial(0,"este","entrada",tipos=("oro",)),i+1)
            vistos.append(ofrecio)
        self.assertEqual(vistos,[0,1,0])

    def test_un_lote_que_contiene_segundo_y_tercer_oro_dispara_una_sola_vez(self):
        from myl.engine import efectos as E
        g=escena()
        g.modo_ventana_respuesta="solo_si_hay_respuesta"
        don=O(g,1,3379,Z.CEMENTERIO)
        g.state.tp=TP.PONER_ORO
        primero=D(g,0,1086,Z.MANO)
        aplicar(g,Action.oro(primero.uid))
        self.assertIs(don.zona,Z.CEMENTERIO)
        lote=[O(g,0,3038,Z.MANO),O(g,0,3080,Z.MANO)]
        # Avaricia/Wurm no están en las cuatro ediciones; usamos cartas
        # reales y la entrada en lote del verbo, sin atribuirlo a Catalepsia.
        r=E.poner_en_oro_pagado(g,0,n=2,desde="mano",
                               seleccion=tuple(c.uid for c in lote),filtro="oro")
        self.assertFalse(r.get("errores"),r)
        self.assertEqual(g.state.contar_historial(0,"este","entrada",tipos=("oro",)),3)
        opc=g.elecciones[0]
        self.assertEqual(opc.jugador,1)
        self.assertEqual(len(opc.candidatos),1,"no es una tarea por cada Oro del lote")
        responder_dracula(g,aceptar=True)
        self.assertIs(don.zona,Z.ORO_PAGADO)

if __name__=="__main__":
    unittest.main(verbosity=2)
