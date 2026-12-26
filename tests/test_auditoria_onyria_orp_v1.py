"""Portable combat ORP04/05 and Dracula attack-cancel reprints. Native fixtures only."""
import unittest
from dataclasses import dataclass
from typing import Callable
from myl.engine import Action,ActionType as A,GameError,Zone as Z,TP,CardType
from myl.engine import continuas as C
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
from plantilla_titanes import colocar_titanes as TT
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_onyria import colocar_onyria as N
from plantilla_libertadores import colocar_libertadores as L
import test_meta_siete_reparaciones as U
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from myl.engine.vista_jugador import proyectar_asiento

@dataclass(frozen=True)
class Caso:
    identificador: str
    impresion: int
    mecanismo: str
    oraculo: str
    esperado: dict
    ejecutar: Callable
    tipo: str="regresion"
    familia: str=""

def escena(j,oro=6,otro=4,siempre=True):
    g=U.setup(j);g.modo_ventana_respuesta="siempre" if siempre else "solo_si_hay_respuesta"
    U.oro(j,oro);U.oro(1-j,otro)
    for k in (0,1):
        for _ in range(8):U.carta(V,k,65,Z.CASTILLO)
    return g
def poner(j,n,z,p=TT):
    return U.carta(p,j,n,z)
def actos(g,uid=None,tipo=None):
    return [a for a in E._legales(g,g.quien_decide()) if (uid is None or a.uid==uid) and (tipo is None or a.tipo is tipo)]
def act(g,a):
    assert a in actos(g),(a.tipo.value,g.state.tp.name,pend(g))
    g.aplicar(a);E._auto(g)
def elegir(g,a):
    """Emite por JSONL el ticket real si el puente lo proyecta; si no, usa árbitro para observar ejecución."""
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    row=next((q for q in o.get("opciones",[]) if d.opciones.get(q["id"])==a),None)
    if row is None:act(g,a);return False
    rec=E._rpc(s,o,"elegir",id=row["id"])
    assert rec["tipo"]=="aplicada",rec.get("tipo")
    E._auto(g);return True
def todos_visibles(g,aa):
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    m=[d.opciones[q["id"]] for q in o.get("opciones",[]) if q["id"] in d.opciones]
    return sum(a in m for a in aa)
def vista(g,j=None):
    return S(g,g.quien_decide() if j is None else j).observar()
def pend(g):
    if not g.elecciones:return {}
    e=g.elecciones[0]
    return {"tipo":e.tipo.value,"clave":e.clave,"actor":e.jugador,"privada":e.privada,
            "min":e.minimo,"max":e.maximo,"n":len(e.candidatos),
            "opciones":tuple(e.opciones)}
def abrir(g,c,*,ex=None,alt=None,obj=None,modo=None):
    aa=actos(g,c.uid,A.JUGAR_CARTA)
    if ex is not None:aa=[a for a in aa if a.via_exhumar==ex]
    if alt is not None:aa=[a for a in aa if a.sin_coste==alt]
    if obj is not None:
        q=[a for a in aa if a.objetivo==obj.uid]
        if q: aa=q
    if modo:
        q=[a for a in aa if getattr(a,"modo_talisman",None)==modo]
        if q: aa=q
    assert aa,(g.db.get(c.def_id).numero,pend(g),g.state.tp.name,g.quien_decide())
    return aa[0],elegir(g,aa[0])
def pasar(g,n=1):
    for i in range(n):
        assert pend(g).get("tipo")=="respuesta",pend(g)
        act(g,Action.no_responder())
def drenar(g,prefer=(),modos=(),maximo=25):
    """Completa solamente continuaciones, nunca un punto de turno libre."""
    arr=[]
    for i in range(maximo):
        if not g.elecciones:return arr
        p=g.elecciones[0];arr.append(p.tipo.value)
        if p.tipo.value=="respuesta":pasar(g)
        elif p.tipo.value=="orden":
            act(g,actos(g,tipo=A.ELEGIR_ORDEN)[0])
        elif p.tipo.value=="opcion":
            q=actos(g,tipo=A.ELEGIR_OPCION)
            assert q
            u=next((a for a in q if a.eleccion in modos),None)
            if u is None:u=next((a for a in q if a.eleccion in ("no","pasar","declinar")),q[0])
            elegir(g,u)
        elif p.tipo.value=="cartas":
            aa=actos(g,tipo=A.ELEGIR_CARTAS);assert aa
            opts=[a for a in aa if any(u in a.uids for u in prefer)]
            a=max(opts,key=lambda a:(sum(u in prefer for u in a.uids),-len(a.uids))) if opts else min(aa,key=lambda a:len(a.uids))
            elegir(g,a)
        else:raise AssertionError(("continuación fuera de alcance",pend(g)))
    raise AssertionError(("drenaje",arr))
