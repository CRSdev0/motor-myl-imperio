"""Portable audit DHEI: exact physical impressions and H1/H773 directed scenarios.
DAR A/B/D/E stable captures, local interpretation for shrinking dynamic E cap.
Synthetic state alterations isolate expiry, not assertions of a playable nested response.
No job or external audit files required; fixtures only, no SQLite mutation.
"""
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
from myl.engine.marcos import MarcoHabilidad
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
def h(g,c):return isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==c.uid
def caps(g):return {x.get('uid') for x in resp(g).objetivos if isinstance(x,dict)} if resp(g) else set()
def reveal(g,k):return [e.datos.get('uid') for e in g.log.events[k:] if e.tipo=='mostrar_carta']
def play(g,c,mode=None):
    aa=actos(g,c.uid,A.JUGAR_CARTA);assert aa,(c.uid,pend(g));m=[a for a in aa if getattr(a,'modo_talisman',None)==mode];elegir(g,(m or aa)[0])

def dhampir(j,n,event,kind):
    r=1-j;g=escena(j,oro=6,otro=5);zone=Z.MANO if event=='etb' else Z.LINEA_ATAQUE if event=='ataque' else Z.LINEA_DEFENSA
    f=poner(j,n,zone,N);show=poner(j,3060,Z.MANO,N);decoy=poner(j,3012,Z.MANO,N);v=poner(r,3007,Z.LINEA_DEFENSA,N);alt=poner(r,3007,Z.LINEA_DEFENSA,N);sheut=poner(r,3382,Z.MANO,N)
    if kind=='sin_mostrar':g.state.mover(show,Z.CEMENTERIO,razon='fixture_sin_mostrar')
    k=len(g.log.events);before=len(g.state.jugadores[j].mano)-(1 if event=='etb' else 0)
    if event=='etb':play(g,f)
    elif event=='salida':g.destruir(f,fuente=v,razon='fixture_evento_salida')
    else:g.disparar_evento_lote('ataque',[f])
    mode='robar' if kind=='roba' else 'desterrar';wanted=(show.uid,) if kind in ('roba','cero') else (show.uid,v.uid)
    # Stop at every exact public declaration, BEFORE choosing or revealing the B card.
    decl=lambda q:bool(q.elecciones and ('habilidad_modo:' in q.elecciones[0].clave or 'dhampir_mesa' in q.elecciones[0].clave))
    tr=route(g,prefs=wanted,modes=(mode,),before=lambda q:h(q,f) or decl(q),cap=45);public=[]
    for _ in range(4):
        if not decl(g):break
        e=g.elecciones[0];public.append({'key':e.clave,'actor':e.jugador,'privada':e.privada,'sin_show':show.uid not in reveal(g,k),'sin_fuga':show.uid not in proyectar_asiento(g,r).por_uid,'tickets':todos_visibles(g,actos(g))==len(actos(g))})
        if e.tipo.value=='opcion':
            a=next((a for a in actos(g,tipo=A.ELEGIR_OPCION) if a.eleccion==mode),None);assert a,(mode,e.opciones);elegir(g,a)
        else:sel(g,() if kind=='cero' else (v.uid,))
        tr+=route(g,prefs=wanted,modes=(mode,),before=lambda q:h(q,f) or decl(q),cap=45)
    window=h(g,f);cap=caps(g);out={'D':window,'modo_A':any('habilidad_modo' in x['key'] for x in public),'orden_AB':bool(public and all(x['sin_show'] and x['sin_fuga'] and x['actor']==j and not x['privada'] for x in public)),'ui_A':bool(public and all(x['tickets'] for x in public)),'objetivo_A':v.uid in cap,'captura0':not cap.intersection({v.uid,alt.uid}),'mostrada_B':reveal(g,k).count(show.uid)==1,'decoy_no_mostrada':decoy.uid not in reveal(g,k),'viva_D':v.zona.en_juego}
    if kind=='stale' and window:g.state.mover(v,Z.MANO,razon='fixture_blanco_sale_D')
    if kind=='cancel' and window:
        out['sheut_oferta']=bool(actos(g,sheut.uid,A.JUGAR_CARTA))
        if out['sheut_oferta']:play(g,sheut,'cancelar')
    tr+=route(g,prefs=wanted,modes=(mode,'cancelar'),cap=60)
    out.update(desterrada=v.zona is Z.DESTIERRO,alternativa_intacta=alt.zona.en_juego,mano_conservada=show.zona is (Z.CEMENTERIO if kind=='sin_mostrar' else Z.MANO),robo=len(g.state.jugadores[j].mano)-before,trace=tr,declaraciones=public)
    return out

