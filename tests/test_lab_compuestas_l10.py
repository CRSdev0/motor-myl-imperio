"""Puerta D10: elegir modos y nombres; Mostrar de Liberona en dos asientos."""
import unittest
from myl.engine import Action,ActionType as A,Zone as Z
from myl.engine import continuas as C
from myl.agentes.contrato import SesionAgente
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas
from tests.test_destinos_y_disparos_l08 import info,ses,drenar,equilibrar,nueva_vista_igual_con_ocultas
from tests.test_disparos_laboratorio_l07 import request

def al_paso(g,pred):
    for _ in range(28):
        if g.elecciones and pred(g.elecciones[0]):return g.elecciones[0]
        assert g.elecciones, (g.state.tp.name,"falta eleccion")
        a=g.acciones_legales()
        obj=next((x for x in a if x.tipo is A.NO_RESPONDER),None)
        aplicar(g,obj if obj is not None else a[0])
    raise AssertionError("ventana no obtenida")

def via_id(g,j,pred):
    s,d,p=info(g,j)
    a=next(o for o in d["opciones"] if pred(o,d))
    r=request(s,d,id_manual=a["id"])
    assert r["tipo"]=="aplicada",r
    return s,d,a

def opciones(g,j,modo):
    s,d,_=info(g,j)
    return [o for o in d["opciones"] if o.get("modo")==modo]

