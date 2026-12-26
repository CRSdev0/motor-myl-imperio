"""Portable C22 P0: declared public capture before D, no stale retarget and
zero-draw response. Built from previously recorded primary falsifying panels.
Uses only on-repo native smoke fixtures. Synthetic D state change is isolated
expiry test, not a claim of a complete legal counter-chain.
"""
import unittest
from test_auditoria_onyria_dhampir_eistibus_v1 import (escena,poner,actos,elegir,abrir,invalida,resp,route,Action,A,Z,N,TT,CardType)
from myl.engine.marcos import MarcoHabilidad,MarcoJugada
from myl.engine import efectos as EF, keywords as K

def deck(g,j):return len(g.state.jugadores[j].castillo)
def hand(g,j):return len(g.state.jugadores[j].mano)
def paid(g,j):return len(g.state.jugadores[j].oro_pagado)
def hd(g,c,key=None):
    m=resp(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and (key is None or m.clave==key)
def mh(g,c):return hd(g,c)
def caps(g):return {x.get("uid") for x in resp(g).objetivos if isinstance(x,dict)} if resp(g) else set()
def mode_before(tr,mode):return any(x.get("tomada")==mode for x in tr)
def play(g,c,obj=None):return abrir(g,c,obj=obj)

def cancel(g,s):
    ok=bool(actos(g,s.uid,A.JUGAR_CARTA))
    if ok:abrir(g,s)
    return ok

def ppan(j,n,k):
    r=1-j;g=escena(j)
    f=poner(j,n,Z.MANO,N);s=poner(r,4253,Z.MANO,TT)
    pre=hand(g,j)-1;abrir(g,f)
    h=route(g,modes=("robar_0",),before=lambda q:hd(q,f),cap=60);d=hd(g,f)
    can=cancel(g,s) if d and k=="cancel" else None
    h+=route(g,modes=("robar_0",),cap=60)
    return {"D":d,"cancel":can,"roba":hand(g,j)-pre,"protege":any(x["jugador"]==j for x in g.state.protecciones_jugador),"mesa":f.zona.en_juego,"pasos":h}

def oruga(j,n,k):
    r=1-j;g=escena(j,oro=8,otro=6)
    f=poner(j,n,Z.LINEA_DEFENSA,N);t=poner(j,3069,Z.MANO,N);s=poner(r,4253,Z.MANO,TT)
    c=poner(r,3101,Z.CEMENTERIO,N);a=poner(r,3101,Z.CEMENTERIO,N)
    pre=deck(g,r);abrir(g,t)
    h=route(g,prefs=(c.uid,),modes=("desterrar",),before=lambda q:hd(q,f),cap=55)
    d=hd(g,f);info={"D":d,"antes_botar":deck(g,r)==pre,"captura_A":d and c.uid in caps(g)}
    if d and k=="cancel":info["cancel"]=cancel(g,s)
    h+=route(g,prefs=(c.uid,),modes=("desterrar",),cap=55)
    info.update(bota=pre-deck(g,r),dest=c.zona is Z.DESTIERRO,otro_cem=a.zona is Z.CEMENTERIO,pasos=h)
    return info

def sheut(g,s,protected):
    aa=actos(g,s.uid,A.JUGAR_CARTA)
    out={"cancelable":g.puede_cancelar_marco(resp(g),s)[0],"sheut":bool(aa)}
    if protected:out["rechazo_puro"]=invalida(g,Action.jugar(s.uid))
    elif aa:play(g,s)
    return out

def holmes(j,n,kind):
    r=1-j;g=escena(j,oro=5,otro=5);etb=kind.startswith("etb")
    f=poner(j,n,Z.MANO if etb else Z.LINEA_ATAQUE,N)
    t=poner(r,3018,Z.LINEA_DEFENSA,N);u=poner(r,3013,Z.LINEA_APOYO,N);gold=poner(r,3306,Z.RESERVA_ORO,N)
    alt=poner(r,3060,Z.LINEA_DEFENSA,N);s=poner(r,4253,Z.MANO);before=hand(g,j)-int(etb)
    if etb:play(g,f)
    else:g.disparar_evento_lote("ataque",[f]) # isolated real dispatch, not a reconstructed attack
    tr=route(g,prefs=(t.uid,u.uid),modes=("en_juego",),before=lambda q:mh(q,f),cap=60)
    out={"D":mh(g,f),"modo_A":mode_before(tr,"en_juego"),"ambos_A":{t.uid,u.uid}<=caps(g),"oro_excluido":gold.uid not in caps(g),
         "sin_convertir_D":t.controller==r and g.state.tipo_efectivo(u) is CardType.TOTEM}
    if mh(g,f):out.update(sheut(g,s,True))
    if kind.endswith("caduca") and mh(g,f):g.state.mover(u,Z.MANO,razon="fixture_declarada_sale_D")
    tr+=route(g,prefs=(t.uid,u.uid),modes=("en_juego",),cap=70)
    out.update(t_propia=t.zona.en_juego and t.controller==j and g.fuerza_efectiva(t)==3,
               u_propia=u.zona.en_juego and u.controller==j and g.state.tipo_efectivo(u) is CardType.ALIADO and g.fuerza_efectiva(u)==3,
               u_mano=u.zona is Z.MANO,oro_intacto=gold.zona is Z.RESERVA_ORO,alt_intacta=alt.controller==r and alt.zona.en_juego,
               robo=hand(g,j)-before,trace=tr)
    return out

def lanza(j,n,kind):
    r=1-j;g=escena(j,oro=4,otro=4);host=poner(j,3018,Z.LINEA_DEFENSA,N);otherhost=poner(j,3043,Z.LINEA_DEFENSA,N)
    f=poner(j,n,Z.MANO,N);w=poner(j,3114,Z.DESTIERRO,N);alt=poner(j,3032,Z.DESTIERRO,N);rival=poner(r,3114,Z.DESTIERRO,N)
    mode="jugar_arma" if kind=="jugar" else "subir_arma"
    play(g,f,host);tr=route(g,prefs=(w.uid,host.uid),modes=(mode,"si"),before=lambda q:mh(q,f),cap=45)
    out={"D":mh(g,f),"modo_A":mode_before(tr,mode),"captura_A":w.uid in caps(g),"rival_excluido":rival.uid not in caps(g),"pago_B":paid(g,j)}
    if kind=="caduca" and mh(g,f):g.state.mover(w,Z.MANO,razon="fixture_arma_sale_D")
    tr+=route(g,prefs=(w.uid,host.uid),modes=(mode,"si"),cap=70)
    out.update(w_en_juego=w.zona.en_juego,w_mano=w.zona is Z.MANO,alt_intacta=alt.zona is Z.DESTIERRO,rival_intacta=rival.zona is Z.DESTIERRO,pago_final=paid(g,j),trace=tr)
    return out

class PublicModeC22(unittest.TestCase):
    def eq(self,obs,want):
        self.assertEqual({k:obs.get(k) for k in want},want,obs)
    def test_peter_0_and_cancel(self):
        for j in (0,1):
            for n in (3005,3165):
                for k in ("zero","cancel"):
                    with self.subTest(j=j,n=n,k=k):
                        w={"D":True,"roba":0,"protege":k!="cancel","mesa":True}
                        if k=="cancel":w["cancel"]=True
                        self.eq(ppan(j,n,k),w)
    def test_oruga_before_response(self):
        for j in (0,1):
            for n in (3135,3234):
                for k in ("normal","cancel"):
                    with self.subTest(j=j,n=n,k=k):
                        w={"D":True,"antes_botar":True,"captura_A":True,"bota":0 if k=="cancel" else 3,"dest":k!="cancel","otro_cem":True}
                        if k=="cancel":w["cancel"]=True
                        self.eq(oruga(j,n,k),w)
    def test_holmes_public_targets(self):
        for j in (0,1):
            for n in (3002,3162):
                for k in ("ataque","ataque_caduca","etb"):
                    with self.subTest(j=j,n=n,k=k):
                        self.eq(holmes(j,n,k),{"D":True,"modo_A":True,"ambos_A":True,"oro_excluido":True,"sin_convertir_D":True,"cancelable":False,"sheut":False,"rechazo_puro":True,"t_propia":True,"u_propia":not k.endswith("caduca"),"u_mano":k.endswith("caduca"),"oro_intacto":True,"alt_intacta":True,"robo":2})
    def test_lanza_public_capture_no_retarget(self):
        for j in (0,1):
            for n in (3113,3212):
                for k in ("jugar","subir","caduca"):
                    with self.subTest(j=j,n=n,k=k):
                        self.eq(lanza(j,n,k),{"D":True,"modo_A":True,"captura_A":True,"rival_excluido":True,"pago_B":1,"w_en_juego":k=="jugar","w_mano":k!="jugar","alt_intacta":True,"rival_intacta":True,"pago_final":2 if k=="jugar" else 1})

if __name__=="__main__":unittest.main()