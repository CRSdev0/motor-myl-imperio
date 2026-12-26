"""Cross Onyria x Libertadores: real public Actions, fresh synthetic games, no DB writes.
Only intended rule expectations are adjudicated. Ticket absence is independent of core result.
Historical attack flag is fixture precondition only; not a replay of prior combat.
"""
from __future__ import annotations
import unittest
# Native test: no external runner, receipts, paths, job or files.
from myl.engine import Action,ActionType as A,Zone as Z,TP,GameError,CardType
from myl.engine.marcos import MarcoHabilidad,MarcoJugada
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
from myl.agentes.contrato import ErrorContrato
from myl.engine.vista_jugador import proyectar_asiento
from plantilla_onyria import colocar_onyria as N
from plantilla_libertadores import colocar_libertadores as L
from plantilla_titanes import colocar_titanes as TT
from test_auditoria_onyria_dhampir_eistibus_v1 import escena,poner,pend,resp
DAR='https://blog.myl.cl/como-jugar-imperio/ DAR Imperio 7.3 A/B/D/E; original text by registered impression; LAB synthetic, not tournament deck.'
OPIO='https://blog.myl.cl/estrategia-onyria-eterno/ printed erratum: Totem/Arma, not Aliado; opponent response during your turn.'
TRACE=[]
def snapshot(g):return (E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion)
def acts(g,c=None,tipo=None):
    return [x for x in E._legales(g,g.quien_decide()) if (c is None or x.uid==c.uid) and (tipo is None or x.tipo is tipo)]
def take(g,a):
    assert a in acts(g),('action not offered',a.tipo.value,pend(g))
    before=snapshot(g);s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    hits=[x['id'] for x in o.get('opciones',[]) if d.opciones.get(x['id'])==a]
    pure=before==snapshot(g)
    # Explicitly record missing/duplicated tickets BEFORE direct core action.
    TRACE.append({'actor':g.quien_decide(),'action':a.tipo.value,'phase':g.state.tp.name,
                  'selector':pend(g).get('clave'),'ticket_count':len(hits),'consulta_pura':pure,
                  'transport':'JSONL' if len(hits)==1 else 'ARBITRO_DIAGNOSTICO'})
    if len(hits)!=1 and g.elecciones and g.elecciones[0].parametro=='declaracion_disparadores':
        ep=g.elecciones[0]
        # Public/synthetic metadata only, no hidden candidates or private contents.
        TRACE[-1]['declaracion']={'tipo':ep.tipo.value,'parametro':ep.parametro,'min':ep.minimo,'max':ep.maximo,
            'n_candidatos':len(ep.candidatos),'n_opciones_arb':len(acts(g,tipo=A.ELEGIR_CARTAS)),
            'n_tickets':len(o.get('opciones',[])),
            'eventos_publicos':[x.get('tipo') for x in g.eventos_publicos()[-8:]],
            'etiquetas_n':len(ep.candidatos_etiquetas)}
    if len(hits)==1:
        got=E._rpc(s,o,'elegir',id=hits[0]);assert got.get('tipo')=='aplicada',got.get('tipo')
    else:g.aplicar(a)
    E._auto(g)
    return len(hits)==1 and pure
def reject(g,a):
    old=snapshot(g)
    try:g.aplicar(a)
    except (GameError,ValueError):return old==snapshot(g)
    return False
def route(g,prefs=(),modes=(),stop=None,cap=90):
    # Stops only at explicit condition or no pending choice; never new turn actions.
    for _ in range(cap):
        if stop and stop(g):return True
        if not g.elecciones:return False
        e=g.elecciones[0];kind=e.tipo.value;aa=acts(g)
        if kind=='respuesta':a=Action.no_responder()
        elif kind=='orden':a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
        elif kind=='opcion':
            oo=[a for a in aa if a.tipo is A.ELEGIR_OPCION]
            a=next((x for m in modes for x in oo if x.eleccion==m),oo[0])
        elif kind=='cartas':
            cc=[a for a in aa if a.tipo is A.ELEGIR_CARTAS];assert cc,pend(g)
            if e.parametro in ('declaracion_disparadores','declaracion_salida'):
                a=max(cc,key=lambda x:len(x.uids))
            else:
                rank={u:i for i,u in enumerate(prefs)}
                a=max(cc,key=lambda x:(sum(u in rank for u in x.uids),-sum(rank.get(u,100) for u in x.uids),-len(x.uids)))
        else:raise AssertionError(('unsupported continuation',kind,e.clave))
        take(g,a)
    raise AssertionError(('continuation cap',pend(g)))
