"""Portable Ballesta #3178 strict-agent search regression, ORP04.
Derived from the explicit F01UI cases; no audit directory or Job imports.
Both seats and both authorized Castillo choices. Terminal counts are
synthetic setup; no manipulation of state during actual game resolution.
The one order permutation is a restored observation-only counterfactual.
"""
import unittest
from myl.engine import Action,ActionType as A,GameError,Zone as Z,TP,CardType
from myl.engine.marcos import MarcoHabilidad,MarcoJugada
from myl.engine.vista_jugador import proyectar_asiento
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
import test_auditoria_onyria_orp_v1 as H
N,TT=H.N,H.TT
escena,poner,actos,pend,resp=H.escena,H.poner,H.actos,H.pend,H.resp
def sig(g):
    return E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events),g._criterio_secuencia_accion
def sig_ext(g):
    # Contents compared in memory only; exported delta names reveal no UIDs.
    p=tuple((i,z.value,tuple((c.uid,c.def_id,c.owner,c.controller,repr(c.conversion)) for c in pl.zona(z)))
            for i,pl in enumerate(g.state.jugadores) for z in Z)
    q=tuple((e.tipo.value,e.clave,e.jugador,tuple(e.candidatos),tuple(e.eleccion_uids),
             tuple(e.opciones),e.minimo,e.maximo) for e in g.elecciones)
    return dict(log_hash=E.huella(g),rng=g.rng.getstate(),zonas=E._contar_estado(g),
                log_len=len(g.log.events),ordinal=g._criterio_secuencia_accion,
                cartas_orden_copia=p,seleccion=q,tp=g.state.tp.name,
                actor=g.quien_decide(),turno=g.state.turno)
def reject(g,a):
    before=sig_ext(g)
    assert a not in actos(g), "raw ilegal ofrecida por arbitro"
    assert before==sig_ext(g), "consulta impura"
    try:g.aplicar(a)
    except (GameError,ValueError):
        assert before==sig_ext(g),"rechazo altera estado/ordinal"
        return True
    raise AssertionError("raw fuera de Castillo autorizada indebidamente")
def view_actions(g):
    s=S(g,g.quien_decide());h=sig(g);o=s.observar();d=s._decision()
    return s,o,d,{d.opciones[x["id"]]:x["id"] for x in o.get("opciones",[]) if x.get("id") in d.opciones},sig(g)==h
def visible(g,aa):
    _,_,_,ops,pure=view_actions(g)
    return pure and all(a in ops for a in aa)
def use(g,a,trace,critical=False):
    assert a in actos(g),("accion no enumerada",a.tipo.name,pend(g))
    s,o,d,ops,pure=view_actions(g)
    q=dict(actor=g.quien_decide(),tipo=a.tipo.name,etapa=pend(g).get("tipo"),
           clave=pend(g).get("clave"),foco=critical,ticket=a in ops,consulta_pura=pure,
           cantidad=len(a.uids))
    # Only mode labels explicitly chosen by a test; no private candidate lists.
    if a.tipo is A.ELEGIR_OPCION and critical:q["modo"]=a.eleccion
    if a in ops:
        r=E._rpc(s,o,"elegir",id=ops[a]);q["respuesta"]=r.get("tipo")
        if r.get("tipo")!="aplicada":
            q["ticket"]=False
            assert a in actos(g),("ticket fallo y estado cambiado",pend(g))
            g.aplicar(a);q["via"]="arbitro_tras_fallo_ticket"
        else:q["via"]="jsonl"
    else:
        g.aplicar(a);q["via"]="arbitro_sin_ticket"
    trace.append(q);E._auto(g)
    return q["ticket"] and pure

def cardplay(g,c,tr,*,mode=None,obj=None,critical=False):
    aa=actos(g,c.uid,A.JUGAR_CARTA)
    if mode is not None:aa=[a for a in aa if getattr(a,"modo_talisman",None)==mode]
    if obj is not None:
        match=[a for a in aa if a.objetivo==obj.uid]
        if match:aa=match
    assert aa,("setup no se juega",g.db.get(c.def_id).numero,pend(g))
    a=next((a for a in aa if not a.sin_coste),aa[0])
    use(g,a,tr,critical)
