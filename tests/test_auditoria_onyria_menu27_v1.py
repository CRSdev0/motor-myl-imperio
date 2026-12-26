"""C27 UI mode coverage, 48 exact fixtures. Native rule assertions distinct from UI.
All live named modes projected as tickets, chosen one uses strict JSONL;
only fallback diagnoses unavailable ticket. No claim of a full attack/control chain.
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso,escena,poner,actos,elegir,abrir,invalida,act,route,resp,Action,A,Z,TP,N,TT,E,S)
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
import hashlib,json
RULE="Texto impreso y DAR 7.3 A/B/D/E + glosario Objetivo; declaración pública no conoce tope privado."
PAN=("robar_0","robar_1","robar_2")
ORU=("desterrar","robar")
HOL=("en_juego","tope_propio_1","tope_propio_2","tope_rival_1","tope_rival_2")
LAN=("jugar_arma","subir_arma")
def snapshot(g):return E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion
def strict(g,j):
    s=S(g,j);o=s.observar();d=s._decision()
    return s,o,d
def menu(g,j):
    s,o,d=strict(g,j)
    return o,d,[(d.opciones.get(x["id"]),{k:v for k,v in x.items() if k!="id"}) for x in o.get("opciones",[]) if x.get("id") in d.opciones]
def live_mode(g,f,root,j):
    if not g.elecciones:return False
    p=g.elecciones[0]
    return p.tipo.value=="opcion" and not p.privada and p.jugador==j and p.clave==f"habilidad_modo:{j}:{root}" and (p.paso_pendiente or {}).get("params",{}).get("fuente_uid")==f.uid
def live_d(g,f,root,r):
    m=resp(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==f.uid and m.clave==root and g.quien_decide()==r
def hidden_ok(g,view,hidden):
    return all(x.uid not in view.por_uid for x in hidden)
def firma(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode("utf8")).hexdigest()
def test_mode(g,j,f,root,mode,expected):
    r=1-j
    mode_stop=lambda q:live_mode(q,f,root,j)
    d_stop=lambda q:live_d(q,f,root,r)
    h=route(g,modes=("si",),before=lambda q:mode_stop(q) or d_stop(q),cap=65)
    if not mode_stop(g):return {"modo_A":False,"D_temprano":d_stop(g),"pasos":h}
    pre=snapshot(g);s,o,d=strict(g,j)
    aa=actos(g,tipo=A.ELEGIR_OPCION);selrows=[[(x["id"],{k:v for k,v in x.items() if k!="id"}) for x in o.get("opciones",[]) if d.opciones.get(x["id"])==a] for a in aa]
    got=[z[0][1] for z in selrows if len(z)==1]
    hidden=[x for q in (0,1) for x in g.state.jugadores[q].castillo]
    other=S(g,r).observar(); choice=next((a for a in aa if a.eleccion==mode),None)
    out={"modo_A":True,"modos_legales":sorted(a.eleccion for a in aa),"alternativas":set(a.eleccion for a in aa)==set(expected),
         "paridad":len(got)==len(aa),"descriptores":len(got)==len(aa) and all(z.get("modo")==a.eleccion and z.get("descripcion") and z.get("carta")==d.vista.por_uid.get(f.uid) for a,z in zip(aa,got)) and len({z["descripcion"] for z in got})==len(aa),
         "privada_A":hidden_ok(g,d.vista,hidden),"rival_espera":other.get("tipo")=="espera" and not other.get("opciones"),
         "firma_A":firma([(a.eleccion,[p[1] for p in z]) for a,z in zip(aa,selrows)]),"pura":snapshot(g)==pre,
         "modo_elegible":choice is not None}
    if choice is None:return out
    matches=selrows[aa.index(choice)]
    if len(matches)==1:
        rec=E._rpc(s,o,"elegir",id=matches[0][0]);assert rec["tipo"]=="aplicada",rec.get("tipo")
        E._auto(g);out["ticket_modo"]=True
    else:act(g,choice);out["ticket_modo"]=False
    return out
def d_view(g,j,f,root,mode,targets,hidden):
    r=1-j
    h=route(g,prefs=tuple(x.uid for x in targets),modes=(mode,"si"),before=lambda q:live_d(q,f,root,r),cap=70)
    if not live_d(g,f,root,r):return {"D":False,"pasos":h}
    m=resp(g);_,o,d=strict(g,r);ctx=o.get("responde_a") or {}
    captured={x.get("uid") for x in m.objetivos if isinstance(x,dict) and x.get("uid") is not None}
    expect={x.uid for x in targets}
    refs={d.vista.por_uid.get(x.uid) for x in targets}
    obj_tickets=[x.get("ticket") for x in h if x.get("tipo")=="cartas" and "habilidad_objetivo:" in x.get("clave","")]
    return {"D":True,"captura_A":captured==expect,"objetivos_UI":None not in refs and all(any(z==ref or (isinstance(z,dict) and ref in z.values()) for z in (ctx.get("objetivos_publicos") or ())) for ref in refs) and len(ctx.get("objetivos_publicos") or ())==len(refs),
       "firma_D":firma(ctx),"modo_D":ctx.get("modo")==mode,"privada_D":hidden_ok(g,d.vista,hidden),"ticket_objetivos":all(obj_tickets) if targets else True,
       "captura_oculta":bool(captured.intersection(x.uid for x in hidden)),"pasos":h}
def fixture(j,n,event,mode,flip):
    r=1-j;g=escena(j,oro=8,otro=6);targets=[];roots=None
    # Different top identities make privacy contrast meaningful without changing count.
    p=poner(j,3032 if flip else 3018,Z.CASTILLO,N);q=poner(r,3018 if flip else 3032,Z.CASTILLO,N)
    for k,c in ((j,p),(r,q)):
        pile=g.state.jugadores[k].castillo;pile.remove(c);pile.appendleft(c)
    secrets=list(g.state.jugadores[j].castillo)+list(g.state.jugadores[r].castillo)
    if n in (3005,3165):
        opts=PAN;root="etb:peter_pan_roba_y_protege";f=poner(j,n,Z.MANO,N)
        p0=len(g.state.jugadores[j].mano)-1;abrir(g,f)
    elif n in (3135,3234):
        opts=ORU;root="oruga_recompensa";f=poner(j,n,Z.LINEA_DEFENSA,N)
        c=poner(r,3101,Z.CEMENTERIO,N);alt=poner(r,3101,Z.CEMENTERIO,N)
        targets=[c] if mode=="desterrar" else []
        pre=len(g.state.jugadores[r].castillo)
        if event=="jugada":
            t=poner(j,3069,Z.MANO,N);p0=len(g.state.jugadores[j].mano)-1;abrir(g,t)
        else:
            t=poner(j,3018,Z.LINEA_DEFENSA,N);p0=len(g.state.jugadores[j].mano);g._ganar_control(t,r)
    elif n in (3002,3162):
        opts=HOL;root=event+":sherlock_holmes_convierte_roba_protege";f=poner(j,n,Z.MANO if event=="etb" else Z.LINEA_ATAQUE,N)
        a=poner(r,3018,Z.LINEA_DEFENSA,N);b=poner(r,3013,Z.LINEA_APOYO,N);poner(r,3306,Z.RESERVA_ORO,N)
        targets=[a,b] if mode=="en_juego" else []
        tops=[] if targets else list(g.state.jugadores[j if "propio" in mode else r].castillo)[:int(mode[-1])]
        p0=len(g.state.jugadores[j].mano)-int(event=="etb")
        if event=="etb":abrir(g,f)
        else:g.disparar_evento_lote("ataque",[f])
    else:
        opts=LAN;root="etb:lanza_sacra_arma_destierro";host=poner(j,3018,Z.LINEA_DEFENSA,N);poner(j,3043,Z.LINEA_DEFENSA,N)
        f=poner(j,n,Z.MANO,N);w=poner(j,3114,Z.DESTIERRO,N);alt=poner(j,3032,Z.DESTIERRO,N);poner(r,3114,Z.DESTIERRO,N)
        targets=[w];abrir(g,f,obj=host)
    out=test_mode(g,j,f,root,mode,opts)
    if not out.get("modo_elegible"):return out
    out.update(d_view(g,j,f,root,mode,targets,secrets))
    if not out.get("D") or flip:return out
    if n in (3113,3212):out["pagado_antes_D"]=len(g.state.jugadores[j].oro_pagado)
    route(g,prefs=tuple(x.uid for x in targets)+((host.uid,) if n in (3113,3212) else ()),modes=(mode,"no"),cap=75)
    if n in (3005,3165):
        out["resolucion"]=len(g.state.jugadores[j].mano)-p0==int(mode[-1]) and any(x["jugador"]==j for x in g.state.protecciones_jugador)
    elif n in (3135,3234):
        out["resolucion"]=pre-len(g.state.jugadores[r].castillo)==3 and (c.zona is Z.DESTIERRO if mode=="desterrar" else len(g.state.jugadores[j].mano)-p0==1) and alt.zona is Z.CEMENTERIO
    elif n in (3002,3162):
        out["resolucion"]=all(x.zona.en_juego and x.controller==j and g.fuerza_efectiva(x)==3 for x in targets+tops) and len(g.state.jugadores[j].mano)-p0==2
    else: out["resolucion"]=(w.zona.en_juego if mode=="jugar_arma" else w.zona is Z.MANO) and alt.zona is Z.DESTIERRO;out["pago_final"]=len(g.state.jugadores[j].oro_pagado)
    return out
def run(j,n,event,mode):
    a=fixture(j,n,event,mode,False);b=fixture(j,n,event,mode,True)
    a['contra']=bool(a.get('firma_A') and a.get('firma_D') and a.get('firma_A')==b.get('firma_A') and a.get('firma_D')==b.get('firma_D') and b.get('privada_A') and b.get('privada_D') and b.get('modo_A') and b.get('D'))
    a['contra_estado']={k:b.get(k) for k in ('modo_A','D','privada_A','privada_D','firma_A','firma_D')}
    return a
cases=[]
def add(j,n,event,m):
    e={"modo_A":True,"alternativas":True,"paridad":True,"descriptores":True,"privada_A":True,"rival_espera":True,"contra":True,"pura":True,
       "modo_elegible":True,"ticket_modo":True,"D":True,"captura_A":True,"objetivos_UI":True,"modo_D":True,"privada_D":True,
       "ticket_objetivos":True,"captura_oculta":False,"resolucion":True}
    if n in (3113,3212):e.update(pagado_antes_D=1,pago_final=2 if m=="jugar_arma" else 1)
    cases.append(Caso(f"ONY-MENU27-{n}-{event}-{m}-J{j}",n,"STRICT modo y objetivos D; rama ejecutada",RULE,e,lambda j=j,n=n,event=event,m=m:run(j,n,event,m),familia="declaraciones_UI"))
for n in (3005,3165):
 for j in (0,1):
  for m in PAN:add(j,n,"etb",m)
for j in (0,1):
 for i,ev in enumerate(("jugada","control_ganado")):
  for k,m in enumerate(ORU):add(j,(3135,3234)[(j+i+k)%2],ev,m)
 for i,ev in enumerate(("etb","ataque")):
  for k,m in enumerate(HOL):add(j,(3002,3162)[(j+i+k)%2],ev,m)
 for n in (3113,3212):
  for m in LAN:add(j,n,"etb",m)
assert len(cases)==48
class MenuC27Test(unittest.TestCase):
    def test_modos_publicos(self):
        for case in cases:
            with self.subTest(id=case.identificador):
                got=case.ejecutar()
                self.assertEqual({k:got.get(k) for k in case.esperado},case.esperado)

if __name__=="__main__":unittest.main()