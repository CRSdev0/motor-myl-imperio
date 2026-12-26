"""Actual use_etb after Espejo, not an artificial entry or direct trigger.
Positive original controls separate from OBS of literal gain-of-ability.
Pistolas FAQ expressly permits trigger in non-entry moment, not a second use.
No patch here. Both Espejo variants, both Gobogeg impressions, both seats."""
import unittest
import json
from test_auditoria_onyria_dhampir_eistibus_v1 import (
    Caso, escena, poner, actos, elegir, abrir, resp, route, S, A, Z, N, L, TT)

# Same strict public projection test as the directed receipt; no hidden UIDs.
def objetivo_visible(g,cs):
    s=S(g,g.quien_decide()); o=s.observar(); d=s._decision()
    public=o.get("responde_a",{}).get("objetivos_publicos",[])
    full=json.dumps(public,ensure_ascii=False)
    return sum(bool(d.vista.por_uid.get(c.uid)) and d.vista.por_uid[c.uid] in full for c in cs)



from myl.engine.marcos import MarcoHabilidad,MarcoJugada
from myl.engine.vista_jugador import proyectar_asiento
GOB="etb:gobogeg_busca_totem_y_oro"
MOR="etb:james_moriarty_roba_una"
PIS="activada:pistolas_duelo_dispara_o_roba"
REY="etb:rey_pajaros_dispara_etb_aliado_coste_1"
SRC=("ONY #3149/3248; Gobogeg #3091/3190, Moriarty #3064; LIB #2031 Pistolas de Duelo "
     "foto FAQ SHA C45EDDA7CA232BE8FDF1B09515AEA3F7D4556683C39135A6D36DD454B52C5234, "
     "#2084 Rey foto oficial SHA 8A0D622910A10EAD80C08075129F9ABE69F09CFA07DB40B09AF4598B73AD980C. "
     "FAQ https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/ Pistolas: "
     "permite disparar sin entrar, no repetir el mismo turno. DAR 7.3/7.5; "
     "texto gana habilidad de Espejo, sin dictamen nominal de combinación; inferencia separada.")
cases=[]
def hd(g,f,key):
    m=resp(g);return isinstance(m,MarcoHabilidad) and m.fuente==f.uid and m.clave==key
def optional_pending(g,j):
    e=g.elecciones[0] if g.elecciones else None
    return bool(e and e.jugador==j and e.parametro=="declaracion_disparadores")
def hidden_both(g,c):
    return all(c.uid not in proyectar_asiento(g,i).por_uid for i in (0,1))
def physical(g,f):
    return g.state.identidad_copia(f),f.zona,g.db.get(f.def_id).numero
def copy(g,j,n,rec,donor):
    t=poner(j,n,Z.MANO,N);spare=poner(j,3024,Z.CEMENTERIO,N)
    abrir(g,t);h=route(g,prefs=(rec.uid,donor.uid),before=lambda q:isinstance(resp(q),MarcoJugada) and resp(q).uid==t.uid)
    m=resp(g);caps={x.get("uid") for x in getattr(m,"objetivos",())}
    d={"copy_A":bool(m and {rec.uid,donor.uid}<=caps),
       "copy_public":objetivo_visible(g,[rec,donor])==2 if m else False}
    h+=route(g,prefs=(rec.uid,donor.uid),modes=("imbloqueable","furia"))
    d.update(talisman_dest=t.zona is Z.DESTIERRO,donor_CEM=donor.zona is Z.CEMENTERIO,spare_CEM=spare.zona is Z.CEMENTERIO)
    return d
def attach(g,j,rec):
    w=poner(j,2031,Z.LINEA_DEFENSA,L)
    w.controller=j;rec.armas.append(w.uid);g.state._armas_version+=1
    return w
def pis_actions(g,w):
    a=g._activadas_de(w)
    return [x for x in actos(g,w.uid,A.ACTIVAR_HABILIDAD)
            if a[0 if x.objetivo is None else x.objetivo].get("clave")==PIS and
            a[0 if x.objetivo is None else x.objetivo].get("opcion")=="disparar"]
def pay_and_open(g,j,w,pay):
    aa=pis_actions(g,w)
    if not aa:return {"oferta":False}
    a=next((x for x in aa if pay.uid in x.uids),None) or next((x for x in aa if not x.uids),None)
    if a is None:return {"oferta":True,"pago_oferta":False}
    ticket=elegir(g,a)
    h=route(g,prefs=(pay.uid,),before=lambda q:hd(q,w,PIS),cap=50)
    return {"oferta":True,"pago_oferta":True,"ticket":ticket,"D_pistolas":hd(g,w,PIS),"pago_D":pay.zona is Z.CEMENTERIO,"pasos":h}
