"""Permanent Onyria audit regressions (portable to tests/).

No external QA runner, reference image path, Job, network or SQLite writes.
Source optical oracles are literal; photo files live in audit evidence, not
required at runtime. These behavioral contrasts supplement existing native
clause/structure tests; the short Decks below test only copy errors. Both seats
and actual arbiter-legal Actions. Mixed Cienpiés space/hyphen identity is OBS:
do not assert either cross-print homologation.
"""
from __future__ import annotations

import copy
import unittest
from myl.engine import Action, ActionType as A, GameError, Zone as Z, TP, CardType
from myl.engine import continuas as C, efectos as EF, filtros as F, keywords as K
from myl.engine.cards import Deck
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import texto_impreso_efectivo
from plantilla_onyria import colocar_onyria as N, entrada_de_onyria
from plantilla_titanes import colocar_titanes as TT
import test_meta_siete_reparaciones as U


def scene(j, oro=3, otro=5):
    g=U.setup(j)
    g.modo_ventana_respuesta="siempre"
    U.oro(j,oro); U.oro(1-j,otro)
    return g


def put(j,n,z,p=N):
    return U.carta(p,j,n,z)


def acts(g,c,kind=A.ACTIVAR_HABILIDAD):
    return [a for a in g.acciones_legales() if a.tipo is kind and a.uid==c.uid]


def sig(g):
    """No hash collisions or mutable reference snapshots: zones/log/RNG/ordinal."""
    return copy.deepcopy((g.state.turno,g.state.tp,g.state.activo,g.state.prioridad,
        g._criterio_secuencia_accion,g._criterio_accion_actual,g._criterio_jugador_accion_actual,
        g.rng.getstate(),[e.to_dict() for e in g.log.events],
        [(tuple((z.value,tuple((c.uid,c.def_id,c.controller,c.owner) for c in p.zona(z))) for z in Z),
          p.oro_puesto_este_turno,p.ha_hecho_accion_en_vigilia,p.oro_virtual)
         for p in g.state.jugadores],
        [(e.tipo.value,e.clave,e.jugador,tuple(e.candidatos),tuple(e.opciones)) for e in g.elecciones]))


def marco_d(g,c):
    if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":
        return None
    m=g._marco_por_id(g.elecciones[0].marco)
    return m if isinstance(m,MarcoHabilidad) and m.fuente==c.uid else None


def target_ids(g,c):
    m=marco_d(g,c)
    return {q["uid"] for q in m.objetivos if "uid" in q} if m else set()


def top(g,j,*cards):
    d=g.state.jugadores[j].castillo
    for c in reversed(cards):
        d.remove(c);d.appendleft(c)


