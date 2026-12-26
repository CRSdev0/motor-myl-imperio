"""Exact Peacemaker strict A/D. Both prints/seats, always D & actual
response-capable mode, private Castle counterfactual. Separate no-response
fast path test: no D is expected, CEM and Castle resolution both still work.
"""
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso, escena, poner, actos, elegir, abrir, pend, stage, resp, route, act, E, S, Z, A, Action, TP, V, N, TT, invalida)


from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
import json
from myl.agentes.contrato import SesionAgente
from myl.agentes.perfil_estricto import completar_superficie
casos=[]
CL="etb:peacemaker_busca_tres_armas"
MODES=("castillo_propio","cementerio_propio")
def raw_apply(g,a):
    assert a in actos(g),(a,stage(g))
    g.aplicar(a);E._auto(g)
def raw_route(g,*,prefs=(),modes=(),before=None,cap=60):
    out=[]
    for _ in range(cap):
        if before and before(g):return out
        if not g.elecciones:return out
        e=g.elecciones[0];aa=actos(g);k=e.tipo.value
        if k=="respuesta":a=next(x for x in aa if x.tipo is A.NO_RESPONDER)
        elif k=="orden":a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
        elif k=="opcion":
            opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION];a=next((x for m in modes for x in opts if x.eleccion==m),opts[0])
        elif k=="cartas":
            opts=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
            if e.parametro in ("declaracion_disparadores","declaracion_salida"):a=max(opts,key=lambda x:len(x.uids))
            else:
                om={u:i for i,u in enumerate(prefs)}
                a=max(opts,key=lambda x:(sum(u in om for u in x.uids),-sum(om.get(u,100) for u in x.uids),-len(x.uids)))
        else:raise AssertionError(k)
        out.append({"tipo":k,"clave":e.clave,"asiento":e.jugador,"rpc":False});raw_apply(g,a)
    raise AssertionError("raw route did not settle")
def projected(g,j,strict):
    if strict:
        s=S(g,j);return s.observar(),s._decision()
    # Conditional mode intentionally forbids external acting sessions.
    # Reuse the shadow Decision + same pure strict projection, but never RPC.
    s=SesionAgente(g,j,sombra=True,laboratorio_doble=True);d=s._decision()
    completar_superficie(g,j,d,g.acciones_legales(j))
    return {"opciones":d.menu,**d.extra},d
def one(j,n,origin,context,hidden):
    r=1-j;g=escena(j,oro=2,otro=6,siempre=context=="siempre")
    f=poner(j,n,Z.MANO,N);bearer=poner(j,3018,Z.LINEA_DEFENSA,N)
    public=[poner(j,k,Z.CEMENTERIO,N) for k in (3114,3289,3288)]
    # Counterfactual only own private Castle, equal size, different types.
    secrets=[poner(j,k,Z.CASTILLO,N) for k in ((3114,3289,3288) if hidden==0 else (3018,3265,3306))]
    if context=="contra":poner(r,4253,Z.MANO,TT)
    if context=="fast":assert not g._hay_cartas_con_respuesta(), "fixture fast path has a response anywhere"
    # No response card for fast. Other cards are exact fixture public.
    strict=context=="siempre"
    avanzar=route if strict else raw_route
    if strict:abrir(g,f,obj=bearer)
    else:
        aa=actos(g,f.uid,A.JUGAR_CARTA); assert aa
        raw_apply(g,next((a for a in aa if a.objetivo==bearer.uid),aa[0]))
    mode=lambda u:bool(u.elecciones and u.elecciones[0].clave==f"habilidad_modo:{j}:{CL}")
    own=lambda u:isinstance(resp(u),MarcoHabilidad) and resp(u).fuente==f.uid
    h=avanzar(g,before=lambda u:mode(u) or own(u),cap=45)
    out={"modo_A":mode(g),"portada":f.uid in bearer.armas}
    if not mode(g):return out
    before=(E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion)
    o,d=projected(g,j,strict)
    aa=[a for a in actos(g) if a.tipo is A.ELEGIR_OPCION]
    rs=[(q,d.opciones.get(q["id"])) for q in o.get("opciones",[]) if d.opciones.get(q["id"]) in aa]
    signature=sorted((q.get("modo"),q.get("descripcion")) for q,_ in rs)
    out.update(ticket_ambos=len(rs)==2 and {q.get("modo") for q,_ in rs}==set(MODES),
        modo_legal={a.eleccion for a in aa}==set(MODES),
        fuente_correcta=all(q.get("carta")==d.vista.por_uid.get(f.uid) for q,_ in rs) and len(rs)==2,
        propia_privada=all(c.uid not in proyectar_asiento(g,j).por_uid for c in secrets),
        rival_privada=all(c.uid not in proyectar_asiento(g,r).por_uid for c in secrets),
        consulta_pura=before==(E.huella(g),g.rng.getstate(),len(g.log.events),g._criterio_secuencia_accion),
        firma=signature)
    rival=S(g,r) if strict else SesionAgente(g,r,sombra=True,laboratorio_doble=True)
    ro=rival.observar()
    out["rival_sin_tickets"]=ro.get("tipo")=="espera" and not ro.get("opciones")
    choice=next(a for a in aa if a.eleccion==origin)
    if strict:out["ticket_elegido"]=elegir(g,choice)
    else:out["ticket_elegido"]=None;raw_apply(g,choice)
    out["estricto_ejercitado"]=strict
    h+=avanzar(g,prefs=tuple(x.uid for x in (public if origin=="cementerio_propio" else secrets)),before=own)
    out["D"]=own(g)
    if own(g):
        assert g.quien_decide()==r
        m=resp(g);v,dv=projected(g,r,strict)
        ctx=v.get("responde_a") or {}
        expected_refs={dv.vista.por_uid[x.uid] for x in public} if origin=="cementerio_propio" else set()
        raw={x["uid"] for x in m.objetivos if "uid" in x}
        out.update(modo_D=ctx.get("modo")==origin,cantidad_D=ctx.get("cantidad_buscar")==3,
            capturas_motor=raw==({x.uid for x in public} if origin=="cementerio_propio" else set()),
            capturas_visibles=set(ctx.get("objetivos_publicos") or ())==expected_refs,
            privada_D=all(x.uid not in dv.vista.por_uid for x in secrets))
    h+=avanzar(g,prefs=tuple(x.uid for x in (public if origin=="cementerio_propio" else secrets)),cap=55)
    out.update(cem_mano=sum(x.zona is Z.MANO for x in public),castillo_mano=sum(x.zona is Z.MANO for x in secrets),pasos=h)
    return out
