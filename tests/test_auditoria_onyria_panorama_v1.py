"""Permanent ONY PANORAMA c14 ordinary-action parity regressions.

42 impression IDs and 68 action indices, independently frozen in this test
from the historical panel, not generated from the implementation manifest.
Only free Vigilia, current actor owns/controls visible printed source.
Neither response coverage nor a ruling on every offered effect is claimed.
All preliminary arrangements and hidden-zone permutations are explicit
fixtures. Real application uses JSONL tickets, never fallback to arbiter.
No external paths, runner, Job, QA matrix, or receipt file.
"""
from __future__ import annotations
import json
import unittest
from collections import defaultdict
from myl.engine import Action, ActionType as A, Zone as Z, TP, CardType
from myl.engine.vista_jugador import proyectar_asiento
from tools.sesion_agente_estricto import SesionEstricta as S
from plantilla_onyria import colocar_onyria as N
from plantilla_cartas import colocar as V
import test_meta_siete_reparaciones as U
from test_auditoria_libertadores_contratos import auto,route,invalida

def escena(j,oro=6,otro=4):
    g=U.setup(j)
    g.modo_ventana_respuesta="siempre"
    U.oro(j,oro);U.oro(1-j,otro)
    for k in (0,1):
        for _ in range(8):U.carta(V,k,65,Z.CASTILLO)
    return g

def poner(j,n,z,p=N):return U.carta(p,j,n,z)
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def rpc(s,o,t,**rest):
    return json.loads(s.jsonl(canon({"v":1,"tipo":t,
        **{k:o[k] for k in ("partida","asiento","revision","decision")},**rest})))
def pend(g):
    return {"tipo":g.elecciones[0].tipo.value} if g.elecciones else {}

def setup(j):
    g=escena(j,oro=4,otro=4)
    for x in (j,1-j):
        a=poner(x,3123,Z.LINEA_DEFENSA)
        poner(x,3018,Z.LINEA_DEFENSA)
        w=poner(x,3012,Z.LINEA_DEFENSA);a.armas.append(w.uid)
        poner(x,3116,Z.LINEA_APOYO)
        poner(x,3306,Z.RESERVA_ORO)
        for n in (3018,3012,3306):poner(x,n,Z.MANO)
        for n in (3123,3029,3012):poner(x,n,Z.CEMENTERIO)
        for n in (3123,3012):poner(x,n,Z.DESTIERRO)
        poner(x,3123,Z.CASTILLO)
    return g

def fuente(g,j,n,z="mesa"):
    assert z=="mesa"
    c=poner(j,n,Z.MANO);t=g.db.get(c.def_id).tipo
    zone={CardType.ALIADO:Z.LINEA_DEFENSA,CardType.ARMA:Z.LINEA_DEFENSA,
          CardType.TOTEM:Z.LINEA_APOYO,CardType.ORO:Z.RESERVA_ORO}[t]
    g.state.mover(c,zone,razon="fixture_panorama_nativo")
    c.turno_entrada_juego=g.state.turno-1;g.registrar_habilidades_de(c)
    if t is CardType.ARMA:
        portador=next(x for x in g.state.jugadores[j].zona(Z.LINEA_DEFENSA)
            if x is not c and g.db.get(x.def_id).tipo is CardType.ALIADO and not x.armas)
        portador.armas.append(c.uid)
    return c