class AuditoriaOnyriaIdentidadOro(unittest.TestCase):
    def reject(self,g,accion):
        before=sig(g)
        self.assertNotIn(accion,g.acciones_legales())
        self.assertEqual(sig(g),before,"consulta debe ser pura")
        with self.assertRaises(GameError):
            g.aplicar(accion)
        self.assertEqual(sig(g),before,"rechazo no altera log, ordinal, zonas ni RNG")

    def copies(self,g,main,side=()):
        d=Deck(main,g.db);d.side=list(side)
        return (d.validar(racial=False),
                list(d.validar_torneo(impresiones_verificadas=set(main)|set(side)).errores))

    def test_eistibus_mismo_titulo_y_limite_main_side(self):
        # Photos 160/132 + 231 -> Ángel Eistibus. Existing native checks each
        # clause; this catches split identity, filters and aggregate copy cap.
        for j in (0,1):
            with self.subTest(j=j):
                g=scene(j,0,0)
                a=put(j,3132,Z.MANO);b=put(j,3231,Z.MANO)
                da,db=g.db.get(a.def_id),g.db.get(b.def_id)
                self.assertEqual((da.numero,db.numero),("3132","3231"))
                self.assertEqual((da.nombre,db.nombre),("Ángel Eistibus","Ángel Eistibus"))
                self.assertEqual(g._clave_nombre(a),g._clave_nombre(b))
                self.assertTrue(F.de_nombre_exacto(da.nombre)(db,F.Contexto()))
                self.assertTrue(F.mismo_nombre_entre_ellas()(db,F.Contexto(elegidas=[da])))
                for main,side,excess in (([da.id,da.id,db.id],[],False),
                                          ([da.id,da.id,db.id,db.id],[],True),
                                          ([da.id,da.id,db.id],[db.id],True)):
                    for errors in self.copies(g,main,side):
                        self.assertEqual(any("copias" in x for x in errors),excess)

    def test_cienpies_nombre_exacto_y_unica_misma_impresion(self):
        # JO-037 SHA 49638B4D...57CC2: Cienpiés SP, not Ciempiés SP.
        # TIT #4059 optical title Cienpiés-SP, no assumed equivalence.
        for j in (0,1):
            with self.subTest(j=j):
                g=scene(j,0,0)
                a=put(j,3384,Z.MANO);t=put(j,4059,Z.MANO,TT)
                d,dt=g.db.get(a.def_id),g.db.get(t.def_id)
                self.assertEqual((d.id,d.numero,d.nombre),(50384,"3384","Cienpiés SP"))
                self.assertEqual(entrada_de_onyria(3384)["nombre"],"Cienpiés SP")
                self.assertEqual(g.state.nombre_de(a),"Cienpiés SP")
                self.assertTrue(F.de_nombre_exacto("Cienpiés SP")(d,F.Contexto()))
                self.assertFalse(F.de_nombre_exacto("Ciempiés SP")(d,F.Contexto()))
                self.assertEqual(dt.nombre,"Cienpiés-SP")
                self.assertTrue(d.es_unica)
                for main,side,excess in (([d.id],[],False),([d.id,d.id],[],True),([d.id],[d.id],True)):
                    for errors in self.copies(g,main,side):
                        self.assertEqual(any("copias" in x for x in errors),excess)

    def test_fotos_londres_inti_abramelin_dos_verbos(self):
        # Photos 160/033,267,268, actual destructive/banish verbs, with
        # independent silence control; no keyword-string-only assertion.
        for j in (0,1):
            for n in (3033,3267,3268):
                z=Z.LINEA_APOYO if n==3033 else Z.LINEA_DEFENSA
                for verb in ("destruir","desterrar"):
                    for sil in (False,True):
                        with self.subTest(j=j,n=n,verb=verb,sil=sil):
                            g=scene(j,0,0);a=put(j,n,z);s=put(1-j,3007,Z.LINEA_DEFENSA)
                            self.assertTrue(g.db.get(a.def_id).texto_flags&K.KW_INDESTERRABLE)
                            self.assertFalse(g.db.get(a.def_id).texto_flags&K.KW_INDESTRUCTIBLE)
                            if sil:EF.perder_habilidad(g,1-j,carta=a.uid,fuente=s,duracion="turno")
                            if verb=="destruir":
                                g.destruir_varias([a],fuente=s)
                                self.assertIs(a.zona,Z.CEMENTERIO)
                            else:
                                g.desterrar_varias([a],fuente=s,controlador=1-j)
                                self.assertIs(a.zona,Z.DESTIERRO if sil else z)

    def test_ama_portador_gana_indesterrable_no_indestructible(self):
        # 160/288 INM-079: only equipped carrier, both actual verbs. Existing
        # native tests cover bonus; this contrasts independent immunity.
        for j in (0,1):
            for verb in ("destruir","desterrar"):
                for equipped in (False,True):
                    with self.subTest(j=j,verb=verb,equipped=equipped):
                        g=scene(j,5,6);a=put(j,3018,Z.LINEA_DEFENSA)
                        f=g.fuerza_efectiva(a)
                        if equipped:
                            w=put(j,3288,Z.MANO)
                            aa=acts(g,w,A.JUGAR_CARTA)
                            self.assertTrue(aa)
                            U.aplicar(next((x for x in aa if x.objetivo==a.uid),aa[0]))
                            U.sim(reserva=(a.uid,))
                            self.assertIn(w.uid,a.armas)
                        k=C.keywords_con_auras(g,a)
                        self.assertEqual(g.fuerza_efectiva(a)-f,int(equipped))
                        self.assertEqual(bool(k&K.KW_INDESTERRABLE),equipped)
                        self.assertFalse(k&K.KW_INDESTRUCTIBLE)
                        src=put(1-j,3007,Z.LINEA_DEFENSA)
                        if verb=="destruir":
                            g.destruir_varias([a],fuente=src)
                            self.assertIs(a.zona,Z.CEMENTERIO)
                        else:
                            g.desterrar_varias([a],fuente=src,controlador=1-j)
                            self.assertIs(a.zona,Z.LINEA_DEFENSA if equipped else Z.DESTIERRO)

    def test_mycroft_estadistica_causa_umbral_humpty(self):
        # 160/124 + 223 both F2/C1; force affects real obligation to attack.
        for j in (0,1):
            with self.subTest(j=j):
                g=scene(j,0,0);a=put(j,3124,Z.LINEA_DEFENSA);b=put(j,3223,Z.LINEA_DEFENSA)
                for q in (a,b):
                    d=g.db.get(q.def_id)
                    self.assertEqual((d.fuerza,d.coste_oro,g.fuerza_efectiva(q)),(2,1,2))
                h=put(j,3053,Z.LINEA_DEFENSA)
                self.assertEqual([g.fuerza_efectiva(q) for q in (a,b)],[1,1])
                self.assertTrue(all(C.obliga_atacar(g,q) for q in (a,b)))
                v=put(j,4109,Z.LINEA_DEFENSA,TT)
                self.assertEqual([g.fuerza_efectiva(q) for q in (a,b)],[2,2])
                self.assertFalse(any(C.obliga_atacar(g,q) for q in (a,b)))
                g.state.mover(v,Z.DESTIERRO,razon="fixture_sale_vaku")
                self.assertTrue(all(C.obliga_atacar(g,q) for q in (a,b)))

    def test_elemental_no_ofrece_mycroft_como_sherlock(self):
        # 160/110 + 209: literal Sherlock Holmes; no false name-family match.
        # A and E distinguish actual search choice and rival discard.
        for j in (0,1):
            for n in (3110,3209):
                with self.subTest(j=j,n=n):
                    g=scene(j,8,5);r=1-j;c=put(j,n,Z.MANO)
                    hands=[put(r,3306,Z.MANO) for _ in range(3)]
                    mys=[put(j,i,Z.CASTILLO) for i in (3124,3223)]
                    shs=[put(j,i,Z.CASTILLO) for i in (3002,3162)]
                    ids={q.uid for q in mys+shs}
                    self.assertIn("Aliado Sherlock Holmes",texto_impreso_efectivo(g,g.db.get(c.def_id)))
                    U.abrir(c)
                    search=lambda:bool(g.elecciones and g.elecciones[0].tipo.value=="cartas"
                                        and ids.intersection(g.elecciones[0].candidatos))
                    U.sim(reserva=tuple(q.uid for q in hands),hasta=search)
                    self.assertTrue(search())
                    self.assertEqual(set(g.elecciones[0].candidatos),{q.uid for q in shs})
                    U.sim(reserva=(shs[1].uid,),prefer=("si",))
                    self.assertIs(shs[1].zona,Z.MANO)
                    self.assertTrue(all(q.zona is Z.CASTILLO for q in mys))
                    self.assertEqual(sum(q.zona is Z.CEMENTERIO for q in hands),3)

    def test_espejo_agotado_no_cobra_ni_declara(self):
        # R58: terminal quota blocks sole Buscar before spend, not hidden scan.
        for j in (0,1):
            with self.subTest(j=j):
                g=scene(j,2,4);c=put(j,3320,Z.RESERVA_ORO);x=put(j,3018,Z.CASTILLO)
                put(1-j,4096,Z.RESERVA_ORO,TT);g.registrar_busqueda(j,2)
                before=sig(g)
                self.assertFalse(acts(g,c))
                self.assertEqual(sig(g),before)
                self.reject(g,Action.habilidad(c.uid))
                self.assertIs(x.zona,Z.CASTILLO)

    def test_espejo_busqueda_legal_paga_antes_de_D_y_no_devuelve(self):
        for j in (0,1):
            for cancel in (False,True):
                with self.subTest(j=j,cancel=cancel):
                    g=scene(j,2,4);c=put(j,3320,Z.RESERVA_ORO);x=put(j,3018,Z.CASTILLO)
                    put(1-j,4096,Z.RESERVA_ORO,TT);sign=put(1-j,4057,Z.RESERVA_ORO,TT)
                    g.registrar_busqueda(j,1);p=g.state.jugadores[j];n=len(p.reserva_oro)
                    a=acts(g,c);self.assertTrue(a);U.aplicar(a[0])
                    U.sim(reserva=(x.uid,),hasta=lambda:bool(marco_d(g,c)))
                    self.assertIsNotNone(marco_d(g,c));self.assertEqual(len(p.reserva_oro),n-1)
                    a=acts(g,sign);self.assertTrue(a)
                    if cancel:U.aplicar(a[0])
                    U.sim(reserva=(x.uid,))
                    self.assertEqual(len(p.reserva_oro),n-1)
                    self.assertIs(x.zona,Z.CASTILLO if cancel else Z.MANO)
                    self.assertEqual(g.busquedas_de_jugador(j),1+int(not cancel))

    def test_huevos_tope_sin_cupo_buscar_con_y_sin_cancelacion(self):
        # R59: photo MA13, top fixed, not private Buscar. Preserve deck order,
        # prior quota, and physical cost even when Signo cancels.
        for j in (0,1):
            for cancel in (False,True):
                with self.subTest(j=j,cancel=cancel):
                    g=scene(j,2,5);c=put(j,3345,Z.RESERVA_ORO)
                    x,y,z=(put(j,n,Z.CASTILLO) for n in (3018,3265,3041))
                    top(g,j,x,y,z);p=g.state.jugadores[j]
                    orden=[q.uid for q in p.castillo]
                    put(1-j,4096,Z.RESERVA_ORO,TT);sign=put(1-j,4057,Z.RESERVA_ORO,TT)
                    g.registrar_busqueda(j,2);n=len(p.reserva_oro)
                    a=acts(g,c);self.assertTrue(a);U.aplicar(a[0])
                    U.sim(hasta=lambda:bool(marco_d(g,c)))
                    self.assertIsNotNone(marco_d(g,c));self.assertEqual(len(p.reserva_oro),n-1)
                    self.assertEqual([q.uid for q in p.castillo],orden)
                    a=acts(g,sign);self.assertTrue(a)
                    if cancel:U.aplicar(a[0])
                    U.sim(reserva=(x.uid,))
                    self.assertEqual(len(p.reserva_oro),n-1)
                    self.assertEqual(g.busquedas_de_jugador(j),2)
                    self.assertEqual([q.uid for q in p.castillo],orden if cancel else orden[1:])
                    if not cancel:
                        self.assertIs(x.zona,Z.ORO_PAGADO)
                        self.assertIs(g.state.tipo_efectivo(x),CardType.ORO)

    def test_oro_peaje_endimion_rechazo_puro_y_pago_real(self):
        # PONER_ORO CEM actual Owl and ordinary Mano. Insufficient actual
        # tax must be rejected before ordinal/log; sufficient and no-tax
        # controls guarantee no new veto. Never rely on menu alone.
        for j in (0,1):
            for cem in (False,True):
                for tax,rich in ((True,False),(True,True),(False,False)):
                    with self.subTest(j=j,cem=cem,tax=tax,rich=rich):
                        g=scene(j,int(rich),3);put(j,3040,Z.LINEA_DEFENSA)
                        orig=Z.CEMENTERIO if cem else Z.MANO
                        oro=put(j,3306,orig);put(1-j,3273,Z.LINEA_DEFENSA)
                        if tax:put(1-j,3018,Z.LINEA_DEFENSA)
                        for _ in range(5 if cem else 4):put(j,3018,Z.MANO)
                        g.state.tp=TP.PONER_ORO;g.state.prioridad=j;g.state.ventana_oro_abierta=True
                        self.assertEqual(C.tasas_poner_oro(g,j),int(tax))
                        if cem:self.assertTrue(g._puede_poner_oro_desde_cementerio(oro,j))
                        action=Action.oro(oro.uid)
                        if tax and not rich:
                            self.reject(g,action);self.assertIs(oro.zona,orig)
                        else:
                            p=g.state.jugadores[j];n=len(p.oro_pagado)
                            U.aplicar(action);U.sim()
                            self.assertIs(oro.zona,Z.RESERVA_ORO)
                            self.assertEqual(len(p.oro_pagado)-n,int(tax))
                            self.assertTrue(p.oro_puesto_este_turno)

    def test_eistibus_otra_carta_y_no_fuente_ni_rival(self):
        # R63: own other card is mandatory; actual B/E, same text reprint.
        for j in (0,1):
            for n in (3132,3231):
                for good in (False,True):
                    with self.subTest(j=j,n=n,good=good):
                        g=scene(j,0,5);f=put(j,n,Z.LINEA_DEFENSA)
                        rival=put(1-j,3101,Z.LINEA_DEFENSA)
                        x=put(j,3101,Z.LINEA_DEFENSA) if good else None
                        cards=[put(j,3052,Z.CEMENTERIO) for _ in range(3)]
                        before=len(g.state.jugadores[1-j].castillo)
                        aa=acts(g,f)
                        if not good:
                            self.assertFalse(aa)
                            self.reject(g,Action.habilidad(f.uid,0,seleccion=(f.uid,)))
                            continue
                        self.assertTrue(aa);U.aplicar(aa[0])
                        from test_auditoria_onyria_dhampir_eistibus_v1 import sel
                        cem_pending=lambda:bool(g.elecciones and "eistibus_cem" in g.elecciones[0].clave)
                        U.sim(reserva=(x.uid,),hasta=lambda:bool(marco_d(g,f)) or cem_pending())
                        self.assertTrue(cem_pending())
                        self.assertEqual(g.elecciones[0].maximo,2)
                        sel(g,cards[:2],por_puente=False)
                        U.sim(hasta=lambda:bool(marco_d(g,f)))
                        self.assertIsNotNone(marco_d(g,f))
                        self.assertEqual(target_ids(g,f),{x.uid,*[q.uid for q in cards[:2]]})
                        self.assertEqual({c.get("uid") for c in marco_d(g,f).objetivos if c.get("ref")=="otra"},{x.uid})
                        U.sim(reserva=tuple(q.uid for q in cards))
                        self.assertEqual(before-len(g.state.jugadores[1-j].castillo),2)
                        self.assertEqual(sum(q.zona is Z.CASTILLO for q in cards),2)
                        self.assertIs(rival.zona,Z.LINEA_DEFENSA)

    def test_mina_cem_costo_y_unica_carta_no_talisman_legal(self):
        # R62: fixture positive/negative, not the separate contested late UI.
        # Cost source and 1 Oro before D; selected legal public target retained.
        for j in (0,1):
            for n in (3102,3201):
                for good in (False,True):
                    with self.subTest(j=j,n=n,good=good):
                        g=scene(j,3,5);f=put(j,n,Z.CEMENTERIO)
                        tal=put(j,3029,Z.CEMENTERIO);rival=put(1-j,3052,Z.CEMENTERIO)
                        x=put(j,3076,Z.CEMENTERIO) if good else None
                        p=g.state.jugadores[j];before=p.n_oro_disponible
                        a=acts(g,f)
                        if not good:
                            self.assertFalse(a);self.reject(g,Action.habilidad(f.uid,0))
                            self.assertIs(f.zona,Z.CEMENTERIO);self.assertEqual(p.n_oro_disponible,before)
                            continue
                        self.assertTrue(a);U.aplicar(a[0])
                        U.sim(reserva=(x.uid,),hasta=lambda:bool(marco_d(g,f)))
                        self.assertIsNotNone(marco_d(g,f))
                        self.assertIs(f.zona,Z.DESTIERRO);self.assertEqual(p.n_oro_disponible,before-1)
                        self.assertEqual(target_ids(g,f),{x.uid})
                        U.sim(reserva=(x.uid,))
                        self.assertIs(x.zona,Z.MANO);self.assertIs(tal.zona,Z.CEMENTERIO)
                        self.assertIs(rival.zona,Z.CEMENTERIO)


if __name__=="__main__":
    unittest.main()
