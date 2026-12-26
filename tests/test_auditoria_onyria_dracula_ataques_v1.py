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


import json
step_until=advance
def objetivo_visible(g,cs):
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    obj=o.get("responde_a",{}).get("objetivos_publicos",[])
    full=json.dumps(obj,ensure_ascii=False)
    return sum(bool(d.vista.por_uid.get(c.uid)) and d.vista.por_uid[c.uid] in full for c in cs)

def ensayo(j,n,z,cuantos):
    at=1-j
    g=escena(at,oro=4,otro=4)
    fuente=poner(j,n,z,N)
    aa=[poner(at,3043,Z.LINEA_DEFENSA,N) for _ in range(3)]
    ids={c.uid for c in aa}
    elegidos=aa[:cuantos]
    objetivos={c.uid for c in elegidos}
    # Control legal: before combat no target can be in Linea de Ataque.
    pre=len([a for a in actos(g,fuente.uid,A.ACTIVAR_HABILIDAD)])
    assert step_until(g,TP.DECLARAR_ATAQUE), "no se alcanzó ataque real"
    attack=next((a for a in actos(g,tipo=A.DECLARAR_ATAQUE) if set(a.uids)==ids),None)
    assert attack is not None,"fixture atq"
    s=S(g,at);o=s.observar();d=s._decision()
    direct=next((x for x in o.get("opciones",[]) if d.opciones.get(x["id"])==attack),None)
    if direct is None:
        h=(E.huella(g),g.rng.getstate(),len(g.log.events))
        prep=E._rpc(s,o,"preparar",intencion={"tipo":"declarar_ataque","cartas":[d.vista.por_uid[u] for u in attack.uids]})
        assert prep.get("tipo")=="validada_sin_ejecutar" and h==(E.huella(g),g.rng.getstate(),len(g.log.events))
        direct=prep["opcion"]
    ticket_at=E._rpc(s,o,"elegir",id=direct["id"]).get("tipo")=="aplicada"
    E._auto(g)
    assert step_until(g,TP.DECLARAR_BLOQUEO),"no se alcanzó bloqueo real"
    blk=next((a for a in actos(g,tipo=A.DECLARAR_BLOQUEO) if not a.pares),None)
    assert blk is not None,"fixture bloqueo vacío"
    elegir(g,blk)
    route(g)
    assert g.state.tp is TP.GUERRA_TALISMANES,"fixture guerra"
    if g.quien_decide()!=j:
        elegir(g,actos(g,tipo=A.PASAR_PRIORIDAD)[0])
    assert g.quien_decide()==j
    op=actos(g,fuente.uid,A.ACTIVAR_HABILIDAD)
    out={"pre_vigilia_actor_atacante":pre,"oferta":bool(op),"ticket_atq":ticket_at}
    if not op:return out
    out["ticket_activar"]=elegir(g,op[0])
    # Multi-selector is an independent declaration, before permitting a response.
    if pend(g).get("tipo")=="cartas":
        e=g.elecciones[0]
        out["candidatas_exactas"]=set(e.candidatos)==ids
        out["min_max"]=[e.minimo,e.maximo]
        out["ticket_seleccionar"]=sel(g,elegidos)
    dm=resp(g)
    out["D_antes_de_efecto"]=isinstance(dm,MarcoHabilidad) and dm.fuente==fuente.uid
    if out["D_antes_de_efecto"]:
        out["fuente_desterrada_D"]=fuente.zona is Z.DESTIERRO
        out["ataques_intactos_D"]=set(g.atacantes)==ids
        out["actor_respuesta"]=g.quien_decide()==at
        out["capturas_exactas_D"]={x.get("uid") for x in dm.objetivos}==objetivos
        s=S(g,at);o=s.observar();d=s._decision();ctx=o.get("responde_a") or {}
        out["blancos_publicos_D"]=objetivo_visible(g,elegidos)
        out["descriptor_exacto_D"]=(ctx.get("edicion")=="onyria" and str(ctx.get("numero"))==str(n) and set(ctx.get("objetivos_publicos") or ())=={d.vista.por_uid[u] for u in objetivos})
    inicio=len(g.log.events)
    route(g,prefs=objetivos,cap=60)
    cancelados=[e.datos.get("carta") for e in g.log.events[inicio:] if e.tipo=="ataque_cancelado"]
    out["cancelados_exactos"]=set(cancelados)==objetivos and len(cancelados)==cuantos
    out["no_redireccion"]=all(c.uid not in cancelados for c in aa[cuantos:])
    out["fuente_desterrada_E"]=fuente.zona is Z.DESTIERRO
    return out

cases=[]
for n in (3014,3015):
    for j in (0,1):
        for z in (Z.MANO,Z.CEMENTERIO):
            for nsel in (1,2):
                expected={"oferta":True,"ticket_atq":True,"ticket_activar":True,
                          "candidatas_exactas":True,"min_max":[0,2],"ticket_seleccionar":True,
                          "D_antes_de_efecto":True,"fuente_desterrada_D":True,
                          "ataques_intactos_D":True,"actor_respuesta":True,
                          "blancos_publicos_D":nsel,"capturas_exactas_D":True,"descriptor_exacto_D":True,"cancelados_exactos":True,
                          "no_redireccion":True,"fuente_desterrada_E":True}
                cases.append(Caso(f"ONY-DRACATQ-{n}-J{j}-{z.name}-{nsel}",n,
                    f"O{n}/activadas/1; {z.name}, {nsel} de 3 atacantes",
                    "Texto impreso ONY reimpreso: desterrarlo de tu mano o Cementerio para cancelar el ataque de hasta dos Aliados; DAR Imperio Paso A/D/E, §5 C1-C3.",
                    expected,lambda j=j,n=n,z=z,nsel=nsel:ensayo(j,n,z,nsel),
                    "dirigida","Ataques reales reimpresión Drácula"))

class TestAuditoriaOnyriaDraculaAtaques(unittest.TestCase):
    def test_ataques_y_vista(self):
        for c in cases:
            with self.subTest(caso=c.identificador):
                obs=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertEqual(obs.get(k),v,(c.identificador,k))
if __name__=="__main__":
    unittest.main()