def activs(g,c,key,mode=None):
    ds=g._activadas_de(c)
    return [a for a in acts(g,c,A.ACTIVAR_HABILIDAD) if ds[0 if a.objetivo is None else a.objetivo].get('clave')==key and (mode is None or ds[0 if a.objetivo is None else a.objetivo].get('opcion')==mode)]
def play(g,c,mode=None):
    aa=acts(g,c,A.JUGAR_CARTA)
    if mode is not None:
        ma=[a for a in aa if getattr(a,'modo_talisman',None)==mode]
        if ma:aa=ma
    if not aa:return False
    take(g,aa[0]);return True
def D(g,c,key=None):
    m=resp(g)
    return ((isinstance(m,MarcoHabilidad) and m.fuente==c.uid and (key is None or m.clave==key)) or (isinstance(m,MarcoJugada) and m.uid==c.uid)) and not getattr(m,'en_e',False)
def caps(g):return {x.get('uid') for x in getattr(resp(g),'objetivos',()) if isinstance(x,dict) and x.get('uid') is not None}
def gold(g,j):return len(g.state.jugadores[j].oro_pagado)
def deck(g,j):return len(g.state.jugadores[j].castillo)
def hand(g,j):return len(g.state.jugadores[j].mano)
def vp(g,j):return g.state.jugadores[j].oro_virtual
def credit_types(g,j):return [list(x.restriccion.tipos) for x in g.state.jugadores[j].creditos_oro_virtual]

