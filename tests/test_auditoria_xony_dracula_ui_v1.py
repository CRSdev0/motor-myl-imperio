"""Cruces post-Onyria/Dracula. Real public arbiter actions and strict tickets.
Synthetic initial layouts only; no mutation of cards, catalog or SQLite.
No raw UID, hidden name, private trace or seed transcript in receipts.
"""
import unittest,hashlib,json
from test_auditoria_onyria_dhampir_eistibus_v1 import (
    escena,poner,actos,elegir,abrir,invalida,act,route,resp,pend,sel,
    Action,A,Z,TP,CardType,D,N,E,S
)
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento

DAR="DAR abril 2026, 7.3 Paso A objetivos/modos, B coste, D respuestas, E resolver; glosario Objetivo y prevenir; https://blog.myl.cl/como-jugar-imperio/"
FAQ="FAQ Imperio https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/"
HOL="etb:sherlock_holmes_convierte_roba_protege"
ORU="oruga_recompensa"
JER="activada:jeremiel_destruye_totem_gana_control"
ROM="activada:romualdito_prevenir_aliado"
AMOR="activada:amor_dulcinea_previene_ganar_control"
ALU="activada:alucard_destierra_tope_o_dos"
MAL="activada:malevolente_anula_o_previene_salida"
HUI="activada:huitzilin_cancelar_habilidad"
LAN="etb:lanza_sacra_arma_destierro"
DHA="etb:dhampir_muestra_aliado_destierra_o_roba"

def info(g):
    return (E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion)
def h(g,c,actor=None,root=None):
    m=resp(g)
    return (isinstance(m,MarcoHabilidad) and m.fuente==c.uid
            and (actor is None or g.quien_decide()==actor)
            and (root is None or m.clave==root))
def stop(g,c,actor=None,root=None,prefs=(),modes=()):
    q=route(g,prefs=prefs,modes=modes,before=lambda x:h(x,c,actor,root),cap=100)
    return h(g,c,actor,root),q
def caps(g):
    return {x.get("uid") for x in resp(g).objetivos if isinstance(x,dict)} if isinstance(resp(g),MarcoHabilidad) else set()
def activ(g,c,key,mode=None):
    ds=g._activadas_de(c)
    return [a for a in actos(g,c.uid,A.ACTIVAR_HABILIDAD)
            if ds[a.objetivo or 0].get("clave")==key and
             (mode is None or ds[a.objetivo or 0].get("opcion")==mode)]
def sig(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode("utf8")).hexdigest()
def make(j,flip):
    g=escena(j,oro=8,otro=6)
    g.state.turno=max(g.state.turno,4)
    g.primer_turno=False
    g.state.tp=TP.VIGILIA_LIBRE
    tops=[]
    for k in (0,1):
        c=poner(k,3323 if (k==0)^flip else 3342,Z.CASTILLO,N)
        pile=g.state.jugadores[k].castillo
        pile.remove(c);pile.appendleft(c);tops.append(c)
    return g,tops
def rows(g,aa,targets=(),hidden=()):
    j=g.quien_decide();p=info(g);s=S(g,j);o=s.observar();d=s._decision();ctx=o.get("responde_a") or {}
    matches=[[{k:v for k,v in q.items() if k!="id"} for q in o.get("opciones",[]) if d.opciones.get(q["id"])==a] for a in aa]
    rr=set(d.vista.por_uid.get(x.uid) for x in targets)
    vals=ctx.get("objetivos_publicos") or []
    present=not (None in rr) and all(any(q==ref or isinstance(q,dict) and ref in q.values() for q in vals) for ref in rr)
    # Never emit ctx/options themselves. Hash only already-sanitized projection.
    return {"paridad":all(len(q)==1 for q in matches),"pura":info(g)==p,
            "ocultas":all(x.uid not in d.vista.por_uid and
                g.db.get(x.def_id).nombre not in json.dumps({"ctx":ctx,"rows":matches},ensure_ascii=False)
                for x in hidden if x.def_id>=0 and x.zona in (Z.CASTILLO,Z.MANO)
                and (x.owner!=j or x.zona is Z.CASTILLO)),
            "objetivos_UI":present,"modo_UI":ctx.get("modo"),
            "firma":sig({"ctx":ctx,"rows":matches})}
def focus_tickets(trace,needle):
    found=[q for q in trace if q.get("tipo") in ("opcion","cartas") and needle in q.get("clave","")]
    return bool(found or needle!='habilidad_modo:') and all(q.get("ticket") is True for q in found)