def nextstep(g,tr,prefs=(),modes=(),critical=False):
    e=g.elecciones[0];aa=actos(g);kind=e.tipo.value
    if kind=="respuesta":a=Action.no_responder()
    elif kind=="orden":a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
    elif kind=="opcion":
        opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION];assert opts,pend(g)
        a=next((x for k in modes for x in opts if x.eleccion==k),opts[0])
        critical=critical or a.eleccion in modes
    elif kind=="cartas":
        opts=[x for x in aa if x.tipo is A.ELEGIR_CARTAS];assert opts,pend(g)
        if e.parametro in ("declaracion_disparadores","declaracion_salida"):
            a=max(opts,key=lambda z:len(z.uids))
        else:
            rank={uid:i for i,uid in enumerate(prefs)}
            # Respect cumulative selections: exact when possible, no forced substitute.
            a=max(opts,key=lambda z:(sum(u in rank for u in z.uids),-sum(rank.get(u,100) for u in z.uids),-len(z.uids)))
            critical=critical or bool(set(a.uids)&set(prefs)) and not e.privada
    else:raise AssertionError(("selector no cubierto",pend(g)))
    # Ballesta's exact selection in E is authorized private information; this
    # focal path MUST have tickets, unlike unrelated compacted selectors.
    m=g.en_curso[-1] if g.en_curso else None
    if (isinstance(m,MarcoHabilidad) and m.clave=="dano_combate:ballesta_abismal_modal"
            and (e.clave.startswith("buscar_origen:") or e.clave.startswith("buscar:"))):
        c=g._buscar_instancia(m.fuente)
        if c is not None and str(g.db.get(c.def_id).numero)=="3178":critical=True
    use(g,a,tr,critical)

def route(g,tr,prefs=(),modes=(),before=None,limit=90):
    for _ in range(limit):
        if before and before(g):return True
        if not g.elecciones:return False
        nextstep(g,tr,prefs,modes)
    raise AssertionError(("limite continuaciones",pend(g)))
def finish(g,tr,prefs=(),modes=()):route(g,tr,prefs,modes)
def wait(g,tr,src,actor,prefs=(),modes=(),clase="habilidad"):
    return route(g,tr,prefs,modes,before=lambda q:dwin(q,src,actor,clase))
def ui_ok(tr):
    focused=[x for x in tr if x["foco"]]
    return bool(focused) and all(x["ticket"] and x["consulta_pura"] for x in focused)
def complete(g,tr,out):
    out.update(ui_foco=ui_ok(tr),pasos=len(tr),tickets_foco=sum(x["foco"] for x in tr),
               sin_ticket_foco=sum(x["foco"] and not x["ticket"] for x in tr),trace=tr)
    return out

def _ballesta_ui_setup(j,tipo):
    r=1-j;g=escena(j,oro=6,otro=5);tr=[]
    h=poner(j,3021,Z.LINEA_DEFENSA,N);w=poner(j,3178,Z.MANO,N)
    # Both castles contain distinct printed identities, not merely identical Oros.
    own=[poner(j,n,Z.CASTILLO,N) for n in (3012,3101,3306,3052,3074,3128)]
    opp=[poner(r,n,Z.CASTILLO,N) for n in (3007,3018,3012,3101,3306,3074)]
    # Unrelated private identities, excluded from this specific search.
    mano=poner(r,3330,Z.MANO,N)
    if tipo.startswith("cupo"):
        poner(r,4096,Z.RESERVA_ORO,TT)
        cap=int(tipo[-1])
        g.registrar_busqueda(j,2-cap) # setup: public prior-turn-count fixture
    cardplay(g,w,tr,obj=h);finish(g,tr,prefs=(h.uid,))
    assert w.uid in h.armas
    for _ in range(60):
        if not g.elecciones and g.state.tp is TP.DECLARAR_ATAQUE:break
        if g.elecciones:nextstep(g,tr);continue
        a=next((a for a in actos(g) if a.tipo in (A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO,A.OMITIR_BATALLA)),None)
        if a:use(g,a,tr);continue
        E._auto(g)
    else:raise AssertionError("no llega ataque")
    a=next((a for a in actos(g,tipo=A.DECLARAR_ATAQUE) if a.uids==(h.uid,)),None);assert a
    turn=g.state.turno;cuota_ataque=g.busquedas_de_jugador(j);mark=len(g.log.events);use(g,a,tr)
    modos_control=("si","aceptar","buscar_castillo")
    modes=modos_control
    for _ in range(115):
        e=g.elecciones[0] if g.elecciones else None
        if e and e.clave==f"buscar_origen:{j}":break
        if e and e.clave.startswith("habilidad_modo:") and "buscar_castillo" not in e.opciones and tipo=="cupo0":
            # No forced substitute: leave the unavailable search recorded.
            break
        if e:nextstep(g,tr,(),modes);continue
        if g.state.terminada or g.state.turno!=turn or g.state.tp is TP.FASE_FINAL_LIBRE:break
        aa=actos(g);a=next((a for a in aa if a.tipo is A.DECLARAR_BLOQUEO and not a.pares),None)
        if a is None:a=next((a for a in aa if a.tipo in (A.PASAR_PRIORIDAD,A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO)),None)
        if a:use(g,a,tr);continue
        E._auto(g)
    return g,w,tr,own,opp,mano,mark,turn,cuota_ataque

