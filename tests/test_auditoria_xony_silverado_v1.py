"""Cross-edition focal laboratory; fixed legal decisions, no agent/bot fallback.

Setup uses actual impressions from the five-catalogue Game. Synthetic board and
fixed gold balances are explicitly a fixture, not a tournament deck. No fixture
moves are made after the first real action. We stop on unexpected decisions,
rather than silently substituting a target or mode. Receipts contain only
public fixture roles/IDs and counts, never raw view/hidden candidates.
"""
from __future__ import annotations
import traceback
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, GameError, TP
from myl.engine.marcos import MarcoJugada, MarcoHabilidad
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta
import test_meta_siete_reparaciones as U
from plantilla_onyria import colocar_onyria as N
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from tests.plantilla_titanes import colocar_titanes as TT

DAR = ("DAR General Imperio abril 2026 5.A, 6.16-18, 7.3, 8: Agrupacion; "
       "declarar modo/blanco, pago, respuesta, resolucion. "
       "https://blog.myl.cl/como-jugar-imperio/")
FAQ = ("https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/ "
       "y textos impresos exactos del catalogo conciliado; no ruling nominal nuevo.")
CASES = []
def case(id_, cards, foco, expected, fn, source, note=""):
    CASES.append(dict(id=id_, impresiones=cards, foco=foco, esperado=expected,
                      ejecutar=fn, fuente=source, alcance=note))

def game(j):
    g = U.setup(j)
    g.modo_ventana_respuesta = "siempre"
    return g

def put(j, no, z, cat=N):
    return U.carta(cat, j, no, z)

def count(g,j,z):
    return len(g.state.jugadores[j].zona(z))

def paid(g,j):
    return count(g,j,Z.ORO_PAGADO)

def menus(g):
    return list(g.acciones_legales(g.quien_decide()))

def find(g, predicate):
    return [a for a in menus(g) if predicate(a)]

def frame(g):
    if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
        return None
    return g._marco_por_id(g.elecciones[0].marco)

