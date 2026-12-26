"""REAL Peacemaker A-D-E quota shrink.
Actor and opponent take legal responses, no registrar_busqueda/state history
fixture. Peacemaker A selects CEM Armas, Sheut attempts Cancelar, Abramelin
discards to Anular Sheut; own Vigilantes Remiel #0072 reacts to real Descartar
and searches an Aliado + Arma in a single Castle. When Castle contains only
Allies, one actual search consumes one of the 2 Terminal quota. Controls no
Remiel, both types, no Terminal. Choice between surviving A captures is OBS
without ruling; record selection preference and whether actor is asked.
"""
from test_auditoria_onyria_dhampir_eistibus_v1 import (Caso, escena, poner, actos, elegir, abrir, pend, stage, resp, route, act, E, S, Z, A, Action, TP, V, N, TT, invalida)


from myl.engine.marcos import MarcoHabilidad,MarcoJugada
casos=[]
PEAC="etb:peacemaker_busca_tres_armas"
ABR="activada:abramelin_descarta_anula_talisman"
REM="descarte:remiel_busca_aliado_y_arma"
def root(g,c,key):
    ds=g._activadas_de(c)
    return [a for a in actos(g,c.uid,A.ACTIVAR_HABILIDAD) if ds[a.objetivo or 0].get("clave")==key]
def own(g,c,k):
    m=resp(g);return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and m.clave==k
def is_j(g,c):
    return isinstance(resp(g),MarcoJugada) and resp(g).uid==c.uid
def trial(j,n,kind,prefer_second):
    r=1-j;g=escena(j,oro=3,otro=6)
    f=poner(j,n,Z.MANO,N);host=poner(j,3018,Z.LINEA_DEFENSA,N)
    a,b,c=[poner(j,k,Z.CEMENTERIO,N) for k in (3288,3114,3289)]
    rival=poner(r,3114,Z.CEMENTERIO,N)
    if kind!="sin_terminal":poner(r,4096,Z.RESERVA_ORO,TT)
    rem=poner(j,72,Z.LINEA_DEFENSA,V) if kind!="sin_remiel" else None
    abr=poner(j,3268,Z.LINEA_DEFENSA,N)
    pay=poner(j,3018,Z.MANO,N)
    sheut=poner(r,4253,Z.MANO,TT)
    # Synthetic known deck BEFORE any action: only Allies unless full test.
    # No hidden rival changes. Remiel actual choice is private Castle at E.
    g.state.jugadores[j].castillo.clear()
    want=poner(j,3018,Z.CASTILLO,N)
    for _ in range(8):poner(j,3265,Z.CASTILLO,N)
    arm=poner(j,3012,Z.CASTILLO,N) if kind=="dos" else None
    abrir(g,f,obj=host)
    h=route(g,prefs=(a.uid,b.uid,c.uid),modes=("cementerio_propio",),
            before=lambda u:own(u,f,PEAC))
    d={"D":own(g,f,PEAC),"cupo_A":g.busquedas_de_jugador(j)}
    if not d["D"]:return d
    m=resp(g);caps={x["uid"] for x in m.objetivos if "uid" in x}
    target={a.uid,b.uid,c.uid} if kind=="sin_terminal" else {a.uid,b.uid}
    d["captura_exacta"]=caps==target
    aa=actos(g,sheut.uid,A.JUGAR_CARTA);d["sheut_oferta"]=bool(aa)
    if not aa:return d
    abrir(g,sheut,modo="cancelar");h+=route(g,before=lambda u:is_j(u,sheut))
    if not is_j(g,sheut):d["sheut_D"]=False;return d
    ms=resp(g);d["sheut_D"]=True
    aa=root(g,abr,ABR);d["abramelin_oferta"]=bool(aa)
    if not aa:return d
    sel=next((x for x in aa if pay.uid in x.uids),None)
    if sel is None:sel=aa[0]
    elegir(g,sel)
    prefs=tuple(x.uid for x in (pay,want,arm) if x)
    h+=route(g,prefs=prefs,modes=("castillo_propio",),before=lambda u:own(u,f,PEAC),cap=120)
    d.update(reanuda_original=own(g,f,PEAC) and resp(g) is m,
             pago_cem=pay.zona is Z.CEMENTERIO,
             sheut_anulada=bool(ms.anulada),
             original_cancelada=bool(m.cancelada),
             remiel_disparo=bool(rem and (any(x.get("clave_marco")==REM for x in h) or any(
                 e.datos.get("clave")==REM for e in g.log.events))),
             cupo_antes_E=g.busquedas_de_jugador(j),
             buscada_remiel=want.zona is Z.MANO,
             arma_remiel=bool(arm and arm.zona is Z.MANO))
    if not d["reanuda_original"]:
        d["pasos"]=h;return d
    after=route(g,prefs=(b.uid,a.uid,c.uid) if prefer_second else (a.uid,b.uid,c.uid),cap=60)
    moved=[x for x in (a,b,c,rival) if x.zona is Z.MANO]
    pe_sel=[q for q in after if q.get("clave","").startswith("peacemaker_cupo_E:")]
    d["selector_publico_exacto"]=all(q.get("asiento")==j and not q.get("privada") and q.get("min")==1 and q.get("max")==1 and q.get("candidatas")==2 and set(q.get("eleccion") or ())<=caps and q.get("ticket") for q in pe_sel) and bool(pe_sel)
    d.update(cupo_final=g.busquedas_de_jugador(j),movidas=len(moved),
             sin_retarget=all(x.uid in caps for x in moved),rival_intacto=rival.zona is Z.CEMENTERIO,
             actor_selector_E=any(x.get("tipo")=="cartas" and x.get("asiento")==j for x in after),
             preferida_mano=(b if prefer_second else a) in moved,
             seleccion=[x for x,y in (("A",a),("B",b),("C",c)) if y in moved],pasos=h+after)
    return d