def pair(j,n,origin,context):
    a=one(j,n,origin,context,0);b=one(j,n,origin,context,1)
    return {"A":a.get("modo_A") and b.get("modo_A"),"ticket_ambos":a.get("ticket_ambos") and b.get("ticket_ambos"),
            "ticket_elegido":a.get("ticket_elegido") and b.get("ticket_elegido") if context=="siempre" else None,
            "estricto_ejercitado":a.get("estricto_ejercitado") and b.get("estricto_ejercitado"),
            "fuente":a.get("fuente_correcta") and b.get("fuente_correcta"),
            "modo_legal":a.get("modo_legal") and b.get("modo_legal"),
            "sin_ocultas":all(x.get("propia_privada") and x.get("rival_privada") and (x.get("privada_D") if x.get("D") else True) for x in (a,b)),
            "contrafactual":a.get("firma")==b.get("firma"),
            "consulta_pura":a.get("consulta_pura") and b.get("consulta_pura"),
            "rival_sin_tickets":a.get("rival_sin_tickets") and b.get("rival_sin_tickets"),
            "D":a.get("D") and b.get("D"),
            "modo_D":a.get("modo_D") and b.get("modo_D"),
            "cantidad_D":a.get("cantidad_D") and b.get("cantidad_D"),
            "capturas_motor":a.get("capturas_motor") and b.get("capturas_motor"),
            "capturas_visibles":a.get("capturas_visibles") and b.get("capturas_visibles"),
            "cem_mano":[a.get("cem_mano"),b.get("cem_mano")],
            "castillo_mano":[a.get("castillo_mano"),b.get("castillo_mano")],
            "contextos":[a,b]}
for j in (0,1):
    for n in (3154,3253):
        for origin in ("cementerio_propio",):
            for context in ("siempre","fast"):
                exp={"A":True,"ticket_ambos":True,"ticket_elegido":True if context=="siempre" else None,"estricto_ejercitado":context=="siempre","fuente":True,"modo_legal":True,"sin_ocultas":True,
                     "contrafactual":True,"consulta_pura":True,"rival_sin_tickets":True,
                     "D":context!="fast","cem_mano":[3,3] if origin=="cementerio_propio" else [0,0],
                     "castillo_mano":[0,0] if origin=="cementerio_propio" else [3,0]}
                if context!="fast":exp.update(modo_D=True,cantidad_D=True,capturas_motor=True,capturas_visibles=True)
                casos.append(Caso(f"ONY-PEACUI-{n}-J{j}-{origin}-{context}",n,"Siempre RPC; conditional sombra/proyección pura + acción raw, no RPC; private counterfactual",
                    "DAR §§6,8 Buscar; ONY 154-160 V exacto; fast no MarcoHabilidad si no hay respuesta",exp,
                    lambda j=j,n=n,o=origin,c=context:pair(j,n,o,c),familia="Peacemaker UI estricta y continuidad",tipo="regresion"))
import unittest
class TestAuditoriaOnyriaPeacemakerVentanas(unittest.TestCase):
    def test_cem_publico_A_y_condicional_8_subcasos(self):
        self.assertEqual(len(casos),8)
        for c in casos:
            with self.subTest(case=c.identificador):
                real=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertIn(k,real)
                    self.assertEqual(real[k],v,(c.identificador,k))