def take(g,c,key,mode=None):
    a=activ(g,c,key,mode)
    return a[0] if len(a)==1 else None
def ticket(g,a):
    return elegir(g,a) if a is not None else False
def finish(g,prefs=(),modes=()):
    route(g,prefs=prefs,modes=modes,cap=100)

def holmes(j,n,kind,flip):
    r=1-j;g,hidden=make(j,flip)
    f=poner(j,n,Z.MANO,N);x=poner(r,1068,Z.LINEA_DEFENSA,D);y=poner(r,1089,Z.LINEA_DEFENSA,D)
    rom=poner(r,1187,Z.RESERVA_ORO,D);hui=poner(r,1129,Z.RESERVA_ORO,D)
    p=g.state.jugadores[j];mano=len(p.mano)-1
    abrir(g,f)
    ok,tr=stop(g,f,r,HOL,prefs=(x.uid,y.uid),modes=("en_juego",))
    out={"D":ok}
    if not ok:return out
    aa=activ(g,rom,ROM);v=rows(g,aa,(x,y),hidden)
    out.update(v,oferta=len(aa)==1,objetivos_A=caps(g)=={x.uid,y.uid},
               no_cancelable=not activ(g,hui,HUI),modo_ticket=focus_tickets(tr,"habilidad_modo:"),
               selector_ticket=focus_tickets(tr,"habilidad_objetivo:"))
    if kind=="prevenir" and aa:
        out["respuesta_ticket"]=ticket(g,aa[0]);good,_=stop(g,rom,j,ROM,prefs=(x.uid,))
        out["D_prevenir"]=good
        if good:
            out["blanco_prevenir"]=caps(g)=={x.uid}
            out["pago"]=g.state.tipo_efectivo(rom) is CardType.ORO and rom.zona is Z.RESERVA_ORO and bool(rom.conversion) and rom.conversion.habilidad=="sin_habilidad"
    finish(g,prefs=(x.uid,y.uid))
    out.update(uno_protegido=x.controller==r and not x.conversion,
               otro_convertido=y.controller==j and bool(y.conversion),
               robo=len(p.mano)-mano==2)
    return out

def jeremiel(j,n,kind,flip):
    # j controls Jeremiel. r controls Oruga/owned card initially.
    r=1-j;g,hidden=make(j,flip)
    src=poner(j,1004 if n==3135 else 1023,Z.LINEA_DEFENSA,D)
    sac=poner(j,1105,Z.LINEA_APOYO,D);x=poner(r,1152,Z.LINEA_DEFENSA,D)
    oru=poner(r,n,Z.LINEA_DEFENSA,N)
    if kind=="retrato":poner(r,1206,Z.LINEA_APOYO,D)
    grave=poner(j,1060,Z.CEMENTERIO,D);otro=poner(j,1060,Z.CEMENTERIO,D)
    aa=activ(g,src,JER);out={"oferta":bool(aa)}
    if kind=="retrato":
        out.update(sin_control=x.controller==r,sin_coste=sac.zona is Z.LINEA_APOYO,
                   no_disparo=not any(e.tipo=="control_ganado_dispara" for e in g.log.events))
        return out
    if not aa:return out
    out["inicio_ticket"]=ticket(g,aa[0])
    good,tr=stop(g,src,r,JER,prefs=(sac.uid,x.uid))
    out["D_jer"]=good
    if not good:return out
    out.update(captura_jer=x.uid in caps(g),pagado=sac.zona is Z.CEMENTERIO)
    pre=len(g.state.jugadores[j].castillo);mano=len(g.state.jugadores[r].mano)
    good,tr=stop(g,oru,j,ORU,prefs=(grave.uid,),modes=("si",kind))
    out["D"]=good
    if not good:return out
    out.update(rows(g,[],(grave,) if kind=="desterrar" else (),hidden),
               control=x.controller==j,modo_ticket=focus_tickets(tr,"habilidad_modo:"),
               selector_ticket=focus_tickets(tr,"habilidad_objetivo:"),
               objetivo_A=caps(g)==({grave.uid} if kind=="desterrar" else set()))
    finish(g,prefs=(grave.uid,))
    out.update(bota=pre-len(g.state.jugadores[j].castillo)==3,
               destierra=grave.zona is Z.DESTIERRO,
               roba=len(g.state.jugadores[r].mano)-mano==1,otra=otro.zona is Z.CEMENTERIO)
    return out