class D10Elecciones(unittest.TestCase):
    def test_alicia_solo_nombres_publicos_validos_y_muestra_ambos_efectos(self):
        for j,n in ((0,234),(1,3333),(1,234),(0,3333)):
            g=escena(j);equilibrar(g)
            f=poner(g,j,n,Z.MANO);g.state.oro_de_prueba(j)
            e0=poner(g,1-j,161,Z.LINEA_DEFENSA)
            e1=poner(g,1-j,161,Z.LINEA_DEFENSA)
            vecino=poner(g,1-j,4009,Z.LINEA_DEFENSA)
            oculto=poner(g,1-j,4108,Z.MANO)
            copia=poner(g,1-j,161,Z.CASTILLO)
            aplicar(g,ofertas(g,f)[0])
            vistos=[]
            for _ in range(24):
                if not g.elecciones or g.elecciones[0].parametro=="nombre":break
                if g.elecciones[0].tipo.value=="respuesta":
                    q=SesionAgente(g,g.quien_decide(),sombra=False,laboratorio_doble=True).observar()
                    k=q.get("responde_a",{}).get("efecto_publico")
                    if k:vistos.append(k)
                    aplicar(g,Action.no_responder())
                else:aplicar(g,g.acciones_legales()[0])
            self.assertEqual(g.elecciones[0].parametro,"nombre")
            self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
            def is_nombre(o,_):return o.get("nombre_declarado")=="Cuatro Esposas"
            s,d,p=info(g,j)
            self.assertNotIn(g.state.nombre_de(oculto),[o.get("nombre_declarado") for o in p["opciones"]])
            nueva_vista_igual_con_ocultas(g,j)
            s,d,o=via_id(g,j,is_nombre)
            self.assertEqual(request(s,d,id_manual=o["id"])["tipo"],"rechazada")
            self.assertTrue(all(C.silenciada(g,q) for q in (e0,e1,copia)))
            self.assertFalse(C.silenciada(g,vecino))
            while g.elecciones:
                if g.elecciones[0].tipo.value=="respuesta":
                    q=SesionAgente(g,g.quien_decide(),sombra=False,laboratorio_doble=True).observar()
                    k=q.get("responde_a",{}).get("efecto_publico")
                    if k:vistos.append(k)
                    aplicar(g,Action.no_responder())
                else:aplicar(g,g.acciones_legales()[0])
            self.assertEqual(set(vistos),{"mostrar_dos_aliados_de_distinto_coste","nombrar_para_silenciar"})
            g.state.mover(f,Z.CEMENTERIO,razon="control")
            self.assertFalse(C.silenciada(g,e0))

    def test_alicia_oro_pago_real_y_solo_modos_pagables(self):
        for j,n in ((0,3016),(1,3035)):
            for modo in ("alicia_robar_tres_barajar_dos","alicia_jugar_arma_totem"):
                g=escena(j);equilibrar(g); f=poner(g,j,n,Z.RESERVA_ORO)
                p=g.state.jugadores[j]
                for carta in tuple(p.mano):
                    g.state.mover(carta,Z.CASTILLO,razon='control_sin_candidatas',index='fondo',barajar_castillo=False)
                self.assertFalse(opciones(g,j,"alicia_jugar_arma_totem"))
                disponible=poner(g,j,2222,Z.MANO)
                self.assertEqual(len(opciones(g,j,modo)),1)
                _,_,accion=via_id(g,j,lambda o,d:o.get("modo")==modo)
                self.assertEqual(accion["coste_oro"],1)
                al_paso(g,lambda x:x.tipo.value!="respuesta") if modo.startswith("alicia_robar") and g.elecciones else None
                while g.elecciones:
                    a=next((a for a in g.acciones_legales()
                             if a.tipo is A.NO_RESPONDER or a.uids==(disponible.uid,) or a.eleccion=="robar"),None)
                    aplicar(g,a or g.acciones_legales()[0])
                self.assertEqual(f.zona,Z.ORO_PAGADO)
                self.assertFalse(p.reserva_oro)
                if modo=="alicia_jugar_arma_totem":self.assertEqual(disponible.zona,Z.LINEA_APOYO)

    def test_ahu_ambos_modos_excluyentes_y_puertas_de_fuente(self):
        for j in (0,1):
            for modo in ("ahu_barajar_carta_coste_dos","ahu_robar_dos"):
                g=escena(j);equilibrar(g)
                f=poner(g,j,2222,Z.MANO);g.state.oro_de_prueba(j)
                victima=poner(g,1-j,4075,Z.LINEA_DEFENSA)
                abadia=poner(g,j,1048,Z.LINEA_APOYO)
                antes=len(g.state.jugadores[j].mano)-1
                aplicar(g,ofertas(g,f)[0])
                e=al_paso(g,lambda p:p.clave==f"habilidad_modo:{j}:etb:ahu_tongariki_baraja_o_roba")
                self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
                nueva_vista_igual_con_ocultas(g,j)
                self.assertEqual(len(info(g,j)[1]["opciones"]),2)
                via_id(g,j,lambda o,_:o.get("modo")==modo)
                while g.elecciones:
                    a=next((a for a in g.acciones_legales()
                             if a.tipo is A.NO_RESPONDER or a.uids==(victima.uid,)),None)
                    aplicar(g,a or g.acciones_legales()[0])
                self.assertEqual(abadia.zona,Z.LINEA_APOYO)
                self.assertEqual(victima.zona,Z.CASTILLO if modo.startswith("ahu_barajar") else Z.LINEA_DEFENSA)
                self.assertEqual(len(g.state.jugadores[j].mano)-antes,0 if modo.startswith("ahu_barajar") else 2)