def eistibus(j,n,kind):
    r=1-j;g=escena(j,oro=2,otro=3);f=poner(j,n,Z.LINEA_DEFENSA,N);other=poner(j,3060 if kind=='coste1' else 3088 if kind=='coste3' else 3007,Z.LINEA_DEFENSA,N);foreign=poner(r,3306,Z.CEMENTERIO,N);cem=[poner(j,3306,Z.CEMENTERIO,N) for _ in range(5)];alt=poner(r,3007,Z.LINEA_DEFENSA,N)
    aura=None
    if kind in ('efectivo','cambia_N'):aura=poner(j,13,Z.LINEA_DEFENSA,V)
    if kind=='cupo1':poner(j,1050,Z.LINEA_DEFENSA,D);g.state.jugadores[j].barajadas_cementerio_este_turno=2
    expectedN=1 if kind=='coste1' else 3 if kind in ('coste3','efectivo','cambia_N') else 2
    capA=1 if kind=='cupo1' else expectedN
    realN=g.coste_en_juego(other);before=len(g.state.jugadores[r].castillo)
    wanted=tuple(x.uid for x in cem[:capA]) if kind!='cero' else tuple()
    ds=g._activadas_de(f);aa=[a for a in actos(g,f.uid,A.ACTIVAR_HABILIDAD) if 'eistibus_bota' in ds[0 if a.objetivo is None else a.objetivo]['clave']];assert aa,(n,pend(g));act_ticket=todos_visibles(g,aa)==len(aa);elegir(g,aa[0])
    step=lambda q:bool(q.elecciones and 'eistibus_cem' in q.elecciones[0].clave)
    tr=route(g,prefs=(other.uid,*wanted),before=lambda q:h(q,f) or step(q),cap=45);out={'N':realN,'selector_A':step(g),'ticket_act':act_ticket}
    if step(g):
        e=g.elecciones[0];out.update(maximo=e.maximo,ui_A=todos_visibles(g,actos(g,tipo=A.ELEGIR_CARTAS))==len(actos(g,tipo=A.ELEGIR_CARTAS)),rival_excluido=foreign.uid not in e.candidatos,exceso_rechazado=invalida(g,Action.elegir_cartas(tuple(x.uid for x in cem[:capA+1]))) if capA+1<=len(cem) else True)
        sel(g,wanted);tr+=route(g,before=lambda q:h(q,f),cap=35)
    window=h(g,f);cap=caps(g);out.update(D=window,otra_A=other.uid in cap,cem_A=len(cap.intersection({x.uid for x in cem})),sin_botar_D=len(g.state.jugadores[r].castillo)==before)
    if kind=='cambia_N' and window and aura:g.state.mover(aura,Z.CEMENTERIO,razon='fixture_aura_sale_D')
    if kind=='otra_sale' and window:g.state.mover(other,Z.MANO,razon='fixture_otra_sale_D')
    if kind=='cem_sale' and window:g.state.mover(cem[0],Z.MANO,razon='fixture_cem_sale_D')
    lim=lambda q:bool(q.elecciones and q.elecciones[0].clave.startswith('eistibus_cupo_E:'))
    tr+=route(g,prefs=wanted,before=lim,cap=50)
    if lim(g):
        e=g.elecciones[0];out.update(subset_E=True,subset_solo_A=set(e.candidatos)==set(wanted),
            subset_max=e.maximo,subset_min=e.minimo,subset_ui=todos_visibles(g,actos(g,tipo=A.ELEGIR_CARTAS))==len(actos(g,tipo=A.ELEGIR_CARTAS)),
            subset_rechazo=invalida(g,Action.elegir_cartas((cem[4].uid,))))
        elegidas=tuple(wanted[-e.maximo:]) if e.maximo else ()
        sel(g,elegidas);tr+=route(g,cap=50)
        out['subset_respeta_eleccion']=all((x.zona is Z.CASTILLO)==(x.uid in elegidas) for x in cem)
    out.update(botadas=before-len(g.state.jugadores[r].castillo),barajadas=sum(x.zona is Z.CASTILLO for x in cem),otra_intacta=alt.zona.en_juego,foreign_intacto=foreign.zona is Z.CEMENTERIO,alternativas_intactas=all(x.zona is Z.CEMENTERIO for x in cem if x.uid not in wanted),selector_E=any(x.get('clave','').startswith('barajar:') for x in tr),trace=tr);return out