def amor(j,kind,flip):
    r=1-j;g,hidden=make(j,flip)
    src=poner(j,1004,Z.LINEA_DEFENSA,D);sac=poner(j,1105,Z.LINEA_APOYO,D)
    a=poner(r,3354,Z.MANO,N)
    x=poner(j if kind=="ajena" else r,1152,Z.LINEA_DEFENSA,D)
    if kind=="ajena":
        assert g._ganar_control(x,r)
        finish(g)
    init=activ(g,src,JER)
    if not init:return {"oferta_jer":False}
    ticket(g,init[0]);good,_=stop(g,src,r,JER,prefs=(sac.uid,x.uid))
    out={"D":good}
    if not good:return out
    aa=activ(g,a,AMOR)
    out.update(rows(g,aa,(x,),hidden),oferta=len(aa)==1,pagado_jer=sac.zona is Z.CEMENTERIO,objetivo_A=x.uid in caps(g))
    if kind=="prevenir" and aa:
        out["respuesta_ticket"]=ticket(g,aa[0]);ok,_=stop(g,a,j,AMOR,prefs=(x.uid,))
        out.update(D_amor=ok,pago_amor=a.zona is Z.DESTIERRO)
        if ok:out["blanco_amor"]=caps(g)=={x.uid}
    finish(g,prefs=(x.uid,))
    out.update(control=x.controller==j,origen_amor=a.zona is Z.MANO,totem_pagado=sac.zona is Z.CEMENTERIO)
    return out

def malevolente(j,kind,flip):
    r=1-j;g,hidden=make(j,flip)
    src=poner(j,1010,Z.LINEA_DEFENSA,D);x=poner(r,1068,Z.LINEA_DEFENSA,D);y=poner(r,1089,Z.LINEA_DEFENSA,D)
    m=poner(r,3321,Z.LINEA_DEFENSA,N)
    mode="tope_rival" if kind=="tope" else "dos_en_juego"
    op=take(g,src,ALU,mode)
    if op is None:return {"oferta_alu":False}
    ticket(g,op)
    good,tr=stop(g,src,r,ALU,prefs=(x.uid,y.uid))
    out={"D":good}
    if not good:return out
    aa=activ(g,m,MAL,"prevenir_salida")
    out.update(rows(g,aa,(x,y) if kind!="tope" else (),hidden),
               oferta=len(aa)==1,anular_ausente=not activ(g,m,MAL,"anular_talisman"),
               objetivo_A=caps(g)==({x.uid,y.uid} if kind!="tope" else set()),
               selector_ticket=focus_tickets(tr,"habilidad_objetivo:"))
    pre=len(g.state.jugadores[r].castillo)
    if kind in ("x","y") and aa:
        target=x if kind=="x" else y
        out["respuesta_ticket"]=ticket(g,aa[0]);good,_=stop(g,m,j,MAL,prefs=(target.uid,))
        out.update(D_prev=good,pago=m.zona is Z.DESTIERRO)
        if good:out["blanco_prev"]=caps(g)=={target.uid}
    finish(g,prefs=(x.uid,y.uid))
    out.update(x_dest=x.zona is Z.DESTIERRO,y_dest=y.zona is Z.DESTIERRO,
               tope_cinco=pre-len(g.state.jugadores[r].castillo)==5)
    return out

def lanza(j,n,mode,cancel,flip):
    r=1-j;g,hidden=make(j,flip)
    host=poner(j,3018,Z.LINEA_DEFENSA,N);poner(j,3043,Z.LINEA_DEFENSA,N)
    f=poner(j,n,Z.MANO,N);w=poner(j,3114,Z.DESTIERRO,N);alt=poner(j,3032,Z.DESTIERRO,N)
    hui=poner(r,1129,Z.RESERVA_ORO if cancel else Z.ORO_PAGADO,D)
    abrir(g,f,obj=host)
    good,tr=stop(g,f,r,LAN,prefs=(w.uid,),modes=(mode,"si"))
    out={"D":good}
    if not good:return out
    aa=activ(g,hui,HUI)
    out.update(rows(g,aa,(w,),hidden),oferta=len(aa)==1,
               objetivo_A=caps(g)=={w.uid},pagado_A=len(g.state.jugadores[j].oro_pagado)==1,
               modo_ticket=focus_tickets(tr,"habilidad_modo:"),selector_ticket=focus_tickets(tr,"habilidad_objetivo:"))
    if cancel and aa:
        out["respuesta_ticket"]=ticket(g,aa[0]);ok,_=stop(g,hui,j,HUI,prefs=(f.uid,))
        out.update(D_HUI=ok,pago_HUI=hui.zona is Z.CASTILLO)
        if ok:out["blanco_HUI"]=caps(g)=={f.uid}
    finish(g,prefs=(w.uid,host.uid))
    out.update(arma_dest=w.zona is Z.DESTIERRO,arma_juego=w.zona.en_juego,
               arma_mano=w.zona is Z.MANO,otra=alt.zona is Z.DESTIERRO,
               pago_final=len(g.state.jugadores[j].oro_pagado))
    return out