def oruga(j,n,kind):
    r=1-j;g=escena(r,oro=9,otro=8);o=poner(j,n,Z.LINEA_DEFENSA,N);p=poner(r,2021,Z.LINEA_DEFENSA,L)
    target=poner(j,3018,Z.LINEA_DEFENSA,N);alt=poner(j,3018,Z.LINEA_DEFENSA,N)
    cem=poner(r,3101,Z.CEMENTERIO,N);calt=poner(r,3101,Z.CEMENTERIO,N)
    # Own Sheut is itself a Talismán and legally triggers Oruga via jugada.
    # Isolate the negative with a non-Talismán cancellation; retain Sheut separately.
    cancel_p=poner(j,2002,Z.LINEA_DEFENSA,L) if kind=='cancel_pacha' else poner(j,4253,Z.MANO,TT) if kind=='cancel_pacha_talisman' else None
    coste_cancel=poner(j,3012,Z.MANO,N) if kind=='cancel_pacha' else None
    cancel_o=poner(r,4253,Z.MANO,TT) if kind=='cancel_oruga' else None
    before=deck(g,r);h0=hand(g,j);start=activs(g,p,'activada:pachamama_convierte_totem_y_control')
    out={'pacha_oferta':bool(start)}
    if not start:return out
    take(g,start[0]);route(g,(target.uid,),stop=lambda q:D(q,p));out.update(pacha_D=D(g,p),pacha_obj=target.uid in caps(g))
    if not D(g,p):return out
    if cancel_p:
        if kind=='cancel_pacha':
            ca=activs(g,cancel_p,'activada:bernardo_cancelar_o_desterrar','cancelar');out['cancel_ofrece']=bool(ca)
            if ca:take(g,ca[0])
            route(g,prefs=(coste_cancel.uid,),modes=('cancelar','si'))
            out['coste_cancel_pagado']=coste_cancel.zona is Z.CASTILLO
        else:
            out['cancel_ofrece']=play(g,cancel_p,'cancelar');route(g,prefs=(p.uid,),modes=('cancelar','si','desterrar'))
        decl={x['selector'] for x in TRACE if (x.get('selector') or '').startswith(('control_ganado:declarar_entrada','jugada:declarar_entrada'))}
        out.update(control_cambio=target.controller==r,otra_intacta=alt.controller==j,oruga_sin_efecto=deck(g,r)==before and cem.zona is Z.CEMENTERIO and calt.zona is Z.CEMENTERIO,
                   control_dispara=sum(x.startswith('control_ganado:') for x in decl),jugada_dispara=sum(x.startswith('jugada:') for x in decl),botadas=before-deck(g,r))
        return out
    root='oruga_recompensa';mode='robar' if kind=='robar' else 'desterrar'
    wanted=(cem.uid,) if mode=='desterrar' else ()
    mode_a=lambda q:bool(q.elecciones and q.elecciones[0].tipo.value=='opcion' and q.elecciones[0].clave==f'habilidad_modo:{j}:{root}')
    if kind=='declina':
        decl=lambda q:bool(q.elecciones and q.elecciones[0].clave==f'control_ganado:declarar_entrada:P{j}')
        route(g,stop=decl);out.update(control_cambio=target.controller==r and g.state.tipo_efectivo(target) is CardType.TOTEM,otra_intacta=alt.controller==j,declara=decl(g))
        if decl(g):
            ss=S(g,j);oo=ss.observar();dd=ss._decision();aa=acts(g,tipo=A.ELEGIR_CARTAS);out['alternativas_exactas']=len(aa)==2 and {len(a.uids) for a in aa}=={0,1}
            out['tickets_declarar']=sum(any(dd.opciones.get(x['id'])==a for x in oo.get('opciones',[])) for a in aa)
            out['ui_declara']=out['tickets_declarar']==len(aa)
            no=next((a for a in aa if not a.uids),None)
            if no:take(g,no)
        route(g);out.update(sin_recompensa=deck(g,r)==before and cem.zona is Z.CEMENTERIO and calt.zona is Z.CEMENTERIO and hand(g,j)==h0)
        return out
    route(g,prefs=wanted,modes=('si',),stop=lambda q:mode_a(q) or D(q,o,root));out.update(control_cambio=target.controller==r and g.state.tipo_efectivo(target) is CardType.TOTEM,otra_intacta=alt.controller==j,modo_A=mode_a(g))
    if not mode_a(g):return out
    oo=acts(g,tipo=A.ELEGIR_OPCION);out['modos_exactos']=set(x.eleccion for x in oo)=={'desterrar','robar'}
    ch=next((x for x in oo if x.eleccion==mode),None)
    if ch is None:return out
    take(g,ch);route(g,wanted,modes=(mode,'si'),stop=lambda q:D(q,o,root));out.update(oruga_D=D(g,o,root),captura_A=caps(g)==set(wanted),sin_botadas_D=deck(g,r)==before)
    if cancel_o and D(g,o,root):out['cancel_ofrece']=play(g,cancel_o,'cancelar')
    route(g,wanted,modes=(mode,'cancelar','si'))
    out.update(botadas=before-deck(g,r),cem_dest=cem.zona is Z.DESTIERRO,alternativa_intacta=calt.zona is Z.CEMENTERIO,robo=hand(g,j)-h0,pacha_usada=not activs(g,p,'activada:pachamama_convierte_totem_y_control'))
    return out

def oruga_guard_setup(j,n,flip=False,double=False):
    r=1-j;g=escena(r,oro=8,otro=8)
    o=poner(j,n,Z.LINEA_DEFENSA,N)
    o2=poner(j,3234 if n==3135 else 3135,Z.LINEA_DEFENSA,N) if double else None
    p=poner(r,2021,Z.LINEA_DEFENSA,L);target=poner(j,3018,Z.LINEA_DEFENSA,N)
    poner(r,3101,Z.CEMENTERIO,N)
    # Same cardinalities and public observations, different hidden identities.
    h=[poner(j,3052 if flip else 3060,Z.MANO,N),poner(r,3060 if flip else 3052,Z.MANO,N),
       poner(j,3012 if flip else 3032,Z.CASTILLO,N),poner(r,3032 if flip else 3012,Z.CASTILLO,N)]
    aa=activs(g,p,'activada:pachamama_convierte_totem_y_control')
    assert aa,'Pachamama fixture lacks legal source'
    take(g,aa[0]);route(g,prefs=(target.uid,),stop=lambda q:D(q,p));assert D(g,p),'Pachamama declaration missing'
    decl=lambda q:bool(q.elecciones and q.elecciones[0].clave==f'control_ganado:declarar_entrada:P{j}')
    route(g,stop=decl)
    return g,o,o2,h,decl(g),target.controller==r