for j in (0,1):
    for n in (3154,3253):
        for kind,second in (("uno",False),("uno",True),("dos",False),("sin_remiel",False),("sin_terminal",False)):
            before=0 if kind=="sin_remiel" else (2 if kind=="dos" else 1)
            final=4 if kind=="sin_terminal" else 2
            moved=3 if kind=="sin_terminal" else max(0,2-before)
            exp={"D":True,"cupo_A":0,"captura_exacta":True,"sheut_oferta":True,"sheut_D":True,
                 "abramelin_oferta":True,"reanuda_original":True,"pago_cem":True,"sheut_anulada":True,"original_cancelada":False,
                 "remiel_disparo":kind!="sin_remiel","cupo_antes_E":before,"buscada_remiel":kind!="sin_remiel","arma_remiel":kind=="dos",
                 "cupo_final":final,"movidas":moved,"sin_retarget":True,"rival_intacto":True}
            exp.update(actor_selector_E=kind=="uno",preferida_mano=(kind!="dos"),selector_publico_exacto=kind=="uno")
            casos.append(Caso(f"ONY-PEAC-REAL-{n}-J{j}-{kind}-pref{int(second)}",n,"Real D chain Sheut/Abramelin/Remiel",
                "DAR A/B/D/E Buscar; Terminal #4096 counts two cards; Remiel V0072 once at discard; Abramelin #3268 cost and annul; choose between old captures local criterion.",
                exp,lambda j=j,n=n,k=kind,b=second:trial(j,n,k,b),familia="Peacemaker dynamic quota actual cross 3 editions",
                tipo="regresion"))

import unittest
class TestAuditoriaOnyriaPeacemakerCuota(unittest.TestCase):
    def test_cadena_real_cupo_20_subcasos(self):
        self.assertEqual(len(casos),20)
        for c in casos:
            with self.subTest(case=c.identificador):
                real=c.ejecutar()
                for k,v in c.esperado.items():
                    self.assertIn(k,real)
                    self.assertEqual(real[k],v,(c.identificador,k))