def is_h(g,c):
    m=frame(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and not m.en_e

def is_j(g,c):
    m=frame(g)
    return isinstance(m,MarcoJugada) and m.uid==c.uid and not m.en_e

def capt(g,c):
    return c.uid in {x.get("uid") for x in getattr(frame(g),"objetivos",())}

def active(g,c,key):
    indexes = {i for i,x in enumerate(g._activadas_de(c)) if x.get("clave")==key}
    return find(g,lambda a:a.tipo is A.ACTIVAR_HABILIDAD and a.uid==c.uid and (a.objetivo or 0) in indexes)

class Drive:
    """Read exact legal menu, use JSONL when its ticket exists; if absent,
    explicitly record UI failure and continue through the independent arbiter.
    Never silently substitute any mode/target or tactical action.
    """
    def __init__(self,g,roles=()):
        self.g=g
        self.h=[]
        self.roles={c.uid:name for name,c in roles}
        self.missing=0
    def addrole(self,name,c):
        self.roles[c.uid]=name
    def role(self,uid):
        return self.roles.get(uid,"otro")
    def apply(self,a,label):
        g=self.g
        if a not in menus(g):
            raise RuntimeError("accion exacta no ofrecida: "+label)
        who=g.quien_decide()
        e=g.elecciones[0] if g.elecciones else None
        m=frame(g)
        row=dict(actor=who,turno=g.state.turno,fase=g.state.tp.name,
                 decision=e.tipo.value if e else "libre",
                 clave=e.clave if e else "",
                 accion=a.tipo.value,rol=self.role(a.uid),
                 cantidad=len(a.uids),modo=a.eleccion,etiqueta=label,
                 marco=type(m).__name__ if m else "",
                 objetivo_marco=self.role(getattr(m,"uid",getattr(m,"fuente",None))) if m else "")
        row["parametro"]=e.parametro if e else ""
        row["privada"]=bool(e and e.privada)
        # Only lab-public roles, irrespective of erroneous privacy flag.
        row["blancos_publicos"]=[self.role(u) for u in a.uids
                                  if self.role(u) in ("blanco publico control","Espiritu","Silverado",
                                                      "primer portador","segundo portador")]
        s=SesionEstricta(g,who); v=s.observar(); dec=s._decision()
        exact=[q for q in v.get("opciones",[]) if dec.opciones.get(q["id"])==a]
        row["ticket"]=bool(exact)
        if exact:
            out=E._rpc(s,v,"elegir",id=exact[0]["id"])
            if out.get("tipo")!="aplicada":
                row["respuesta_jsonl"]=out.get("tipo")
                self.h.append(row)
                raise RuntimeError("ticket exacto rechazado; no repetir por otra ruta")
            row["via"]="JSONL"
        else:
            self.missing+=1
            row["via"]="arbitro_explicito_sin_ticket"
            g.aplicar(a)
        self.h.append(row)
        E._auto(g)
    def exact(self, aa, label):
        if not aa:
            return False
        if len(aa)!=1:
            raise RuntimeError("fixture ambiguo: "+label+" / "+str(len(aa)))
        self.apply(aa[0],label)
        return True
    def chosen(self, opts, prefer, label):
        """Choose the exact announced fixture role, no alternate."""
        if not opts:
            raise RuntimeError("sin acciones "+label)
        want = [a for a in opts if set(a.uids)==set(prefer)]
        if want:
            self.apply(want[0],label); return
        # Legal accumulated selector: only the announced prefix is permitted.
        e=self.g.elecciones[0]
        prefix=set(getattr(e,"eleccion_uids",()))
        for a in opts:
            have=set(a.uids)
            if prefix<have<=set(prefer):
                self.apply(a,label+" (prefijo exacto)"); return
        raise RuntimeError("blanco/paquete exacto ausente "+label)
    def drain(self,stop=lambda g:False,mode=None,prefs=(),accept=True):
        g=self.g
        for _ in range(100):
            if stop(g):return True
            if not g.elecciones:return False
            e=g.elecciones[0];aa=menus(g); k=e.tipo.value
            if k=="respuesta":
                self.exact([a for a in aa if a.tipo is A.NO_RESPONDER],"pasar D")
            elif k=="opcion":
                opts=[a for a in aa if a.tipo is A.ELEGIR_OPCION]
                requested=next((a for a in opts if a.eleccion==mode),None) if mode else None
                if requested is None:
                    sought=("si","usar","aceptar","activar") if accept else ("no","declinar","pasar")
                    requested=next((a for a in opts if a.eleccion in sought),None)
                if requested is None and len(opts)==1:
                    requested=opts[0]
                if requested is None:
                    raise RuntimeError("modo no previsto: "+str(tuple(a.eleccion for a in opts))+" "+e.clave)
                self.apply(requested,"modo exacto: "+requested.eleccion)
            elif k=="orden":
                opts=[a for a in aa if a.tipo is A.ELEGIR_ORDEN]
                self.exact(opts,"orden unico")
            elif k=="cartas":
                opts=[a for a in aa if a.tipo is A.ELEGIR_CARTAS]
                if e.parametro in ("declaracion_disparadores","declaracion_salida"):
                    sizes={len(a.uids) for a in opts}
                    size=max(sizes) if accept else min(sizes)
                    self.exact([a for a in opts if len(a.uids)==size],
                               "declarar unico disparador" if accept else "declinar unico disparador")
                else:
                    eligible=[u for u in prefs if u in e.candidatos]
                    # Prefer a single exact fixture role for one-slot "hasta".
                    if eligible:
                        n=min(e.maximo,max(e.minimo,1))
                        self.chosen(opts,tuple(eligible[:n]),"selector exacto "+e.clave)
                    elif len(opts)==1:
                        self.apply(opts[0],"unica eleccion legal "+e.clave)
                    elif e.minimo==0:
                        self.chosen(opts,(),"declinar selector opcional "+e.clave)
                    else:
                        raise RuntimeError("selector no previsto: "+e.clave+" min="+str(e.minimo))
            else:
                raise RuntimeError("continuacion desconocida "+k)
        raise RuntimeError("limite de continuaciones")
    def turn(self,next_j):
        """Real closes only, never invoke _avanzar_turno directly."""
        g=self.g
        old=g.state.turno
        for _ in range(70):
            if g.state.turno>old and g.state.turno_de==next_j:
                return True
            if g.elecciones:
                self.drain(stop=lambda x:x.state.turno>old)
                continue
            aa=menus(g)
            for k in (A.CERRAR_VENTANA_ORO,A.CERRAR_VENTANA_FASE,
                      A.SALTAR_BATALLA,A.CERRAR_FASE_FINAL):
                q=[x for x in aa if x.tipo is k]
                if q:
                    self.exact(q,"cerrar fase real "+k.value)
                    break
            else:
                raise RuntimeError("no hay cierre exacto de fase "+g.state.tp.name)
        return False

def counter(driver,c,kind):
    return driver.exact(active(driver.g,c,"activada:espiritu_barajarse_"+kind),
                        "Espiritu "+kind)

def lanza(j,how,reimp=False):
    r=1-j;g=game(j)
    src=put(j,3212 if reimp else 3113,Z.MANO)
    child=put(j,4186 if reimp else 4126,Z.DESTIERRO,TT)
    host=put(j,3043,Z.LINEA_DEFENSA); recipient=put(j,3043,Z.LINEA_DEFENSA)
    # Both carriers are Caballero, one occupied by Lanza. No extra capacity aura.
    spirit=put(r,2257,Z.LINEA_DEFENSA,L)
    hand=put(r,2117,Z.MANO,L)
    decoy=put(r,2208,Z.LINEA_APOYO,L)
    ds=g.db.get(src.def_id);dc=g.db.get(child.def_id)
    cost=ds.coste_oro
    childcost=max(1,dc.coste_oro-1)
    U.oro(j,cost+(0 if how=="sin_oro" else childcost))
    # Spirit's response is sacrifice-source, not an Oro price.
    d=Drive(g,(("Lanza",src),("Silverado",child),("primer portador",host),
               ("segundo portador",recipient),("Espiritu",spirit),
               ("blanco publico control",decoy),("carta propia privada rival",hand)))
    out=dict(entrada=False,outer_D=False,outer_captura=False,
             child_D=False,child_H=False,child_captura=False,
             counter_offer=False,contramodo_excluido=False,spirit_pagado=False)
    if not d.exact(find(g,lambda a:a.tipo is A.JUGAR_CARTA and a.uid==src.uid
                         and a.objetivo==host.uid and not a.sin_coste),"jugar Lanza al portador 1"):
        raise RuntimeError("fixture no permite jugar Lanza al primer portador")
    d.drain(stop=lambda x:is_h(x,src) and x.quien_decide()==r,
            mode="subir_arma" if how in ("subir","sin_oro") else "jugar_arma",
            prefs=(child.uid,recipient.uid))
    out["entrada"]=src.zona.en_juego
    outer=frame(g) if is_h(g,src) else None
    if outer:
        out["outer_D"]=True;out["outer_captura"]=capt(g,child)
        out["outer_paga_solo_lanza"]=paid(g,j)==cost
        out["contramodo_excluido"]=not bool(active(g,spirit,"activada:espiritu_barajarse_anular"))
        if how=="outer_cancel":
            out["counter_offer"]=counter(d,spirit,"cancelar")
            if out["counter_offer"]:
                d.drain(stop=lambda x:is_h(x,spirit) and x.quien_decide()==j,
                        prefs=(spirit.uid,))
                out["spirit_pagado"]=spirit.zona is Z.CASTILLO
            d.drain(prefs=(spirit.uid,))
            out["outer_cancelada"]=outer.cancelada
        else:
            d.drain(stop=lambda x:is_j(x,child) and x.quien_decide()==r,
                    prefs=(recipient.uid,child.uid))
    cm=frame(g) if is_j(g,child) else None
    if cm:
        out["child_D"]=True
        out["child_coste_efectivo"]=cm.coste_pagado
        out["child_pagado_en_B"]=paid(g,j)==cost+childcost and cm.coste_b1==childcost
        if how=="child_anular":
            out["counter_offer"]=counter(d,spirit,"anular")
            if out["counter_offer"]:
                d.drain(stop=lambda x:is_h(x,spirit) and x.quien_decide()==j,prefs=(spirit.uid,))
                out["spirit_pagado"]=spirit.zona is Z.CASTILLO
            d.drain(prefs=(spirit.uid,))
        else:
            d.drain(stop=lambda x:is_h(x,child) and x.quien_decide()==r,
                    prefs=(decoy.uid,hand.uid))
    hm=frame(g) if is_h(g,child) else None
    if hm:
        out["child_H"]=True;out["child_captura"]=capt(g,decoy)
        before_h=len(d.h)
        if how=="child_cancel":
            out["counter_offer"]=counter(d,spirit,"cancelar")
            if out["counter_offer"]:
                d.drain(stop=lambda x:is_h(x,spirit) and x.quien_decide()==j,prefs=(spirit.uid,))
                out["spirit_pagado"]=spirit.zona is Z.CASTILLO
            d.drain(prefs=(spirit.uid,))
            out["child_H_cancelada"]=hm.cancelada
        else:
            d.drain(prefs=(decoy.uid,hand.uid))
        out["child_blanco_tardio"]=any("blanco publico control" in x["blancos_publicos"]
                                       for x in d.h[before_h:])
    out.update(lanza_en_juego=src.zona.en_juego,
               child_destino=child.zona.value,child_en_juego=child.zona.en_juego,
               child_en_mano=child.zona is Z.MANO,
               child_en_destierro=child.zona is Z.DESTIERRO,
               segundo_portador=child.uid in recipient.armas,
               decoy_intacto=decoy.zona.en_juego,mano_rival_intacta=hand.zona is Z.MANO,
               primer_portador=src.uid in host.armas,
               espiritu_intacto=spirit.zona.en_juego,
               coste_final=paid(g,j),coste_lanza=cost,coste_reducido_esperable=childcost,
               pago_correcto_final=paid(g,j)==cost+(childcost if cm else 0),
               sin_pendientes=not g.elecciones, tickets=d.missing==0,
               traza=d.h)
    return out

def canon_directo(j,zero=False):
    """Independent source control: Silverado played from hand, not nested."""
    r=1-j;g=game(j)
    canon=put(j,4186 if j else 4126,Z.MANO,TT)
    host=put(j,3043,Z.LINEA_DEFENSA)
    spirit=put(r,2257,Z.LINEA_DEFENSA,L)
    decoy=put(r,2208,Z.LINEA_APOYO,L)
    hand=put(r,2117,Z.MANO,L)
    cost=g.db.get(canon.def_id).coste_oro
    U.oro(j,cost)
    d=Drive(g,(("Silverado",canon),("primer portador",host),("Espiritu",spirit),
               ("blanco publico control",decoy),("private",hand)))
    if not d.exact(find(g,lambda a:a.tipo is A.JUGAR_CARTA and a.uid==canon.uid
                         and a.objetivo==host.uid and not a.sin_coste),"jugar Silverado directo"):
        raise RuntimeError("Silverado directo no jugable")
    pref=(hand.uid,) if zero else (decoy.uid,hand.uid)
    found=d.drain(stop=lambda x:is_h(x,canon) and x.quien_decide()==r,prefs=pref)
    m=frame(g) if found else None
    before=len(d.h)
    choose_zero=any(x["decision"]=="cartas" and x["cantidad"]==0
                    and "declinar selector opcional" in x["etiqueta"] for x in d.h)
    obs={"D_habilidad":bool(m), "captura":capt(g,decoy) if m else False,
         "cero_elegido_antes_D":choose_zero, "pago_impreso":paid(g,j)==cost}
    d.drain(prefs=pref)
    late=d.h[before:]
    obs.update(blanco_tardio=any("blanco publico control" in x["blancos_publicos"] for x in late),
               cero_tardio=any(x["decision"]=="cartas" and x["cantidad"]==0
                                and "declinar selector opcional" in x["etiqueta"] for x in late),
               publico_desterrado=decoy.zona is Z.DESTIERRO,
               mano_desterrada=hand.zona is Z.DESTIERRO,
               espiritu_intacto=spirit.zona.en_juego,
               canon_portado=canon.uid in host.armas,
               pago_no_devuelto=paid(g,j)==cost,tickets=d.missing==0,traza=d.h)
    return obs

def ataque_silverado(j,no,how):
    """Real declared attack (not disparar_evento_lote), under normal vigilia."""
    from myl.engine.vista_jugador import proyectar_asiento
    r=1-j;g=game(j)
    host=put(j,3043,Z.LINEA_DEFENSA)
    canon=put(j,no,Z.LINEA_APOYO,TT);host.armas.append(canon.uid)
    spirit=put(r,2257,Z.LINEA_DEFENSA,L)
    alternate=put(r,2208,Z.LINEA_APOYO,L)
    # In the Mesa variant the intended public target is a real enemy Ally.
    # It can leave during the actual response, and the alternate Totem stays.
    decoy=spirit if how=="mesa" else alternate
    mesa=put(r,3350,Z.LINEA_APOYO,N) if how=="mesa" else None
    private=put(r,2117,Z.MANO,L)
    d=Drive(g,(("Silverado",canon),("primer portador",host),("Espiritu",spirit),
               ("blanco publico control",decoy),("private",private)))
    if mesa:d.addrole("Mesa del Te",mesa)
    # The only attacker is the real veteran carrier.
    assert d.exact(find(g,lambda a:a.tipo is A.CERRAR_VIGILIA),"entrar a Batalla real")
    d.drain(stop=lambda x:x.state.tp is TP.DECLARAR_ATAQUE and not x.elecciones)
    if not d.exact(find(g,lambda a:a==Action.atacar((host.uid,))),"declarar ataque real portador"):
        raise RuntimeError("fixture no alcanza ataque legal")
    prefs=(private.uid,) if how=="cero" else (decoy.uid,private.uid)
    found=d.drain(stop=lambda x:is_h(x,canon) and x.quien_decide()==r,prefs=prefs)
    m=frame(g) if found else None
    out=dict(ataque_real=host.zona is Z.LINEA_ATAQUE,D_habilidad=bool(m),
             captura=capt(g,decoy) if m else False,
             cero_elegido_antes_D=any(x["decision"]=="cartas" and x["cantidad"]==0
                   and "declinar selector opcional" in x["etiqueta"] for x in d.h),
             mano_rival_no_visible=private.uid not in proyectar_asiento(g,j).por_uid,
             publico_D=False,mesa_ofrecida=False,mesa_aplicada=False,
             counter_offer=False,cancelada=False)
    if m:
        ss=SesionEstricta(g,r);ob=ss.observar();dd=ss._decision()
        ref=dd.vista.por_uid.get(decoy.uid)
        public=ob.get("responde_a",{}).get("objetivos_publicos",[])
        # Match the public ref, not a guess based on card-name text.
        import json
        out["publico_D"]=bool(ref and ref in json.dumps(public,ensure_ascii=False))
    before=len(d.h)
    if m and how=="cancelar":
        out["counter_offer"]=counter(d,spirit,"cancelar")
        if out["counter_offer"]:
            d.drain(stop=lambda x:is_h(x,spirit) and x.quien_decide()==j)
        out["spirit_coste"]=spirit.zona is Z.CASTILLO
        d.drain(prefs=prefs)
        out["cancelada"]=m.cancelada
    elif m and how=="mesa":
        ma=active(g,mesa,"activada:mesa_del_te_previene_sube_roba")
        out["mesa_ofrecida"]=bool(ma)
        if ma:
            if not d.exact(ma,"Mesa respuesta real sobre blanco capturado"):
                raise RuntimeError("Mesa exacta ausente")
            d.drain(stop=lambda x:is_h(x,mesa) and x.quien_decide()==j,prefs=(decoy.uid,))
            # Let this response resolve, but stop at the original frame's
            # next D priority if it returns. No fixture move/change of zone.
            d.drain(stop=lambda x:is_h(x,canon),prefs=(private.uid,decoy.uid))
            # If resolution is already complete, target must nonetheless
            # have been moved by the real response, not by a fixture.
            out["mesa_aplicada"]=decoy.zona is Z.MANO
        d.drain(prefs=(private.uid,decoy.uid))
    else:
        d.drain(prefs=prefs)
    late=d.h[before:]
    # Public selector after D may belong to Mesa's separate declaration,
    # which is legal. Count only the unresolved Silverado public choice or
    # general late selection before any nested Mesa response (not its A).
    if how!="mesa":
        out["blanco_tardio"]=any("blanco publico control" in x["blancos_publicos"] for x in late)
    out["cero_tardio"]=any(x["decision"]=="cartas" and x["cantidad"]==0
                           and "declinar selector opcional" in x["etiqueta"] for x in late)
    out.update(publico_desterrado=decoy.zona is Z.DESTIERRO,
               publico_en_mano=decoy.zona is Z.MANO,
               alternativo_intacto=alternate.zona.en_juego,
               mano_desterrada=private.zona is Z.DESTIERRO,
               canon_portado=canon.uid in host.armas,
               tickets=d.missing==0,traza=d.h)
    if how=="mesa":
        # This selector is private and belongs to the affected player. It
        # cannot display its candidates to the Silverado controller.
        out["mano_elige_sujeto"]=any(x["decision"]=="cartas" and x["actor"]==r
             and x["privada"] and "desterrar" in x["clave"] for x in late)
    return out

for j in (0,1):
    for how in ("outer_cancel","child_anular","child_cancel","resolver","subir","sin_oro"):
        # Include reimpresion without counting it as another mechanism.
        reimp = how in ("child_cancel","subir")
        outer=how=="outer_cancel"
        child=how in ("child_anular","child_cancel","resolver")
        etb=how in ("child_cancel","resolver")
        success=how in ("child_cancel","resolver")
        exp=dict(entrada=True, outer_D=True, outer_captura=True,
                 outer_paga_solo_lanza=True, contramodo_excluido=True,
                 child_D=child, child_H=etb, counter_offer=how in ("outer_cancel","child_anular","child_cancel"),
                 spirit_pagado=how in ("outer_cancel","child_anular","child_cancel"),
                 lanza_en_juego=True,primer_portador=True,
                 child_en_juego=success,child_en_mano=how in ("subir","sin_oro"),
                 child_en_destierro=outer,segundo_portador=success,
                 decoy_intacto=how!="resolver",mano_rival_intacta=how!="resolver",
                 espiritu_intacto=how in ("resolver","subir","sin_oro"),
                 pago_correcto_final=True,sin_pendientes=True,tickets=True)
        # Avoid adjudicating annulled card final destination without source;
        # the non-entry and retained cost are independent of this.
        if how=="child_anular":exp.pop("child_en_destierro")
        if child:exp["child_pagado_en_B"]=True
        if etb:exp.update(child_captura=True,child_blanco_tardio=False)
        if outer:exp["outer_cancelada"]=True
        if how=="child_cancel":exp["child_H_cancelada"]=True
        case(f"CR-ONY-LANZA-{how}-J{j}",[3212 if reimp else 3113,4186 if reimp else 4126,2257],
             "Lanza mode A / nested paid child / anular vs cancelar / public target",
             exp,lambda j=j,how=how,reimp=reimp:lanza(j,how,reimp),
             DAR+" "+FAQ+" Textos ONY 113/212; Silverado KVM-107; Espiritu TRI-006.",
             "Dos portadores de la misma raza; Oros de prueba solo como saldo neutro; sin replay de duelo.")
    for zero in (False,True):
        case(f"CR-ONY-CANON-DIRECTO-{'cero' if zero else 'uno'}-J{j}",
             [4186 if j else 4126,2257],
             "Control independiente Silverado directo / declaracion publica hasta 1; rama Mano independiente",
             dict(D_habilidad=True,captura=not zero,cero_elegido_antes_D=zero,
                  pago_impreso=True,blanco_tardio=False,cero_tardio=False,
                  publico_desterrado=not zero,mano_desterrada=True,espiritu_intacto=True,
                  canon_portado=True,pago_no_devuelto=True,tickets=True),
             lambda j=j,zero=zero:canon_directo(j,zero),DAR+" "+FAQ+" Texto KVM-107.",
             "Control mecanistico, no un nuevo cruce triple ni otro defecto por impresion.")
    for no in (4126,4186):
        for how in ("uno","cero","cancelar","mesa"):
            zero=how=="cero";cancel=how=="cancelar";expired=how=="mesa"
            exp=dict(ataque_real=True,D_habilidad=True,captura=not zero,
                     cero_elegido_antes_D=zero,mano_rival_no_visible=True,
                     publico_D=not zero,counter_offer=cancel,cancelada=cancel,
                     mesa_ofrecida=expired,mesa_aplicada=expired,cero_tardio=False,
                     publico_desterrado=not (zero or cancel or expired),
                     publico_en_mano=expired,mano_desterrada=not cancel,
                     canon_portado=True,tickets=True)
            if not expired:exp["blanco_tardio"]=False
            if expired:exp.update(alternativo_intacto=True,mano_elige_sujeto=True)
            if cancel:exp["spirit_coste"]=True
            case(f"CR-ONY-CANON-ATAQUE-{no}-{how}-J{j}",
                 [no,2257]+([3350] if expired else []),
                 "ATAQUE real Silverado: declarar 0/1, cancelar o Mesa retira objetivo; Mano independiente",
                 exp,lambda j=j,no=no,how=how:ataque_silverado(j,no,how),
                 DAR+" "+FAQ+" KVM-107 y FAQ nominal Mesa del Te.",
                 "Portador veterano; usa CERRAR_VIGILIA y DECLARAR_ATAQUE reales. Mesa sale por respuesta, no setter ni retarget.")
assert len(CASES)==32

class TestCruceOnyriaSilverado(unittest.TestCase):
    def _familia(self, prefix):
        for c in CASES:
            if not c["id"].startswith(prefix):continue
            with self.subTest(id=c["id"]):
                obs=c["ejecutar"]()
                for k,v in c["esperado"].items():
                    self.assertIn(k,obs)
                    self.assertEqual(obs[k],v,(c["id"],k,obs.get("traza")))
    def test_lanza_anidada_cancelacion_coste_objetivos(self):
        self._familia("CR-ONY-LANZA-")
    def test_silverado_directo_declaracion_publica_hasta_uno(self):
        self._familia("CR-ONY-CANON-DIRECTO-")
    def test_silverado_ataque_real_y_revalidacion_mesa(self):
        self._familia("CR-ONY-CANON-ATAQUE-")

if __name__=="__main__": unittest.main()