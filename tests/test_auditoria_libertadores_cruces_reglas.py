"""Regresiones de contraste Libertadores: escenarios sintéticos, no certificación de edición.
Sin snapshots dorados: se exige la regla observable por API, en ambos asientos.
Portatil en tests/. El launcher impone afinidad y puede correr unittest.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, GameError, CardType
from myl.engine.marcos import MarcoJugada,MarcoHabilidad
from myl.engine import efectos as FX, continuas as C
from myl.engine.timing import TP
from myl.engine.vista_jugador import proyectar_asiento
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
import test_meta_siete_reparaciones as U

# Helpers locales, sin rutas ni runner externo. El launcher controla CPU/Job.
def escena(j,oro=6,otro=4):
    g=U.setup(j)
    g.modo_ventana_respuesta="siempre"
    U.oro(j,oro);U.oro(1-j,otro)
    for k in (0,1):
        for _ in range(8):U.carta(V,k,65,Z.CASTILLO)
    return g

def poner(j,n,z,plantilla):
    return U.carta(plantilla,j,n,z)

def auto(g):
    if not (g.pendientes_mul or g.elecciones):
        g.auto_avanzar()

def pend(g):
    return U.meta()

def resp(g):
    if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
        return None
    return g._marco_por_id(g.elecciones[0].marco)

def route(g,*,prefs=(),modes=(),before=None,cap=65):
    # Control directo del motor, sin tickets, sin piloto. Solo continúa
    # efectos/ventanas. No inicia una jugada nueva fuera de elección.
    for _ in range(cap):
        if before and before(g):return
        if not g.elecciones:return
        e=g.elecciones[0];acts=g.acciones_legales(g.quien_decide())
        if e.tipo.value=="respuesta":
            a=Action.no_responder()
        elif e.tipo.value=="orden":
            a=next(x for x in acts if x.tipo is A.ELEGIR_ORDEN)
        elif e.tipo.value=="opcion":
            opts=[x for x in acts if x.tipo is A.ELEGIR_OPCION]
            a=next((x for name in modes for x in opts if x.eleccion==name),opts[0])
        elif e.tipo.value=="cartas":
            choices=[x for x in acts if x.tipo is A.ELEGIR_CARTAS]
            if e.parametro in ("declaracion_disparadores","declaracion_salida"):
                a=max(choices,key=lambda x:len(x.uids))
            else:
                rank={u:i for i,u in enumerate(prefs)}
                a=max(choices,key=lambda x:(sum(u in rank for u in x.uids),
                    -sum(rank.get(u,100) for u in x.uids),-len(x.uids)))
        else:raise AssertionError(("continuacion desconocida",pend(g)))
        assert a in acts,(str(a),pend(g))
        g.aplicar(a);auto(g)
    raise AssertionError(("drenaje acotado",pend(g)))

def sel(g,cs):
    e=g.elecciones[0];wanted={x.uid if hasattr(x,"uid") else x for x in cs}
    for _ in range(12):
        if not g.elecciones or g.elecciones[0] is not e:return
        choices=[a for a in g.acciones_legales(g.quien_decide()) if a.tipo is A.ELEGIR_CARTAS]
        direct=next((a for a in choices if set(a.uids)==wanted),None)
        if direct is None:
            direct=next((a for a in choices if set(e.eleccion_uids)<set(a.uids)<=wanted),None)
        assert direct is not None,("seleccion exacta ausente",pend(g),wanted)
        g.aplicar(direct);auto(g)
    raise AssertionError(("seleccion no concluye",pend(g),wanted))

def invalida(g,a):
    def foto():
        return (tuple(tuple((c.uid,c.def_id,c.identidad_copia,c.zona,c.owner,c.controller)
                            for c in p.todas()) for p in g.state.jugadores),
                tuple((p.oro_virtual,p.n_oro_disponible) for p in g.state.jugadores),
                tuple(repr(ev.to_dict()) for ev in g.log.events),
                g.rng.getstate(),g.state.tp,g.quien_decide(),repr(pend(g)))
    before=foto()
    try:g.aplicar(a)
    except (GameError,ValueError):return before==foto()
    return False

def q(j,n,z=Z.LINEA_DEFENSA):return poner(j,n,z,L)
def dj(g,t,r):
    m=resp(g)
    return isinstance(m,MarcoJugada) and m.uid==t.uid and g.quien_decide()==r and not m.en_e
def sel_card(g,t):
    return bool(g.elecciones and g.elecciones[0].tipo.value=="cartas" and t.uid in g.elecciones[0].candidatos)
def acciones(g,c,tipo):
    return [a for a in g.acciones_legales(g.quien_decide()) if a.uid==c.uid and a.tipo is tipo]
def empieza(g,t,ex=None):
    aa=acciones(g,t,A.JUGAR_CARTA)
    if ex is not None:aa=[a for a in aa if a.via_exhumar==ex]
    assert aa,("jugada ausente",g.db.get(t.def_id).numero,pend(g))
    g.aplicar(aa[0])
    auto(g)
def mano(g,j):return len(g.state.jugadores[j].mano)
def oro(g,j):return len(g.state.jugadores[j].oro_pagado)
def castillos(g):return tuple(tuple(c.uid for c in p.castillo) for p in g.state.jugadores)
def no_respuesta(g,j):return all(a.tipo is A.NO_RESPONDER for a in g.acciones_legales(j))

# Independent source/event oracles; no external QA fixtures or agent fallback.
def dh(g,t,r):
    m=resp(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==t.uid and g.quien_decide()==r and not m.en_e
def caps(g):
    m=resp(g)
    return {x["uid"] for x in m.objetivos} if m else set()
def aplicar(g,a):
    assert a in g.acciones_legales(g.quien_decide()), ("acción ausente",str(a))
    g.aplicar(a);auto(g)
def activadas(g,t,key,modo=None):
    indices={i for i,d in enumerate(g._activadas_de(t)) if d.get("clave")==key and d.get("opcion")==modo}
    return [a for a in acciones(g,t,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0) in indices]
def elegir_act(g,t,key,modo=None,costo=()):
    aa=activadas(g,t,key,modo)
    exact=next((a for a in aa if tuple(a.uids)==tuple(x.uid for x in costo)),None)
    if exact is None:exact=next((a for a in aa if not a.uids),None)
    assert exact is not None,("activacion ausente",key,modo)
    aplicar(g,exact)

class TestLibertadoresCrucesReglas(unittest.TestCase):
    def test_haka_efecto_rival_destierro_a_y_no_al_anular(self):
        for j in (0,1):
            r=1-j
            for how in ("mano","rival","anular","propio","sin_blanco"):
                with self.subTest(j=j,how=how):
                    g=escena(j if how=="mano" else r,oro=8,otro=8)
                    t=q(j,2229,Z.MANO if how=="mano" else Z.CASTILLO)
                    a=q(r,2001 if how=="sin_blanco" else 2019);b=q(r,2001)
                    mal=poner(r,1166,Z.MANO,D);m0=mano(g,j)
                    if how=="mano":empieza(g,t)
                    else:
                        deck=g.state.jugadores[j].castillo;deck.remove(t);deck.appendleft(t)
                        FX.botar(g,j if how=="propio" else r,n=1,a="propio" if how=="propio" else "rival")
                        g.despachar_cementerio_pendientes()
                    route(g,before=lambda g:dj(g,t,r),prefs=(t.uid,a.uid),cap=75)
                    abre=how in ("mano","rival","anular")
                    self.assertEqual(dj(g,t,r),abre)
                    if abre:
                        self.assertEqual(caps(g),{a.uid})
                        self.assertEqual(t.zona is Z.DESTIERRO,how!="mano")
                    if how=="anular":
                        self.assertTrue(acciones(g,mal,A.JUGAR_CARTA));empieza(g,mal);route(g,prefs=(t.uid,),cap=80)
                    route(g,prefs=(a.uid,),cap=75)
                    self.assertIs(t.zona,Z.DESTIERRO if how in ("rival","anular") else Z.CEMENTERIO)
                    self.assertEqual(not a.zona.en_juego,how in ("rival","mano"))
                    self.assertTrue(b.zona.en_juego)
                    self.assertEqual(mano(g,j)-m0+(how=="mano"),int(how in ("rival","mano")))

    def test_naval_cementerio_coste_externo_cancelacion_y_duracion(self):
        from tests.plantilla_titanes import colocar_titanes as TT
        for j in (0,1):
            r=1-j
            for mode in ("turno","proximo"):
                for how in ("normal","cancel","recargo_paga","recargo_impide"):
                    with self.subTest(j=j,mode=mode,how=how):
                        g=escena(j,oro=int(how=="recargo_paga"),otro=8)
                        t=q(j,2203,Z.CEMENTERIO);a=q(r,2013,Z.LINEA_APOYO);b=q(r,2013,Z.LINEA_APOYO)
                        if how.startswith("recargo"):poner(r,1003,Z.LINEA_DEFENSA,D)
                        contra=poner(r,4057,Z.RESERVA_ORO,TT)
                        key="activada:combate_naval_quita_habilidad_"+mode
                        aa=activadas(g,t,key);p0=oro(g,j)
                        if how=="recargo_impide":
                            self.assertFalse(aa)
                            idx=next(i for i,d in enumerate(g._activadas_de(t)) if d.get("clave")==key)
                            self.assertTrue(invalida(g,Action.habilidad(t.uid,idx)))
                            self.assertIs(t.zona,Z.CEMENTERIO);continue
                        self.assertTrue(aa);aplicar(g,aa[0]);route(g,prefs=(a.uid,),before=lambda g:dh(g,t,r),cap=65)
                        self.assertTrue(dh(g,t,r));m=resp(g)
                        self.assertEqual(caps(g),{a.uid});self.assertIs(t.zona,Z.DESTIERRO)
                        self.assertEqual(oro(g,j)-p0,int(how=="recargo_paga"))
                        self.assertFalse(C.silenciada(g,a))
                        if how=="cancel":
                            aa=acciones(g,contra,A.ACTIVAR_HABILIDAD);self.assertTrue(aa);aplicar(g,aa[0])
                        route(g,cap=65)
                        self.assertEqual(m.cancelada,how=="cancel")
                        self.assertEqual(C.silenciada(g,a),mode=="turno" and how!="cancel")
                        self.assertFalse(C.silenciada(g,b))
                        if mode=="proximo":
                            g.state.tp=TP.FIN_DE_TURNO;g.auto_avanzar();route(g,cap=65)
                            self.assertEqual(C.silenciada(g,a),how!="cancel")
                            g.state.tp=TP.FIN_DE_TURNO;g.auto_avanzar();route(g,cap=65)
                            self.assertFalse(C.silenciada(g,a))

    def test_naval_talisman_captura_suma_y_no_redirige(self):
        for j in (0,1):
            for how in ("cero","uno","dos","vence"):
                with self.subTest(j=j,how=how):
                    r=1-j;g=escena(j,oro=8,otro=8)
                    t=q(j,2203,Z.MANO);a=q(j,2013,Z.LINEA_APOYO);b=q(r,2013,Z.LINEA_APOYO)
                    alt=q(r,2013,Z.LINEA_APOYO);high=q(r,2161,Z.LINEA_APOYO);bad=q(r,2001)
                    self.assertEqual(g.db.get(high.def_id).coste_oro,4)
                    p0=oro(g,j);empieza(g,t)
                    route(g,before=lambda g:sel_card(g,a) or dj(g,t,r),cap=65)
                    self.assertTrue(sel_card(g,a));e=g.elecciones[0]
                    self.assertEqual((e.minimo,e.maximo),(0,2))
                    self.assertNotIn(bad.uid,e.candidatos)
                    self.assertTrue(invalida(g,Action.elegir_cartas((a.uid,high.uid))))
                    want=() if how=="cero" else (a,) if how=="uno" else (a,b)
                    sel(g,want);route(g,before=lambda g:dj(g,t,r),cap=65)
                    self.assertTrue(dj(g,t,r));self.assertEqual(caps(g),{c.uid for c in want})
                    self.assertEqual(oro(g,j)-p0,2)
                    if how=="vence":g.state.mover(a,Z.CEMENTERIO,razon="fixture_vencimiento")
                    # City #2013 has a legal independent exit trigger that
                    # may shuffle one opposing card. Choose zero there, not
                    # a replacement on Naval's already captured targets.
                    route(g,prefs=tuple(c.uid for c in want),cap=65)
                    self.assertEqual(a.zona is Z.DESTIERRO,how in ("uno","dos"))
                    self.assertEqual(b.zona is Z.DESTIERRO,how in ("dos","vence"))
                    self.assertIs(alt.zona,Z.LINEA_APOYO)
                    self.assertIs(high.zona,Z.LINEA_APOYO)
                    self.assertTrue(bad.zona.en_juego)

    def test_reni_captura_dos_publicas_y_no_sustituye(self):
        for j in (0,1):
            r=1-j
            for how in ("uno","dos","vence","vence_dos"):
                with self.subTest(j=j,how=how):
                    g=escena(j,oro=12,otro=12);t=q(j,2163,Z.MANO)
                    a=q(j,2001,Z.CEMENTERIO);b=q(j,2045,Z.CEMENTERIO)
                    wrong=q(j,2012,Z.CEMENTERIO);foreign=q(r,2001,Z.CEMENTERIO)
                    want=(a,b) if how in ("dos","vence_dos") else (a,)
                    empieza(g,t);route(g,prefs=tuple(c.uid for c in want),before=lambda g:dh(g,t,r),cap=70)
                    self.assertTrue(dh(g,t,r));self.assertEqual(caps(g),{c.uid for c in want})
                    if how.startswith("vence"):g.state.mover(a,Z.DESTIERRO,razon="fixture_vence")
                    route(g,prefs=(b.uid,wrong.uid),cap=70)
                    self.assertEqual(a.zona is Z.MANO,not how.startswith("vence"))
                    self.assertEqual(b.zona is Z.MANO,how in ("dos","vence_dos"))
                    self.assertIs(wrong.zona,Z.CEMENTERIO);self.assertIs(foreign.zona,Z.CEMENTERIO)

    def test_millalobo_reimpresiones_oro_independiente_del_blanco(self):
        for j in (0,1):
            r=1-j
            for n in (2005,2171):
                for how in ("rival","vence","propio","cero","etb","etb_vence","etb_cero"):
                    with self.subTest(j=j,n=n,how=how):
                        g=escena(j if how=="propio" or how.startswith("etb") else r,oro=12,otro=12)
                        t=q(j,n,Z.MANO if how.startswith("etb") else Z.LINEA_DEFENSA)
                        a=q(r,2018);b=q(r,2045);money=q(r,2035,Z.RESERVA_ORO);old=g.state.jugadores[j].oro_virtual
                        if how.startswith("etb"):empieza(g,t)
                        else:g._disparar_ventana("comienzo_vigilia")
                        want=() if how in ("cero","etb_cero") else (a.uid,)
                        route(g,prefs=want,before=lambda g:dh(g,t,r),cap=80)
                        if how!="propio":
                            self.assertTrue(dh(g,t,r));self.assertEqual(caps(g),set(want))
                            self.assertEqual(g.state.jugadores[j].oro_virtual,old)
                        if how in ("vence","etb_vence"):g.state.mover(a,Z.CEMENTERIO,razon="fixture_vence")
                        route(g,prefs=(b.uid,),cap=80)
                        self.assertEqual(g.state.jugadores[j].oro_virtual-old,0 if how=="propio" else 1)
                        self.assertEqual(a.zona is Z.DESTIERRO,how in ("rival","etb"))
                        self.assertTrue(b.zona.en_juego);self.assertIs(money.zona,Z.RESERVA_ORO)

    def test_pihuchen_pan_coste_completo_y_rechazo_sin_mutar(self):
        for j in (0,1):
            for n in (13,14,15):
                for how in ("jugar","poner"):
                    with self.subTest(j=j,n=n,how=how):
                        r=1-j;g=escena(j,oro=15,otro=15)
                        for _ in range(15):poner(j,65,Z.CASTILLO,V)
                        q(j,2052);poner(r,1212,Z.LINEA_APOYO,D)
                        p=g.state.jugadores[j];p.botadas_desterradas_castillo_este_turno=n
                        a=q(j,2018,Z.CEMENTERIO if how=="poner" else Z.MANO);old=len(p.destierro)
                        paid=n==13
                        self.assertEqual(C.puede_jugar_carta(g,j,a)[0],paid)
                        if how=="jugar":
                            aa=acciones(g,a,A.JUGAR_CARTA);self.assertEqual(bool(aa),paid)
                            if not paid:self.assertTrue(invalida(g,Action.jugar(a.uid)))
                            else:aplicar(g,aa[0])
                        else:FX.poner_en_juego(g,j,carta=a.uid,desde="cementerio_propio")
                        route(g,cap=80)
                        self.assertEqual(a.zona.en_juego,paid)
                        self.assertEqual(len(p.destierro)-old,2 if paid else 0)

    def test_chonchon_historial_exacto_y_anulacion(self):
        for j in (0,1):
            r=1-j
            for turn in (9,7,8,5,None):
                for etb in (False,True):
                    with self.subTest(j=j,turn=turn,etb=etb):
                        g=escena(j,oro=15,otro=15);g.state.turno=9
                        a=q(j,2111,Z.MANO)
                        if turn is not None:g.state.busquedas_historial.append({"jugador":j,"castillo":r,"turno":turn})
                        if etb:counter=poner(r,1129,Z.RESERVA_ORO,D)
                        else:
                            counter=q(r,2246,Z.MANO)
                            for _ in range(6):q(r,2001,Z.MANO)
                        empieza(g,a)
                        if etb:route(g,modes=("propio",),before=lambda g:dh(g,a,r),cap=90)
                        else:route(g,before=lambda g:dj(g,a,r),cap=65)
                        self.assertTrue(dh(g,a,r) if etb else dj(g,a,r))
                        m=resp(g);protected=turn in (9,7)
                        legal=g.puede_cancelar_marco(m,counter)[0] if etb else g.puede_anular_marco(m,counter)[0]
                        self.assertEqual(legal,not protected)
                        self.assertEqual(bool(acciones(g,counter,A.ACTIVAR_HABILIDAD if etb else A.JUGAR_CARTA)),not protected)
                        if protected and not etb:self.assertTrue(invalida(g,Action.jugar(counter.uid)))

    def test_bernardo_y_espiritu_cancelan_activada_desde_cementerio(self):
        for j in (0,1):
            for n in (2002,2168,2257):
                with self.subTest(j=j,n=n):
                    r=1-j;g=escena(r,oro=10,otro=10);t=q(j,n);root=q(r,2114,Z.CEMENTERIO);target=q(j,2013,Z.LINEA_APOYO)
                    bad=q(j,2001,Z.MANO);pay=q(j,2031,Z.MANO) if n!=2257 else t
                    elegir_act(g,root,"activada:ataque_bandido_cementerio_quita_y_destruye")
                    route(g,prefs=(target.uid,),before=lambda g:dh(g,root,j),cap=80)
                    self.assertTrue(dh(g,root,j));rm=resp(g)
                    self.assertIs(root.zona,Z.DESTIERRO);self.assertEqual(caps(g),{target.uid})
                    if n!=2257:elegir_act(g,t,"activada:bernardo_cancelar_o_desterrar","cancelar",(pay,))
                    else:elegir_act(g,t,"activada:espiritu_barajarse_cancelar")
                    route(g,prefs=(pay.uid,root.uid),before=lambda g:dh(g,t,r),cap=80)
                    self.assertTrue(dh(g,t,r));self.assertIs(pay.zona,Z.CASTILLO);self.assertIs(bad.zona,Z.MANO)
                    route(g,cap=80)
                    self.assertTrue(rm.cancelada);self.assertIs(root.zona,Z.DESTIERRO)
                    self.assertTrue(target.zona.en_juego);self.assertFalse(C.silenciada(g,target))

    def test_hijo_batalla_obligatoria_rechaza_parciales_y_nuevos(self):
        for j in (0,1):
            for how in ("rival","propio","ausente","sin_legales"):
                with self.subTest(j=j,how=how):
                    g=escena(j);f=q(j if how=="propio" else 1-j,2181)
                    if how=="ausente":g.state.mover(f,Z.CEMENTERIO,razon="fixture_sin_aura")
                    old=[q(j,2018),q(j,2018)] if how!="sin_legales" else []
                    for a in old:a.turno_entrada_juego=g.state.turno-1
                    nuevo=q(j,2018);nuevo.turno_entrada_juego=g.state.turno;g.state.tp=TP.VIGILIA_LIBRE
                    skip=Action(A.SALTAR_BATALLA);close=Action(A.CERRAR_VIGILIA)
                    self.assertEqual(skip in g.acciones_legales(j),how=="ausente")
                    self.assertIn(close,g.acciones_legales(j));i=len(g.log.events)
                    if how=="ausente":aplicar(g,skip)
                    else:
                        if how!="sin_legales":self.assertTrue(invalida(g,skip))
                        aplicar(g,close)
                    if how in ("ausente","sin_legales"):
                        self.assertTrue(any(e.tipo=="sin_batalla" for e in g.log.events[i:]))
                        continue
                    self.assertIs(g.state.tp,TP.DECLARAR_ATAQUE)
                    uids=tuple(c.uid for c in old+([f] if how=="propio" else []))
                    aa=[a for a in g.acciones_legales(j) if a.tipo is A.DECLARAR_ATAQUE]
                    self.assertEqual(len(aa),1);self.assertEqual(set(aa[0].uids),set(uids))
                    self.assertTrue(invalida(g,Action.atacar((old[0].uid,))))
                    self.assertTrue(invalida(g,Action.atacar((*uids,nuevo.uid))))
                    aplicar(g,aa[0]);self.assertTrue(any(e.tipo=="declarar_ataque" for e in g.log.events[i:]))

if __name__=="__main__":
    unittest.main()