def dhampir(j,n,mode,cancel,flip):
    r=1-j;g,hidden=make(j,flip)
    f=poner(j,n,Z.MANO,N);show=poner(j,3060,Z.MANO,N)
    decoy=poner(j,3012 if not flip else 3032,Z.MANO,N)
    x=poner(r,3007,Z.LINEA_DEFENSA,N);alt=poner(r,3007,Z.LINEA_DEFENSA,N)
    hui=poner(r,1129,Z.RESERVA_ORO if cancel else Z.ORO_PAGADO,D)
    pre=len(g.state.jugadores[j].mano)-1
    abrir(g,f);good,tr=stop(g,f,r,DHA,prefs=(show.uid,x.uid) if mode=="desterrar" else (show.uid,),modes=(mode,"si"))
    # Only use live exact root gathered from known printing; compare prefix.
    out={"D":good}
    if not good:return out
    aa=activ(g,hui,HUI);v=rows(g,aa,(x,) if mode=="desterrar" else (),hidden+[decoy])
    shows=[e for e in g.eventos_publicos() if e.get("tipo")=="mostrar_carta"]
    out.update(v,oferta=len(aa)==1,objetivo_A=caps(g)==({x.uid} if mode=="desterrar" else set()),
               muestra=any(e.get("uid")==show.uid for e in shows),no_decoy=not any(e.get("uid")==decoy.uid for e in shows),
               modo_ticket=focus_tickets(tr,"habilidad_modo:"),selector_ticket=focus_tickets(tr,"habilidad_objetivo:"))
    if cancel and aa:
        out["respuesta_ticket"]=ticket(g,aa[0]);good,_=stop(g,hui,j,HUI,prefs=(f.uid,))
        out.update(D_HUI=good,pago_HUI=hui.zona is Z.CASTILLO)
        if good:out["blanco_HUI"]=caps(g)=={f.uid}
    finish(g,prefs=(show.uid,x.uid))
    out.update(destierra=x.zona is Z.DESTIERRO,otra=alt.zona.en_juego,
               roba=len(g.state.jugadores[j].mano)-pre,mano_mostrada=show.zona is Z.MANO)
    return out

# Expectations classify rule vs strict independently. Receipt stores a hash of
# the projected context only, never direct hidden information. Two independent
# initial layouts per case with identical public cards and different hidden top.
cases=[]
def add(foco,ids,j,kind,test,args,expected,source):
    cases.append((f"ONYD-{foco}-{'-'.join(map(str,ids))}-{kind}-J{j}",foco,ids,test,args,expected,source))