# Frozen exact roots/indices and native mode IDs from PANORAMA c14.
# No runtime reading of the production manifest: it cannot change the oracle.
# Each row: impression, expanded index, null native index, mode, chosen cost length.
_EXPECTED=(
    (3007,0,True,None,0),
    (3021,0,False,"barajar_coste_3",0),
    (3021,1,False,"botar_por_aliados_totems",0),
    (3025,3,False,"oro",1),
    (3033,0,True,None,0),
    (3034,0,False,"ganan",0),
    (3034,1,False,"pierden",0),
    (3037,0,True,None,0),
    (3045,0,False,"en_juego",1),
    (3045,1,False,"cementerio",1),
    (3046,0,False,"desde_mano",0),
    (3046,1,False,"desde_cementerio",0),
    (3048,0,False,"destruir",0),
    (3048,1,False,"jugar_mano",0),
    (3048,2,False,"jugar_cementerio",0),
    (3050,0,True,None,0),
    (3072,0,True,None,0),
    (3076,0,True,None,0),
    (3081,0,True,None,0),
    (3089,0,True,None,0),
    (3114,0,True,None,0),
    (3125,0,False,"cambiar_portador",0),
    (3125,1,False,"subir_arma",0),
    (3125,2,False,"destruir_bestia",0),
    (3125,3,False,"destruir_coste_1",0),
    (3125,4,False,"robar_dos",0),
    (3132,0,True,None,0),
    (3156,0,True,None,0),
    (3160,0,True,None,0),
    (3167,0,True,None,0),
    (3180,0,True,None,0),
    (3186,0,True,None,0),
    (3188,0,True,None,0),
    (3204,0,True,None,0),
    (3205,0,True,None,1),
    (3213,0,True,None,0),
    (3224,0,False,"cambiar_portador",0),
    (3224,1,False,"subir_arma",0),
    (3224,2,False,"destruir_bestia",0),
    (3224,3,False,"destruir_coste_1",0),
    (3224,4,False,"robar_dos",0),
    (3231,0,True,None,0),
    (3255,0,True,None,0),
    (3259,0,True,None,0),
    (3261,0,False,"gana",0),
    (3261,1,False,"pierde",0),
    (3264,0,True,None,0),
    (3297,0,False,"furia",0),
    (3297,1,False,"indestructible",0),
    (3297,2,False,"imbloqueable",0),
    (3305,0,False,"ganan",0),
    (3305,1,False,"pierden",0),
    (3305,2,False,"gana_y_pierde",0),
    (3305,3,False,"barajar_y_robar",1),
    (3315,0,False,"gana",0),
    (3315,1,False,"pierde",0),
    (3348,0,True,None,0),
    (3360,0,False,"botar_4",0),
    (3360,1,False,"descartar_1",0),
    (3366,0,False,"barajar_oponentes_suma_3",0),
    (3366,1,False,"buscar_carta",0),
    (3371,1,False,None,0),
    (3372,1,False,None,0),
    (3375,0,False,"botar",0),
    (3375,1,False,"destruir",0),
    (3375,2,False,"desterrar",0),
    (3377,0,False,"desde_mano",0),
    (3377,1,False,"desde_cementerio",0),
)
rows=defaultdict(list)
for n,i,nullidx,mode,cost_n in _EXPECTED:
    rows[n].append({"indice":i,"indice_nulo":nullidx,"modo":mode,"seleccion_n":cost_n})
assert len(rows)==42 and len(_EXPECTED)==68

def fingerprint(g):
    return (g.state.turno,g.state.tp,g.quien_decide(),
            tuple(tuple((c.uid,c.def_id,c.identidad_copia,c.zona,c.owner,c.controller)
                        for c in p.todas()) for p in g.state.jugadores),
            tuple((p.oro_virtual,p.n_oro_disponible) for p in g.state.jugadores),
            tuple(canon(e.to_dict()) for e in g.log.events),g.rng.getstate(),
            tuple((e.tipo.value,e.jugador,e.clave,tuple(e.candidatos),tuple(e.eleccion_uids))
                  for e in g.elecciones))
def index(a):return 0 if a.objetivo is None else a.objetivo
def native(g,j,c):
    return [a for a in g.acciones_legales(j) if a.uid==c.uid and a.tipo is A.ACTIVAR_HABILIDAD]
def view(g,j,c):
    s=S(g,j);o=s.observar();d=s._decision()
    menu=[(d.opciones[x["id"]],x) for x in o.get("opciones",()) if x["id"] in d.opciones
          and d.opciones[x["id"]].uid==c.uid and d.opciones[x["id"]].tipo is A.ACTIVAR_HABILIDAD]
    return s,o,d,menu
def norm(menu):
    return sorted(canon({k:v for k,v in s.items() if k!="id"}) for a,s in menu)
def relevant(g,j,c):
    idx={row["indice"] for row in rows[int(g.db.get(c.def_id).numero)]}
    return [a for a in native(g,j,c) if index(a) in idx]