class D10Liberona(unittest.TestCase):
    def abrir(self,j,b,embrion=False):
        g=escena(j);equilibrar(g);p=g.state.jugadores[j]
        d=poner(g,j,2103,Z.MANO);g.state.oro_de_prueba(j)
        if b:poner(g,j,2103,Z.LINEA_DEFENSA)
        if embrion:
            t=poner(g,j,4223,Z.CASTILLO);p.castillo.remove(t);p.castillo.appendleft(t)
        a=tuple(p.castillo); aplicar(g,ofertas(g,d)[0])
        al_paso(g,lambda x:x.clave.startswith(f"liberona:{j}:"))
        return g,a

    def test_doble_puede_declinar_opcion_ordenar_tope_publicidad_y_privacidad(self):
        for j in (0,1):
            for segunda in (None,False,True):
                g,a=self.abrir(j,segunda is not None)
                p=g.state.jugadores[j];antes=len(p.mano)
                pub=[e for e in g.eventos_publicos() if e.get("tipo")=="mostrar_carta"
                     and e.get("motivo")=="liberona_mostrar"]
                self.assertEqual([e["uid"] for e in pub],[x.uid for x in a[:4]])
                self.assertEqual(ses(g,1-j).observar()["tipo"],"espera")
                nueva_vista_igual_con_ocultas(g,j)
                e=g.elecciones[0]
                self.assertEqual(e.minimo,1)
                via_id(g,j,lambda o,_:o["tipo"]=="elegir_carta_mostrada")
                if segunda is not None:
                    self.assertEqual(g.elecciones[0].minimo,0)
                    via_id(g,j,lambda o,_:o["tipo"]==("elegir_carta_mostrada" if segunda else "declinar_carta_adicional"))
                e=g.elecciones[0]
                self.assertEqual(e.parametro,"orden_liberona")
                orden=tuple(reversed(e.candidatos))
                for u in orden:
                    if len(g.acciones_legales(j))==1:aplicar(g,g.acciones_legales(j)[0]);continue
                    s,d,_=info(g,j)
                    c=g._buscar_instancia(u)
                    ref=next(x["ref"] for x in d["eleccion"]["candidatas"]
                             if x["numero"]==g.db.get(c.def_id).numero)
                    self.assertEqual(request(s,d,id_manual=next(x["id"] for x in d["opciones"]
                        if x.get("agregar")==ref))["tipo"],"aplicada")
                self.assertEqual(tuple(c.uid for c in list(p.castillo)[:len(orden)]),orden)
                self.assertEqual(tuple(list(p.castillo)[len(orden):]),a[4:])
                self.assertEqual(len(p.mano)-antes,2 if segunda else 1)
    def test_escudo_responde_sin_anular_y_evitar_mostrar(self):
        for j in (0,1):
            for proteger in (False,True):
                g=escena(j);equilibrar(g);p=g.state.jugadores[j]
                f=poner(g,j,2103,Z.MANO);g.state.oro_de_prueba(j)
                pago=poner(g,1-j,227,Z.RESERVA_ORO)
                esc=poner(g,1-j,4053,Z.MANO)
                antes=len(p.mano)-1
                aplicar(g,ofertas(g,f)[0])
                al_paso(g,lambda e:e.tipo.value=="respuesta" and e.jugador==1-j
                        and bool(ofertas(g,esc)))
                if proteger:aplicar(g,ofertas(g,esc)[0])
                while g.elecciones:
                    ac=g.acciones_legales()
                    aplicar(g,next((a for a in ac if a.tipo is A.NO_RESPONDER),ac[0]))
                self.assertEqual(f.zona,Z.LINEA_DEFENSA)
                self.assertEqual(esc.zona,Z.CEMENTERIO if proteger else Z.MANO)
                self.assertEqual(pago.zona,Z.ORO_PAGADO if proteger else Z.RESERVA_ORO)
                self.assertEqual(len(p.mano)-antes,0 if proteger else 1)
                publicas=[e for e in g.eventos_publicos() if e.get("tipo")=="mostrar_carta"
                          and e.get("motivo")=="liberona_mostrar"]
                self.assertEqual(len(publicas),0 if proteger else 4)

    def test_protegida_se_muestra_pero_no_puede_elegirse_para_manipular_mano(self):
        for j in (0,1):
            g,a=self.abrir(j,True,embrion=True)
            self.assertEqual(str(g.db.get(a[0].def_id).numero),"4223")
            e=g.elecciones[0]
            self.assertNotIn(a[0].uid,e.candidatos)
            self.assertTrue(any(v.get("uid")==a[0].uid and v.get("tipo")=="mostrar_carta"
                 for v in g.eventos_publicos()))
            self.assertTrue(all(a[0].uid not in z.uids for z in g.acciones_legales(j)))

if __name__=="__main__":unittest.main()