def guard_menu(g,j,hidden,kind=A.ELEGIR_CARTAS):
    old=snapshot(g);s=S(g,j);obs=s.observar();d=s._decision();rr=S(g,1-j);ro=rr.observar()
    # Waiting has no decision, by contract. Do not request a rival ticket/view;
    # separately check the host's authorized sanitized projection for privacy.
    no_decide=False
    try:rr._decision()
    except ErrorContrato as exc:
        if str(exc)!="no_decide":raise
        no_decide=True
    rival_view=proyectar_asiento(g,1-j)
    aa=acts(g,tipo=kind);rows={a:[x for x in obs.get('opciones',[]) if d.opciones.get(x['id'])==a] for a in aa}
    # Compare exact rows without opaque action-ticket ids, not whole view
    # (own hidden hand is intentionally visible only to its holder).
    signature=sorted((len(a.uids),str(a.uid) if kind is A.ELEGIR_ORDEN else '',
        tuple(sorted((k,repr(v)) for k,v in rrw.items() if k!='id'))) for a,ls in rows.items() for rrw in ls)
    own_priv=all(x.uid not in d.vista.por_uid for x in hidden[1:]);rival_priv=all(x.uid not in rival_view.por_uid for x in (hidden[0],*hidden[2:]))
    visible={'pura':old==snapshot(g),'privacidad':own_priv and rival_priv,'rival_espera':no_decide and ro.get('tipo')=='espera' and set(ro)=={'v','tipo','partida'},
             'paridad':bool(aa) and all(len(ls)==1 for ls in rows.values()),'firma':signature}
    return s,obs,d,aa,rows,visible

def oruga_guard(j,n,double):
    # The two setups permute actual hidden identities, then traverse the same legal path.
    g,o,o2,h,reached,control=oruga_guard_setup(j,n,False,double)
    out={'declaracion':reached,'control_real':control}
    if not reached:return out
    s,ob,d,aa,rows,v=guard_menu(g,j,h);out.update({k:v[k] for k in ('pura','privacidad','rival_espera','paridad')})
    # U.setup stores a module-global game, but these helpers use their explicit g.
    # Build counterfactual before selecting, then continue the original game only.
    gg,oo,oo2,hh,reached2,control2=oruga_guard_setup(j,n,True,double)
    if reached2:
        _,_,_,_,_,v2=guard_menu(gg,j,hh)
        out['contra']=control2 and v2['pura'] and v2['privacidad'] and v2['rival_espera'] and v2['paridad'] and v2['firma']==v['firma']
    else:out['contra']=False
    if not double:
        none=next((a for a in aa if not a.uids),None);yes=next((a for a in aa if len(a.uids)==1),None)
        out['cero_y_uno']=len(aa)==2 and none is not None and yes is not None
        if not (none and yes and len(rows[none])==len(rows[yes])==1):
            out.update(cruzado_puro=False,caducado_puro=False,declina=False);return out
        nr,yr=rows[none][0],rows[yes][0]
        pre=snapshot(g);bad=E._rpc(S(g,1-j),ob,'elegir',id=yr['id']);out['cruzado_puro']=bad.get('tipo')=='rechazada' and pre==snapshot(g)
        old=deck(g,1-j);res=E._rpc(s,ob,'elegir',id=nr['id']);E._auto(g)
        pre=snapshot(g);stale=E._rpc(s,ob,'elegir',id=yr['id']);out['caducado_puro']=stale.get('tipo')=='rechazada' and pre==snapshot(g)
        route(g);out['declina']=res.get('tipo')=='aplicada' and deck(g,1-j)==old
        return out
    # Two distinct physical observers (both reprints), real control event.
    # Order actions are incremental: choose next token, not arbitrary list.
    order=lambda q:bool(q.elecciones and q.elecciones[0].clave==f'control_ganado:orden_entrada:P{j}')
    old=deck(g,1-j);hp=hand(g,j)
    route(g,stop=order);out['orden_real']=order(g)
    if not order(g):return out
    s,ob,d,aa,rows,v=guard_menu(g,j,h,A.ELEGIR_ORDEN)
    out.update(orden_dos=len(aa)==2,orden_paridad=v['paridad'],orden_privada=v['privacidad'],orden_rival_espera=v['rival_espera'],orden_pura=v['pura'])
    if not aa:return out
    take(g,aa[-1]);route(g,modes=('robar','si'))
    out.update(dos_recompensas=old-deck(g,1-j)==6 and hand(g,j)-hp==2)
    return out