def private_permute(g,j,c):
    r=1-j;p=g.state.jugadores[r]
    # Swapping actual cards between hidden zones, preserve UID universe,
    # owner, sizes, own/public state; no game move/event (counterfactual only).
    x=poner(r,3029,Z.MANO,N);y=poner(r,3152,Z.CASTILLO,N)
    vv=proyectar_asiento(g,j)
    assert x.uid not in vv.por_uid and y.uid not in vv.por_uid
    a0=relevant(g,j,c);s0,o0,d0,m0=view(g,j,c);h=fingerprint(g)
    vi=p.mano.index(x);ci=p.castillo.index(y)
    p.mano[vi]=y;p.castillo[ci]=x;x.zona,y.zona=Z.CASTILLO,Z.MANO
    try:
        hh=fingerprint(g);a1=relevant(g,j,c);s1,o1,d1,m1=view(g,j,c)
        pure=hh==fingerprint(g)
        # Same live ticket still validates against authoritative legal list;
        # separately reprojected view, not cache-only comparison.
        same_cache=s0.observar()==o0
        usable=True;count=0
        selected=[(a,t) for a,t in m0 if a in a0]
        # Validate one per manifest index and at least a second distinct
        # payment for each costly index if the fixture has candidates.
        targets=[]
        for i in sorted({index(a) for a,t in selected}):
            opts=[(a,t) for a,t in selected if index(a)==i]
            targets.extend(opts[:2])
        for a,t in targets:
            intent={k:t[k] for k in ("tipo","carta","modo","pago_cartas","ventana") if k in t}
            rr=rpc(s0,o0,"preparar",intencion=intent)
            usable=usable and rr.get("tipo")=="validada_sin_ejecutar" and rr.get("opcion",{}).get("id")==t["id"]
            count+=1
        # Test invalid token from other seat, with otherwise legitimate old ticket.
        cross=True
        if targets:
            rr=rpc(S(g,r),o0,"elegir",id=targets[0][1]["id"])
            cross=rr.get("tipo")=="rechazada"
        pure=pure and hh==fingerprint(g)
        hidden=(x.uid not in d1.vista.por_uid and y.uid not in d1.vista.por_uid)
    finally:
        p.mano[vi]=x;p.castillo[ci]=y;x.zona,y.zona=Z.MANO,Z.CASTILLO
    expected={q["indice"]:q for q in rows[int(g.db.get(c.def_id).numero)]}
    # All specifically observed modes and payments still present, no invented actions.
    assert all((a.objetivo is None)==expected[index(a)]["indice_nulo"]
               and len(a.uids)==expected[index(a)]["seleccion_n"]
               and g._activadas_de(c)[index(a)].get("opcion")==expected[index(a)]["modo"]
               for a in a0),"Cambió la identidad exacta de una rama impresa"
    seen=[a for a,t in m0 if a in a0]
    info=True
    for a,t in m0:
        if a not in a0:continue
        q=expected[index(a)]
        info=info and bool(t.get("descripcion")) and t.get("ventana")=="activar" and t.get("coste_declarado") is not None
        info=info and len(t.get("pago_cartas",()))==len(a.uids)
        info=info and all(u in d0.vista.por_uid for u in a.uids) and t.get("pago_cartas",[])==[d0.vista.por_uid[u] for u in a.uids]
    return {"todos_indices":set(index(a) for a in a0)==set(expected),"paridad":all(a in seen for a in a0),
        "sin_inventar":all(a in native(g,j,c) for a,t in m0),"modos_invariantes":norm(m0)==norm(m1),
        "vista_invariante":o0.get("vista")==o1.get("vista"),"arbitro_invariante":a0==a1,
        "sin_fuga":hidden,"mismo_ticket":same_cache and usable and count>0,"rechazo_otro_asiento":cross,
        "pura":pure and h==fingerprint(g),"descripciones_pago":info,
        "n_modos":len(set(index(a) for a in a0)),"n_acciones":len(a0),"n_proyectadas":len(seen),"n_validaciones":count}

def counter(j,n):
    g=setup(j);c=fuente(g,j,n,"mesa");return private_permute(g,j,c)

# Actual ticket application and stale/foreign payment checks, focused
# independent effect oracles, not a fallback to arbiter on missing projection.
def begin(g,j,c,i,payment=None):
    legal=native(g,j,c)
    chosen=next((a for a in legal if index(a)==i and (payment is None or a.uids==(payment.uid,))),None)
    s,o,d,menu=view(g,j,c)
    h=fingerprint(g)
    cross=True
    if payment is not None:
        bad=poner(1-j,3029,Z.MANO,N)
        # New decision after the synthetic setup addition; wrong-owner payment
        # must be rejected by the arbiter without mutation.
        cross=invalida(g,Action.habilidad(c.uid,i,seleccion=(bad.uid,)))
        s,o,d,menu=view(g,j,c);h=fingerprint(g)
    ticket=next((t for a,t in menu if a==chosen),None)
    if ticket is None:return None,{"ticket":False,"oferta":chosen is not None,"pago_ajeno_puro":cross}
    rr=rpc(S(g,1-j),o,"elegir",id=ticket["id"])
    other=rr.get("tipo")=="rechazada" and h==fingerprint(g)
    rr=rpc(s,o,"elegir",id=ticket["id"])
    ok=rr.get("tipo")=="aplicada"
    if not ok:return None,{"ticket":False,"oferta":True,"pago_ajeno_puro":cross}
    h=fingerprint(g)
    stale=rpc(s,o,"elegir",id=ticket["id"]).get("tipo")=="rechazada" and h==fingerprint(g)
    auto(g)
    return chosen,{"ticket":ok,"oferta":True,"rechazo_ticket_antiguo":stale,"rechazo_ticket_ajeno":other,
        "pago_ajeno_puro":cross}