def _jsonl_invalid(g,s,o,ticket):
    before=sig_ext(g)
    rec=E._rpc(s,o,"elegir",id=ticket)
    return rec.get("tipo")=="rechazada" and before==sig_ext(g)

def _ficha_key(g,uid):
    c=g._buscar_instancia(uid);f=g.db.get(c.def_id)
    return (f.nombre,str(f.numero),g.db.ediciones.get(f.edicion_id,{}).get("slug"))

def _menu_busqueda_exacta(g,j):
    s,o,d,ops,pure=view_actions(g)
    e=g.elecciones[0];native=actos(g,tipo=A.ELEGIR_CARTAS)
    data=o.get("eleccion") or {};rows=data.get("candidatas") or []
    refs={x.get("ref"):x for x in rows}
    # Compare identities to the legal native action set, not the deck order.
    expected=set(e.eleccion_uids)
    for a in native:expected.update(a.uids)
    expected_keys=sorted(_ficha_key(g,uid) for uid in expected)
    actual_keys=sorted((x["nombre"],str(x["numero"]),x.get("edicion")) for x in rows) if rows else []
    mapping=True
    for row in o.get("opciones",[]):
        if row.get("id") not in d.opciones:continue
        a=d.opciones[row["id"]]
        ids=row.get("cartas") or []
        if a.tipo is not A.ELEGIR_CARTAS or any(ref not in refs for ref in ids):
            mapping=False;continue
        k1=sorted(_ficha_key(g,uid) for uid in a.uids)
        k2=sorted((refs[z]["nombre"],str(refs[z]["numero"]),refs[z].get("edicion")) for z in ids)
        mapping=mapping and k1==k2
    return s,o,d,ops,dict(pura=pure,paridad=set(ops)==set(native),
                         lista_exacta=(actual_keys==expected_keys and len(refs)==len(rows)),
                         identidad_ticket=mapping,maximo=data.get("maximo"),
                         seleccionadas=len(data.get("seleccionadas") or []))

