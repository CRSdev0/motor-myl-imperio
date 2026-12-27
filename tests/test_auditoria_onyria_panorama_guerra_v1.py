"""Portable ONY PANORAMA ordinary War with priority.
Requires companion native test_auditoria_onyria_panorama_v1.py and its
independent frozen 42/68 manifest oracle (not the implementation file).
Case distribution: 168 both seats/attacker-defender timing/privacy fixture;
16 actual legal attack/no-block/priority transfer, tickets and effects;
8 actual incompatible/compatible virtual credit vs physical tax payments.
No external paths, jobs, receipts, generated product manifest import.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP, CardType
from myl.engine.marcos import MarcoHabilidad
from tools.sesion_agente_estricto import SesionEstricta as S
from plantilla_onyria import colocar_onyria as N
from plantilla_dracula import colocar_dracula as D
from test_auditoria_onyria_panorama_v1 import (
    setup,fuente,rows,native,view,norm,index,fingerprint,begin,
    escena,poner,rpc,pend,auto,route,invalida,
)
from test_auditoria_onyria_dhampir_eistibus_v1 import resp

def actos(g,uid=None,tipo=None):
    return [a for a in g.acciones_legales(g.quien_decide()) if (uid is None or a.uid==uid) and (tipo is None or a.tipo is tipo)]
def elegir(g,a):
    assert a in actos(g)
    g.aplicar(a);auto(g)

VIGILIA_ONLY={3048:{0,1,2},3264:{0},3377:{0,1}}
TURNO_ONLY={3021:{0,1},3045:{0,1},3046:{0,1},3204:{0},3205:{0}}

def set_war(g,j,defender):
    t=1-j if defender else j
    att=poner(t,3123,Z.LINEA_ATAQUE,N)
    # Only phase/priority/attacker layout is fixture; arbiter consulted normally.
    st=g.state
    st.turno_de=st.activo=t;st.inactivo=1-t;st.prioridad=j
    st.tp=TP.GUERRA_TALISMANES;st.guerra_terminada=False
    st.pases_consecutivos=0 if defender else 1;st.ventana_fase=None;st.ventana_fase_jugador=None
    g.atacantes=[att.uid]
    return g.quien_decide()==j and st.quien_tiene_prioridad()==j and (st.turno_de!=j)==defender

def expected_indices(n,defender):
    all_idx={q["indice"] for q in rows[n]}
    forbidden=VIGILIA_ONLY.get(n,set())|(TURNO_ONLY.get(n,set()) if defender else set())
    return all_idx-forbidden,forbidden

def relevant(g,j,c,idx):
    return [a for a in native(g,j,c) if index(a) in idx]

def counter(j,n,defender):
    g=setup(j);c=fuente(g,j,n,"mesa")
    permitted,forbidden=expected_indices(n,defender)
    all_idx=permitted|forbidden
    # Capture exact actions in free Vigilia before phase transition, including
    # any explicit (own) cost. Those forbidden in War must now reject purely.
    vigil=relevant(g,j,c,all_idx)
    phase=set_war(g,j,defender)
    r=1-j;p=g.state.jugadores[r]
    x=poner(r,3029,Z.MANO,N);y=poner(r,3152,Z.CASTILLO,N)
    a0=relevant(g,j,c,all_idx);s0,o0,d0,m0=view(g,j,c)
    seen=[a for a,t in m0 if a in a0]
    bad=[a for a in vigil if index(a) in forbidden]
    timing_pure=all(invalida(g,a) for a in bad)
    h=fingerprint(g)
    assert x.uid not in d0.vista.por_uid and y.uid not in d0.vista.por_uid
    mi=p.mano.index(x);ci=p.castillo.index(y)
    p.mano[mi]=y;p.castillo[ci]=x;x.zona,y.zona=Z.CASTILLO,Z.MANO
    try:
        hh=fingerprint(g)
        a1=relevant(g,j,c,all_idx);s1,o1,d1,m1=view(g,j,c)
        same=s0.observar()==o0
        valid=True;cross=True;nv=0
        for i in sorted(permitted):
            options=[(a,t) for a,t in m0 if a in a0 and index(a)==i]
            for a,t in options[:2]:
                req={k:t[k] for k in ("tipo","carta","modo","pago_cartas","ventana") if k in t}
                rr=rpc(s0,o0,"preparar",intencion=req)
                valid=valid and rr.get("tipo")=="validada_sin_ejecutar" and rr.get("opcion",{}).get("id")==t["id"]
                cross=cross and rpc(S(g,r),o0,"elegir",id=t["id"]).get("tipo")=="rechazada"
                nv+=1
        pure=hh==fingerprint(g)
        privacy=x.uid not in d1.vista.por_uid and y.uid not in d1.vista.por_uid
    finally:
        p.mano[mi]=x;p.castillo[ci]=y;x.zona,y.zona=Z.MANO,Z.CASTILLO
    exact=True
    for a,t in m0:
        if a not in a0:continue
        exact=exact and t.get("ventana")=="activar" and bool(t.get("descripcion")) and t.get("coste_declarado") is not None
        exact=exact and all(u in d0.vista.por_uid for u in a.uids)
        exact=exact and t.get("pago_cartas",[])==[d0.vista.por_uid[u] for u in a.uids]
    native_all=native(g,j,c)
    missing=sorted({index(a) for a in a0 if a not in seen})
    # Receipt only index sets, cardinalities and boolean checks.
    return {"fase_prioridad":phase,"indices_arbitro":sorted(set(index(a) for a in a0)),
        "indices_esperados":sorted(permitted),"indices_faltantes":missing,
        "paridad":not missing,"regla_timing":set(index(a) for a in a0)==permitted,
        "rechazo_timing_puro":timing_pure and {index(a) for a in bad}==forbidden,
        "sin_inventar":all(a in native_all for a,t in m0),
        "sin_prioridad":not g.acciones_legales(r) and S(g,r).observar().get("tipo")=="espera",
        "modos_invariantes":norm(m0)==norm(m1),"vista_invariante":o0.get("vista")==o1.get("vista"),
        "arbitro_invariante":a0==a1,"sin_fuga":privacy,"mismo_ticket":same and valid and (nv>0 if permitted else nv==0),
        "rechazo_otro_asiento":cross,"pura":pure and h==fingerprint(g),"descripciones_pago":exact,
        "n_acciones":len(a0),"n_proyectadas":len(seen),"n_validaciones":nv}

def actual_war(j,defender):
    t=1-j if defender else j
    g=escena(t)
    att=poner(t,3123,Z.LINEA_DEFENSA,N)
    # Enter the public combat decision at its precise point, then take actual
    # legal attack and no-block actions and priority pass (if attacker).
    g.state.tp=TP.DECLARAR_ATAQUE
    a=Action.atacar((att.uid,))
    assert a in g.acciones_legales(t)
    g.aplicar(a);auto(g);route(g)
    assert g.state.tp is TP.DECLARAR_BLOQUEO and g.quien_decide()==1-t
    a=Action.bloquear(())
    assert a in g.acciones_legales(1-t)
    g.aplicar(a);auto(g);route(g)
    assert g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==1-t
    if not defender:
        passes=[a for a in g.acciones_legales(1-t) if a.tipo is A.PASAR_PRIORIDAD]
        assert len(passes)==1
        g.aplicar(passes[0]);auto(g)
    assert g.quien_decide()==j and g.state.tp is TP.GUERRA_TALISMANES and g.state.turno_de==t and att.zona is Z.LINEA_ATAQUE
    return g,att

def dready(g):
    return pend(g).get("tipo")=="respuesta"

def execute(j,n,defender):
    g,att=actual_war(j,defender);r=1-j;pick=int(defender)
    if n==3315:
        c=poner(j,n,Z.RESERVA_ORO,N);x=poner(j,3018,Z.LINEA_DEFENSA,N)
        v=g.fuerza_efectiva(x);a,out=begin(g,j,c,pick)
        if not a:return out
        route(g,prefs=(x.uid,),before=dready)
        out["blanco_antes_D"]=dready(g)
        route(g,prefs=(x.uid,))
        out["efecto_exacto"]=g.fuerza_efectiva(x)==v+(2 if not defender else -2)
    elif n==3025:
        c=poner(j,n,Z.LINEA_DEFENSA,N);x=poner(j,3018,Z.MANO,N);y=poner(j,3306,Z.MANO,N);p=(x,y)[pick]
        v=g.state.jugadores[j].oro_virtual;a,out=begin(g,j,c,3,p)
        if not a:return out
        route(g,before=dready)
        out["pago_antes_D"]=p.zona is Z.DESTIERRO and (y if not defender else x).zona is Z.MANO and dready(g)
        out["efecto_posterior"]=g.state.jugadores[j].oro_virtual==v
        route(g)
        out["efecto_exacto"]=g.state.jugadores[j].oro_virtual==v+1
    elif n==3360:
        c=poner(j,n,Z.LINEA_APOYO,N);x=poner(r,3041,Z.MANO,N)
        v=len(g.state.jugadores[r].castillo);a,out=begin(g,j,c,pick)
        if not a:return out
        route(g,before=dready)
        out["pago_antes_D"]=c.zona is Z.CEMENTERIO and dready(g)
        out["efecto_posterior"]=len(g.state.jugadores[r].castillo)==v and x.zona is Z.MANO
        route(g,prefs=(x.uid,))
        out["efecto_exacto"]=(len(g.state.jugadores[r].castillo)==v-4 and x.zona is Z.MANO) if not defender else (len(g.state.jugadores[r].castillo)==v and x.zona is Z.CEMENTERIO)
    elif n==3305:
        c=poner(j,n,Z.RESERVA_ORO,N);x=poner(j,3018,Z.MANO,N);y=poner(j,3306,Z.MANO,N);p=(x,y)[pick]
        v=len(g.state.jugadores[j].mano);k=len(g.state.jugadores[j].castillo)
        a,out=begin(g,j,c,3,p)
        if not a:return out
        route(g,before=dready)
        out["pago_antes_D"]=p.zona is Z.CASTILLO and (y if not defender else x).zona is Z.MANO and dready(g)
        out["efecto_posterior"]=len(g.state.jugadores[j].mano)==v-1 and len(g.state.jugadores[j].castillo)==k+1
        route(g)
        out["efecto_exacto"]=len(g.state.jugadores[j].mano)==v and len(g.state.jugadores[j].castillo)==k
    else:raise AssertionError("foco no reconocido")
    out["guerra_real"]=att.zona is Z.LINEA_ATAQUE and g.state.tp is TP.GUERRA_TALISMANES
    return out


def real_combat(g,j):
    x=poner(j,3123,Z.LINEA_DEFENSA,N)
    g.state.tp=TP.DECLARAR_ATAQUE
    a=Action.atacar((x.uid,));assert a in g.acciones_legales(j)
    g.aplicar(a);auto(g);route(g)
    assert g.state.tp is TP.DECLARAR_BLOQUEO and g.quien_decide()==1-j
    a=Action.bloquear(());assert a in g.acciones_legales(1-j)
    g.aplicar(a);auto(g);route(g)
    assert g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==1-j
    a=next(a for a in g.acciones_legales(1-j) if a.tipo is A.PASAR_PRIORIDAD)
    g.aplicar(a);auto(g)
    assert g.state.tp is TP.GUERRA_TALISMANES and g.quien_decide()==j and g.state.turno_de==j
def exact_action(g,c,i,p=None):
    return next((a for a in actos(g,c.uid,A.ACTIVAR_HABILIDAD)
        if (0 if a.objetivo is None else a.objetivo)==i and (p is None or a.uids==(p.uid,))),None)
def focus(j,war,compatible):
    r=1-j;g=escena(j,oro=0,otro=0)
    src=poner(j,3045,Z.LINEA_DEFENSA,N)
    target=poner(r,3018,Z.LINEA_DEFENSA,N)
    cost=poner(j,3012,Z.MANO,N);other=poner(j,3012,Z.CEMENTERIO,N)
    if compatible:
        gen=poner(j,1042,Z.MANO,D)
        price=g.coste_efectivo(gen,jugador=j)
        for _ in range(price+1):poner(j,3306,Z.RESERVA_ORO,N)
        a=next(a for a in actos(g,gen.uid,A.JUGAR_CARTA) if not a.sin_coste)
        elegir(g,a);route(g)
        assert gen.zona.en_juego
    else:
        gen=poner(j,3005,Z.LINEA_DEFENSA,N)
        poner(j,3306,Z.RESERVA_ORO,N)
        a=exact_action(g,gen,0);assert a
        elegir(g,a);route(g)
    # Fixture: continuous tax enters the test board after real credit generation.
    fee=poner(r,3034,Z.LINEA_APOYO,N)
    p=g.state.jugadores[j];q=g.state.jugadores[r]
    assert p.oro_virtual==1 and len(p.creditos_oro_virtual)==1 and len(p.reserva_oro)==1
    lote=p.creditos_oro_virtual[0]
    charge=lote.restriccion.compatible("Aliados",accion="activar")
    assert charge==compatible
    if war:real_combat(g,j)
    assert g.quien_decide()==j
    fisico=p.reserva_oro[0];old_other=q.oro_virtual
    tasa=g.coste_tasa_habilidad(src,j)
    aa=[a for a in actos(g,src.uid,A.ACTIVAR_HABILIDAD) if a.objetivo==0]
    a=exact_action(g,src,0,cost)
    s=S(g,j);o=s.observar();d=s._decision()
    menu=[(d.opciones[t["id"]],t) for t in o.get("opciones",()) if t["id"] in d.opciones and d.opciones[t["id"]] in aa]
    data={"tasa":tasa,"credito_compatible":charge,"oferta":a is not None,
          "alternativas_coste_real":set(a.uids for a in aa)=={(cost.uid,),(other.uid,)},
          "paridad":all(a in [b for b,t in menu] for a in aa),
          "n_a_oro_virtual_explicito":sum(a.seleccion_oro_virtual is not None for a in aa),
          "n_a_oro_virtual_unidades":sum(sum(v for k,v in (a.seleccion_oro_virtual or ())) for a in aa),
          "n_acciones":len(aa),"n_proyectadas":len(menu)}
    if a is None:return data
    row=next((t for b,t in menu if b==a),None)
    data["pago_descrito"]=bool(row and row.get("coste_declarado",{}).get("accion")=="mostrar"
       and row.get("coste_declarado",{}).get("oro_declarado")==0
       and row.get("pago_cartas")==[d.vista.por_uid[cost.uid]])
    data["recargo_visible_explicito"]=bool(row and (row.get("recargo_visible_estimado")==1
          or row.get("oro_fisico_requerido")==1
          or row.get("importe_final")==1))
    if row is not None:
        rece=rpc(s,o,"elegir",id=row["id"])
        data["ticket"]=rece.get("tipo")=="aplicada"
        if not data["ticket"]:return data
        auto(g)
    else:
        # Deliberately independent arbiter application in an observed UI gap;
        # never count as successful ticket.
        data["ticket"]=False
        g.aplicar(a);auto(g)
    route(g,prefs=(target.uid,),before=lambda x:pend(x).get("tipo")=="respuesta")
    m=resp(g)
    data.update(D=isinstance(m,MarcoHabilidad) and m.fuente==src.uid and not m.en_e,
        virtual_consumido=1-p.oro_virtual,oro_fisico_pago=fisico.zona is Z.ORO_PAGADO,
        coste_mostrar_sigue=cost.zona is Z.MANO and other.zona is Z.CEMENTERIO,
        credito_rival_intacto=q.oro_virtual==old_other,
        blanco_antes_control=target.controller==r)
    route(g,prefs=(target.uid,))
    data["efecto_exacto"]=target.controller==j and g.state.tipo_efectivo(target) is CardType.ALIADO
    return data

class TestAuditoriaOnyriaPanoramaGuerra(unittest.TestCase):
    def verify(self,out,*keys):
        for key in keys:self.assertTrue(out.get(key,False),key)
    def test_42_impresiones_con_prioridad_y_restricciones_en_guerra(self):
        for n in sorted(rows):
            for j in (0,1):
                for defender in (False,True):
                    with self.subTest(impresion=n,asiento=j,defensor=defender):
                        self.verify(counter(j,n,defender),"fase_prioridad","paridad","regla_timing","rechazo_timing_puro",
                           "sin_inventar","sin_prioridad","modos_invariantes","vista_invariante","arbitro_invariante","sin_fuga",
                           "mismo_ticket","rechazo_otro_asiento","pura","descripciones_pago")
    def test_aplicaciones_reales_de_ambas_prioridades_y_stale(self):
        for n in (3315,3025,3360,3305):
            for j in (0,1):
                for defender in (False,True):
                    with self.subTest(impresion=n,asiento=j,defensor=defender):
                        out=execute(j,n,defender)
                        self.verify(out,"oferta","ticket","rechazo_ticket_antiguo","rechazo_ticket_ajeno",
                            "pago_ajeno_puro","efecto_exacto","guerra_real")
                        if n==3315:self.verify(out,"blanco_antes_D")
                        else:self.verify(out,"pago_antes_D","efecto_posterior")
    def test_otto_mostrar_con_tasa_credito_restringido_o_fisico(self):
        for j in (0,1):
            for war in (False,True):
                for compatible in (False,True):
                    with self.subTest(asiento=j,guerra=war,compatible=compatible):
                        out=focus(j,war,compatible)
                        self.verify(out,"oferta","alternativas_coste_real","paridad","pago_descrito","ticket","D",
                            "coste_mostrar_sigue","credito_rival_intacto","blanco_antes_control","efecto_exacto")
                        self.assertEqual(out["tasa"],1)
                        self.assertEqual(out["credito_compatible"],compatible)
                        self.assertEqual(out["virtual_consumido"],int(compatible))
                        self.assertEqual(out["oro_fisico_pago"],not compatible)
                        # Do not freeze the native representation of a credit
                        # allocation: it may be deferred to B. The exact legal
                        # Action parity and real resource consumption above are
                        # the contract, not the presence of a transport field.

if __name__=="__main__":unittest.main()

