"""Portable Onyria audit regressions (run from repo tests/).
Source: printed impressions named per test; DAR A/B/D/E public targets fixed
before response, not rediscovered at E. Synthetic departures exercise stale
references, not representations of legal responses. No external audit harness,
seed/job runner, JSON receipts, or monkey-patched game functionality.
Gobogeg copied response and Allan mass/multi-target budget are NOT certified.
"""
from __future__ import annotations
import json
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP, GameError
from myl.engine import continuas as C
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from myl.engine.vista_jugador import proyectar_asiento
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
from plantilla_cartas import colocar as V
from plantilla_onyria import (colocar_onyria as N, partida_onyria,
    def_de_onyria, neutralizar_onyria, jugar_onyria, responder_onyria)
from plantilla_libertadores import colocar_libertadores as L
from plantilla_titanes import colocar_titanes as TT
import test_meta_siete_reparaciones as U

MOCHA="activada:mocha_dick_dos_del_cementerio"
ROX="activada:lord_john_roxton_armas"
def escena(j,oro=6,otro=5):
    g=U.setup(j);g.modo_ventana_respuesta="siempre"
    U.oro(j,oro);U.oro(1-j,otro)
    for k in (0,1):
        for _ in range(8):U.carta(V,k,65,Z.CASTILLO)
    return g
def put(j,n,z,p=N):return U.carta(p,j,n,z)
def acts(g,uid=None,tipo=None):
    return [a for a in g.acciones_legales(g.quien_decide()) if (uid is None or a.uid==uid) and (tipo is None or a.tipo is tipo)]
def apply(g,a):
    assert a in acts(g),(a,g.quien_decide(),g.state.tp)
    g.aplicar(a)
    if not (g.pendientes_mul or g.elecciones):g.auto_avanzar()
def visible(g,aa):
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    actual=[d.opciones[x["id"]] for x in o.get("opciones",[]) if x["id"] in d.opciones]
    return all(a in actual for a in aa)
def start(g,c):
    aa=acts(g,c.uid,A.JUGAR_CARTA);assert aa,c.uid
    apply(g,next((a for a in aa if not a.sin_coste),aa[0]))
def frame(g):
    return g._marco_por_id(g.elecciones[0].marco) if g.elecciones and g.elecciones[0].tipo.value=="respuesta" else None
def en_h(g,c,key=None):
    m=frame(g);return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and (key is None or m.clave==key)
def en_j(g,c):
    m=frame(g);return isinstance(m,MarcoJugada) and m.uid==c.uid
def route(g,prefs=(),modes=(),stop=None):
    for _ in range(70):
        if stop and stop():return
        if not g.elecciones:return
        e=g.elecciones[0];aa=acts(g);typ=e.tipo.value
        if typ=="respuesta":a=next(a for a in aa if a.tipo is A.NO_RESPONDER)
        elif typ=="orden":a=next(a for a in aa if a.tipo is A.ELEGIR_ORDEN)
        elif typ=="opcion":
            opts=[a for a in aa if a.tipo is A.ELEGIR_OPCION]
            a=next((q for m in modes for q in opts if q.eleccion==m),opts[0])
        elif typ=="cartas":
            opts=[a for a in aa if a.tipo is A.ELEGIR_CARTAS]
            if e.parametro in ("declaracion_disparadores","declaracion_salida"):
                a=max(opts,key=lambda z:len(z.uids))
            else:
                om={u:i for i,u in enumerate(prefs)}
                a=max(opts,key=lambda q:(sum(u in om for u in q.uids),-sum(om.get(u,100) for u in q.uids),-len(q.uids)))
        else:raise AssertionError(typ)
        apply(g,a)
    raise AssertionError("drenaje no terminó")
def public(g,c):
    s=S(g,g.quien_decide());o=s.observar();d=s._decision()
    ref=d.vista.por_uid.get(c.uid)
    # Compare opaque public token, not raw UID or card name.
    def contains(x):
        if isinstance(x,dict):return any(contains(v) for v in x.values())
        if isinstance(x,(list,tuple)):return any(contains(v) for v in x)
        return x==ref
    return bool(ref and contains(o.get("responde_a",{}).get("objetivos_publicos",[])))