def ballesta_ui(j,lado,tipo):
    r=1-j;g,w,tr,own,opp,mano,mark,turno_ataque,cuota_ataque=_ballesta_ui_setup(j,tipo)
    current=g.elecciones[0] if g.elecciones else None
    found=bool(current and current.clave==f"buscar_origen:{j}")
    out={"origen":found,"combate":H.dano_evento(g,r,mark)==4}
    if tipo=="cupo0":
        # With exhausted public quota, no new secret inspection is authorized.
        v=S(g,j).observar();v2=S(g,r).observar()
        out.update(sin_menu_privado=not (v.get("eleccion") or {}).get("candidatas")
                   or (v.get("eleccion") or {}).get("tipo")!="buscar_ballesta_castillo",
                   rival_sin_busqueda=(v2.get("eleccion") or {}).get("tipo")!="buscar_ballesta_castillo",
                   cuota_sin_incremento=cuota_ataque==2 and
                     g._busquedas_jugador_turno.get((turno_ataque,j),0)==cuota_ataque,
                   turno_ataque=turno_ataque,turno_observado=g.state.turno,
                   cuota_ataque=cuota_ataque,
                   cuota_turno_ataque_final=g._busquedas_jugador_turno.get((turno_ataque,j),0),
                   cuota_turno_observado=g.busquedas_de_jugador(j))
        # Independent behavioral evidence: exact Terminal rejection in the
        # attack turn, not an accidental zero after auto-advance of phase.
        ev=g.log.events[mark:]
        blocked=[e for e in ev if e.tipo=="buscar_bloqueado" and e.jugador==j
                 and e.datos.get("turno")==turno_ataque and e.datos.get("motivo")=="limite_turno"
                 and e.datos.get("maximo")==2 and e.datos.get("usadas")==2]
        out["bloqueo_cupo_exacto"]=len(blocked)==1
        out["sin_busqueda_resuelta"]=not any(e.tipo=="buscar_resuelto" and e.jugador==j
                                            and e.datos.get("turno")==turno_ataque for e in ev)
        out["sin_destierro_busqueda"]=all(c.zona is not Z.DESTIERRO for c in own+opp)
        out["sin_busquedas_historial"]=not any(x.get("turno")==turno_ataque and x.get("jugador")==j
                                              for x in g.state.busquedas_historial)
        return complete(g,tr,out)
    if not found:return complete(g,tr,out)
    s,o,d,ops,pure=view_actions(g)
    native=actos(g,tipo=A.ELEGIR_OPCION)
    a=next((x for x in native if x.eleccion==("castillo_propio" if lado==j else "castillo_rival")),None)
    out["origen_paridad"]=pure and set(ops)==set(native) and {x.eleccion for x in native}=={"castillo_propio","castillo_rival"}
    out["origen_sin_identidades"]=not (o.get("eleccion") or {}).get("candidatas")
    rival=S(g,r).observar();out["origen_rival_oculto"]=(rival.get("eleccion") or {}).get("tipo")!="elige_castillo_ballesta_en_e"
    if a is None:return complete(g,tr,out)
    ticket=ops.get(a)
    other=next((ops[x] for x in native if x!=a and x in ops),None)
    if ticket and other:
        out["origen_cruzado_puro"]=_jsonl_invalid(g,S(g,r),o,other)
        rec=E._rpc(s,o,"elegir",id=ticket);out["origen_pago_jsonl"]=rec.get("tipo")=="aplicada"
        E._auto(g)
        out["origen_stale_puro"]=_jsonl_invalid(g,s,o,other)
    else:
        out.update(origen_cruzado_puro=False,origen_pago_jsonl=False,origen_stale_puro=False)
        use(g,a,tr,True)
    e=g.elecciones[0] if g.elecciones else None
    out["selector"]=bool(e and e.clave==f"buscar:{j}:castillo_"+("propio" if lado==j else "rival"))
    if not out["selector"]:return complete(g,tr,out)
    quota=3 if not tipo.startswith("cupo") else int(tipo[-1])
    out["limite_arb"]=e.minimo==0 and e.maximo==quota
    selected_set=set(e.candidatos);current_other=g.state.jugadores[1-lado].castillo
    wrong=next(c for c in current_other if c.uid not in selected_set)
    out["otro_castillo_excluido"]=wrong.uid not in selected_set
    out["mano_excluida"]=mano.uid not in selected_set
    out["rechazo_otro_puro"]=reject(g,Action.elegir_cartas((wrong.uid,)))
    # Validate simultaneous privacy observations: only searching actor sees list.
    s,o,d,ops,ui=_menu_busqueda_exacta(g,j);out.update({"selector_"+k:v for k,v in ui.items()})
    rv=S(g,r).observar();out["selector_rival_oculto"]=(rv.get("eleccion") or {}).get("tipo")!="buscar_ballesta_castillo"
    out["selector_rival_sin_uids"]=all(uid not in proyectar_asiento(g,r).por_uid for uid in selected_set)
    out["mano_rival_sin_uid"]=mano.uid not in proyectar_asiento(g,j).por_uid
    # Counterfactual order permutation ONLY on fixture, immediately restored.
    # Compare authorized descriptor (not unstable ticket/decision IDs).
    deck=g.state.jugadores[lado].castillo;other_deck=g.state.jugadores[1-lado].castillo
    old=list(deck);old2=list(other_deck)
    original=(o.get("eleccion") or {}).get("candidatas")
    try:
        deck.clear();deck.extend(reversed(old));other_deck.clear();other_deck.extend(reversed(old2))
        perm=S(g,j).observar();rv2=S(g,r).observar()
        out["permutacion_estable"]=original==(perm.get("eleccion") or {}).get("candidatas")
        out["permutacion_rival_oculta"]=(rv2.get("eleccion") or {}).get("tipo")!="buscar_ballesta_castillo"
    finally:
        deck.clear();deck.extend(old);other_deck.clear();other_deck.extend(old2)
    chosen=(own if lado==j else opp)
    desired=[c.uid for c in chosen if c.uid in selected_set][-quota:]
    if tipo=="cero":desired=[]
    initial_castillo=set(c.uid for c in deck)
    out["candidatas_reales"]=selected_set<=initial_castillo
    selected_tickets=[];stale=None;cross=None
    original_selected=e
    for _ in range(quota+3):
        if not g.elecciones or g.elecciones[0] is not original_selected:break
        s,o,d,ops,ui=_menu_busqueda_exacta(g,j)
        native=actos(g,tipo=A.ELEGIR_CARTAS)
        # Exact prefix / confirm: any legal combination of three chosen UIDs
        # by successive marks; no enumeration of combinatorial powerset.
        actual=set(e.eleccion_uids);want=set(desired)
        a=next((z for z in native if set(z.uids)==want),None)
        if a is None:
            a=next((z for z in native if actual<set(z.uids)<=want),None)
        if a is None:raise AssertionError(("no legal confirm/prefix",pend(g),len(desired)))
        ticket=ops.get(a);ot=next((ops[z] for z in native if z!=a and z in ops),None)
        if ticket:
            if cross is None:
                cross=_jsonl_invalid(g,S(g,r),o,ticket)
            rec=E._rpc(s,o,"elegir",id=ticket)
            selected_tickets.append(rec.get("tipo")=="aplicada" and ui["paridad"] and ui["lista_exacta"] and ui["identidad_ticket"])
            E._auto(g)
            if ot and stale is None:stale=_jsonl_invalid(g,s,o,ot)
        else:
            selected_tickets.append(False);use(g,a,tr,True)
    out.update(seleccion_jsonl=bool(selected_tickets) and all(selected_tickets),
               seleccion_cruzada_pura=cross is True,seleccion_stale_pura=stale is True)
    finish(g,tr)
    out.update(desterradas=sum(g._buscar_instancia(uid).zona is Z.DESTIERRO for uid in desired)==len(desired),
               otras_no_desterradas=all(g._buscar_instancia(uid).zona is not Z.DESTIERRO for uid in initial_castillo-set(desired)),
               cantidad=len(desired),cerrada=(S(g,j).observar().get("eleccion") or {}).get("tipo")!="buscar_ballesta_castillo")
    return complete(g,tr,out)

