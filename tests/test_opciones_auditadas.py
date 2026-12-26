
import unittest
from myl.engine import Action, ActionType as A, Zone as Z
from myl.agentes.contrato import SesionAgente,codificar
from tools import laboratorio_ia_doble as L
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as B
from test_cartera_compuestas import escena
def observa(g,j):
    s=SesionAgente(g,j,sombra=False,laboratorio_doble=True); return s,s.observar()
def pact(g,pred):
    a=next(a for a in g.acciones_legales() if pred(a));g.aplicar(a);return a
def pasadas(g):
    while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
        pact(g,lambda a:a.tipo is A.NO_RESPONDER)
def resumen(g,j):
    s,o=observa(g,j)
    c=g.elecciones[0]
    acts=g.acciones_legales(j)
    info={"asiento":j,"motor":len(acts),"wire":len(o.get("opciones",[])),"tipo":c.clave,"min":c.minimo,"max":c.maximo,
        "modo_wire":[x.get("modo") for x in o.get("opciones",[]) if "modo" in x],"fam":L._familia(g,o),
        "destino":o.get("eleccion",{}).get("destino_indicado")}
    otro=SesionAgente(g,1-j,sombra=False,laboratorio_doble=True).observar()
    assert otro["tipo"]=="espera"
    return s,o,info
def envio(s,o,t,**k):
    return __import__('json').loads(s.jsonl(codificar({"v":1,"tipo":t,**{y:o[y] for y in ("partida","asiento","revision","decision")},**k})))
def armar(j,oro,totems):
    g=escena();g.modo_ventana_respuesta="siempre"
    g.state.turno_de=g.state.activo=g.state.prioridad=j;g.state.inactivo=1-j
    for _ in range(oro):g.state.oro_de_prueba(j)
    adi=D(g,j,1070,Z.MANO)
    cs=[D(g,j,n,Z.CASTILLO) for n in totems]
    col=V(g,1-j,276,Z.MANO);B(g,1-j,2209,Z.CEMENTERIO)
    c=g.state.jugadores[j].castillo
    for t in reversed(cs):c.remove(t);c.appendleft(t)
    pact(g,lambda a:a.tipo is A.JUGAR_CARTA and a.uid==adi.uid)
    pasadas(g);return g,cs
def prueba(j,modo,oro=3,totems=(1085,1033)):
    g,cs=armar(j,oro,totems);info=[]
    s,o,q=resumen(g,j);info.append(q)
    m=next((w for w in o.get("opciones",[]) if w.get("modo")==("adivina_jugar_un_totem" if modo=="jugar" else "adivina_ambos_a_mano")),None)
    if m:
        mal=envio(s,o,"elegir",id="desconocido");assert mal["tipo"]=="rechazada"
        res=envio(s,o,"elegir",id=m["id"]);assert res["tipo"]=="aplicada";q["elegida_por_contrato"]=True
    else:pact(g,lambda a:a.eleccion==modo)
    pasadas(g)
    if g.elecciones:
        s,o,q=resumen(g,j);info.append(q)
        assert all(len(a.uids)==1 for a in g.acciones_legales(j))
        opos=o.get("opciones",[])
        if opos:
            assert len(opos)==len(g.acciones_legales(j))
            res=envio(s,o,"elegir",id=opos[0]["id"]);assert res["tipo"]=="aplicada";q["elegida_por_contrato"]=True
        else:pact(g,lambda a:a.tipo is A.ELEGIR_CARTAS)
        pasadas(g)
    z=[c.zona.name for c in cs]
    if modo=="mano": assert z==["MANO"]*len(cs)
    elif oro>=2 and cs:assert z.count("LINEA_APOYO")==1
    else:assert not any(x=="LINEA_APOYO" for x in z)
    p=[e.datos.get("coste") for e in g.log.events if e.tipo=="coste_pagado" and e.datos.get("carta") in {c.uid for c in cs}]
    return {"info":info,"zonas":z,"pago":p}