cases=[]
for j in (0,1):
 for n in (3006,3166):
    for event,i in (('ataque',0),('etb',1),('salida',2)):
        for kind in ('normal','roba','cero','stale'):
            ex={'D':True,'modo_A':True,'orden_AB':True,'ui_A':True,'objetivo_A':kind in ('normal','stale'),'captura0':kind in ('roba','cero'),'mostrada_B':True,'decoy_no_mostrada':True,'viva_D':True,'desterrada':kind=='normal','alternativa_intacta':True,'mano_conservada':True,'robo':2 if kind=='roba' else 0}
            cases.append(Caso(f"ODHEI-{n}-{event}-{kind}-J{j}",n,f"O{n}/programa/{i}/modos_declaracion/{int(kind=='roba')} {event} {kind}",DAR,ex,lambda j=j,n=n,e=event,k=kind:dhampir(j,n,e,k),'regresion','dhampir-A-B'))
    for kind in ('sin_mostrar','cancel'):
        ex={'D':False,'mostrada_B':False,'desterrada':False,'alternativa_intacta':True} if kind=='sin_mostrar' else {'D':True,'modo_A':True,'orden_AB':True,'ui_A':True,'objetivo_A':True,'mostrada_B':True,'sheut_oferta':True,'desterrada':False,'alternativa_intacta':True,'mano_conservada':True}
        cases.append(Caso(f"ODHEI-{n}-ataque-{kind}-J{j}",n,f"O{n}/programa/0 {kind}",DAR,ex,lambda j=j,n=n,k=kind:dhampir(j,n,'ataque',k),'regresion','dhampir-A-B'))
 for n in (3132,3231):
    for kind in ('coste1','coste3','efectivo','cero','cem_sale','cupo1','otra_sale','cambia_N'):
        nominalN=1 if kind=='coste1' else 3 if kind in ('coste3','efectivo','cambia_N') else 2
        capA=1 if kind=='cupo1' else nominalN
        exp={'N':nominalN,'selector_A':True,'ticket_act':True,'maximo':capA,'ui_A':True,'rival_excluido':True,'exceso_rechazado':True,'D':True,'otra_A':True,'cem_A':0 if kind=='cero' else capA,'sin_botar_D':True,'otra_intacta':True,'foreign_intacto':True,'alternativas_intactas':True,'selector_E':False}
        ty='observacion' if kind in ('otra_sale','cambia_N') else 'regresion'
        if kind=='cambia_N':exp.update(subset_E=True,subset_solo_A=True,subset_max=2,subset_min=0,subset_respeta_eleccion=True,subset_rechazo=True)
        if ty=='regresion':exp.update(botadas=nominalN,barajadas=0 if kind=='cero' else capA-int(kind=='cem_sale'))
        cases.append(Caso(f"ODHEI-{n}-{kind}-J{j}",n,f"O{n}/activadas/0 {kind}",DAR,exp,lambda j=j,n=n,k=kind:eistibus(j,n,k),ty,'eistibus-A-N'))
assert len(cases)==88,len(cases)

class TestAuditoriaOnyriaDhampirEistibus(unittest.TestCase):
    def _run(self, familia, tipo):
        selected=[c for c in cases if c.familia==familia and c.tipo==tipo]
        self.assertTrue(selected)
        for c in selected:
            with self.subTest(case=c.identificador):
                actual=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertIn(k,actual)
                    self.assertEqual(actual[k],v,(c.identificador,k))

    def test_dhampir_A_B_56_subcases(self):
        self._run("dhampir-A-B","regresion")
    def test_eistibus_stable_A_E_24_subcases(self):
        self._run("eistibus-A-N","regresion")
    def test_eistibus_local_observations_expiry_dynamic_cap_8_subcases(self):
        self._run("eistibus-A-N","observacion")