def rootacts(g,c,key,modo=None):
    d=g._activadas_de(c)
    i=next(i for i,a in enumerate(d) if a.get("clave")==key and (modo is None or a.get("opcion")==modo))
    return i,[a for a in acts(g,c.uid,A.ACTIVAR_HABILIDAD) if a.objetivo==i or (i==0 and a.objetivo is None)]
def gold(g,j):return g.state.jugadores[j].n_oro_disponible
def purity(g):return E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events)

class TestAuditoriaOnyriaObjetivosCopia(unittest.TestCase):
    def reject(self,g,a):
        prior=purity(g)
        with self.assertRaises((GameError,ValueError)):g.aplicar(a)
        self.assertEqual(purity(g),prior)

    def mocha(self,j,modelo,stale):
        # #3340 real copying of LIB Mocha; target is not printed Mocha.
        r=1-j;g=escena(j);t=put(j,3340,Z.MANO);m=put(j,modelo,Z.LINEA_DEFENSA,L)
        a=put(j,3005,Z.LINEA_DEFENSA);hidden=put(r,3358,Z.MANO)
        start(g,t);route(g,prefs=(a.uid,m.uid),modes=("copiar",),stop=lambda:en_j(g,t))
        self.assertNotIn(hidden.uid,proyectar_asiento(g,j).por_uid)
        route(g,prefs=(a.uid,m.uid),modes=("copiar",))
        self.assertEqual(g.state.nombre_de(a),g.state.nombre_de(m))
        self.assertNotEqual(a.def_id,m.def_id)
        q=put(j,3055,Z.CEMENTERIO);s=put(j,3052,Z.CEMENTERIO)
        bad=put(r,3055,Z.CEMENTERIO);tal=put(j,3029,Z.CEMENTERIO)
        _,aa=rootacts(g,a,MOCHA);self.assertTrue(aa);apply(g,aa[0])
        route(g,prefs=(q.uid,),stop=lambda:en_h(g,a,MOCHA));self.assertTrue(en_h(g,a,MOCHA))
        if stale=="target":g.state.mover(q,Z.DESTIERRO,razon="fixture_stale")
        if stale=="source":g.state.mover(a,Z.DESTIERRO,razon="fixture_source")
        route(g,prefs=(s.uid,))
        self.assertEqual(q.zona.en_juego,stale!="target")
        if stale!="target":self.assertTrue(C.silenciada(g,q))
        self.assertIs(s.zona,Z.CEMENTERIO);self.assertIs(bad.zona,Z.CEMENTERIO);self.assertIs(tal.zona,Z.CEMENTERIO)
    def test_mocha_copia_raiz_real(self):
        for j in (0,1):
            for n in (2001,2167):
                with self.subTest(j=j,n=n):self.mocha(j,n,"none")
    def test_mocha_copia_referencia_caduca_fuente_sale(self):
        for j in (0,1):
            for n in (2001,2167):
                for stale in ("target","source"):
                    with self.subTest(j=j,n=n,stale=stale):self.mocha(j,n,stale)

    def test_cheshire_nativo_mano_y_cem_ambas_ventanas(self):
        # Same native fixture as test_lote_onyria_12 but both seats/modes.
        for j in (0,1):
            for k in ("mano","cementerio"):
                for modo in ("siempre","solo_si_hay_respuesta"):
                    with self.subTest(j=j,k=k,modo=modo):
                        r=1-j;g=partida_onyria(1);g.modo_ventana_respuesta=modo
                        f=N(g,j,3054,Z.MANO);t=N(g,j,3029,Z.MANO if k=="mano" else Z.CEMENTERIO)
                        a=N(g,j,3128,Z.LINEA_DEFENSA);b=N(g,r,3128,Z.LINEA_DEFENSA)
                        neutralizar_onyria(g,def_de_onyria(3128))
                        for _ in range(2):g.state.oro_de_prueba(j)
                        jugar_onyria(g,f);pay=gold(g,j)
                        responder_onyria(g,opcion=k,elegir=[t.uid,a.uid,b.uid])
                        self.assertIs(t.zona,Z.DESTIERRO);self.assertIs(a.zona,Z.CASTILLO);self.assertIs(b.zona,Z.CASTILLO)
                        self.assertIs(f.zona,Z.LINEA_DEFENSA);self.assertEqual(gold(g,j),pay)

    def test_cheshire_cem_no_autorizado(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=escena(j);f=put(j,3054,Z.LINEA_DEFENSA);t=put(j,3029,Z.CEMENTERIO)
                put(j,3128,Z.LINEA_DEFENSA);put(1-j,3052,Z.LINEA_DEFENSA)
                self.assertFalse(g.puede_jugar_por_efecto(j,t,sin_pagar_coste_impreso=True,fuente=f)[0])
                self.reject(g,Action.jugar(t.uid));self.assertIs(t.zona,Z.CEMENTERIO)
                self.assertTrue(any(a.via_exhumar for a in acts(g,t.uid,A.JUGAR_CARTA)))

    def test_cheshire_objetivo_sale_no_retarget_fuente_sale_resuelve(self):
        for j in (0,1):
            for stale in ("target","source"):
                with self.subTest(j=j,stale=stale):
                    r=1-j;g=escena(j);f=put(j,3054,Z.MANO);t=put(j,3029,Z.CEMENTERIO)
                    a=put(j,3128,Z.LINEA_DEFENSA);b=put(r,3052,Z.LINEA_DEFENSA);spare=put(j,3029,Z.CEMENTERIO)
                    start(g,f);route(g,prefs=(t.uid,),modes=("cementerio",),stop=lambda:en_h(g,f,"etb:cheshire_juega_talisman"))
                    self.assertTrue(en_h(g,f,"etb:cheshire_juega_talisman"));self.assertTrue(public(g,t));pay=gold(g,j)
                    g.state.mover(t if stale=="target" else f,Z.DESTIERRO if stale=="target" else Z.CEMENTERIO,razon="fixture_D")
                    route(g,prefs=(a.uid,b.uid,spare.uid))
                    self.assertIs(t.zona,Z.DESTIERRO);self.assertIs(spare.zona,Z.CEMENTERIO)
                    self.assertEqual(a.zona is Z.CASTILLO and b.zona is Z.CASTILLO,stale=="source")
                    self.assertEqual(gold(g,j),pay)

    def test_roxton_arma_propia_A_sin_pago_y_sin_retarget(self):
        for j in (0,1):
            for n in (3125,3224):
                for stale in (False,True):
                    with self.subTest(j=j,n=n,stale=stale):
                        g=escena(j);f=put(j,n,Z.LINEA_DEFENSA);a=put(j,3012,Z.CEMENTERIO);b=put(j,3012,Z.CEMENTERIO)
                        wrong=put(1-j,3012,Z.CEMENTERIO);tal=put(j,3029,Z.CEMENTERIO);pay=gold(g,j)
                        _,aa=rootacts(g,f,ROX,"subir_arma");self.assertTrue(aa)
                        apply(g,aa[0]);route(g,prefs=(a.uid,),stop=lambda:en_h(g,f,ROX))
                        self.assertTrue(en_h(g,f,ROX));self.assertTrue(public(g,a));self.assertEqual(gold(g,j),pay)
                        if stale:g.state.mover(a,Z.DESTIERRO,razon="fixture_roxton_D")
                        route(g,prefs=(b.uid,))
                        self.assertIs(a.zona,Z.DESTIERRO if stale else Z.MANO);self.assertIs(b.zona,Z.CEMENTERIO)
                        self.assertIs(wrong.zona,Z.CEMENTERIO);self.assertIs(tal.zona,Z.CEMENTERIO)
                        self.assertFalse(rootacts(g,f,ROX,"subir_arma")[1]);self.assertEqual(gold(g,j),pay)

    def test_roxton_arma_ajena_no_es_candidata(self):
        for j in (0,1):
            for n in (3125,3224):
                with self.subTest(j=j,n=n):
                    g=escena(j);f=put(j,n,Z.LINEA_DEFENSA);a=put(1-j,3012,Z.CEMENTERIO);put(j,3029,Z.CEMENTERIO)
                    ix,aa=rootacts(g,f,ROX,"subir_arma");self.assertFalse(aa)
                    self.reject(g,Action.habilidad(f.uid,ix));self.assertIs(a.zona,Z.CEMENTERIO)

    def test_mina_paga_y_muestra_cementerio_propio(self):
        for j in (0,1):
            for n in (3102,3201):
                for stale in (False,True):
                    with self.subTest(j=j,n=n,stale=stale):
                        g=escena(j,3);f=put(j,n,Z.CEMENTERIO);a=put(j,3076,Z.CEMENTERIO)
                        tal=put(j,3029,Z.CEMENTERIO);wrong=put(1-j,3052,Z.CEMENTERIO)
                        spare=put(j,3052,Z.CEMENTERIO);pay=gold(g,j)
                        aa=acts(g,f.uid,A.ACTIVAR_HABILIDAD);self.assertTrue(aa)
                        apply(g,aa[0]);route(g,prefs=(a.uid,),stop=lambda:en_h(g,f))
                        self.assertTrue(en_h(g,f));self.assertTrue(public(g,a));self.assertIs(f.zona,Z.DESTIERRO)
                        self.assertEqual(pay-gold(g,j),1)
                        if stale:g.state.mover(a,Z.DESTIERRO,razon="fixture_mina_D")
                        route(g,prefs=(spare.uid,))
                        self.assertIs(a.zona,Z.DESTIERRO if stale else Z.MANO)
                        for c in (tal,wrong,spare):self.assertIs(c.zona,Z.CEMENTERIO)

    def test_eistibus_otra_carta_publica_no_fuente(self):
        for j in (0,1):
            for n in (3132,3231):
                with self.subTest(j=j,n=n):
                    g=escena(j,0);f=put(j,n,Z.LINEA_DEFENSA);wrong=put(1-j,3101,Z.LINEA_DEFENSA)
                    cs=[put(j,3052,Z.CEMENTERIO) for _ in range(3)]
                    self.assertFalse(acts(g,f.uid,A.ACTIVAR_HABILIDAD));self.reject(g,Action.habilidad(f.uid,0,seleccion=(f.uid,)))
                    a=put(j,3101,Z.LINEA_DEFENSA);before=len(g.state.jugadores[1-j].castillo)
                    aa=acts(g,f.uid,A.ACTIVAR_HABILIDAD);self.assertTrue(aa);apply(g,aa[0])
                    # New public CEM subset is declared before D. Preserve
                    # the original choice to shuffle exactly two, not zero.
                    from test_auditoria_onyria_dhampir_eistibus_v1 import sel
                    cem_pending=lambda:bool(g.elecciones and "eistibus_cem" in g.elecciones[0].clave)
                    route(g,prefs=(a.uid,),stop=lambda:en_h(g,f) or cem_pending())
                    self.assertTrue(cem_pending())
                    self.assertEqual(g.elecciones[0].maximo,2)
                    sel(g,cs[:2],por_puente=False)
                    route(g,stop=lambda:en_h(g,f));self.assertTrue(en_h(g,f));self.assertTrue(public(g,a));self.assertFalse(public(g,f))
                    self.assertEqual({q.get("uid") for q in frame(g).objetivos if q.get("ref")=="eistibus_cem"},{c.uid for c in cs[:2]})
                    route(g,prefs=tuple(c.uid for c in cs));self.assertEqual(before-len(g.state.jugadores[1-j].castillo),2)
                    self.assertEqual(sum(c.zona is Z.CASTILLO for c in cs),2);self.assertIs(wrong.zona,Z.LINEA_DEFENSA)

    def test_disfraz_lado_publico_busqueda_privada(self):
        for j in (0,1):
            for side in ("propio","rival"):
                with self.subTest(j=j,side=side):
                    r=1-j;g=escena(j,7);t=put(j,3314,Z.MANO);a=put(r,3128,Z.LINEA_DEFENSA)
                    own=put(j,3128,Z.CASTILLO);opp=put(r,3128,Z.CASTILLO)
                    good,bad=(own,opp) if side=="propio" else (opp,own);owner=good.owner
                    hidden=put(r,3029,Z.MANO)
                    aa=acts(g,t.uid,A.JUGAR_CARTA);self.assertTrue(aa);self.assertTrue(visible(g,aa))
                    # Hidden swap leaves all public action choices invariant.
                    p=g.state.jugadores[r];i=p.mano.index(hidden);k=p.castillo.index(opp)
                    p.mano[i]=opp;p.castillo[k]=hidden;opp.zona,hidden.zona=Z.MANO,Z.CASTILLO
                    try:self.assertEqual(acts(g,t.uid,A.JUGAR_CARTA),aa)
                    finally:p.mano[i]=hidden;p.castillo[k]=opp;opp.zona,hidden.zona=Z.CASTILLO,Z.MANO
                    start(g,t);route(g,prefs=(a.uid,),modes=("castillo_"+side,),stop=lambda:en_j(g,t))
                    self.assertTrue(en_j(g,t));self.assertTrue(public(g,a));obs=S(g,g.quien_decide()).observar()
                    self.assertEqual(obs.get("responde_a",{}).get("castillo_asiento"),owner)
                    self.assertNotIn(opp.uid,proyectar_asiento(g,j).por_uid)
                    def search():return bool(g.elecciones and g.elecciones[0].clave.startswith("buscar:"))
                    route(g,modes=("castillo_"+side,),stop=search);self.assertTrue(search());e=g.elecciones[0]
                    self.assertTrue(e.privada);self.assertIn(good.uid,e.candidatos);self.assertNotIn(bad.uid,e.candidatos)
                    self.assertEqual(e.dueno_castillo,owner)
                    route(g,prefs=(good.uid,),modes=("castillo_"+side,));self.assertTrue(good.zona.en_juego)
                    self.assertEqual(good.controller,j);self.assertIs(bad.zona,Z.CASTILLO)

    def test_inmunidad_cancelacion_fijada_A_3020_3022_y_control(self):
        for j in (0,1):
            for n in (3020,3022,3059):
                with self.subTest(j=j,n=n):
                    r=1-j;g=escena(j,0,0)
                    for k in (0,1):
                        for _ in range(8):put(k,3306,Z.RESERVA_ORO)
                    f=put(j,n,Z.MANO);counter=put(r,4253,Z.MANO,TT);put(r,3023,Z.LINEA_DEFENSA)
                    start(g,f);route(g,modes=("buscar",),stop=lambda:en_h(g,f));self.assertTrue(en_h(g,f));m=frame(g)
                    self.assertEqual(g.puede_cancelar_marco(m,counter)[0],n==3059)
                    self.assertEqual(bool(acts(g,counter.uid,A.JUGAR_CARTA)),n==3059)
                    if n!=3059:
                        self.assertIn("cancelar",m.inmunidades_fijadas)
                        g.state.mover(f,Z.CEMENTERIO,razon="fixture_sale_D")
                        self.assertFalse(g.puede_cancelar_marco(m,counter)[0])
                        self.assertFalse(acts(g,counter.uid,A.JUGAR_CARTA))

    def test_allan_copia_y_original_recargo_uid(self):
        # Literal 'este Aliado', FAQ Allan tax for actual activation/play.
        # One source or mixed original+grant; not a mass trigger adjudication.
        for j in (0,1):
            for n in (3149,3248):
                for mixed in (False,True):
                    with self.subTest(j=j,n=n,mixed=mixed):
                        r=1-j;g=escena(j,7,5);t=put(j,n,Z.MANO);rec=put(j,3040,Z.LINEA_DEFENSA)
                        other=put(j,3040,Z.LINEA_DEFENSA);don=put(j,3024,Z.CEMENTERIO)
                        start(g,t);route(g,prefs=(rec.uid,don.uid))
                        original=put(j,3024,Z.LINEA_DEFENSA) if mixed else None
                        g.state.turno_de=g.state.activo=g.state.prioridad=r;g.state.inactivo=j;g.state.tp=TP.VIGILIA_LIBRE
                        s=put(r,3030,Z.MANO);before=purity(g)
                        self.assertEqual(g.coste_adicional_total(s,r,objetivos=(rec.uid,)),1)
                        self.assertEqual(g.coste_adicional_total(s,r,objetivos=(other.uid,)),0)
                        if original:self.assertEqual(g.recargo_por_afectar(r,(original.uid,)),1)
                        self.assertEqual(purity(g),before);pay=gold(g,r)
                        start(g,s);route(g,prefs=(rec.uid,),stop=lambda:en_j(g,s))
                        self.assertTrue(en_j(g,s));self.assertEqual(pay-gold(g,r),2)

if __name__=="__main__":unittest.main()