def pistol(j,n,don,k):
    r=1-j;g=escena(j,oro=7,otro=5)
    original=k=="original";rec=poner(j,don if original else 3101,Z.LINEA_DEFENSA,N)
    donor=None if original else poner(j,don,Z.CEMENTERIO,N)
    tot=poner(j,3074,Z.CASTILLO,N);oro=poner(j,3016,Z.CASTILLO,N)
    pid=physical(g,rec)
    d={"donor_print":don,"receptor_coste":g.db.get(rec.def_id).coste_oro}
    # Hidden opponent witness is never a source for the public own CEM copy.
    hidden=poner(r,don,Z.MANO,N)
    if not original:
        d.update(copy(g,j,n,rec,donor))
        d["sin_ETB_ganar"]=tot.zona is Z.CASTILLO and oro.zona is Z.CASTILLO
        d["identidad_igual_tras_ganar"]=physical(g,rec)==pid
    if k=="expiry":
        ident=g.state.identidad_copia(rec)
        # Fixture only removes the receiver and transfers it to hand.
        # Re-entry MUST follow the genuine game path, which rebuilds the
        # declarative trigger registry. State.mover alone does not do so.
        g.state.mover(rec,Z.CEMENTERIO,razon="fixture_receptor_sale")
        g.state.mover(rec,Z.MANO,razon="fixture_receptor_a_mano")
        abrir(g,rec)
        route(g,cap=65)
        d["identity_changed"]=g.state.identidad_copia(rec)!=ident
        d["reentrada_real"]=rec.zona.en_juego
        d["sin_concesion_E"]=not g.entrada_concedida(rec).get("programa")
        d["sin_ETB_viejo"]=not any(x.clave==GOB for x in g.registro.de(rec.uid))
    w=attach(g,j,rec);pay=poner(j,3029,Z.MANO,N)
    counter=poner(r,4253,Z.MANO,TT) if k=="cancel" else None
    d["ocultas_antes_D"]=hidden_both(g,tot) and hidden_both(g,oro) and hidden.uid not in proyectar_asiento(g,j).por_uid
    d.update(pay_and_open(g,j,w,pay))
    d["ocultas_D_pistolas"]=hidden_both(g,tot) and hidden_both(g,oro)
    if not d.get("D_pistolas"):
        d.update(ETB_D=False,declino=False,cancela=False,totem=False,oro=False,pago_final=pay.zona is Z.CEMENTERIO)
        return d
    # Explicit original receiver's ETB. Optional declaration occurs after
    # resolving Pistolas. Decline only that declaration, not its parent.
    h=route(g,prefs=(),before=lambda q:optional_pending(q,j) or (hd(q,rec,GOB) and q.quien_decide()==r),cap=65)
    d["declino"]=False
    if optional_pending(g,j):
        if k=="decline":
            aa=actos(g,tipo=A.ELEGIR_CARTAS)
            a=next((x for x in aa if not x.uids),None)
            d["declino"]=a is not None
            if a is not None:elegir(g,a)
        else:
            aa=actos(g,tipo=A.ELEGIR_CARTAS)
            elegir(g,max(aa,key=lambda x:len(x.uids)))
    h+=route(g,prefs=(),before=lambda q:hd(q,rec,GOB) and q.quien_decide()==r,cap=65)
    at=hd(g,rec,GOB);d.update(ETB_D=at,ocultas_ETB_D=hidden_both(g,tot) and hidden_both(g,oro))
    d["cancela"]=bool(counter and at and actos(g,counter.uid,A.JUGAR_CARTA))
    if d["cancela"]:abrir(g,counter,modo="cancelar")
    pid2=g.state.identidad_copia(rec)
    h+=route(g,prefs=(tot.uid,oro.uid),modes=("cancelar","si","aceptar"),cap=70)
    d.update(totem=tot.zona is Z.MANO,oro=oro.zona is Z.MANO,
             pago_final=pay.zona is Z.CEMENTERIO,rec_mesa=rec.zona.en_juego,
             mismo_UID_uso=g.state.identidad_copia(rec)==pid2,
             hidden_rival=hidden.uid not in proyectar_asiento(g,j).por_uid,pasos_uso=h)
    # Separate actual second weapon, same portador and turn; FAQ forbids
    # second ETB. No assertion on whether payment itself is offerable.
    if k in ("original","copy") and d["totem"] and d["oro"]:
        # No two Armas on one portador: replace the first by explicit fixture
        # movement, preserving recipient identity and its spent ETB.
        old_id=g.state.identidad_copia(rec)
        g.state.mover(w,Z.CEMENTERIO,razon="fixture_arma_sale_entre_usos")
        if w.uid in rec.armas:
            rec.armas.remove(w.uid);g.state._armas_version+=1
        assert g.state.identidad_copia(rec)==old_id
        b=attach(g,j,rec);p2=poner(j,3029,Z.MANO,N)
        t2=poner(j,3074,Z.CASTILLO,N);o2=poner(j,3016,Z.CASTILLO,N)
        x=pay_and_open(g,j,b,p2)
        if x.get("D_pistolas"):route(g,prefs=(t2.uid,o2.uid),cap=65)
        d["no_repite_ETB"]=t2.zona is Z.CASTILLO and o2.zona is Z.CASTILLO
    return d