def sel(g,cs,*,por_puente=True):
    e=g.elecciones[0];assert e.tipo.value=="cartas",pend(g)
    expected=set(x.uid if hasattr(x,"uid") else x for x in cs)
    seen=[]
    while g.elecciones and g.elecciones[0] is e:
        aa=actos(g,tipo=A.ELEGIR_CARTAS)
        direct=next((a for a in aa if set(a.uids)==expected),None)
        if direct:
            seen.append(elegir(g,direct) if por_puente else (act(g,direct) or False))
            if g.elecciones and g.elecciones[0] is e:
                assert e.eleccion_uids and set(e.eleccion_uids)==expected
                a=next(x for x in actos(g,tipo=A.ELEGIR_CARTAS) if set(x.uids)==expected)
                seen.append(elegir(g,a) if por_puente else (act(g,a) or False))
            break
        a=next((a for a in aa if set(e.eleccion_uids)<set(a.uids)<=expected),None)
        assert a,(len(expected),pend(g),len(aa))
        seen.append(elegir(g,a) if por_puente else (act(g,a) or False))
    assert not g.elecciones or g.elecciones[0] is not e
    return all(seen)
def invalida(g,a):
    h=(E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events))
    try:g.aplicar(a)
    except (GameError,ValueError):
        return h==(E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events))
    return False

def resp(g):
    return g._marco_por_id(g.elecciones[0].marco) if pend(g).get("tipo")=="respuesta" else None
def nums(g, cs):
    return [int(g.db.get(g.state.get(u).def_id).numero) for u in cs]
def fzona(g,c):
    return c.zona.value
def stage(g):
    m=resp(g)
    return (g.quien_decide(),pend(g).get("tipo"),getattr(m,"uid",None),getattr(m,"clave",None))
def select(g,a):
    aa=actos(g,tipo=A.ELEGIR_OPCION)
    assert len(q:=[x for x in aa if x.eleccion==a])==1,(a,pend(g))
    return elegir(g,q[0])
def route(g,*,prefs=(),modes=(),before=None,cap=32):
    """Avanza solo continuaciones. Registra qué ramas se tomaron y si tuvieron ticket."""
    hist=[]
    for _ in range(cap):
        if before and before(g):return hist
        if not g.elecciones:return hist
        e=g.elecciones[0]
        aa=actos(g)
        kind=e.tipo.value
        data={"tipo":kind,"clave":e.clave,"asiento":e.jugador,"privada":e.privada,"min":e.minimo,"max":e.maximo}
        if kind=="respuesta":
            m=resp(g)
            data["marco"]=type(m).__name__
            data["uid_marco"]=getattr(m,"uid",None)
            data["clave_marco"]=getattr(m,"clave",None)
            data["opciones_no_paso"]=[(x.tipo.name,x.uid) for x in aa if x.tipo is not A.NO_RESPONDER]
            pasar(g)
        elif kind=="orden":
            a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
            data["ticket"]=elegir(g,a)
        elif kind=="opcion":
            opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION]
            assert opts, (pend(g),stage(g))
            a=next((q for h in modes for q in opts if q.eleccion==h),opts[0])
            data["disponibles"]=[q.eleccion for q in opts]
            data["tomada"]=a.eleccion;data["ticket"]=elegir(g,a)
        elif kind=="cartas":
            cards=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
            assert cards, (pend(g),stage(g))
            if e.parametro in ("declaracion_disparadores","declaracion_salida"):
                a=max(cards,key=lambda z:len(z.uids))
            else:
                om={c:i for i,c in enumerate(prefs)}
                a=max(cards,key=lambda q:(sum(u in om for u in q.uids),-sum(om.get(u,100) for u in q.uids),-len(q.uids)))
            data["eleccion"]=list(a.uids)
            data["candidatas"]=len(e.candidatos)
            data["ticket"]=elegir(g,a)
        else:raise AssertionError((kind,pend(g),stage(g)))
        hist.append(data)
    raise AssertionError((stage(g),hist[-6:]))


DAR="DAR abril 2026 §7.3 A elegir efecto/objetivos, B Mostrar coste; Hasta (líneas846–847) elige 0 o más objetivos A. Texto impreso ONY3006/3166 y 3132/3231; N coste en juego conserva fórmula anterior. https://blog.myl.cl/como-jugar-imperio/"
def advance(g,tp):
    for _ in range(45):
        if g.state.tp is tp and not g.elecciones:return True
        if g.elecciones:route(g,cap=60);continue
        if g.state.terminada:return False
        aa=actos(g);a=next((a for a in aa if a.tipo in (A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO,A.OMITIR_BATALLA)),None)
        if a is not None:elegir(g,a);continue
        before=g.state.tp;E._auto(g)
        if not g.elecciones and g.state.tp is before:return False
    return False