def force(j,i):
    g=escena(j);c=poner(j,3315,Z.RESERVA_ORO,N);x=poner(j,3018,Z.LINEA_DEFENSA,N)
    v=g.fuerza_efectiva(x)
    a,out=begin(g,j,c,i)
    if not a:return out
    route(g,prefs=(x.uid,),before=lambda q:pend(q).get("tipo")=="respuesta")
    out["blanco_antes_D"]=pend(g).get("tipo")=="respuesta"
    route(g,prefs=(x.uid,))
    out["efecto_exacto"]=g.fuerza_efectiva(x)==v+(2 if i==0 else -2)
    return out
def van(j,pick):
    g=escena(j);c=poner(j,3025,Z.LINEA_DEFENSA,N)
    x=poner(j,3018,Z.MANO,N);y=poner(j,3306,Z.MANO,N);p=(x,y)[pick]
    v=g.state.jugadores[j].oro_virtual
    a,out=begin(g,j,c,3,p)
    if not a:return out
    route(g,before=lambda q:pend(q).get("tipo")=="respuesta")
    out["pago_antes_D"]=p.zona is Z.DESTIERRO and (y if pick==0 else x).zona is Z.MANO and pend(g).get("tipo")=="respuesta"
    out["efecto_posterior"]=g.state.jugadores[j].oro_virtual==v
    route(g)
    out["efecto_exacto"]=g.state.jugadores[j].oro_virtual==v+1
    return out
def cueva(j,i):
    g=escena(j);r=1-j;c=poner(j,3360,Z.LINEA_APOYO,N)
    x=poner(r,3041,Z.MANO,N)
    tiles=len(g.state.jugadores[r].castillo)
    a,out=begin(g,j,c,i)
    if not a:return out
    route(g,before=lambda q:pend(q).get("tipo")=="respuesta")
    out["pago_antes_D"]=c.zona is Z.CEMENTERIO and pend(g).get("tipo")=="respuesta"
    out["efecto_posterior"]=len(g.state.jugadores[r].castillo)==tiles and x.zona is Z.MANO
    route(g,prefs=(x.uid,))
    out["efecto_exacto"]=(len(g.state.jugadores[r].castillo)==tiles-4 and x.zona is Z.MANO) if i==0 else (len(g.state.jugadores[r].castillo)==tiles and x.zona is Z.CEMENTERIO)
    return out
def udjat(j,pick):
    g=escena(j);c=poner(j,3305,Z.RESERVA_ORO,N)
    x=poner(j,3018,Z.MANO,N);y=poner(j,3306,Z.MANO,N);p=(x,y)[pick]
    n=len(g.state.jugadores[j].mano);k=len(g.state.jugadores[j].castillo)
    a,out=begin(g,j,c,3,p)
    if not a:return out
    route(g,before=lambda q:pend(q).get("tipo")=="respuesta")
    out["pago_antes_D"]=p.zona is Z.CASTILLO and (y if pick==0 else x).zona is Z.MANO and pend(g).get("tipo")=="respuesta"
    out["efecto_posterior"]=len(g.state.jugadores[j].mano)==n-1 and len(g.state.jugadores[j].castillo)==k+1
    route(g)
    out["efecto_exacto"]=len(g.state.jugadores[j].mano)==n and len(g.state.jugadores[j].castillo)==k
    return out

class TestAuditoriaOnyriaPanorama(unittest.TestCase):
    def test_catalogo_42_impresiones_68_indices_ambos_asientos(self):
        for n in sorted(rows):
            for j in (0,1):
                with self.subTest(impresion=n,asiento=j):
                    data=counter(j,n)
                    for key in ("todos_indices","paridad","sin_inventar","modos_invariantes",
                                "vista_invariante","arbitro_invariante","sin_fuga","mismo_ticket",
                                "rechazo_otro_asiento","pura","descripciones_pago"):
                        self.assertTrue(data[key],key)
    def _execution(self,n,func,pre):
        for j in (0,1):
            for i in (0,1):
                with self.subTest(impresion=n,asiento=j,rama=i):
                    data=func(j,i)
                    for key in ("ticket","oferta","rechazo_ticket_antiguo","rechazo_ticket_ajeno",
                                "pago_ajeno_puro","efecto_exacto",*pre):
                        self.assertTrue(data.get(key,False),key)
    def test_dulce_canasta_dos_modos_blanco_antes_de_D(self):
        self._execution(3315,force,("blanco_antes_D",))
    def test_van_helsing_oro_dos_pagos_propios_antes_de_D(self):
        self._execution(3025,van,("pago_antes_D","efecto_posterior"))
    def test_cueva_dos_modos_autocoste_antes_de_D(self):
        self._execution(3360,cueva,("pago_antes_D","efecto_posterior"))
    def test_udjat_barajar_dos_pagos_propios_antes_de_D(self):
        self._execution(3305,udjat,("pago_antes_D","efecto_posterior"))

if __name__=="__main__":unittest.main()