def disfraz(j,side,veto):
    r=1-j;g=escena(j,oro=12,otro=8)
    f=poner(j,3314,Z.MANO,N);obj=poner(r,3128,Z.LINEA_DEFENSA,N)
    copies={k:poner(k,3128,Z.CASTILLO,N) for k in (j,r)}
    decoy=poner(j if side=='propio' else r,3052,Z.CASTILLO,N)
    if veto:poner(r,2040,Z.LINEA_DEFENSA,L)
    intended=copies[j if side=='propio' else r];other=copies[r if side=='propio' else j]
    old=gold(g,j);off=play(g,f,'castillo_'+side);out={'oferta':off}
    if off:
        route(g,prefs=(obj.uid,),modes=('castillo_'+side,),stop=lambda q:D(q,f));out.update(D=D(g,f))
        if D(g,f):out.update(destierro_A=f.zona is Z.DESTIERRO,objetivo_A=obj.uid in caps(g),pago_real=gold(g,j)-old)
        route(g,prefs=(intended.uid,),modes=('castillo_'+side,),cap=90)
    out.update(entrada=intended.zona.en_juego and intended.controller==j,otro_intacto=other.zona is Z.CASTILLO,decoy_intacto=decoy.zona is Z.CASTILLO,fuente_dest=f.zona is Z.DESTIERRO,ninguna_entrada=not intended.zona.en_juego and not other.zona.en_juego)
    # In veto case only the no-entry result is independently adjudicated; offering a doomed mandatory effect depends on the precise permit semantics.
    return out

EI='activada:eistibus_bota';BER='activada:bernardo_cancelar_o_desterrar'
def eist_key(g,c):return next(x['clave'] for x in g._activadas_de(c) if x['clave'].startswith(EI))
def eist_decl(g,j,f,other,cs):
    key=eist_key(g,f);aa=activs(g,f,key)
    out={'oferta':bool(aa)}
    if not aa:return out
    take(g,aa[0]);route(g,prefs=(other.uid,*[x.uid for x in cs]),stop=lambda q:D(q,f),cap=80)
    out.update(D=D(g,f),captura=caps(g)=={other.uid,*[x.uid for x in cs]})
    return out

def eist(j,n,kind):
    r=1-j;tax=kind in ('pago','insuficiente');pay=kind=='pago';g=escena(j,oro=5,otro=int(pay))
    f=poner(j,n,Z.LINEA_DEFENSA,N);other=poner(j,3007,Z.LINEA_DEFENSA,N)
    cs=[poner(j,3052,Z.CEMENTERIO,N) for _ in range(3)]
    foreign=poner(r,3052,Z.CEMENTERIO,N);b=poner(r,2002,Z.LINEA_DEFENSA,L);cost=poner(r,3012,Z.MANO,N)
    if tax:poner(j,2056,Z.LINEA_DEFENSA,L)
    before=deck(g,r);rb=gold(g,r);out=eist_decl(g,j,f,other,cs[:2]);out['sin_botadas_D']=deck(g,r)==before
    if not D(g,f):return out
    aa=activs(g,b,BER,'cancelar');out['respuesta_ofrecida']=bool(aa)
    cancel=kind in ('pago','sin_tasa')
    if cancel and aa:
        take(g,aa[0]);route(g,prefs=(cost.uid,),modes=('cancelar',),stop=lambda q:D(q,b),cap=80)
        out.update(cancel_D=D(g,b),coste_B=cost.zona is Z.CASTILLO,oro_B=gold(g,r)-rb)
    route(g,prefs=tuple(x.uid for x in cs[:2]),modes=('cancelar','si'),cap=90)
    out.update(botadas=before-deck(g,r)+(1 if cost.zona is Z.CASTILLO else 0),barajadas=sum(x.zona is Z.CASTILLO for x in cs),alternativa_intacta=cs[2].zona is Z.CEMENTERIO,foreign_intacto=foreign.zona is Z.CEMENTERIO,otra_intacta=other.zona.en_juego,misma_copia_agotada=not activs(g,f,eist_key(g,f)))
    return out

