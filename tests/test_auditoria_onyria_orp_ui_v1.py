"""Portable ORP UI regressions: both seats, real combat, public mode/target
descriptors and tickets; privacy, stale/cross-seat tickets, target expiry.
Uses only the already portable ORP gameplay fixture helpers and native APIs.
Source-moves during D are contrafactual privacy checks, not ruling assertions.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
from test_auditoria_onyria_orp_v1 import (Caso, escena, poner, abrir, route, resp,
    select_attack, dano_evento, actos, elegir, todos_visibles, invalida, pend, TT, N)

cases_ui=[]
DAR="Transcripcion SQL exacta ONY ORP 04/05 y DAR Imperio abril 2026 §§7.3 A-D-E, C combate y objetivos; no ruling nominal nuevo."
def _run_ui(j,n,kind):
    r=1-j;g=escena(j,oro=6,otro=5)
    h=poner(j,3021,Z.LINEA_DEFENSA,N);w=poner(j,n,Z.MANO,N)
    if kind=="mixta":poner(j,3002,Z.LINEA_DEFENSA,N)
    a=poner(r,3265,Z.LINEA_DEFENSA,N);b=poner(r,3265,Z.LINEA_DEFENSA,N)
    own=poner(j,3265,Z.CEMENTERIO,N);alt=poner(j,3265,Z.CEMENTERIO,N)
    enemy=poner(r,3265,Z.CEMENTERIO,N)
    fresh=poner(r,3306,Z.MANO,N)
    secreta=poner(j,3306,Z.MANO,N)
    # Blocker is a real Ally; only one selected attack.
    blocker=poner(r,3002,Z.LINEA_DEFENSA,N) if kind=="bloqueado" else None
    cancel=poner(r,4253,Z.MANO,TT) if kind=="cancelado" else None
    deck_extra=[poner(r,3306,Z.CASTILLO,N) for _ in range(6)]
    before_force=g.fuerza_efectiva(h)
    abrir(g,w,obj=h);route(g,cap=60)
    equipped=w.uid in h.armas and w.zona.en_juego
    force=g.fuerza_efectiva(h)
    turno0=g.state.turno;q0=len(g.log.events);hand0=len(g.state.jugadores[j].mano)
    aa,rej=select_attack(g,h)
    out={"arma_equipada":equipped,"incremento_fuerza":force-before_force,"ataque":aa}
    if not aa:return out
    stop=lambda q:isinstance(resp(q),MarcoHabilidad) and resp(q).fuente==w.uid
    mode=("buscar_castillo" if kind.startswith("buscar") else "desterrar_coste_3") if n==3178 else ("robar_dos" if kind=="robar" else "poner_aliado")
    dests=tuple(deck_extra[-3:])
    prefs=tuple(x.uid for x in dests) if kind.startswith("buscar") else ((a.uid,) if n==3178 else (own.uid,))
    modes=("no","declinar") if kind=="declina" else ("si","aceptar",mode,"castillo_rival")
    hist=[];block_actual=False;found=False
    for _ in range(60):
        if g.elecciones:
            focus=lambda q:bool(q.elecciones and (q.elecciones[0].clave.startswith("dano_combate:declarar_entrada:") or q.elecciones[0].clave.startswith("habilidad_modo:") or (q.elecciones[0].tipo.value=="cartas" and ("orb_ballesta_mesa" in q.elecciones[0].clave or "orb_baston_cem" in q.elecciones[0].clave))))
            hist+=route(g,prefs=prefs,modes=modes,before=lambda q:stop(q) or focus(q),cap=70)
            if focus(g):
                e=g.elecciones[0];aa=actos(g)
                pure=(E.huella(g),g.rng.getstate(),len(g.log.events),E._contar_estado(g))
                all_tickets=todos_visibles(g,aa)==len(aa)
                pure_after=(E.huella(g),g.rng.getstate(),len(g.log.events),E._contar_estado(g))
                out["consulta_pura"]=out.get("consulta_pura",True) and pure==pure_after
                if e.clave.startswith("dano_combate:declarar_entrada:"):
                    choices=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
                    out.update(activacion_ticket=all_tickets,declinar_ofrecido=any(not x.uids for x in choices))
                    a0=min(choices,key=lambda x:len(x.uids)) if kind=="declina" else max(choices,key=lambda x:len(x.uids))
                    selected=elegir(g,a0)
                    if kind=="declina":out.update(declinacion_ejercida=not a0.uids,declinacion_ticket=selected)
                    continue
                if e.clave.startswith("habilidad_modo:"):
                    opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION]
                    out.update(modos_ticket=all_tickets,modos_exactos={x.eleccion for x in opts}==({"buscar_castillo","desterrar_coste_3"} if n==3178 else {"poner_aliado","robar_dos"}))
                    a0=next(x for x in opts if x.eleccion==mode)
                    hist.append({"tomada":mode,"ticket":elegir(g,a0)})
                    continue
                choices=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
                target=a if n==3178 else own
                forbidden=fresh if n==3178 else enemy
                out.update(blancos_ticket=all_tickets,paridad_blancos={tuple(x.uids) for x in choices}=={(uid,) for uid in e.candidatos},blanco_legal=target.uid in e.candidatos,blanco_ilegal=forbidden.uid not in e.candidatos,ilegal_rechazo_puro=invalida(g,Action.elegir_cartas((forbidden.uid,))))
                elegido=next(x for x in choices if x.uids==(target.uid,))
                out["blanco_ticket_elegido"]=elegir(g,elegido)
                continue
            if stop(g):found=True;break
            continue
        if g.state.terminada or g.state.tp is TP.FASE_FINAL_LIBRE or g.state.turno!=turno0:break
        acts=actos(g)
        blocks=[x for x in acts if x.tipo is A.DECLARAR_BLOQUEO and (tuple(x.pares)==((blocker.uid,h.uid),) if blocker else not x.pares)]
        if blocks:
            block_actual=bool(blocker);elegir(g,blocks[0]);continue
        normal=next((x for x in acts if x.tipo in (A.PASAR_PRIORIDAD,A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO)),None)
        if normal:elegir(g,normal);continue
        tt=g.state.tp;E._auto(g)
        if not g.elecciones and tt is g.state.tp:break
    selected_before=any(x.get("tomada")==mode for x in hist)
    out.update(D=found,modo_A=selected_before,bloqueo=block_actual,dano=dano_evento(g,r,q0))
    if found:
        hand0=len(g.state.jugadores[j].mano); robo_inicio=len(g.log.events)  # D before effect
        m=resp(g);caps={x.get("uid") for x in m.objetivos}
        out["publico_A"]=(a if n==3178 else own).uid in caps
        v=S(g,r);obs=v.observar();dec=v._decision();ctx=obs.get("responde_a") or {}
        target=a if n==3178 else own
        target_ref=dec.vista.por_uid.get(target.uid)
        target_mode=kind not in ("buscar_rival","robar")
        out.update(D_publico=ctx.get("tipo")=="habilidad_publica" and ctx.get("numero")==str(n) and ctx.get("edicion")=="onyria" and ctx.get("modo")==mode,
            D_blanco_exacto=(target_ref is not None and set(ctx.get("objetivos_publicos") or ())=={target_ref}) if target_mode else not ctx.get("objetivos_publicos"),
            rival_no_ve_mano=(secreta.uid not in dec.vista.por_uid),propio_no_ve_mano_rival=(fresh.uid not in proyectar_asiento(g,j).por_uid),ninguna_identidad_castillo=all(x.uid not in dec.vista.por_uid and x.uid not in proyectar_asiento(g,j).por_uid for x in dests))
        out["privada_D"]=not any(x.uid in proyectar_asiento(g,r).por_uid or x.uid in caps for x in dests)
        if kind=="caduca":
            target=a if n==3178 else own
            g.state.mover(target,Z.DESTIERRO,razon="fixture_publico_objetivo_caduca_durante_D")
        if kind=="cancelado":
            ok=bool(actos(g,cancel.uid,A.JUGAR_CARTA));out["cancelar_ofrecido"]=ok
            if ok:abrir(g,cancel)
        hist+=route(g,prefs=tuple(x.uid for x in dests) if kind.startswith("buscar") else ((b.uid,a.uid) if n==3178 and kind=="caduca" else (alt.uid,own.uid) if n==3179 and kind=="caduca" else prefs),modes=modes,cap=70)
    out.update(a_dest=a.zona is Z.DESTIERRO,b_intacto=b.zona.en_juego,own_activo=own.zona.en_juego,alt_intacto=alt.zona is Z.CEMENTERIO,enemy_intacto=enemy.zona is Z.CEMENTERIO,
               buscadas=sum(x.zona is Z.DESTIERRO for x in dests),robo=len(g.state.jugadores[j].mano)-hand0)
    if found:
        lotes=[e.datos.get("n") for e in g.log.events[robo_inicio:] if e.tipo=="robar" and e.jugador==j]
        out["robo_lotes"]=lotes
        if kind=="robar":
            out["robo"]=lotes[0] if lotes else 0
            out["robo_fin_turno"]=lotes[1:] in ([],[1])
        else:
            out["control_robo_ordinario"]=lotes in ([],[1])
    return out
for j in (0,1):
 for n in (3178,3179):
    kinds=("buscar_rival","desterrar","declina") if n==3178 else ("robar","poner","declina")
    for k in kinds:
        ex={"arma_equipada":True,"incremento_fuerza":1,"ataque":True}
        if k=="bloqueado":ex.update(bloqueo=True,dano=0,D=False)
        elif k in ("mixta","declina"):
            ex.update(D=False,dano=4)
            if k=="declina":ex.update(declinacion_ejercida=True)
        else:
            ex.update(D=True,dano=4,modo_A=True)
            if k not in ("buscar_rival","robar"):ex.update(publico_A=True)
            if k=="buscar_rival":ex.update(privada_D=True,buscadas=3,b_intacto=True)
            if k=="desterrar":ex.update(a_dest=True,b_intacto=True)
            if k=="poner":ex.update(own_activo=True,alt_intacto=True,enemy_intacto=True)
            if k=="robar":ex.update(robo=2,robo_fin_turno=True)
            else:ex.update(control_robo_ordinario=True)
            if k=="caduca":ex.update(b_intacto=True) if n==3178 else ex.update(own_activo=False,alt_intacto=True,enemy_intacto=True)
            if k=="cancelado":
                ex.update(cancelar_ofrecido=True)
                ex.update(a_dest=False,b_intacto=True) if n==3178 else ex.update(own_activo=False,alt_intacto=True,enemy_intacto=True)
        ex.update(consulta_pura=True,activacion_ticket=True,declinar_ofrecido=True)
        if k=="declina":ex.update(declinacion_ticket=True)
        else:
            ex.update(modos_ticket=True,modos_exactos=True,D_publico=True,D_blanco_exacto=True,rival_no_ve_mano=True,propio_no_ve_mano_rival=True,ninguna_identidad_castillo=True)
            if k in ("desterrar","poner"):ex.update(blancos_ticket=True,paridad_blancos=True,blanco_legal=True,blanco_ilegal=True,ilegal_rechazo_puro=True,blanco_ticket_elegido=True)
        cases_ui.append(Caso(f"ONY-ORPUI-{n}-{k}-J{j}",n,f"O{n}/programa/0 combate real {k}",DAR,ex,lambda j=j,n=n,k=k:_run_ui(j,n,k),"regresion","arma_dano_combate_modos"))
assert len(cases_ui)==12

cases_neg=[]
DAR="Transcripcion SQL exacta ONY ORP 04/05 y DAR Imperio abril 2026 §§7.3 A-D-E, C combate y objetivos; no ruling nominal nuevo."
def _run_neg(j,n,kind):
    r=1-j;g=escena(j,oro=6,otro=5)
    h=poner(j,3021,Z.LINEA_DEFENSA,N);w=poner(j,n,Z.MANO,N)
    if kind=="mixta":poner(j,3002,Z.LINEA_DEFENSA,N)
    a=poner(r,3265,Z.LINEA_DEFENSA,N);b=poner(r,3265,Z.LINEA_DEFENSA,N)
    own=poner(j,3265,Z.CEMENTERIO,N);alt=poner(j,3265,Z.CEMENTERIO,N)
    enemy=poner(r,3265,Z.CEMENTERIO,N)
    fresh=poner(r,3306,Z.MANO,N)
    secreta=poner(j,3306,Z.MANO,N)
    # Blocker is a real Ally; only one selected attack.
    blocker=poner(r,3002,Z.LINEA_DEFENSA,N) if kind=="bloqueado" else None
    cancel=poner(r,4253,Z.MANO,TT) if kind=="cancelado" else None
    deck_extra=[poner(r,3306,Z.CASTILLO,N) for _ in range(6)]
    before_force=g.fuerza_efectiva(h)
    abrir(g,w,obj=h);route(g,cap=60)
    equipped=w.uid in h.armas and w.zona.en_juego
    force=g.fuerza_efectiva(h)
    turno0=g.state.turno;q0=len(g.log.events);hand0=len(g.state.jugadores[j].mano)
    aa,rej=select_attack(g,h)
    out={"arma_equipada":equipped,"incremento_fuerza":force-before_force,"ataque":aa}
    if not aa:return out
    stop=lambda q:isinstance(resp(q),MarcoHabilidad) and resp(q).fuente==w.uid
    mode=("buscar_castillo" if kind.startswith("buscar") else "desterrar_coste_3") if n==3178 else ("robar_dos" if kind=="robar" else "poner_aliado")
    dests=tuple(deck_extra[-3:])
    prefs=tuple(x.uid for x in dests) if kind.startswith("buscar") else ((a.uid,) if n==3178 else (own.uid,))
    modes=("no","declinar") if kind=="declina" else ("si","aceptar",mode,"castillo_rival")
    hist=[];block_actual=False;found=False
    for _ in range(60):
        if g.elecciones:
            focus=lambda q:bool(q.elecciones and (q.elecciones[0].clave.startswith("dano_combate:declarar_entrada:") or q.elecciones[0].clave.startswith("habilidad_modo:") or (q.elecciones[0].tipo.value=="cartas" and ("orb_ballesta_mesa" in q.elecciones[0].clave or "orb_baston_cem" in q.elecciones[0].clave))))
            hist+=route(g,prefs=prefs,modes=modes,before=lambda q:stop(q) or focus(q),cap=70)
            if focus(g):
                e=g.elecciones[0];aa=actos(g)
                pure=(E.huella(g),g.rng.getstate(),len(g.log.events),E._contar_estado(g))
                all_tickets=todos_visibles(g,aa)==len(aa)
                pure_after=(E.huella(g),g.rng.getstate(),len(g.log.events),E._contar_estado(g))
                out["consulta_pura"]=out.get("consulta_pura",True) and pure==pure_after
                if e.clave.startswith("dano_combate:declarar_entrada:"):
                    choices=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
                    out.update(activacion_ticket=all_tickets,declinar_ofrecido=any(not x.uids for x in choices))
                    a0=min(choices,key=lambda x:len(x.uids)) if kind=="declina" else max(choices,key=lambda x:len(x.uids))
                    selected=elegir(g,a0)
                    if kind=="declina":out.update(declinacion_ejercida=not a0.uids,declinacion_ticket=selected)
                    continue
                if e.clave.startswith("habilidad_modo:"):
                    opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION]
                    out.update(modos_ticket=all_tickets,modos_exactos={x.eleccion for x in opts}==({"buscar_castillo","desterrar_coste_3"} if n==3178 else {"poner_aliado","robar_dos"}))
                    a0=next(x for x in opts if x.eleccion==mode)
                    ses=S(g,j);o=ses.observar();dd=ses._decision()
                    row=next((x for x in o.get("opciones",[]) if dd.opciones.get(x["id"])==a0),None)
                    otro=next((x for x in o.get("opciones",[]) if dd.opciones.get(x["id"])!=a0),None)
                    if row is None or otro is None:
                        out.update(ticket_cruzado_rechazo_puro=False,alternativo_vencido_rechazo_puro=False)
                        chosen=elegir(g,a0)
                    else:
                        sig=lambda:(E.huella(g),g.rng.getstate(),len(g.log.events),E._contar_estado(g))
                        before=sig()
                        rejected=E._rpc(S(g,r),o,"elegir",id=otro["id"])
                        out["ticket_cruzado_rechazo_puro"]=rejected.get("tipo")=="rechazada" and before==sig()
                        chosen=E._rpc(ses,o,"elegir",id=row["id"]).get("tipo")=="aplicada"
                        E._auto(g);before=sig()
                        stale=E._rpc(ses,o,"elegir",id=otro["id"])
                        out["alternativo_vencido_rechazo_puro"]=stale.get("tipo")=="rechazada" and before==sig()
                    hist.append({"tomada":mode,"ticket":chosen})
                    continue
                choices=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
                target=a if n==3178 else own
                forbidden=fresh if n==3178 else enemy
                out.update(blancos_ticket=all_tickets,paridad_blancos={tuple(x.uids) for x in choices}=={(uid,) for uid in e.candidatos},blanco_legal=target.uid in e.candidatos,blanco_ilegal=forbidden.uid not in e.candidatos,ilegal_rechazo_puro=invalida(g,Action.elegir_cartas((forbidden.uid,))))
                elegido=next(x for x in choices if x.uids==(target.uid,))
                out["blanco_ticket_elegido"]=elegir(g,elegido)
                continue
            if stop(g):found=True;break
            continue
        if g.state.terminada or g.state.tp is TP.FASE_FINAL_LIBRE or g.state.turno!=turno0:break
        acts=actos(g)
        blocks=[x for x in acts if x.tipo is A.DECLARAR_BLOQUEO and (tuple(x.pares)==((blocker.uid,h.uid),) if blocker else not x.pares)]
        if blocks:
            block_actual=bool(blocker);elegir(g,blocks[0]);continue
        normal=next((x for x in acts if x.tipo in (A.PASAR_PRIORIDAD,A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO)),None)
        if normal:elegir(g,normal);continue
        tt=g.state.tp;E._auto(g)
        if not g.elecciones and tt is g.state.tp:break
    selected_before=any(x.get("tomada")==mode for x in hist)
    out.update(D=found,modo_A=selected_before,bloqueo=block_actual,dano=dano_evento(g,r,q0))
    if found:
        hand0=len(g.state.jugadores[j].mano); robo_inicio=len(g.log.events)  # D before effect
        m=resp(g);caps={x.get("uid") for x in m.objetivos}
        out["publico_A"]=(a if n==3178 else own).uid in caps
        v=S(g,r);obs=v.observar();dec=v._decision();ctx=obs.get("responde_a") or {}
        target=a if n==3178 else own
        target_ref=dec.vista.por_uid.get(target.uid)
        target_mode=kind not in ("buscar_rival","robar")
        out.update(D_publico=ctx.get("tipo")=="habilidad_publica" and ctx.get("numero")==str(n) and ctx.get("edicion")=="onyria" and ctx.get("modo")==mode,
            D_blanco_exacto=(target_ref is not None and set(ctx.get("objetivos_publicos") or ())=={target_ref}) if target_mode else not ctx.get("objetivos_publicos"),
            rival_no_ve_mano=(secreta.uid not in dec.vista.por_uid),propio_no_ve_mano_rival=(fresh.uid not in proyectar_asiento(g,j).por_uid),ninguna_identidad_castillo=all(x.uid not in dec.vista.por_uid and x.uid not in proyectar_asiento(g,j).por_uid for x in dests))
        out["privada_D"]=not any(x.uid in proyectar_asiento(g,r).por_uid or x.uid in caps for x in dests)
        if kind=="fuente_sale":
            # Counterfactual only: after D accepted, source moves to private zone.
            # Do not adjudicate whether this cancels the already-declared ability.
            g.state.mover(w,Z.MANO,razon="fixture_fuente_ORP_sale_D")
            new=S(g,r);o2=new.observar();d2=new._decision();ctx2=o2.get("responde_a") or {}
            out["fuente_no_reidentificada"]=w.uid not in d2.vista.por_uid and (not ctx2.get("fuente") or ctx2.get("fuente") in d2.vista.por_ref)
            out["mano_ajena_no_visible"]=secreta.uid not in d2.vista.por_uid
        if kind=="caduca":
            target=a if n==3178 else own
            g.state.mover(target,Z.DESTIERRO,razon="fixture_publico_objetivo_caduca_durante_D")
            new=S(g,r);o2=new.observar();d2=new._decision();ctx2=o2.get("responde_a") or {}
            out["blanco_vencido_excluido"]=not ctx2.get("objetivos_publicos")
            out["blanco_vencido_contado"]=ctx2.get("objetivos_publicos_vencidos")==1
        if kind=="cancelado":
            ok=bool(actos(g,cancel.uid,A.JUGAR_CARTA));out["cancelar_ofrecido"]=ok
            if ok:abrir(g,cancel)
        hist+=route(g,prefs=tuple(x.uid for x in dests) if kind.startswith("buscar") else ((b.uid,a.uid) if n==3178 and kind=="caduca" else (alt.uid,own.uid) if n==3179 and kind=="caduca" else prefs),modes=modes,cap=70)
    out.update(a_dest=a.zona is Z.DESTIERRO,b_intacto=b.zona.en_juego,own_activo=own.zona.en_juego,alt_intacto=alt.zona is Z.CEMENTERIO,enemy_intacto=enemy.zona is Z.CEMENTERIO,
               buscadas=sum(x.zona is Z.DESTIERRO for x in dests),robo=len(g.state.jugadores[j].mano)-hand0)
    if found:
        lotes=[e.datos.get("n") for e in g.log.events[robo_inicio:] if e.tipo=="robar" and e.jugador==j]
        out["robo_lotes"]=lotes
        if kind=="robar":
            out["robo"]=lotes[0] if lotes else 0
            out["robo_fin_turno"]=lotes[1:] in ([],[1])
        else:
            out["control_robo_ordinario"]=lotes in ([],[1])
    return out
for j in (0,1):
 for n in (3178,3179):
    kinds=("caduca","fuente_sale")
    for k in kinds:
        ex={"arma_equipada":True,"incremento_fuerza":1,"ataque":True}
        if k=="bloqueado":ex.update(bloqueo=True,dano=0,D=False)
        elif k in ("mixta","declina"):
            ex.update(D=False,dano=4)
            if k=="declina":ex.update(declinacion_ejercida=True)
        else:
            ex.update(D=True,dano=4,modo_A=True)
            if k not in ("buscar_rival","robar"):ex.update(publico_A=True)
            if k=="buscar_rival":ex.update(privada_D=True,buscadas=3,b_intacto=True)
            if k=="desterrar":ex.update(a_dest=True,b_intacto=True)
            if k=="poner":ex.update(own_activo=True,alt_intacto=True,enemy_intacto=True)
            if k=="robar":ex.update(robo=2,robo_fin_turno=True)
            else:ex.update(control_robo_ordinario=True)
            if k=="caduca":ex.update(b_intacto=True) if n==3178 else ex.update(own_activo=False,alt_intacto=True,enemy_intacto=True)
            if k=="cancelado":
                ex.update(cancelar_ofrecido=True)
                ex.update(a_dest=False,b_intacto=True) if n==3178 else ex.update(own_activo=False,alt_intacto=True,enemy_intacto=True)
        if k=="fuente_sale":
            # Only public authorization, not outcome of changing source.
            ex.pop("control_robo_ordinario",None)
            ex.update(fuente_no_reidentificada=True,mano_ajena_no_visible=True)
        if k=="caduca":
            ex.update(blanco_vencido_excluido=True,blanco_vencido_contado=True)
        ex.update(ticket_cruzado_rechazo_puro=True,alternativo_vencido_rechazo_puro=True)
        ex.update(consulta_pura=True,activacion_ticket=True,declinar_ofrecido=True)
        if k=="declina":ex.update(declinacion_ticket=True)
        else:
            ex.update(modos_ticket=True,modos_exactos=True,D_publico=True,D_blanco_exacto=True,rival_no_ve_mano=True,propio_no_ve_mano_rival=True,ninguna_identidad_castillo=True)
            if k in ("desterrar","poner","caduca","fuente_sale"):ex.update(blancos_ticket=True,paridad_blancos=True,blanco_legal=True,blanco_ilegal=True,ilegal_rechazo_puro=True,blanco_ticket_elegido=True)
        cases_neg.append(Caso(f"ONY-ORPUI-NEG-{n}-{k}-J{j}",n,f"O{n}/programa/0 combate real {k}",DAR,ex,lambda j=j,n=n,k=k:_run_neg(j,n,k),"regresion","arma_dano_combate_modos"))
assert len(cases_neg)==8

class TestAuditoriaOnyriaORPUI(unittest.TestCase):
    def test_public_modes_targets_and_privacy(self):
        for c in cases_ui:
            with self.subTest(caso=c.identificador):
                obs=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertEqual(obs.get(k),v,(c.identificador,k))
    def test_expiry_and_cross_seat(self):
        for c in cases_neg:
            with self.subTest(caso=c.identificador):
                obs=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertEqual(obs.get(k),v,(c.identificador,k))
if __name__=="__main__":
    unittest.main()