def rey(j,n,k):
    r=1-j;g=escena(j,oro=6,otro=5)
    original=k=="original"
    rec=poner(j,3064 if original else 3128,Z.LINEA_DEFENSA,N)
    donor=None if original else poner(j,3064,Z.CEMENTERIO,N)
    top=poner(j,3101,Z.CASTILLO,N);p=g.state.jugadores[j]
    p.castillo.remove(top);p.castillo.appendleft(top)
    hidden=poner(r,3064,Z.MANO,N)
    pid=physical(g,rec);d={"c1_receptor":g.db.get(rec.def_id).coste_oro==1}
    if not original and k!="sin_grant":
        d.update(copy(g,j,n,rec,donor))
        d.update(sin_ETB_ganar=top.zona is Z.CASTILLO,identidad_igual_tras_ganar=physical(g,rec)==pid)
    y=poner(j,2084,Z.MANO,L)
    abrir(g,y);h=route(g,prefs=(rec.uid,),before=lambda q:hd(q,y,REY),cap=55)
    d["D_rey"]=hd(g,y,REY);d["top_oculto_D"]=hidden_both(g,top)
    d["receptor_publico_D"]=bool(d["D_rey"] and objetivo_visible(g,[rec])==1)
    if hd(g,y,REY):
        m=resp(g);d["receptor_fijo"]=rec.uid in {x.get("uid") for x in m.objetivos}
    h+=route(g,prefs=(rec.uid,),before=lambda q:hd(q,rec,MOR) and q.quien_decide()==r,cap=65)
    d["ETB_D"]=hd(g,rec,MOR);d["top_oculto_ETB_D"]=hidden_both(g,top)
    h+=route(g,prefs=(),cap=65)
    d.update(roba=top.zona is Z.MANO,rec_mesa=rec.zona.en_juego,rey_mesa=y.zona.en_juego,
             mismo_UID_uso=physical(g,rec)==pid,hidden_rival=hidden.uid not in proyectar_asiento(g,j).por_uid,pasos=h)
    return d
def add(n,j,don,k,kind):
    # Copy-dependent cases are OBS because interpretation concerns what is
    # included in the gained text box, not because the activation is unreal.
    typ="control" if k in ("original","sin_grant") else "OBS"
    if kind=="pistolas":
        e={"receptor_coste":2,"ocultas_antes_D":True,"ocultas_D_pistolas":True}
        if k!="original":
            e.update(copy_A=True,copy_public=True,talisman_dest=True,donor_CEM=True,spare_CEM=True,
                     sin_ETB_ganar=True,identidad_igual_tras_ganar=True)
        if k=="expiry":e.update(identity_changed=True,reentrada_real=True,sin_concesion_E=True,sin_ETB_viejo=True,ETB_D=False,totem=False,oro=False)
        else:
            e.update(oferta=True,pago_oferta=True,D_pistolas=True,pago_D=True,pago_final=True,
                    ETB_D=k!="decline",declino=k=="decline",cancela=k=="cancel",
                    totem=k in ("copy","original"),oro=k in ("copy","original"),
                    ocultas_ETB_D=True,rec_mesa=True,mismo_UID_uso=True,hidden_rival=True)
            if k in ("original","copy"):e["no_repite_ETB"]=True
        f=lambda j=j,n=n,d=don,k=k:pistol(j,n,d,k)
    else:
        e={"c1_receptor":True,"top_oculto_D":True,"top_oculto_ETB_D":True,
           "ETB_D":k!="sin_grant","roba":k!="sin_grant","rec_mesa":True,"rey_mesa":True,
           "mismo_UID_uso":True,"hidden_rival":True}
        if k!="sin_grant":e.update(D_rey=True,receptor_publico_D=True,receptor_fijo=True)
        if k=="copy":e.update(copy_A=True,copy_public=True,talisman_dest=True,donor_CEM=True,spare_CEM=True,
                               sin_ETB_ganar=True,identidad_igual_tras_ganar=True)
        f=lambda j=j,n=n,k=k:rey(j,n,k)
    cases.append(Caso(f"ONY-ETBGAIN-{kind}-{n}-{don}-J{j}-{k}",n,k,SRC,e,f,typ,"copia_ETB_explicito"))
for j in (0,1):
    for n,don in ((3149,3091),(3248,3190)):
        for k in ("original","copy","cancel"):add(n,j,don,k,"pistolas")
        add(n,j,3064,"copy","rey")
    add(3149,j,3091,"decline","pistolas")
    add(3248,j,3190,"expiry","pistolas")
    add(3149,j,3064,"original","rey")
    add(3248,j,3064,"sin_grant","rey")
assert len(cases)==24
class TestAuditoriaOnyriaEspejoETB(unittest.TestCase):
    """Only original controls and exact local donor branches, not a certified
    generic copy mechanism. Catalog partial remains guarded independently in
    test_onyria_cobertura.test_espejo_parcial_ambas_impresiones.
    """
    def test_etb_explicito_cuadro_local_24_subcasos(self):
        self.assertEqual(len(cases),24)
        for c in cases:
            with self.subTest(case=c.identificador,criterio=c.tipo):
                real=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertIn(k,real)
                    self.assertEqual(real[k],v,(c.identificador,k))