def opio(j,n,repeat):
    r=1-j;g=escena(j,oro=6,otro=2 if repeat else 1)
    casa=poner(j,n,Z.LINEA_APOYO,N);poner(j,2056,Z.LINEA_DEFENSA,L)
    other=poner(j,3007,Z.LINEA_DEFENSA,N)
    f1=poner(j,3132,Z.LINEA_DEFENSA,N);f2=poner(j,3231,Z.LINEA_DEFENSA,N)
    bs=[poner(r,2002,Z.LINEA_DEFENSA,L) for _ in range(2)];costs=[poner(r,3012,Z.MANO,N) for _ in range(2)]
    cs=[poner(j,3052,Z.CEMENTERIO,N) for _ in range(3)]
    seen=[];credits=[];pays=[];gone=[]
    for i,f in enumerate((f1,f2)):
        if i==1 and not repeat:break
        first=eist_decl(g,j,f,other,cs[:2]);ok=first.get('D',False) and first.get('captura',False)
        aa=activs(g,bs[i],BER,'cancelar') if ok else []
        seen.append(bool(aa));p0=gold(g,r)
        if not aa:break
        take(g,aa[0]);route(g,prefs=(costs[i].uid,),modes=('cancelar',),cap=90)
        credits.append(vp(g,j));pays.append(gold(g,r)-p0);gone.append(costs[i].zona is Z.CASTILLO)
    alltypes=credit_types(g,j)
    return {'respuestas':seen,'oro_pagos':pays,'costes_barajados':gone,'creditos_acumulados':credits,'tipos_errata':len(alltypes)==1 and set(alltypes[0])=={'Tótems','Armas'},'eistibus_sin_barajar':all(c.zona is Z.CEMENTERIO for c in cs)}

def opio_neg(j,n,kind):
    r=1-j;turn=r if kind=='turno_rival' else j
    g=escena(turn,oro=5,otro=0 if kind=='rechazo' else 4)
    casa=poner(j,n,Z.LINEA_APOYO,N)
    # Normal rival use in its OWN turn must not charge the Casa observer.
    if kind=='turno_rival':
        f=poner(r,3132,Z.LINEA_DEFENSA,N);other=poner(r,3007,Z.LINEA_DEFENSA,N)
        cs=[poner(r,3052,Z.CEMENTERIO,N) for _ in range(3)]
        old=deck(g,j);a=eist_decl(g,r,f,other,cs[:2]);route(g,prefs=tuple(x.uid for x in cs[:2]))
        return {'activacion_real':a.get('D') and a.get('captura'),'credito':vp(g,j),'botadas':old-deck(g,j),'barajadas':sum(x.zona is Z.CASTILLO for x in cs)}
    poner(j,2056,Z.LINEA_DEFENSA,L)
    f=poner(j,3132,Z.LINEA_DEFENSA,N);other=poner(j,3007,Z.LINEA_DEFENSA,N);cs=[poner(j,3052,Z.CEMENTERIO,N) for _ in range(3)]
    b=poner(r,2002,Z.LINEA_DEFENSA,L);cost=poner(r,3012,Z.MANO,N)
    d=eist_decl(g,j,f,other,cs[:2]);out={'activacion_real':d.get('D') and d.get('captura')}
    if not D(g,f):return out
    aa=activs(g,b,BER,'cancelar');out['respuesta_ofrecida']=bool(aa)
    if kind=='rechazo':
        idx=next(i for i,z in enumerate(g._activadas_de(b)) if z.get('clave')==BER and z.get('opcion')=='cancelar')
        out['rechazo_puro']=reject(g,Action.habilidad(b.uid,idx,seleccion=(cost.uid,)))
        # Even a failed attempted activation does not generate Casa credit.
        out['sin_credito_rechazo']=vp(g,j)==0
    old=deck(g,r);gp=gold(g,r);route(g,prefs=tuple(x.uid for x in cs[:2]))
    out.update(credito=vp(g,j),botadas=old-deck(g,r),barajadas=sum(x.zona is Z.CASTILLO for x in cs),coste_intacto=cost.zona is Z.MANO,pago_intacto=gold(g,r)==gp)
    return out