def select_attack(g,t):
    if not advance(g,TP.DECLARAR_ATAQUE):return False,False
    aa=[a for a in actos(g,tipo=A.DECLARAR_ATAQUE) if a.uids==(t.uid,)]
    if not aa:return False,invalida(g,Action.atacar([t.uid]))
    elegir(g,aa[0]);return True,False
def damage(g):
    # Stop at Fase Final or first automatic turn transition (no optional window legitimately opens).
    turno=g.state.turno
    for _ in range(45):
        if g.elecciones:route(g,cap=70);continue
        if g.state.tp is TP.FASE_FINAL_LIBRE or g.state.terminada or g.state.turno==turno+1:return True
        aa=actos(g);a=next((x for x in aa if x.tipo is A.DECLARAR_BLOQUEO and not x.pares),None)
        if a is None:a=next((x for x in aa if x.tipo in (A.PASAR_PRIORIDAD,A.CERRAR_VENTANA_FASE)),None)
        if a is not None:elegir(g,a);continue
        before=g.state.tp;E._auto(g)
        if not g.elecciones and g.state.tp is before:return False
    return False
def dano_evento(g,j,desde):
    ev=[e for e in g.log.events[desde:] if e.tipo=="danar_castillo" and e.jugador==j]
    assert all(e.datos.get("aplicado")==len(e.datos.get("cartas",[])) for e in ev),ev
    return sum(e.datos["aplicado"] for e in ev)

cases=[]
DAR="Transcripcion SQL exacta ONY ORP 04/05 y DAR Imperio abril 2026 §§7.3 A-D-E, C combate y objetivos; no ruling nominal nuevo."
def _test_orp(j,n,kind):
    r=1-j;g=escena(j,oro=6,otro=5)
    h=poner(j,3021,Z.LINEA_DEFENSA,N);w=poner(j,n,Z.MANO,N)
    if kind=="mixta":poner(j,3002,Z.LINEA_DEFENSA,N)
    a=poner(r,3265,Z.LINEA_DEFENSA,N);b=poner(r,3265,Z.LINEA_DEFENSA,N)
    own=poner(j,3265,Z.CEMENTERIO,N);alt=poner(j,3265,Z.CEMENTERIO,N)
    enemy=poner(r,3265,Z.CEMENTERIO,N)
    fresh=poner(r,3306,Z.MANO,N)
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
            decl=lambda q:bool(q.elecciones and q.elecciones[0].parametro=="declaracion_disparadores" and q.elecciones[0].clave.startswith("dano_combate:"))
            hist+=route(g,prefs=prefs,modes=modes,before=lambda q:stop(q) or (kind=="declina" and decl(q)),cap=70)
            if kind=="declina" and decl(g):
                choices=[x for x in actos(g,tipo=A.ELEGIR_CARTAS) if not x.uids]
                assert len(choices)==1,pend(g)
                out["declinacion_ejercida"]=True
                out["declinacion_ticket"]=elegir(g,choices[0])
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
        out["privada_D"]=not any(x.uid in proyectar_asiento(g,r).por_uid or x.uid in caps for x in dests)
        if kind=="caduca":
            target=a if n==3178 else own
            g.state.mover(target,Z.DESTIERRO,razon="fixture_publico_objetivo_caduca_durante_D")
        if kind=="cancelado":
            ok=bool(actos(g,cancel.uid,A.JUGAR_CARTA));out["cancelar_ofrecido"]=ok
            if ok:abrir(g,cancel)
        hist+=route(g,prefs=tuple(x.uid for x in dests) if kind.startswith("buscar") else ((b.uid,a.uid) if n==3178 and kind=="caduca" else (alt.uid,own.uid) if n==3179 and kind=="caduca" else prefs),modes=modes,cap=70)
    out.update(a_dest=a.zona is Z.DESTIERRO,b_intacto=b.zona.en_juego,own_activo=own.zona.en_juego,alt_intacto=alt.zona is Z.CEMENTERIO,enemy_intacto=enemy.zona is Z.CEMENTERIO,
               buscadas=sum(x.zona is Z.DESTIERRO for x in dests),robo=len(g.state.jugadores[j].mano)-hand0,trace=hist)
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
    kinds=("buscar_rival","desterrar","caduca","cancelado","mixta","bloqueado","declina") if n==3178 else ("robar","poner","caduca","cancelado","mixta","bloqueado","declina")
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
        cases.append(Caso(f"ONY-ORB-NUEVO-{n}-{k}-J{j}",n,f"O{n}/programa/0 combate real {k}",DAR,ex,lambda j=j,n=n,k=k:_test_orp(j,n,k),"regresion","arma_dano_combate_modos"))
assert len(cases)==28

class TestAuditoriaOnyriaORP(unittest.TestCase):
    def test_orp_combate_real(self):
        for c in cases:
            with self.subTest(caso=c.identificador):
                obs=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertEqual(obs.get(k),v,(c.identificador,k))
if __name__=="__main__":
    unittest.main()