"""Portable regressions for ONY P0PROFD c17 data + precise raw preflight.
Execute after candidate DCORE/DDATA/PURE gates, not with old base.
Printed exact roots; DAR §§6 A/B/D/E, 8 Buscar/Barajar. Synthetic state
mutations only establish prior quota/copy expiry; legal actions via arbiter.
No external audit helpers, absolute paths, receipts, or runner.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, GameError, Zone as Z
from myl.engine.marcos import MarcoHabilidad,MarcoJugada
from myl.engine import continuas as C, keywords as K
from tools import laboratorio_ia_estricto as E
from plantilla_onyria import colocar_onyria as N
from plantilla_titanes import colocar_titanes as TT
from plantilla_cartas import colocar as V
import test_meta_siete_reparaciones as U

def scene(j,oro=3,otro=5):
    g=U.setup(j);g.modo_ventana_respuesta="siempre"
    U.oro(j,oro);U.oro(1-j,otro)
    for k in (0,1):
        for _ in range(8):U.carta(V,k,65,Z.CASTILLO)
    return g
def put(j,n,z,p=N):return U.carta(p,j,n,z)
def acts(g,c=None,t=None):
    return [a for a in g.acciones_legales(g.quien_decide()) if (c is None or a.uid==c.uid) and (t is None or a.tipo is t)]
def root(g,c,key,mode=None):
    i=next(i for i,d in enumerate(g._activadas_de(c)) if d.get("clave")==key and (mode is None or d.get("opcion")==mode))
    return i,[a for a in acts(g,c,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0)==i]
def apply(g,a):
    assert a in acts(g),(a,g.state.tp,g.quien_decide())
    g.aplicar(a)
    if not (g.elecciones or g.pendientes_mul):g.auto_avanzar()
def frame(g):
    return g._marco_por_id(g.elecciones[0].marco) if g.elecciones and g.elecciones[0].tipo.value=="respuesta" else None
def own_h(g,c):
    m=frame(g);return isinstance(m,MarcoHabilidad) and m.fuente==c.uid
def own_j(g,c):
    m=frame(g);return isinstance(m,MarcoJugada) and m.uid==c.uid
def targets(g,c):
    return {x["uid"] for x in frame(g).objetivos if "uid" in x} if own_h(g,c) else set()
def reserve(g,j):return len(g.state.jugadores[j].reserva_oro)
def purity(g):
    return E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events),g._criterio_secuencia_accion
def route(g,prefs=(),stop=None):
    for _ in range(70):
        if stop and stop():return
        if not g.elecciones:return
        e=g.elecciones[0];aa=acts(g);kind=e.tipo.value
        if kind=="respuesta":a=next(x for x in aa if x.tipo is A.NO_RESPONDER)
        elif kind=="orden":a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
        elif kind=="opcion":a=next(x for x in aa if x.tipo is A.ELEGIR_OPCION)
        elif kind=="cartas":
            opts=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
            assert opts,(kind,e.clave)
            if e.parametro in ("declaracion_disparadores","declaracion_salida"):a=max(opts,key=lambda x:len(x.uids))
            else:
                om={uid:i for i,uid in enumerate(prefs)}
                a=max(opts,key=lambda q:(sum(u in om for u in q.uids),-sum(om.get(u,100) for u in q.uids),-len(q.uids)))
        else:raise AssertionError(kind)
        apply(g,a)
    raise AssertionError("route did not settle")

class TestAuditoriaOnyriaCostesPublicos(unittest.TestCase):
    def assert_raw_reject(self,g,c,i):
        # Compare complete relevant public outcome, including the ordinal
        # that used to change even though the actual action was rejected.
        s=purity(g)
        self.assertFalse(any((a.objetivo or 0)==i for a in acts(g,c,A.ACTIVAR_HABILIDAD)))
        self.assertEqual(purity(g),s)
        with self.assertRaises((GameError,ValueError)):g.aplicar(Action.habilidad(c.uid,i))
        self.assertEqual(purity(g),s)

    def test_mung_ambas_impresiones_cupo_agotado_no_paga(self):
        for j in (0,1):
            for n in (3145,3244):
                with self.subTest(j=j,n=n):
                    g=scene(j,oro=2);f=put(j,n,Z.CEMENTERIO);wanted=put(j,3018,Z.CASTILLO)
                    put(1-j,4096,Z.RESERVA_ORO,TT);g.registrar_busqueda(j,2);p=reserve(g,j)
                    i,_=root(g,f,"activada:mung_cementerio_busca_aliado")
                    self.assert_raw_reject(g,f,i);self.assertIs(f.zona,Z.CEMENTERIO)
                    self.assertEqual(reserve(g,j),p);self.assertIs(wanted.zona,Z.CASTILLO)
                    self.assertEqual(g.busquedas_de_jugador(j),2)

    def test_mung_ambas_impresiones_ultimo_cupo_y_cancelacion(self):
        for j in (0,1):
            for n in (3145,3244):
                for cancel in (False,True):
                    with self.subTest(j=j,n=n,cancel=cancel):
                        g=scene(j,oro=2);f=put(j,n,Z.CEMENTERIO);wanted=put(j,3018,Z.CASTILLO)
                        wrong=put(j,3306,Z.CASTILLO);put(1-j,4096,Z.RESERVA_ORO,TT)
                        signo=put(1-j,4057,Z.RESERVA_ORO,TT);g.registrar_busqueda(j,1);p=reserve(g,j)
                        _,aa=root(g,f,"activada:mung_cementerio_busca_aliado")
                        self.assertTrue(aa);apply(g,aa[0]);route(g,stop=lambda:own_h(g,f))
                        self.assertTrue(own_h(g,f));self.assertIs(f.zona,Z.DESTIERRO)
                        self.assertEqual(reserve(g,j),p-1)
                        aa=acts(g,signo,A.ACTIVAR_HABILIDAD);self.assertTrue(aa)
                        if cancel:apply(g,aa[0])
                        route(g,prefs=(wanted.uid,))
                        self.assertIs(f.zona,Z.DESTIERRO);self.assertEqual(reserve(g,j),p-1)
                        self.assertIs(wanted.zona,Z.CASTILLO if cancel else Z.MANO)
                        self.assertIs(wrong.zona,Z.CASTILLO);self.assertEqual(g.busquedas_de_jugador(j),1 if cancel else 2)

    def moreau(self,j,n,count,stale=False,cancel=False):
        g=scene(j,oro=2);f=put(j,n,Z.RESERVA_ORO)
        x=put(j,3018,Z.CEMENTERIO);y=put(1-j,3265,Z.CEMENTERIO);z=put(1-j,3041,Z.CEMENTERIO)
        s=put(1-j,4057,Z.RESERVA_ORO,TT);p=reserve(g,j);b=len(g.state.jugadores[j].mano)
        _,aa=root(g,f,"activada:isla_moreau_baraja_roba");self.assertTrue(aa);apply(g,aa[0])
        picks=(x.uid,y.uid)[:count];route(g,prefs=picks,stop=lambda:own_h(g,f))
        self.assertTrue(own_h(g,f));self.assertEqual(targets(g,f),set(picks));self.assertEqual(reserve(g,j),p-1)
        if stale:g.state.mover(x,Z.DESTIERRO,razon="fixture_copia_publica_caduca")
        if cancel:
            a=acts(g,s,A.ACTIVAR_HABILIDAD);self.assertTrue(a);apply(g,a[0])
        route(g,prefs=(y.uid,z.uid))
        self.assertIs(x.zona,Z.DESTIERRO if stale else (Z.CASTILLO if count>=1 and not cancel else Z.CEMENTERIO))
        self.assertIs(y.zona,Z.CASTILLO if count==2 and not cancel else Z.CEMENTERIO)
        self.assertIs(z.zona,Z.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[j].mano)-b,0 if cancel else 1)
        self.assertEqual(reserve(g,j),p-1);self.assertFalse(acts(g,f,A.ACTIVAR_HABILIDAD))

    def test_moreau_ambas_impresiones_hasta_dos_y_robo_independiente(self):
        for j in (0,1):
            for n in (3159,3258):
                for k in (0,1,2):
                    with self.subTest(j=j,n=n,count=k):self.moreau(j,n,k)

    def test_moreau_ambas_impresiones_caducidad_y_cancelacion_no_retoma(self):
        for j in (0,1):
            for n in (3159,3258):
                for cancel in (False,True):
                    with self.subTest(j=j,n=n,cancel=cancel):self.moreau(j,n,2,stale=not cancel,cancel=cancel)

    def test_pater_umbral_propio_y_rechazo_ordinal(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=scene(j);f=put(j,3274,Z.LINEA_DEFENSA);x=put(1-j,3018,Z.LINEA_DEFENSA)
                for _ in range(2):put(j,3306,Z.DESTIERRO)
                put(1-j,3306,Z.DESTIERRO)
                i,_=root(g,f,"activada:dis_pater_baraja_aliado_oponente")
                self.assert_raw_reject(g,f,i);self.assertTrue(x.zona.en_juego)

    def test_pater_publica_fija_blanco_no_retarget(self):
        for j in (0,1):
            for stale in (False,True):
                with self.subTest(j=j,stale=stale):
                    g=scene(j);f=put(j,3274,Z.LINEA_DEFENSA)
                    x=put(1-j,3018,Z.LINEA_DEFENSA);alt=put(1-j,3265,Z.LINEA_DEFENSA)
                    for _ in range(3):put(j,3306,Z.DESTIERRO)
                    _,aa=root(g,f,"activada:dis_pater_baraja_aliado_oponente")
                    self.assertTrue(aa);apply(g,aa[0]);route(g,prefs=(x.uid,),stop=lambda:own_h(g,f))
                    self.assertTrue(own_h(g,f));self.assertEqual(targets(g,f),{x.uid})
                    if stale:g.state.mover(x,Z.DESTIERRO,razon="fixture_copia_caduca")
                    route(g,prefs=(alt.uid,));self.assertIs(x.zona,Z.DESTIERRO if stale else Z.CASTILLO)
                    self.assertTrue(alt.zona.en_juego)

    def test_cerbero_dos_modos_cupo_and_sabuesos(self):
        for j in (0,1):
            for n,mode in ((3260,None),(3261,"gana"),(3261,"pierde")):
                for quota in (1,2):
                    with self.subTest(j=j,n=n,mode=mode,quota=quota):
                        g=scene(j);f=put(j,n,Z.LINEA_DEFENSA);x=put(1-j,3018,Z.LINEA_DEFENSA)
                        beast=put(j,3041,Z.CASTILLO);wrong=put(j,3265,Z.CASTILLO)
                        put(1-j,4096,Z.RESERVA_ORO,TT);g.registrar_busqueda(j,quota)
                        key="activada:sabuesos_busca_bestia_y_gana_2" if n==3260 else "activada:cerbero_busca_bestia_y_fuerza"
                        i,aa=root(g,f,key,mode);target=x if n==3261 else f;base=g.fuerza_efectiva(target)
                        if quota==2:
                            self.assert_raw_reject(g,f,i);self.assertIs(beast.zona,Z.CASTILLO)
                            self.assertEqual(g.fuerza_efectiva(target),base);self.assertEqual(g.busquedas_de_jugador(j),2);continue
                        self.assertTrue(aa);apply(g,aa[0]);route(g,prefs=(x.uid,),stop=lambda:own_h(g,f))
                        self.assertTrue(own_h(g,f))
                        if n==3261:self.assertEqual(targets(g,f),{x.uid})
                        route(g,prefs=(beast.uid,));self.assertIs(beast.zona,Z.CEMENTERIO)
                        self.assertIs(wrong.zona,Z.CASTILLO);self.assertEqual(g.fuerza_efectiva(target),base+(-2 if mode=="pierde" else 2))
                        self.assertEqual(g.busquedas_de_jugador(j),2);self.assertFalse(acts(g,f,A.ACTIVAR_HABILIDAD))

    def test_nanna_coste_indesterrable_legal_control(self):
        for j in (0,1):
            for immune in (False,True):
                with self.subTest(j=j,immune=immune):
                    r=1-j;g=scene(r,oro=5,otro=3);f=put(j,3278,Z.LINEA_DEFENSA)
                    if immune:
                        w=put(j,3288,Z.LINEA_DEFENSA);f.armas.append(w.uid)
                    t=put(r,3358,Z.MANO);x=put(r,3018,Z.LINEA_DEFENSA)
                    a=acts(g,t,A.JUGAR_CARTA);self.assertTrue(a);apply(g,a[0])
                    route(g,prefs=(x.uid,),stop=lambda:own_j(g,t));self.assertTrue(own_j(g,t));m=frame(g)
                    i,aa=root(g,f,"activada:nanna_desterrarse_anular_talisman")
                    self.assertEqual(bool(C.keywords_con_auras(g,f)&K.KW_INDESTERRABLE),immune)
                    if immune:self.assert_raw_reject(g,f,i)
                    else:
                        self.assertTrue(aa);apply(g,aa[0]);route(g,prefs=(t.uid,),stop=lambda:own_h(g,f))
                        self.assertTrue(own_h(g,f));self.assertIs(f.zona,Z.DESTIERRO)
                    route(g,prefs=(x.uid,));self.assertEqual(bool(m.anulada),not immune)
                    self.assertIs(f.zona,Z.LINEA_DEFENSA if immune else Z.DESTIERRO)

    def test_huitzilin_origen_reserva_vs_pagado(self):
        for j in (0,1):
            for paid in (False,True):
                with self.subTest(j=j,paid=paid):
                    r=1-j;g=scene(r,oro=4,otro=4);f=put(j,3290,Z.ORO_PAGADO if paid else Z.RESERVA_ORO)
                    src=put(r,4158,Z.LINEA_APOYO,TT)
                    _,aa=root(g,src,"activada:metropolitan_convierte_aliado_f3")
                    self.assertTrue(aa);apply(g,aa[0]);route(g,stop=lambda:own_h(g,src))
                    self.assertTrue(own_h(g,src));m=frame(g)
                    i,aa=root(g,f,"activada:huitzilin_cancelar_habilidad")
                    if paid:self.assert_raw_reject(g,f,i)
                    else:
                        self.assertTrue(aa);apply(g,aa[0]);route(g,prefs=(src.uid,),stop=lambda:own_h(g,f))
                        self.assertTrue(own_h(g,f));self.assertIs(f.zona,Z.CASTILLO)
                    route(g);self.assertEqual(bool(m.cancelada),not paid)
                    self.assertIs(f.zona,Z.ORO_PAGADO if paid else Z.CASTILLO)
                    if not paid:self.assertFalse(acts(g,src,A.ACTIVAR_HABILIDAD))

if __name__=="__main__":unittest.main()