def antartica(j,rich):
    r=1-j;g=escena(j,oro=int(rich),otro=4)
    f=poner(j,3075,Z.LINEA_APOYO,N);tr=poner(j,2003,Z.LINEA_DEFENSA,L);target=poner(j,3007,Z.CEMENTERIO,N)
    normal=poner(j,3060,Z.MANO,N)
    # Exact readiness antecedent, constructed prior history flag, not a claim of combat replay.
    g.state.jugadores[j].ataco_turno_anterior=True
    ak='activada:antarctica_oro_aliados_y_roba';tk='activada:trentren_paga_bota_juega'
    aa=activs(g,f,ak);out={'antarctica_oferta':bool(aa)}
    if not aa:return out
    take(g,aa[0]);route(g);out['credito_inicial']=vp(g,j)==1 and credit_types(g,j)==[['Aliados']]
    b=hand(g,j);od=deck(g,j);op=gold(g,j)
    xx=activs(g,tr,tk,'cementerio');out['trentren_oferta']=bool(xx)
    if xx and rich:
        take(g,xx[0]);route(g,prefs=(target.uid,),modes=('cementerio',),stop=lambda q:D(q,tr));out.update(trentren_D=D(g,tr),pago_B=gold(g,j)-op,botar_B=od-deck(g,j))
        route(g,prefs=(target.uid,),modes=('cementerio',));out['gratis_entra']=target.zona.en_juego
    out.update(credito_sigue=vp(g,j)==1,no_robo_por_activada=hand(g,j)==b)
    out['objetivo_intacto']=target.zona is Z.CEMENTERIO
    # #3060 is cost 1 without an ETB; with no physical Oro left, this ordinary
    # legal play must consume the restricted credit and its real draw exactly once.
    hp=hand(g,j);dp=deck(g,j);pp=gold(g,j)
    out['normal_oferta']=play(g,normal)
    if out['normal_oferta']:
        route(g,stop=lambda q:D(q,normal));out.update(normal_D=D(g,normal),credito_pagado_D=vp(g,j)==0,oro_fisico_extra=gold(g,j)-pp)
        route(g);out.update(normal_entra=normal.zona.en_juego,robo_consumo=dp-deck(g,j),mano_compensada=hand(g,j)==hp)
    return out

cases=[]
def add(focus,ids,j,kind,exp,func,src=DAR):
    cases.append({'id':f'XOL-{focus}-{ids[0]}-J{j}-{kind}','foco':focus,'impresiones':ids,'asiento':j,'fuente':src,'esperado':exp,'ejecutar':func})
