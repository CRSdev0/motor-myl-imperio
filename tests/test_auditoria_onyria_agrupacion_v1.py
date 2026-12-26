"""Portable native DAR 5.A-5.D regressions, to integrate after gates.
Exact ONY six Totem impressions and actual phase entry by turn-boundary
fixture + public API (no fake earlier TP/window). Historic AGRUORD 18,
PAYEv2 and FASEGUARD. No Job, QA matrix, external artifacts or test runner.
Print-text and cross-edition negative controls are independent of token data.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP, GameError
from myl.engine import continuas as C, efectos as EF
from myl.engine.marcos import MarcoJugada
from plantilla_onyria import colocar_onyria as N
from plantilla_libertadores import colocar_libertadores as L
from plantilla_cartas import colocar as V
import test_meta_siete_reparaciones as U
from test_auditoria_libertadores_contratos import auto,route,resp,invalida

def escena(j,oro=6,otro=4):
    g=U.setup(j);g.modo_ventana_respuesta="siempre"
    U.oro(j,oro);U.oro(1-j,otro)
    for p in (0,1):
        for _ in range(8):U.carta(V,p,65,Z.CASTILLO)
    return g

def poner(j,n,z,pl=N):return U.carta(pl,j,n,z)
def actos(g,uid=None,tipo=None):
    return [a for a in g.acciones_legales(g.quien_decide())
            if (uid is None or uid==a.uid) and (tipo is None or a.tipo is tipo)]
def elegir(g,a):
    assert a in actos(g)
    g.aplicar(a);auto(g)
def pend(g):return {"tipo":g.elecciones[0].tipo.value} if g.elecciones else {}

def previous(j,oro=0,otro=0):
    return escena(1-j,oro=otro,otro=oro)
def start(g,j):
    assert g.state.turno_de==1-j and not g.elecciones
    old=g.state.turno
    g._avanzar_turno()
    assert g.state.turno==old+1 and g.state.turno_de==j and g.state.tp is TP.INICIO_DE_TURNO
    g.auto_avanzar()
def in_group(g,j):return g.state.ventana_fase=="agrupacion_propia" and g.quien_decide()==j
def paid(j,n):return [poner(j,3306,Z.ORO_PAGADO,N) for _ in range(n)]
def res(j,n):return [poner(j,3306,Z.RESERVA_ORO,N) for _ in range(n)]
def events(g,k,name):return [e for e in g.log.events[k:] if e.tipo==name]
def count_g(g,k):return len(events(g,k,"agrupar"))
def own_declaration(g,c,j):
    q=actos(g,c.uid,A.JUGAR_CARTA)
    if not in_group(g,j) or not q:return False
    elegir(g,q[0]);return True
def beforeD(g,c,j):
    m=resp(g)
    return isinstance(m,MarcoJugada) and m.uid==c.uid and g.quien_decide()==1-j and not m.en_e
def close_group(g,j):
    assert in_group(g,j)
    a=next(a for a in actos(g) if a.tipo is A.CERRAR_VENTANA_FASE)
    elegir(g,a)
def globo(j,initial_res):
    r=1-j;g=previous(j)
    old_paid=paid(j,2);old_res=res(j,initial_res)
    attack=poner(j,3123,Z.LINEA_ATAQUE,N)
    c=poner(j,3069,Z.MANO,N)
    len_f=poner(j,3116,Z.LINEA_APOYO,N);res(r,2)
    deck=len(g.state.jugadores[r].castillo);k=len(g.log.events)
    start(g,j)
    route(g)
    obs={"ventana":in_group(g,j),"pagados_previos_agrupados":all(x.zona is Z.RESERVA_ORO for x in old_paid),
        "aliado_agrupado":attack.zona is Z.LINEA_DEFENSA,
        "disparo_leng_antes":len(g.state.jugadores[r].castillo)==deck-2,
        "agrupar_antes":count_g(g,k)==1,
        "oferta":in_group(g,j) and bool(actos(g,c.uid,A.JUGAR_CARTA))}
    if not own_declaration(g,c,j):return obs
    route(g,before=lambda gg:beforeD(gg,c,j))
    obs["pago_antes_D"]=beforeD(g,c,j) and len(g.state.jugadores[j].oro_pagado)==1
    route(g)
    obs.update(jugada_destierro=c.zona is Z.DESTIERRO,
        pago_no_reagrupado=len(g.state.jugadores[j].oro_pagado)==1,
        una_agrupacion=count_g(g,k)==1,
        no_duplica_leng=len(g.state.jugadores[r].castillo)==deck-2)
    return obs
def no_recursos(j):
    g=previous(j);c=poner(j,3069,Z.MANO,N);k=len(g.log.events)
    start(g,j);route(g)
    return {"sin_ventana":not in_group(g,j),"agrupa":count_g(g,k)==1,
        "sin_oferta":not actos(g,c.uid,A.JUGAR_CARTA),
        "rechazo_puro":invalida(g,Action.jugar(c.uid)),"mano":c.zona is Z.MANO}
def apnap(j):
    r=1-j;g=previous(j);old=paid(j,1);res(j,1)
    rival_paid=paid(r,1);rival_res=res(r,2)
    a=poner(j,3069,Z.MANO,N);b=poner(r,3115,Z.MANO,N)
    k=len(g.log.events);start(g,j);route(g)
    obs={"primero_activo":in_group(g,j) and bool(actos(g,a.uid,A.JUGAR_CARTA)),
         "ya_agrupo":count_g(g,k)==1 and old[0].zona is Z.RESERVA_ORO}
    if not own_declaration(g,a,j):return obs
    route(g)
    obs["segundo_rival"]=in_group(g,r) and bool(actos(g,b.uid,A.JUGAR_CARTA))
    obs["pago_activo_sigue"]=len(g.state.jugadores[j].oro_pagado)==1
    if not own_declaration(g,b,r):return obs
    route(g)
    obs.update(una_agrupacion=count_g(g,k)==1,pago_final_activo=len(g.state.jugadores[j].oro_pagado)==1,
        rival_pagos_intactos=all(x.zona is Z.ORO_PAGADO for x in rival_paid+rival_res),
        globo_destierro=a.zona is Z.DESTIERRO,pegana_entra=b.zona is Z.LINEA_APOYO)
    return obs
def carcosa(j):
    r=1-j;g=previous(j);res(j,1);c=poner(j,3069,Z.MANO,N)
    src=poner(r,2245,Z.LINEA_APOYO,L)
    k=len(g.log.events);start(g,j)
    # Real trigger's mode and exact target, not a synthetic discard.
    route(g, prefs=(c.uid,),modes=("mano",),cap=100)
    return {"desterrado_por_disparo":c.zona is Z.DESTIERRO,
        "sin_ventana_innecesaria":not in_group(g,j),
        "no_oferta":not actos(g,c.uid,A.JUGAR_CARTA),
        "agrupa_una":count_g(g,k)==1,"rechazo_puro":invalida(g,Action.jugar(c.uid))}
def ngenechen(j):
    r=1-j;g=previous(j);x=res(r,1)[0];b=poner(r,3115,Z.MANO,N)
    n=poner(r,2004,Z.LINEA_DEFENSA,L);prior=paid(r,1)
    k=len(g.log.events);start(g,j);route(g,cap=100)
    p=g.state.jugadores[r]
    obs={"credito_antes_ventana":p.oro_virtual==1,
        "ventana_rival_despues_disparo":in_group(g,r),
        "oferta":in_group(g,r) and bool(actos(g,b.uid,A.JUGAR_CARTA)),
        "agrupa_una":count_g(g,k)==1}
    if not own_declaration(g,b,r):return obs
    route(g)
    obs.update(virtual_consumido=p.oro_virtual==0,fisico_pagado=x.zona is Z.ORO_PAGADO,
        pago_rival_previo_sigue=prior[0].zona is Z.ORO_PAGADO,pegana_entra=b.zona is Z.LINEA_APOYO)
    return obs
def terminal(j,wayra):
    r=1-j;g=previous(j);t=poner(j,262,Z.ORO_PAGADO,V)
    if wayra:poner(r,2097,Z.LINEA_DEFENSA,L)
    c=poner(j,3069,Z.MANO,N);res(j,1)
    k=len(g.log.events);start(g,j);route(g)
    obs={"ventana":in_group(g,j),"terminal_en_reserva_antes":t.zona is Z.RESERVA_ORO,
        "estado_silencio":C.silenciada(g,t),"limite_busqueda":C.limite_busquedas_turno(g,j),
        "mano_protegida":g.prohibicion_mirar(r,j,"mano") is not None,
        "agrupa_una":count_g(g,k)==1}
    if in_group(g,j):
        close_group(g,j);route(g)
    obs["terminal_en_reserva_despues"]=t.zona is Z.RESERVA_ORO
    obs["silencio_persiste"]=C.silenciada(g,t)==wayra
    return obs
def proteccion(j):
    r=1-j;g=escena(j,oro=0,otro=0)
    s=poner(j,3156,Z.LINEA_APOYO,N)
    a=actos(g,s.uid,A.ACTIVAR_HABILIDAD)[0];elegir(g,a);route(g)
    assert s.zona is Z.DESTIERRO and g.state.dano_suprimido(j,"directo")
    # Earlier ordinary activation actually resolved. Advance real turn
    # boundaries without playing a full intermediate duel.
    g._avanzar_turno();assert g.state.turno_de==r
    durante_rival=g.state.dano_suprimido(j,"directo")
    c=poner(j,3069,Z.MANO,N);x=poner(j,3018,Z.MANO,N)
    paid(j,1);k=len(g.log.events)
    start(g,j);route(g)
    obs={"proteccion_durante_rival":durante_rival,
         "previa_expirada":not g.state.dano_suprimido(j,"directo"),
         "ventana":in_group(g,j),"agrupa_una":count_g(g,k)==1}
    if not own_declaration(g,c,j):return obs
    route(g)
    obs["globo_destierro"]=c.zona is Z.DESTIERRO
    deck=len(g.state.jugadores[j].castillo)
    EF.botar(g,r,a="rival",n=2)
    route(g,prefs=(x.uid,))
    obs["prevencion_nueva"]=x.zona is Z.CEMENTERIO and len(g.state.jugadores[j].castillo)==deck
    mano=len(g.state.jugadores[j].mano)
    g._disparar_ventana("fase_final");route(g)
    obs["robo_final_2"]=len(g.state.jugadores[j].mano)==mano+2
    return obs


# Six printed exact roots, actual ordinary action transitions between phases.
PHASES=("agrupacion_propia","vigilia_inicio","batalla_inicio","fase_final_inicio")
PRINTS=(3115,3116,3117,3214,3215,3216)
def get_phase(g,t,j,phase):
    # Previous-turn fixture enters actual INICIO_DE_TURNO and natural grouping.
    assert g.state.turno_de==1-t
    g._avanzar_turno();g.auto_avanzar()
    for _ in range(25):
        if g.elecciones:
            route(g,cap=85)
        if g.state.turno_de!=t or g.state.terminada:return False
        if g.state.ventana_fase==phase and g.quien_decide()==j:return True
        if g.state.ventana_fase is not None:
            choices=actos(g,tipo=A.CERRAR_VENTANA_FASE)
        elif g.state.tp is TP.PONER_ORO:
            choices=actos(g,tipo=A.CERRAR_VENTANA_ORO)
        elif g.state.tp is TP.VIGILIA_LIBRE and phase in ("batalla_inicio","fase_final_inicio"):
            if phase=="batalla_inicio":choices=actos(g,tipo=A.CERRAR_VIGILIA)
            else:choices=actos(g,tipo=A.SALTAR_BATALLA) or actos(g,tipo=A.CERRAR_VIGILIA)
        else:return False
        if len(choices)!=1:return False
        elegir(g,choices[0])
    raise AssertionError("traversal cap")

def actual_phase(j,n,phase,own):
    r=1-j;t=j if own else r
    g=escena(1-t,oro=0,otro=0)
    # Known tax on Totems (both players), and exact printed own reduction.
    b=poner(r,2002,Z.LINEA_DEFENSA,L)
    c=poner(j,n,Z.MANO,N)
    b1=(3 if n in (3115,3214) else 2)-int(not own)
    total=b1+1
    if own:
        funds=paid(j,total);old=[]
    else:
        funds=res(j,total);old=paid(j,1)
    res(r,3)
    if phase=="batalla_inicio":
        # Native ready non-attacking-yet ally, enables actual CERRAR_VIGILIA.
        poner(t,3123,Z.LINEA_DEFENSA,N)
    # A rival phase permission must not widen unrelated hand or CEM cards.
    origen=poner(j,2216,Z.CEMENTERIO,L)
    globo=poner(j,3069,Z.MANO,N)
    conejo=poner(j,3095,Z.MANO,N)
    discard=poner(j,3018,Z.MANO,N)
    k=len(g.log.events)
    reached=get_phase(g,t,j,phase)
    out={"alcanzada":reached}
    if not reached:return out
    out["pago_disponible"]=all(x.zona is Z.RESERVA_ORO for x in funds)
    out["agrupa_una"]=count_g(g,k)==1
    aa=actos(g,c.uid,A.JUGAR_CARTA)
    out["oferta"]=bool(aa)
    if not own:
        out["sin_ampliar_otros"]=not any(a.uid in {globo.uid,conejo.uid,origen.uid,discard.uid}
                     and a.tipo in (A.JUGAR_CARTA,A.ACTIVAR_HABILIDAD) for a in actos(g))
        out["rechazo_origen_rival"]=invalida(g,Action.habilidad(origen.uid,0,seleccion=(discard.uid,)))
        out["rechazo_globo_rival"]=invalida(g,Action.jugar(globo.uid))
    if not aa:return out
    elegir(g,aa[0]);route(g,before=lambda gg:beforeD(gg,c,j),cap=85)
    m=resp(g)
    out["D_pago_exacto"]=beforeD(g,c,j) and m.coste_b1==b1 and m.coste_pagado==total and all(x.zona is Z.ORO_PAGADO for x in funds)
    if phase=="fase_final_inicio":
        # Stop at completed Paso E, before auto advances past final phase.
        # Each response is a public legal action; no synthetic turn/phase edit.
        turno_resolucion=g.state.turno
        for _ in range(95):
            if not g.elecciones:break
            assert g.elecciones[0].tipo.value=="respuesta", pend(g)
            paso=Action.no_responder()
            assert paso in actos(g)
            g.aplicar(paso)
        else:raise AssertionError("drenaje fase final")
        assert g.state.turno==turno_resolucion and not g.elecciones
    else:
        route(g,cap=95)
    out.update(entra=c.zona is Z.LINEA_APOYO,agrupa_una_final=count_g(g,k)==1,
        pago_conservado=all(x.zona is Z.ORO_PAGADO for x in funds+old))
    return out

class TestAuditoriaOnyriaAgrupacion(unittest.TestCase):
    def check(self,out,*keys):
        for key in keys:self.assertTrue(out.get(key,False),key)

    def test_globo_recursos_agrupados_y_disparo_antes(self):
        for j in (0,1):
            for rr in (0,1):
                with self.subTest(j=j,reserva=rr):
                    self.check(globo(j,rr),"ventana","pagados_previos_agrupados","aliado_agrupado","disparo_leng_antes",
                        "agrupar_antes","oferta","pago_antes_D","jugada_destierro","pago_no_reagrupado","una_agrupacion","no_duplica_leng")
    def test_sin_recursos_no_abre_ventana(self):
        for j in (0,1):
            with self.subTest(j=j):self.check(no_recursos(j),"sin_ventana","agrupa","sin_oferta","rechazo_puro","mano")
    def test_apnap_agrupado_y_pago_de_ambos_no_reagrupado(self):
        for j in (0,1):
            with self.subTest(j=j):self.check(apnap(j),"primero_activo","ya_agrupo","segundo_rival","pago_activo_sigue",
                "una_agrupacion","pago_final_activo","rival_pagos_intactos","globo_destierro","pegana_entra")
    def test_carcosa_quita_jugada_antes_de_abrir_ventana(self):
        for j in (0,1):
            with self.subTest(j=j):self.check(carcosa(j),"desterrado_por_disparo","sin_ventana_innecesaria","no_oferta","agrupa_una","rechazo_puro")
    def test_ngenechen_habilita_jugada_rival_tras_disparo(self):
        for j in (0,1):
            with self.subTest(j=j):self.check(ngenechen(j),"credito_antes_ventana","ventana_rival_despues_disparo","oferta","agrupa_una",
                "virtual_consumido","fisico_pagado","pago_rival_previo_sigue","pegana_entra")
    def test_terminal_agrupado_y_wayra_silencio_real(self):
        for j in (0,1):
            for w in (False,True):
                with self.subTest(j=j,wayra=w):
                    out=terminal(j,w)
                    self.check(out,"ventana","terminal_en_reserva_antes","agrupa_una","terminal_en_reserva_despues","silencio_persiste")
                    self.assertEqual(out["estado_silencio"],w)
                    self.assertEqual(out["limite_busqueda"],None if w else 2)
                    self.assertEqual(out["mano_protegida"],not w)
    def test_proteccion_previa_expira_globo_nuevo_dura_y_roba(self):
        for j in (0,1):
            with self.subTest(j=j):self.check(proteccion(j),"proteccion_durante_rival","previa_expirada","ventana","agrupa_una",
                "globo_destierro","prevencion_nueva","robo_final_2")
    def test_seis_totems_cuatro_fases_rival_transiciones_publicas(self):
        for j in (0,1):
            for n in PRINTS:
                for phase in PHASES:
                    with self.subTest(j=j,impresion=n,fase=phase):
                        self.check(actual_phase(j,n,phase,False),"alcanzada","pago_disponible","agrupa_una","oferta",
                            "sin_ampliar_otros","rechazo_origen_rival","rechazo_globo_rival","D_pago_exacto","entra","agrupa_una_final","pago_conservado")
    def test_seis_totems_agrupacion_propia_precio_sin_reduccion(self):
        for j in (0,1):
            for n in PRINTS:
                with self.subTest(j=j,impresion=n):
                    self.check(actual_phase(j,n,"agrupacion_propia",True),"alcanzada","pago_disponible","agrupa_una","oferta",
                        "D_pago_exacto","entra","agrupa_una_final","pago_conservado")

if __name__=="__main__":unittest.main()