class OpcionesAdivinaLaboratorio(unittest.TestCase):
    def test_modo_y_destino_para_ambos_asientos(self):
        for j in (0,1):
            with self.subTest(j=j):
                x=prueba(j,"jugar")
                self.assertEqual([(q["motor"],q["wire"]) for q in x["info"]],[(2,2),(2,2)])
                self.assertTrue(all(q["elegida_por_contrato"] for q in x["info"]))
                self.assertEqual(x["pago"],[1])
                y=prueba(j,"mano")
                self.assertEqual([(q["motor"],q["wire"]) for q in y["info"]],[(2,2)])
                self.assertEqual(y["pago"],[])
    def test_sin_reserva_y_un_unico_totem_no_crean_menu_ficticio(self):
        for j in (0,1):
            with self.subTest(j=j):
                self.assertEqual(len(prueba(j,"jugar",1)["info"]),1)
                self.assertEqual(len(prueba(j,"jugar",3,(1085,))["info"]),1)
    def test_el_id_ajeno_caduco_o_vacio_no_es_jugada(self):
        g,cs=armar(1,3,(1085,1033))
        actor,o,q=resumen(g,1)
        a=next(x for x in o["opciones"] if x.get("modo")=="adivina_jugar_un_totem")
        rival=SesionAgente(g,0,sombra=False,laboratorio_doble=True)
        self.assertEqual(envio(rival,o,"elegir",id=a["id"])["tipo"],"rechazada")
        self.assertEqual(envio(actor,o,"elegir",id=a["id"])["tipo"],"aplicada")
        pasadas(g); actor,v,q=resumen(g,1)
        self.assertEqual(q["min"],1)
        self.assertFalse(any(not q.uids for q in g.acciones_legales(1)))
        self.assertEqual(envio(actor,o,"elegir",id=a["id"])["tipo"],"rechazada")
        self.assertEqual(len(v["eleccion"]["candidatas"]),2)
        self.assertEqual({x["numero"] for x in v["eleccion"]["candidatas"]},{"1085","1033"})


class PrioridadContinuacionLaboratorio(unittest.TestCase):
    def test_no_agrega_presupuesto_ni_hereda_contexto_de_otro_asiento(self):
        from types import SimpleNamespace as N
        p=N(jugador=0,tipo=N(value="cartas"),n=3,eleccion_uids=(1,2))
        q=N(elecciones=[p],acciones_legales=lambda j:[Action.elegir_cartas((1,2,3)),Action.elegir_cartas((1,2))])
        marca=(p,0,(1,2))
        self.assertTrue(L._credito_continuacion_parcial(q,0,marca))
        self.assertFalse(L._credito_continuacion_parcial(q,1,marca))
        self.assertFalse(L._credito_continuacion_parcial(q,0,None))
        q.elecciones[0]=N(**vars(p))
        self.assertFalse(L._credito_continuacion_parcial(q,0,marca))
        q.elecciones[0]=p
        q.acciones_legales=lambda j:[Action.elegir_cartas((1,2))]
        self.assertFalse(L._credito_continuacion_parcial(q,0,marca))

class OrigenMisilesLaboratorio(unittest.TestCase):
    def test_ambos_castillos_sin_proyectar_el_rival(self):
        from tests.test_titanes_pulso_mixto import escena, poner, ofertas
        for j in (0,1):
            for ori in ("propio","rival"):
                with self.subTest(j=j,origen=ori):
                    g=escena(j);g.modo_ventana_respuesta="siempre";k=1-j
                    m=poner(g,j,4082,Z.MANO)
                    rival=poner(g,k,2018,Z.LINEA_DEFENSA)
                    poner(g,k,2018,Z.LINEA_DEFENSA)
                    for _ in range(3):g.state.oro_de_prueba(j)
                    poner(g,k,4286,Z.RESERVA_ORO)
                    for quien in (j,k):
                        poner(g,quien,4286,Z.CASTILLO)
                        for _ in range(6):poner(g,quien,2018,Z.CASTILLO)
                    g.aplicar(ofertas(g,m)[0])
                    pact(g,lambda a:a.uids==(rival.uid,))
                    pasadas(g)
                    s,o,v=resumen(g,j)
                    self.assertEqual((v["motor"],v["wire"]),(2,2))
                    self.assertEqual({x["modo"] for x in o["opciones"]},{"misiles_castillo_propio","misiles_castillo_rival"})
                    op=next(q for q in o["opciones"] if q["modo"]==f"misiles_castillo_{ori}")
                    self.assertEqual(envio(s,o,"elegir",id=op["id"])["tipo"],"aplicada")
                    pasadas(g);s,o,v=resumen(g,j)
                    self.assertEqual(v["motor"],2)
                    if ori=="propio":self.assertEqual(v["wire"],2)
                    else:
                        self.assertEqual(v["wire"],0)
                        self.assertEqual(o["tipo"],"espera")