for j in (0,1):
 for n in (3135,3234):
    for kind in ('desterrar','robar','cancel_pacha','cancel_oruga','cancel_pacha_talisman','declina'):
        ex={'pacha_oferta':True,'pacha_D':True,'pacha_obj':True,'otra_intacta':True}
        if kind=='cancel_pacha':ex.update(cancel_ofrece=True,control_cambio=False,oruga_sin_efecto=True,coste_cancel_pagado=True,control_dispara=0,jugada_dispara=0)
        elif kind=='cancel_pacha_talisman':ex.update(cancel_ofrece=True,control_cambio=False,oruga_sin_efecto=False,control_dispara=0,jugada_dispara=1,botadas=3)
        elif kind=='declina':ex.update(control_cambio=True,declara=True,alternativas_exactas=True,sin_recompensa=True)
        else:
            ex.update(control_cambio=True,modo_A=True,modos_exactos=True,oruga_D=True,captura_A=True,sin_botadas_D=True,pacha_usada=True,alternativa_intacta=True,botadas=0 if kind=='cancel_oruga' else 3,cem_dest=kind=='desterrar',robo=int(kind=='robar'))
            if kind=='cancel_oruga':ex['cancel_ofrece']=True
        ids=[n,2021]+([2002,3012] if kind=='cancel_pacha' else [4253] if kind.startswith('cancel') else [])
        add('ORUGA',ids,j,kind,ex,lambda j=j,n=n,k=kind:oruga(j,n,k))
 for n in (3135,3234):
    for dob in (False,True):
        ex={'declaracion':True,'control_real':True,'pura':True,'privacidad':True,'rival_espera':True,'paridad':True,'contra':True}
        if dob:ex.update(orden_real=True,orden_dos=True,orden_paridad=True,orden_privada=True,orden_rival_espera=True,orden_pura=True,dos_recompensas=True)
        else:ex.update(cero_y_uno=True,cruzado_puro=True,caducado_puro=True,declina=True)
        add('ORUGA-GUARD',[n,2021]+([3234 if n==3135 else 3135] if dob else []),j,f'doble{int(dob)}',ex,lambda j=j,n=n,d=dob:oruga_guard(j,n,d))
 for side in ('propio','rival'):
    for veto in (False,True):
        ex={'entrada':not veto,'otro_intacto':True,'decoy_intacto':True,'ninguna_entrada':veto}
        if not veto:ex.update(oferta=True,D=True,destierro_A=True,objetivo_A=True,fuente_dest=True)
        add('DISFRAZ',[3314,2040,3128],j,f'{side}-{int(veto)}',ex,lambda j=j,s=side,v=veto:disfraz(j,s,v))
 for n in (3132,3231):
    for k in ('pago','insuficiente','sin_tasa','pasa'):
        cancel=k in ('pago','sin_tasa');ex={'oferta':True,'D':True,'captura':True,'sin_botadas_D':True,'respuesta_ofrecida':k!='insuficiente','botadas':0 if cancel else 2,'barajadas':0 if cancel else 2,'alternativa_intacta':True,'foreign_intacto':True,'otra_intacta':True,'misma_copia_agotada':True}
        if cancel:ex.update(cancel_D=True,coste_B=True,oro_B=int(k=='pago'))
        add('EISTIBUS',[n,2002]+([2056] if k in ('pago','insuficiente') else []),j,k,ex,lambda j=j,n=n,k=k:eist(j,n,k))
 for n in (3117,3216):
    for rep in (False,True):
        count=2 if rep else 1;ex={'respuestas':[True]*count,'oro_pagos':[1]*count,'costes_barajados':[True]*count,'creditos_acumulados':[1]*count,'tipos_errata':True,'eistibus_sin_barajar':True}
        add('CASA',[n,2056,2002,3132,3231],j,f'rep{int(rep)}',ex,lambda j=j,n=n,r=rep:opio(j,n,r),DAR+' '+OPIO)
 for n in (3117,3216):
    for k in ('rechazo','pasa','turno_rival'):
        ex={'activacion_real':True,'credito':0,'botadas':2,'barajadas':2}
        if k!='turno_rival':ex.update(respuesta_ofrecida=(k=='pasa'),coste_intacto=True,pago_intacto=True)
        if k=='rechazo':ex.update(rechazo_puro=True,sin_credito_rechazo=True)
        add('CASA-NEG',[n,2056,2002,3132],j,k,ex,lambda j=j,n=n,k=k:opio_neg(j,n,k),DAR+' '+OPIO)
 for rich in (False,True):
    ex={'antarctica_oferta':True,'credito_inicial':True,'trentren_oferta':rich,'credito_sigue':True,'no_robo_por_activada':True,'objetivo_intacto':not rich,'normal_oferta':True,'normal_D':True,'credito_pagado_D':True,'oro_fisico_extra':0,'normal_entra':True,'robo_consumo':1,'mano_compensada':True}
    if rich:ex.update(trentren_D=True,pago_B=1,botar_B=4,gratis_entra=True)
    add('ANTARTICA',[3075,2003,3007,3060],j,f'oro{int(rich)}',ex,lambda j=j,r=rich:antartica(j,r))
assert len(cases)==80

class TestCruceOnyriaLibertadores(unittest.TestCase):
    def _panel(self,foco):
        for c in cases:
            if c['foco']!=foco:continue
            with self.subTest(id=c['id']):
                TRACE.clear();got=c['ejecutar']()
                self.assertEqual({k:got.get(k) for k in c['esperado']},c['esperado'])
                self.assertTrue(all(t['ticket_count']==1 and t['consulta_pura'] for t in TRACE),
                                [(t['action'],t['selector']) for t in TRACE if t['ticket_count']!=1 or not t['consulta_pura']])
                self.assertTrue(got.get('ui_declara',True))
    def test_oruga_pachamama_control_y_declinar(self):self._panel('ORUGA')
    def test_oruga_privacidad_tickets_y_orden(self):self._panel('ORUGA-GUARD')
    def test_disfraz_guerrillero_veto(self):self._panel('DISFRAZ')
    def test_eistibus_bernardo_kuyen_pagos_cancelacion(self):self._panel('EISTIBUS')
    def test_casa_respuesta_real_y_una_vez(self):self._panel('CASA')
    def test_casa_rechazo_pasa_turno_rival(self):self._panel('CASA-NEG')
    def test_antartica_credito_restringido_trentren(self):self._panel('ANTARTICA')

if __name__=='__main__':unittest.main()