class BallestaBusquedaUI(unittest.TestCase):
    def test_veinte_controles_bilaterales(self):
        for j in (0,1):
            for lado in (j,1-j):
                for tipo in ("tres","cero","cupo1","cupo2","cupo0"):
                    with self.subTest(j=j,lado=lado,tipo=tipo):
                        obs=ballesta_ui(j,lado,tipo)
                        if tipo=="cupo0":
                            ex=dict(combate=True,origen=False,sin_menu_privado=True,
                                    rival_sin_busqueda=True,cuota_sin_incremento=True,bloqueo_cupo_exacto=True,
                                    sin_busqueda_resuelta=True,sin_destierro_busqueda=True,sin_busquedas_historial=True)
                        else:
                            n=3 if not tipo.startswith("cupo") else int(tipo[-1])
                            ex=dict(combate=True,origen=True,origen_paridad=True,
                                    origen_sin_identidades=True,origen_rival_oculto=True,
                                    origen_cruzado_puro=True,origen_pago_jsonl=True,origen_stale_puro=True,
                                    selector=True,limite_arb=True,otro_castillo_excluido=True,mano_excluida=True,
                                    rechazo_otro_puro=True,selector_pura=True,selector_paridad=True,
                                    selector_lista_exacta=True,selector_identidad_ticket=True,
                                    selector_maximo=n,selector_seleccionadas=0,selector_rival_oculto=True,
                                    selector_rival_sin_uids=True,mano_rival_sin_uid=True,
                                    permutacion_estable=True,permutacion_rival_oculta=True,candidatas_reales=True,
                                    seleccion_jsonl=True,seleccion_cruzada_pura=True,seleccion_stale_pura=True,
                                    desterradas=True,otras_no_desterradas=True,
                                    cantidad=0 if tipo=="cero" else n,cerrada=True)
                        for k,v in ex.items():
                            self.assertEqual(obs.get(k),v,(j,lado,tipo,k))

if __name__=="__main__":unittest.main()