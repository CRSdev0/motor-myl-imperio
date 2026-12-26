"""Nuevas regresiones nativas propuestas para integrar tras verificar, no modifican producto.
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

class TestLibertadoresReglasAdicionales(unittest.TestCase):
    def _fonda(self,j,pan=None):
        g=escena(j,oro=10,otro=10);r=1-j
        for k in (j,r):
            for _ in range(24):poner(k,65,Z.CASTILLO,V)
        q(j,2250,Z.LINEA_APOYO);b=q(j,2018);arma=q(j,2252,Z.LINEA_DEFENSA)
        b.armas.append(arma.uid)
        q(j,2251,Z.RESERVA_ORO);q(j,2254,Z.RESERVA_ORO)
        if pan is not None:
            poner(r,1212,Z.LINEA_APOYO,D)
            for p in g.state.jugadores:p.botadas_desterradas_castillo_este_turno=pan
        return g

    def test_fonda_solo_oponente_y_pan_acumulado(self):
        # Fixture de verbo: no es un combate ni una simulación completa.
        for j in (0,1):
            for pan in (None,14,15):
                for actor in (j,1-j):
                    with self.subTest(j=j,pan=pan,actor=actor):
                        g=self._fonda(j,pan);r=1-j
                        antes=[len(p.castillo) for p in g.state.jugadores]
                        FX.botar(g,actor,n=2,a="cada_jugador");route(g)
                        esperado=2 if pan is None else 15-pan
                        self.assertEqual(antes[j]-len(g.state.jugadores[j].castillo),esperado if actor==j else 0)
                        self.assertEqual(antes[r]-len(g.state.jugadores[r].castillo),esperado)
                        self.assertEqual(C.limite_botar_desterrar_castillo(g),None if pan is None else 15)

    def test_fonda_costo_propio_trentren(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=self._fonda(j);t=q(j,2169);objetivo=q(j,2018,Z.MANO);antes=len(g.state.jugadores[j].castillo)
                acc=acciones(g,t,A.ACTIVAR_HABILIDAD);self.assertTrue(acc)
                g.aplicar(acc[0]);auto(g);route(g,prefs=(objetivo.uid,),modes=("mano",),cap=75)
                self.assertTrue(objetivo.zona.en_juego)
                self.assertEqual(antes-len(g.state.jugadores[j].castillo),4)

    def test_kultrung_limite_de_control_no_de_construccion(self):
        for j in (0,1):
            for z,prev_owner,legal in ((Z.RESERVA_ORO,j,False),(Z.ORO_PAGADO,j,False),(Z.RESERVA_ORO,1-j,True),(Z.CEMENTERIO,j,True)):
                with self.subTest(j=j,z=z,prev_owner=prev_owner):
                    g=escena(j,oro=12,otro=8);prev=q(prev_owner,2125,z);inst=q(j,2125,Z.MANO)
                    g.state.tp=TP.PONER_ORO;g.state.ventana_oro_abierta=True
                    exact=Action.oro(inst.uid)
                    self.assertEqual(exact in g.acciones_legales(g.quien_decide()),legal)
                    self.assertEqual(g.puede_entrar_en_juego(inst,j)[0],legal)
                    if legal:g.aplicar(exact);auto(g);route(g,cap=50)
                    else:self.assertTrue(invalida(g,exact))
                    self.assertEqual(inst.zona.en_juego,legal);self.assertIs(prev.zona,z)

    def test_kultrung_cementerio_efecto_rival_vs_propio(self):
        for j in (0,1):
            for actor in (j,1-j):
                for zona in (Z.RESERVA_ORO,Z.MANO,Z.CASTILLO):
                    with self.subTest(j=j,actor=actor,zona=zona):
                        g=escena(1-j,oro=12,otro=12);x=q(j,2125,zona)
                        a="rival" if actor!=j else "propio"
                        if zona is Z.CASTILLO:
                            cs=g.state.jugadores[j].castillo;cs.remove(x);cs.appendleft(x)
                            FX.aplicar(g,["botar"],actor,n=1,a=a)
                        elif zona is Z.MANO:FX.aplicar(g,["descartar"],actor,n=1,a=a,solo_carta=x.uid,al_azar=True)
                        else:FX.aplicar(g,["destruir"],actor,carta=x.uid,a=a)
                        for _ in range(5):
                            if g._cementerio_pendientes and not g.elecciones:g.despachar_cementerio_pendientes()
                            route(g,cap=65)
                            if not g._cementerio_pendientes and not g.elecciones:break
                        self.assertIs(x.zona,Z.MANO if actor!=j else Z.CEMENTERIO)

    def test_humberstone_condicional_cancelacion(self):
        # Historial prefijo sintético, luego activación y respuesta reales.
        for j in (0,1):
            for actor,n,legal in ((1-j,0,True),(1-j,1,True),(1-j,2,False),(j,2,True)):
                with self.subTest(j=j,actor=actor,n=n):
                    g=escena(j,oro=8,otro=5);f=q(j,2202,Z.LINEA_APOYO);t=q(j,2018,Z.MANO)
                    canc=poner(1-j,1129,Z.RESERVA_ORO,D)
                    for _ in range(n):g.registrar_activacion(actor,fuera_del_juego=False)
                    acts=acciones(g,f,A.ACTIVAR_HABILIDAD);self.assertTrue(acts)
                    g.aplicar(acts[0]);auto(g)
                    stop=lambda g:isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==f.uid
                    route(g,prefs=(t.uid,),before=stop,cap=65);self.assertTrue(stop(g))
                    aa=acciones(g,canc,A.ACTIVAR_HABILIDAD);self.assertEqual(bool(aa),legal)
                    if aa:g.aplicar(aa[0]);auto(g)
                    route(g,prefs=(t.uid,),cap=65);self.assertEqual(t.zona.en_juego,not legal)

    def test_husares_protegen_solo_heroes_propios_toda_batalla(self):
        # Fixture de fase y verbo; explícitamente no representa una ronda de combate.
        for j in (0,1):
            for phase in (TP.VIGILIA_LIBRE,TP.DECLARAR_ATAQUE,TP.DECLARAR_BLOQUEO,TP.GUERRA_TALISMANES,TP.ASIGNACION_DANO):
                for verb in ("destruir","desterrar"):
                    with self.subTest(j=j,phase=phase,verb=verb):
                        g=escena(1-j);q(j,2106);hero=q(j,2105);otro=q(j,2018);rh=q(1-j,2105);src=q(1-j,2001)
                        g.state.tp=phase
                        for c in (hero,otro,rh):
                            if verb=="destruir":FX.destruir(g,1-j,carta=c.uid,a="todos",fuente=src)
                            else:FX.desterrar(g,1-j,carta=c.uid,a="ambos",fuente=src)
                        self.assertEqual(hero.zona.en_juego,phase is not TP.VIGILIA_LIBRE)
                        self.assertFalse(otro.zona.en_juego);self.assertFalse(rh.zona.en_juego)

    def test_tamaya_no_sustituye_dinosaurio_ni_copia(self):
        for j in (0,1):
            for z in (Z.CEMENTERIO,Z.CASTILLO):
                for vence in (False,True):
                    with self.subTest(j=j,z=z,vence=vence):
                        g=escena(j,oro=15,otro=7);f=q(j,2086,Z.MANO);x=q(j,2127,z);decoy=q(j,2088,Z.MANO)
                        empieza(g,f)
                        h=lambda g:isinstance(resp(g),MarcoHabilidad) and resp(g).fuente==f.uid
                        route(g,before=h);self.assertTrue(h(g))
                        route(g,prefs=(x.uid,),modes=("castillo_propio" if z is Z.CASTILLO else "cementerio_propio",),before=lambda g:sel_card(g,x))
                        self.assertTrue(sel_card(g,x));sel(g,(x,))
                        a=next((a for a in g.acciones_legales(g.quien_decide()) if a.tipo is A.ELEGIR_OPCION and a.eleccion=="jugar"),None);self.assertIsNotNone(a)
                        coste=g.coste_efectivo(x,jugador=j,reduccion_efecto=(1,0));copy=x.identidad_copia
                        if vence:
                            g.state.mover(x,Z.CEMENTERIO,razon="fixture_vence")
                            g.state.mover(x,Z.MANO,razon="fixture_reentrada")
                            self.assertNotEqual(x.identidad_copia,copy)
                        before=oro(g,j);g.aplicar(a);auto(g)
                        stop=lambda g:isinstance(resp(g),MarcoJugada) and resp(g).uid in (x.uid,decoy.uid)
                        route(g,prefs=(x.uid,),before=stop)
                        if not vence:
                            self.assertTrue(stop(g));self.assertEqual(resp(g).uid,x.uid);self.assertEqual(resp(g).coste_pagado,coste)
                        else:self.assertFalse(stop(g));self.assertEqual(oro(g,j),before)
                        route(g,prefs=(x.uid,))
                        self.assertEqual(x.zona.en_juego,not vence);self.assertIs(decoy.zona,Z.MANO)

    def test_brown_jugar_exhumar_vs_poner(self):
        for j in (0,1):
            for via in ("exhumar","poner"):
                with self.subTest(j=j,via=via):
                    g=escena(j,oro=15,otro=15);p=q(j,2018);testigo=q(j,2048);carrier=q(j,2001);brown=q(j,2119,Z.LINEA_APOYO)
                    p.armas.append(brown.uid);g.state._armas_version+=1;g.registrar_habilidades_de(brown);g.registrar_habilidades_de(p)
                    arma=q(j,2012,Z.CEMENTERIO);before=g.fuerza_efectiva(testigo)
                    if via=="exhumar":
                        aa=[a for a in acciones(g,arma,A.JUGAR_CARTA) if a.objetivo==carrier.uid and a.via_exhumar]
                        self.assertTrue(aa);g.aplicar(aa[0]);auto(g)
                        route(g,prefs=(testigo.uid,),before=lambda g:dj(g,arma,1-j))
                        self.assertTrue(dj(g,arma,1-j));self.assertEqual(g.fuerza_efectiva(testigo)-before,1)
                    else:FX.poner_en_juego(g,j,carta=arma.uid,desde="cementerio",portador=carrier.uid)
                    route(g,prefs=(testigo.uid,),cap=100)
                    self.assertTrue(arma.zona.en_juego);self.assertIn(arma.uid,carrier.armas)
                    self.assertEqual(g.fuerza_efectiva(testigo)-before,int(via=="exhumar"))

if __name__=="__main__":unittest.main()
