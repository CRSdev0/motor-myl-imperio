"""C27 three residual mode roots; tickets and public D only; no nominal ruling
on Talismans in unavailable zones (Y Vivieron Felices).
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso,escena,poner,actos,elegir,abrir,invalida,act,route,resp,Action,A,Z,TP,N,TT,E,S)
from myl.engine.marcos import MarcoJugada,MarcoHabilidad
import copy
cases=[]
def state(g):return E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion
def view(g,j):
    s=S(g,j);o=s.observar();d=s._decision()
    return s,o,d
def rows(s,o,d,aa):
    return [[{k:v for k,v in x.items() if k!="id"} for x in o.get("opciones",[]) if d.opciones.get(x["id"])==a] for a in aa]
def jd(g,c,r):return isinstance(resp(g),MarcoJugada) and resp(g).uid==c.uid and g.quien_decide()==r
def hd(g,c,j):return isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==c.uid and g.quien_decide()==j
def md(g,c,j):
    return bool(g.elecciones and g.elecciones[0].tipo.value=="opcion" and not g.elecciones[0].privada and g.elecciones[0].clave==f"talisman_modo:{j}:{c.uid}" and g.quien_decide()==j)
def mode(g,c,j,m,legal):
    """Open native playable card via strict ticket. Explicit chooser only if multiple legal modes."""
    pre=state(g);s,o,d=view(g,j);aa=actos(g,c.uid,A.JUGAR_CARTA)
    mm=rows(s,o,d,aa);out={"oferta":bool(aa),"entrada_visible":bool(aa) and all(len(x)==1 for x in mm),"consulta_pura":state(g)==pre}
    if not aa:return out
    a=next((x for x in aa if getattr(x,"modo_talisman",None)==m),aa[0])
    out["ticket_entrada"]=elegir(g,a)
    if not md(g,c,j):
        route(g,before=lambda q:md(q,c,j) or jd(q,c,1-j),cap=30)
    out["selector"]=md(g,c,j)
    if not out["selector"]:
        # Exclusive response route should not manufacture a redundant mode.
        out.update(paridad=True if len(legal)==1 else False,alternativas=True if len(legal)==1 else False,
                   descriptor=True if len(legal)==1 else False,ticket_modo=None,privada_A=True)
        return out
    b=state(g);s,o,d=view(g,j);aa=actos(g,tipo=A.ELEGIR_OPCION);rr=rows(s,o,d,aa)
    got=[x[0] for x in rr if len(x)==1]
    out.update(paridad=len(got)==len(aa),alternativas={a.eleccion for a in aa}==set(legal),
      descriptor=len(got)==len(aa) and all(x.get("modo")==a.eleccion and x.get("descripcion") for a,x in zip(aa,got)),
      consulta_pura=out["consulta_pura"] and state(g)==b,privada_A=all(x.uid not in d.vista.por_uid for q in (0,1) for x in g.state.jugadores[q].castillo))
    ch=next((a for a in aa if a.eleccion==m),None)
    out["ticket_modo"]=elegir(g,ch) if ch else False
    return out
def dcheck(g,c,j,verbs):
    h=route(g,before=lambda q:jd(q,c,1-j),cap=55)
    if not jd(g,c,1-j):return {"D":False,"pasos":h}
    m=resp(g);_,o,d=view(g,1-j);ctx=o.get("responde_a") or {}
    cap=[q for q in m.objetivos if isinstance(q,dict)]
    expect={q.get("uid") for q in cap if q.get("uid") is not None}
    refs={d.vista.por_uid.get(u) for u in expect}
    return {"D":True,"programa_D":[x.get("v") for x in m.programa]==verbs,
            "modo_visible_D":ctx.get("modo"),"objetivos_D":len(cap),"objetivos_publicos_D":None not in refs and all(any(z==ref or (isinstance(z,dict) and ref in z.values()) for z in (ctx.get("objetivos_publicos") or ())) for ref in refs),
            "oculto_D":all(x.uid not in d.vista.por_uid for q in (0,1) for x in g.state.jugadores[q].castillo),"pasos":h}
def felices(j,counter):
    r=1-j;g=escena(j,oro=7,otro=5);c=poner(j,3327,Z.MANO,N)
    a=poner(j,3055,Z.LINEA_DEFENSA,N);b=poner(r,3055,Z.LINEA_DEFENSA,N)
    x=poner(j,3366,Z.LINEA_APOYO,N);y=poner(r,3366,Z.LINEA_APOYO,N)
    w=poner(j,3380,Z.LINEA_APOYO,N);w2=poner(r,3380,Z.LINEA_APOYO,N);a.armas.append(w.uid);b.armas.append(w2.uid)
    gold=poner(r,3306,Z.RESERVA_ORO,N);t=poner(r,3384,Z.MANO,N)
    out=mode(g,c,j,"talisman",("aliado","totem","arma","talisman"))
    out.update(dcheck(g,c,j,["perder_habilidad","barajar_todas"]))
    if out.get("D") and counter:
        aa=actos(g,t.uid,A.JUGAR_CARTA);out["contra_oferta"]=bool(aa)
        if aa:abrir(g,t)
    route(g,modes=("anular",),cap=65)
    out.update(fuente_desterrada=c.zona is Z.DESTIERRO,otros_tipos_intactos=all(z.zona.en_juego for z in (a,b,x,y,w,w2,gold)))
    # Not asserting any broad claim for Talisman identities outside play.
    return out
def amor(j,counter):
    r=1-j;g=escena(r,oro=7,otro=5);c=poner(j,3354,Z.MANO,N);julio=poner(r,3313,Z.MANO,N)
    a=poner(j,3055,Z.LINEA_DEFENSA,N);otro=poner(r,3041,Z.LINEA_DEFENSA,N);contra=poner(r,3384,Z.MANO,N)
    abrir(g,julio)
    route(g,prefs=(a.uid,),modes=("subir_rival",),before=lambda q:jd(q,julio,j),cap=45)
    origin=jd(g,julio,j);out={"origen_D":origin}
    if not origin:return out
    out.update(mode(g,c,j,"prevenir_salida",("prevenir_salida","prevenir_y_barajar")))
    h=route(g,prefs=(a.uid,),before=lambda q:jd(q,c,r),cap=45)
    out.update(dcheck(g,c,j,["prevenir"]))
    if out.get("D") and counter:
        aa=actos(g,contra.uid,A.JUGAR_CARTA);out["contra_oferta"]=bool(aa)
        if aa:abrir(g,contra)
    route(g,modes=("anular",),cap=65)
    out.update(previene=a.zona.en_juego,otro_intacto=otro.zona.en_juego)
    return out
def sheut(j,protected):
    r=1-j;g=escena(r,oro=6,otro=4);s=poner(j,3382,Z.MANO,N)
    target=poner(r,3324 if protected else 3380,Z.MANO,N);priv=poner(j,3306,Z.MANO,N)
    if protected:
        g.state.tp=TP.PONER_ORO;g.state.prioridad=r;g.state.ventana_oro_abierta=True
        aa=actos(g,target.uid,A.PONER_ORO)
    else:aa=actos(g,target.uid,A.ACTIVAR_HABILIDAD)
    if not aa:return {"fuente_legal":False}
    elegir(g,aa[0]);route(g,before=lambda q:hd(q,target,j),cap=45)
    out={"fuente_legal":True,"origen_D":hd(g,target,j)}
    if not out["origen_D"]:return out
    aa=actos(g,s.uid,A.JUGAR_CARTA)
    if protected:
        out.update(oferta=bool(aa),rechazo_puro=invalida(g,Action.jugar(s.uid)))
    else:
        out.update(mode(g,s,j,"cancelar",("cancelar",)))
        out.update(dcheck(g,s,j,["cancelar"]))
    route(g,modes=("cancelar",),cap=65)
    out.update(desterrada=s.zona is Z.DESTIERRO,cancelada=any(e.tipo=="habilidad_cancelada" and e.datos.get("fuente")==target.uid for e in g.log.events),mano_intacta=priv.zona is Z.MANO)
    return out
COMMON={"oferta":True,"entrada_visible":True,"consulta_pura":True,"ticket_entrada":True,"paridad":True,"alternativas":True,"descriptor":True,"privada_A":True,"D":True,"programa_D":True,"oculto_D":True}
def add(j,n,k,fn,arg,exp,root,tipo="regresion"):
    cases.append(Caso(f"ONY-MENU27X-{n}-{k}-J{j}",n,root,"Impresión exacta. Contrato árbitro/STRICT, modo público y resolución aislada. No adjudicar alcance Talismanes fuera de juego.",exp,lambda j=j,fn=fn,arg=arg:fn(j,arg),tipo=tipo,familia="modos_residuales_UI"))
for j in (0,1):
 for b in (False,True):
    ex={**COMMON,"ticket_modo":True,"fuente_desterrada":True,"otros_tipos_intactos":True}
    ex.update(modo_visible_D="talisman")
    if b:ex["contra_oferta"]=True
    add(j,3327,"talisman-"+str(b),felices,b,ex,"O3327/resolucion_talisman/modos_declaracion/3")
    ex={**COMMON,"origen_D":True,"ticket_modo":True,"previene":not b,"otro_intacto":True}
    ex.update(modo_visible_D="prevenir_salida")
    if b:ex["contra_oferta"]=True
    add(j,3354,"prevenir-"+str(b),amor,b,ex,"O3354/resolucion_talisman/modos_declaracion/1")
 for prot in (False,True):
    ex={"fuente_legal":True,"origen_D":True,"oferta":not prot,"desterrada":not prot,"cancelada":not prot,"mano_intacta":True}
    if prot:ex["rechazo_puro"]=True
    else:ex.update(COMMON,modo_visible_D="cancelar",objetivos_D=1)
    add(j,3382,"cancelar-protege-"+str(prot),sheut,prot,ex,"O3382/resolucion_talisman/modos_declaracion/1")
assert len(cases)==12
class MenuC27Test(unittest.TestCase):
    def test_modos_publicos(self):
        for case in cases:
            with self.subTest(id=case.identificador):
                got=case.ejecutar()
                self.assertEqual({k:got.get(k) for k in case.esperado},case.esperado)

if __name__=="__main__":unittest.main()