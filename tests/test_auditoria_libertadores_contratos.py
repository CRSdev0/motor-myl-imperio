"""Nuevas regresiones nativas propuestas para integrar tras verificar, no modifican producto.
Sin snapshots dorados: se exige la regla observable por API, en ambos asientos.
Portatil en tests/. El launcher impone afinidad y puede correr unittest.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, GameError, CardType
from myl.engine.marcos import MarcoJugada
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

class TestContratosLibAuditoria(unittest.TestCase):
    def test_duelo_predeclara_costo_y_blanco_y_no_reembolsa(self):
        # DAR B: «Para jugar ... Destruye». Desde Mano y Exhumar; ambos asientos.
        for j in (0,1):
            for z in (Z.MANO,Z.CEMENTERIO):
                for cancel in (False,True):
                    with self.subTest(j=j,z=z,cancel=cancel):
                        r=1-j;g=escena(j,oro=0,otro=8);g.state.generar_oro_virtual(j,8)
                        t=q(j,2115,z);p=q(j,2141);x=q(r,2059);caro=q(r,2101)
                        otro=q(j,2059);mal=poner(r,1166,Z.MANO,D)
                        empieza(g,t,ex=z is Z.CEMENTERIO)
                        route(g,prefs=(p.uid,x.uid),before=lambda g:dj(g,t,r),cap=60)
                        self.assertTrue(dj(g,t,r))
                        m=resp(g)
                        self.assertEqual(g.db.get(t.def_id).coste_oro,1)
                        self.assertEqual(m.coste_pagado,1)
                        self.assertEqual(g.state.jugadores[j].oro_virtual,7)
                        self.assertEqual(oro(g,j),0)
                        self.assertIs(p.zona,Z.CEMENTERIO)
                        self.assertIs(otro.zona,Z.LINEA_DEFENSA)
                        self.assertIs(x.zona,Z.LINEA_DEFENSA)
                        self.assertIn(x.uid,[y["uid"] for y in m.objetivos])
                        self.assertNotIn(caro.uid,[y["uid"] for y in m.objetivos])
                        paid=g.state.jugadores[j].oro_virtual
                        if cancel:empieza(g,mal)
                        route(g,prefs=(t.uid,),cap=65)
                        self.assertEqual(bool(m.anulada),cancel)
                        self.assertEqual(g.state.jugadores[j].oro_virtual,paid)
                        self.assertEqual(oro(g,j),0)
                        self.assertIs(p.zona,Z.CEMENTERIO)
                        self.assertIs(x.zona,Z.LINEA_DEFENSA if cancel else Z.CEMENTERIO)
                        self.assertIs(caro.zona,Z.LINEA_DEFENSA)
                        self.assertIs(otro.zona,Z.LINEA_DEFENSA)
                        self.assertIs(t.zona,Z.DESTIERRO if z is Z.CEMENTERIO else Z.CEMENTERIO)

    def test_duelo_costo_fisico_exacto_sin_segundo_pago(self):
        for j in (0,1):
            for cancel in (False,True):
                with self.subTest(j=j,cancel=cancel):
                    r=1-j;g=escena(j,oro=8,otro=8)
                    t=q(j,2115,Z.MANO);prop=q(j,2141);x=q(r,2059)
                    alt=q(j,2059);mal=poner(r,1166,Z.MANO,D)
                    saldo=g.state.jugadores[j]
                    reserva0={c.uid for c in saldo.reserva_oro}
                    pagado0={c.uid for c in saldo.oro_pagado}
                    empieza(g,t);route(g,prefs=(prop.uid,x.uid),before=lambda g:dj(g,t,r))
                    self.assertTrue(dj(g,t,r))
                    m=resp(g)
                    self.assertEqual(m.coste_pagado,1)
                    self.assertIs(prop.zona,Z.CEMENTERIO)
                    self.assertIs(alt.zona,Z.LINEA_DEFENSA)
                    ids_res={c.uid for c in saldo.reserva_oro}
                    ids_pag={c.uid for c in saldo.oro_pagado}
                    movidos=reserva0-ids_res
                    self.assertEqual(len(movidos),1)
                    self.assertEqual(ids_pag-pagado0,movidos)
                    self.assertEqual(saldo.oro_virtual,0)
                    if cancel:empieza(g,mal)
                    route(g,prefs=(t.uid,))
                    self.assertEqual(bool(m.anulada),cancel)
                    self.assertEqual({c.uid for c in saldo.reserva_oro},ids_res)
                    self.assertEqual({c.uid for c in saldo.oro_pagado},ids_pag)
                    self.assertIs(prop.zona,Z.CEMENTERIO)
                    self.assertIs(x.zona,Z.LINEA_DEFENSA if cancel else Z.CEMENTERIO)
    def test_duelo_blanco_vencido_no_se_sustituye(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(j,oro=0,otro=8);g.state.generar_oro_virtual(j,8)
                t=q(j,2115,Z.MANO);p=q(j,2141);x=q(r,2059);otro=q(r,2059)
                empieza(g,t);route(g,prefs=(p.uid,x.uid),before=lambda g:dj(g,t,r),cap=55)
                self.assertTrue(dj(g,t,r));self.assertIs(p.zona,Z.CEMENTERIO)
                # Contrafactual de vencimiento, no se presenta como respuesta real.
                g.state.mover(x,Z.DESTIERRO,razon="fixture_vencimiento")
                route(g,prefs=(otro.uid,),cap=55)
                self.assertIs(x.zona,Z.DESTIERRO);self.assertIs(otro.zona,Z.LINEA_DEFENSA)
                self.assertIs(p.zona,Z.CEMENTERIO)

    def test_desafiar_baraja_antes_de_buscar_aliados_sin_releer_copia(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(j,oro=8,otro=8)
                t=q(j,2042,Z.MANO);ref=q(j,2066);c=q(r,2022,Z.CASTILLO)
                same=q(r,2066,Z.CASTILLO)
                cost=g.db.get(ref.def_id).coste_oro
                self.assertEqual(cost,g.db.get(c.def_id).coste_oro)
                nd=next(d for d in sorted(g.db.all(),key=lambda x:x.id)
                  if g.db.ediciones[d.edicion_id].get("slug")=="libertadores"
                  and d.tipo in (CardType.TALISMAN,CardType.TOTEM) and d.coste_oro==cost)
                bad=q(r,int(nd.numero),Z.CASTILLO)
                empieza(g,t);route(g,prefs=(ref.uid,),before=lambda g:dj(g,t,r),cap=55)
                self.assertTrue(dj(g,t,r));self.assertIs(t.zona,Z.DESTIERRO)
                self.assertIs(ref.zona,Z.LINEA_DEFENSA)
                self.assertNotIn(c.uid,proyectar_asiento(g,j).por_uid)
                route(g,before=lambda g:sel_card(g,c),cap=65)
                self.assertTrue(sel_card(g,c),"falta Buscar por referencia ya barajada")
                self.assertIs(ref.zona,Z.CASTILLO)
                self.assertNotIn(same.uid,g.elecciones[0].candidatos)
                self.assertNotIn(bad.uid,g.elecciones[0].candidatos)
                sel(g,(c,));route(g,cap=60)
                self.assertTrue(c.zona.en_juego);self.assertEqual(c.controller,j)
                self.assertIs(bad.zona,Z.CASTILLO);self.assertIs(same.zona,Z.CASTILLO)

    def test_cancha_cierra_respuestas_raiz_y_conserva_dos_armas(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(j,oro=8,otro=8)
                t=q(j,2029,Z.MANO);a=q(j,2018);b=q(j,2001)
                w1=q(j,2159,Z.CASTILLO);w2=q(j,2160,Z.CEMENTERIO)
                mal=poner(r,1166,Z.MANO,D);nanna=poner(r,1172,Z.LINEA_DEFENSA,D)
                empieza(g,t);route(g,before=lambda g:dj(g,t,r),cap=55)
                self.assertTrue(dj(g,t,r))
                self.assertFalse(acciones(g,mal,A.JUGAR_CARTA))
                self.assertFalse(acciones(g,nanna,A.ACTIVAR_HABILIDAD))
                self.assertTrue(invalida(g,Action.jugar(mal.uid)))
                self.assertTrue(invalida(g,Action.habilidad(nanna.uid)))
                route(g,prefs=(w1.uid,w2.uid,a.uid,b.uid),cap=75)
                self.assertTrue(w1.zona.en_juego and w2.zona.en_juego)
                self.assertFalse(g.state.puede_salir_del_juego(a,fuente=None))
                # Neighbor control (new root, no inherited prohibition).
                h=escena(j,oro=8,otro=8);t2=q(j,2042,Z.MANO)
                p=q(j,2066);m2=poner(r,1166,Z.MANO,D)
                empieza(h,t2);route(h,prefs=(p.uid,),before=lambda h:dj(h,t2,r),cap=55)
                self.assertTrue(dj(h,t2,r))
                self.assertTrue(acciones(h,m2,A.JUGAR_CARTA))

    def test_auto_destierro_declara_y_anula_sin_ejecutar_raiz(self):
        # FAQ Imperio «Cartas Anuladas jugadas desde el Destierro»:
        # aquellas que se destierran al jugarse estan ALLI desde A. #2076
        # permanece excepcion nominal. #2115 Mano/CEM se prueba arriba.
        for j in (0,1):
            for n in (2028,2042,2044,2075,2158,2183,2215,2233,2246):
                with self.subTest(j=j,n=n):
                    r=1-j;respuesta=n in (2183,2246)
                    g=escena(r if respuesta else j,oro=12,otro=12)
                    g.primer_turno=False
                    t=q(j,n,Z.MANO);mal=poner(r,1166,Z.MANO,D)
                    prefs=[];modes=[];root=None;mr=None
                    if n==2215:
                        prefs+=[q(j,2001,Z.CEMENTERIO),q(j,2045,Z.DESTIERRO)];modes+=["barajar"]
                    if n in (2028,2044):
                        prefs.append(q(j,2059))
                        if n==2028:prefs.append(q(r,2059))
                    if n==2042:prefs+=[q(j,2066),q(r,2022,Z.CASTILLO)]
                    if n==2158:prefs.append(q(j,2059))
                    if n==2233:modes+=["Talismán","Talisman","talisman"]
                    if respuesta:
                        root=q(r,2117,Z.MANO);q(r,2035,Z.MANO)
                        if n==2246:prefs += [q(j,2001,Z.MANO) for _ in range(4)]
                        empieza(g,root);route(g,before=lambda g:dj(g,root,j),cap=55)
                        self.assertTrue(dj(g,root,j));mr=resp(g);prefs.insert(0,root)
                    empieza(g,t);route(g,prefs=tuple(c.uid for c in prefs),modes=tuple(modes),before=lambda g:dj(g,t,r),cap=75)
                    self.assertTrue(dj(g,t,r));marco=resp(g)
                    self.assertIs(t.zona,Z.DESTIERRO)
                    # La jugada raiz Lucerna sigue viva si se Anula nuestra respuesta.
                    # Se excluye solo esa fuente del control de zonas de los objetivos y se comprueba aparte.
                    chequeadas=[c for c in prefs if root is None or c.uid!=root.uid]
                    before=oro(g,j);h=mano(g,j);p=castillos(g);z=[c.zona for c in chequeadas]
                    self.assertTrue(acciones(g,mal,A.JUGAR_CARTA))
                    empieza(g,mal);route(g,prefs=(t.uid,),cap=90)
                    self.assertTrue(marco.anulada)
                    self.assertIs(t.zona,Z.DESTIERRO)
                    self.assertGreaterEqual(oro(g,j),before)
                    self.assertEqual(mano(g,j),h)
                    self.assertEqual(castillos(g),p)
                    self.assertEqual([c.zona for c in chequeadas],z)
                    if mr is not None:
                        self.assertFalse(mr.anulada)
                        self.assertIs(root.zona,Z.CEMENTERIO)

    def test_escarapela_restriccion_pura_real_ambas_impresiones(self):
        # Texto: no puedes poner Oros en juego en tu proximo turno.
        # Inicio y avance de turno por API; no redisparar manualmente C.
        from myl.engine import TP
        for j in (0,1):
            for n in (2014,2180):
                with self.subTest(j=j,n=n):
                    r=1-j
                    g=escena(r,oro=4,otro=4)
                    t=q(j,n,Z.MANO);probe=q(j,2035,Z.MANO);turno=g.state.turno
                    g.state.tp=TP.INICIO_DE_VIGILIA;g.auto_avanzar()
                    route(g,modes=("robar",),cap=90)
                    self.assertIs(t.zona,Z.RESERVA_ORO)
                    self.assertFalse(g.prohibe_poner_oro(j))
                    for _ in range(20):
                        if g.state.turno>turno:break
                        if g.elecciones:route(g,modes=("robar",));continue
                        aa=g.acciones_legales(g.quien_decide())
                        avance=next(a for k in (A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO,A.SALTAR_BATALLA,A.OMITIR_BATALLA,A.CERRAR_FASE_FINAL) for a in aa if a.tipo is k)
                        g.aplicar(avance);auto(g)
                    self.assertEqual(g.state.turno_de,j)
                    self.assertTrue(g.prohibe_poner_oro(j))
                    self.assertFalse(acciones(g,probe,A.PONER_ORO))
                    self.assertTrue(invalida(g,Action.oro(probe.uid)))
                    self.assertIs(probe.zona,Z.MANO)

if __name__=="__main__":
    unittest.main()