baseui={"paridad":True,"pura":True,"ocultas":True,"objetivos_UI":True,"contra_privacidad":True}
for j in (0,1):
  for n in (3002,3162):
    for k in ("prevenir","pasar"):
      e=dict(baseui,D=True,oferta=True,no_cancelable=True,objetivos_A=True,
             modo_ticket=True,selector_ticket=True,modo_UI="en_juego",uno_protegido=k=="prevenir",otro_convertido=True,robo=True)
      if k=="prevenir":e.update(respuesta_ticket=True,D_prevenir=True,blanco_prevenir=True,pago=True)
      add("HOL-ROM",(n,1187,1129),j,k,holmes,(j,n,k),e,DAR+" Holmes/Romualdito no cancelar vs prevenir; textos exactos ONY/DRAC.")
  for n in (3135,3234):
    for k in ("desterrar","robar","retrato"):
      e={"oferta":False,"sin_control":True,"sin_coste":True,"no_disparo":True} if k=="retrato" else dict(baseui,
             oferta=True,inicio_ticket=True,D_jer=True,captura_jer=True,pagado=True,D=True,control=True,
             modo_ticket=True,selector_ticket=True,objetivo_A=True,modo_UI=k,bota=True,destierra=k=="desterrar",roba=k=="robar",otra=True)
      add("ORU-JER",(n,1004 if n==3135 else 1023,1206) if k=="retrato" else (n,1004 if n==3135 else 1023),j,k,jeremiel,(j,n,k),e,DAR+" Texto Oruga ganar control real y Jeremiel coste de destruccion (Paso B); Retrato prohíbe control ajeno.")
  for k in ("prevenir","declinar","ajena"):
    e=dict(baseui,D=True,oferta=k!="ajena",pagado_jer=True,objetivo_A=True,control=k!="prevenir",origen_amor=k!="prevenir",totem_pagado=True)
    if k=="prevenir":e.update(respuesta_ticket=True,D_amor=True,pago_amor=True,blanco_amor=True)
    add("AMOR-JER",(3354,1004),j,k,amor,(j,k),e,DAR+" Amor desde Mano paga autodestierro, dueño de carta afectada; Jeremiel destruccion previa.")
  for k in ("x","y","declinar","tope"):
    e=dict(baseui,D=True,oferta=k!="tope",anular_ausente=True,objetivo_A=True,selector_ticket=True,
          x_dest=k not in ("x","tope"),y_dest=k not in ("y","tope"),tope_cinco=k=="tope")
    if k in ("x","y"):e.update(respuesta_ticket=True,D_prev=True,pago=True,blanco_prev=True)
    add("MAL-ALU",(3321,1010),j,k,malevolente,(j,k),e,DAR+" Alucard hasta dos sumando <=3, Malevolente prevencion una salida (habilidad, no Talismán).")
  for n in (3113,3212):
    for mode in ("jugar_arma","subir_arma"):
      for c in (True,False):
        e=dict(baseui,D=True,oferta=c,objetivo_A=True,pagado_A=True,modo_ticket=True,selector_ticket=True,modo_UI=mode,
               arma_dest=c,arma_juego=not c and mode=="jugar_arma",arma_mano=not c and mode=="subir_arma",otra=True,
               pago_final=2 if not c and mode=="jugar_arma" else 1)
        if c:e.update(respuesta_ticket=True,D_HUI=True,pago_HUI=True,blanco_HUI=True)
        add("LAN-HUI",(n,1129),j,mode+str(c),lanza,(j,n,mode,c),e,DAR+" Lanza seleccion de zona publica previo D; Huitzilin solo Reserva, coste B barajar fuente.")
  for n in (3006,3166):
    for mode in ("desterrar","robar"):
      for c in (True,False):
        e=dict(baseui,D=True,oferta=c,objetivo_A=True,muestra=True,no_decoy=True,modo_ticket=True,selector_ticket=True,
               modo_UI=mode,destierra=mode=="desterrar" and not c,otra=True,
               roba=2 if mode=="robar" and not c else 0,mano_mostrada=True)
        if c:e.update(respuesta_ticket=True,D_HUI=True,pago_HUI=True,blanco_HUI=True)
        add("DHA-HUI",(n,1129),j,mode+str(c),dhampir,(j,n,mode,c),e,DAR+" Dhampir mostrar Aliado propio antes de D, rival sin resto Mano; Huitzilin en Reserva.")

class TestCruceOnyriaDraculaUI(unittest.TestCase):
    def verify(self,focuses):
        for ident,foco,ids,fn,args,expected,source in cases:
            if foco not in focuses:continue
            with self.subTest(id=ident):
                a=fn(*args,False);b=fn(*args,True)
                if "contra_privacidad" in expected:
                    a["contra_privacidad"]=bool(a.get("firma") and a.get("firma")==b.get("firma")
                        and a.get("ocultas") and b.get("ocultas") and a.get("pura") and b.get("pura"))
                self.assertEqual({k:a.get(k) for k in expected},expected)
    def test_amor_jeremiel_dueno_y_prevencion_publica(self):
        self.verify({"AMOR-JER"})
    def test_malevolente_alucard_dos_blancos_y_tope(self):
        self.verify({"MAL-ALU"})
    def test_dhampir_huitzilin_modo_publico_coste_reserva_privacidad(self):
        self.verify({"DHA-HUI"})
    def test_controles_cruzados_preexistentes(self):
        self.verify({"HOL-ROM","ORU-JER","LAN-HUI"})
if __name__=="__main__":unittest.main()