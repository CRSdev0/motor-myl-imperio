"""Permanent focused regressions from the verified triple audit.
Native fixtures, no external scripts, no Job dependency, no snapshots or forced outcomes.
The external corpus remains the full acceptance gate; these tests preserve critical behavior.
"""
import unittest

from myl.engine import Action, ActionType as A, Zone as Z, TP, CardType
from myl.engine.marcos import MarcoHabilidad
from myl.engine import continuas as CT
from myl.engine.vista_jugador import proyectar_asiento
from myl.engine.cards import conversion_de
from tools.sesion_agente_estricto import SesionEstricta as S
from tests.plantilla_titanes import colocar_titanes as TT
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from plantilla_cartas import colocar as V
from test_auditoria_libertadores_contratos import (
    escena, poner, auto, route, resp, acciones, empieza, invalida, dj, sel,
)


def l(j,n,z=Z.LINEA_DEFENSA):return poner(j,n,z,L)
def d(j,n,z=Z.MANO):return poner(j,n,z,D)
def t(j,n,z=Z.MANO):return poner(j,n,z,TT)
def act(g,a):
    assert a in g.acciones_legales(g.quien_decide())
    g.aplicar(a);auto(g)
def offered(g,c,key):
    ids={i for i,x in enumerate(g._activadas_de(c)) if x.get('clave')==key}
    return [a for a in acciones(g,c,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0) in ids]
def dh(g,c,r):
    m=resp(g)
    return isinstance(m,MarcoHabilidad) and m.fuente==c.uid and g.quien_decide()==r and not m.en_e

def advance(g):
    g._concluir_efectos_de_turno();g._avanzar_turno();g.auto_avanzar();route(g,modes=('robar',),cap=100)

def vigilia(g):
    for _ in range(12):
        if g.elecciones:route(g,modes=('robar',),cap=100);continue
        if g.state.tp is TP.VIGILIA_LIBRE:return
        aa=g.acciones_legales(g.quien_decide())
        a=next((a for k in (A.CERRAR_VENTANA_FASE,A.CERRAR_VENTANA_ORO) for a in aa if a.tipo is k),None)
        if a is None:g.auto_avanzar()
        else:act(g,a)
    raise AssertionError('no llegó a Vigilia')

def top(g,j,n=1071):
    c=d(j,n,Z.CASTILLO);p=g.state.jugadores[j];p.castillo.remove(c);p.castillo.appendleft(c);return c

def snapshot(g,c):
    return (c.identidad_copia,c.zona,c.controller,c.def_id,g.state.tipo_efectivo(c),g.state.definicion_efectiva(c).habilidad,conversion_de(c))

def poner_oro(g,j,c):
    p=g.state.jugadores[j];p.oro_puesto_este_turno=False;p.ha_hecho_accion_en_vigilia=False
    g.state.turno_de=g.state.activo=j;g.state.inactivo=1-j;g.state.tp=TP.PONER_ORO;g.state.ventana_oro_abierta=True;g.primer_turno=False
    aa=acciones(g,c,A.PONER_ORO);assert aa;act(g,aa[0])

class TestAuditoriaCruceTriple(unittest.TestCase):
    def test_exhumar_talisman_destierro_en_D_y_no_reembolsa(self):
        # DAR Exhumar: Talismán al Destierro al jugarlo, también anulado.
        for j in (0,1):
            for cancel in (False,True):
                with self.subTest(j=j,cancel=cancel):
                    r=1-j;g=escena(j,oro=10,otro=10);g.primer_turno=False
                    f=l(j,2116,Z.CEMENTERIO);obj=l(r,2059);alt=l(r,2048);mal=d(r,1166)
                    p=g.state.jugadores[j];cost=g.db.get(f.def_id).coste_oro;paid=len(p.oro_pagado)
                    original=list(g.state.jugadores[r].castillo)[:2]
                    self.assertTrue(invalida(g,Action.jugar(f.uid,via_exhumar=True,sin_coste=True)))
                    empieza(g,f,ex=True);route(g,prefs=(obj.uid,),modes=('rival',),before=lambda g:dj(g,f,r),cap=100)
                    self.assertTrue(dj(g,f,r));m=resp(g)
                    self.assertIs(m.origen,Z.CEMENTERIO);self.assertIs(f.zona,Z.DESTIERRO)
                    self.assertEqual(m.coste_pagado,cost);self.assertEqual(len(p.oro_pagado)-paid,cost)
                    self.assertEqual({x['uid'] for x in m.objetivos},{obj.uid})
                    self.assertFalse(obj.conversion);self.assertTrue(all(c.zona is Z.CASTILLO for c in original))
                    if cancel:empieza(g,mal)
                    route(g,prefs=(obj.uid,),modes=('rival',),cap=100)
                    self.assertEqual(m.anulada,cancel);self.assertIs(f.zona,Z.DESTIERRO)
                    self.assertEqual(len(p.oro_pagado)-paid,cost)
                    self.assertEqual(bool(obj.conversion),not cancel);self.assertFalse(alt.conversion)
                    self.assertEqual(sum(c.zona is Z.DESTIERRO for c in original),0 if cancel else 2)

    def test_escarapela_impide_entrada_convertida_pero_no_agrupar_pagar(self):
        for j in (0,1):
            for n in (2014,2180):
                with self.subTest(j=j,n=n):
                    r=1-j;g=escena(r,oro=13,otro=13);f=l(j,n,Z.MANO)
                    paid=l(j,2035,Z.ORO_PAGADO);l(r,2035,Z.ORO_PAGADO)
                    g.state.tp=TP.INICIO_DE_VIGILIA;g.auto_avanzar();route(g,modes=('robar',),cap=100)
                    self.assertIs(f.zona,Z.RESERVA_ORO);self.assertFalse(g.prohibe_poner_oro(j))
                    advance(g);self.assertEqual(g.state.turno_de,j);self.assertTrue(g.prohibe_poner_oro(j));self.assertIs(paid.zona,Z.RESERVA_ORO)
                    vigilia(g)
                    for source,owner,side in ((t(j,4274),r,'rival'),(d(j,1038),j,'propio')):
                        c=top(g,owner);ini=snapshot(g,c);p=g.state.jugadores[j];physical=len(p.oro_pagado)
                        empieza(g,source);route(g,modes=(side,),cap=100)
                        self.assertTrue(source.zona.en_juego);self.assertGreater(len(p.oro_pagado),physical)
                        self.assertEqual(snapshot(g,c),ini);self.assertIs(g.state.jugadores[owner].castillo[0],c)
                        self.assertTrue(all(c.uid not in proyectar_asiento(g,i).por_uid for i in (0,1)))
                    advance(g);self.assertFalse(g.prohibe_poner_oro(j))
                    advance(g);self.assertFalse(g.prohibe_poner_oro(j))
                    vigilia(g);src=t(j,4274);c=top(g,r)
                    empieza(g,src);route(g,cap=100)
                    self.assertIs(c.zona,Z.ORO_PAGADO);self.assertEqual(c.controller,j);self.assertIs(g.state.tipo_efectivo(c),CardType.ORO)

    def test_absorber_silencio_indefinido_sobre_superviviente(self):
        # Prisionero protege de barajar a carta sin habilidad; Absorber no debe
        # recuperar la habilidad de quien sobrevivió solo por cambio de turno.
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(r,oro=10,otro=10);prison=d(j,1044,Z.CEMENTERIO);g.registrar_habilidades_de(prison)
                a=l(j,2001);b=l(j,2018);unprotected=l(r,2018);oro=t(r,4057,Z.RESERVA_ORO);f=t(r,4048)
                empieza(g,f);route(g,cap=100)
                self.assertIs(f.zona,Z.CEMENTERIO);self.assertIs(unprotected.zona,Z.CASTILLO)
                self.assertIs(oro.zona,Z.RESERVA_ORO);self.assertFalse(CT.silenciada(g,oro))
                self.assertTrue(all(c.zona.en_juego and CT.silenciada(g,c) for c in (a,b)))
                advance(g)
                self.assertTrue(all(c.zona.en_juego and CT.silenciada(g,c) for c in (a,b)))

    def test_chuvino_solo_turno_propio_y_una_vez(self):
        key='activada:chuvino_baraja_mezcla_y_roba'
        for j in (0,1):
            with self.subTest(j=j):
                g=escena(1-j,oro=8,otro=8);f=l(j,2139);l(j,2018,Z.MANO)
                g.state.tp=TP.GUERRA_TALISMANES;g.state.prioridad=j
                self.assertEqual(g.quien_decide(),j);self.assertFalse(offered(g,f,key))
                self.assertTrue(invalida(g,Action.habilidad(f.uid,0)))
                g=escena(j,oro=8,otro=8);f=l(j,2139);alt=l(j,2018,Z.MANO);p=g.state.jugadores[j];h=len(p.mano)
                aa=offered(g,f,key);self.assertTrue(aa)
                s=S(g,j);o=s.observar();d0=s._decision()
                self.assertTrue(any(d0.opciones.get(x['id'])==aa[0] and x.get('modo')=='chuvino_barajar_mezcla_y_robar' for x in o.get('opciones',[])))
                act(g,aa[0]);route(g,before=lambda gg:bool(gg.elecciones and gg.elecciones[0].clave==f'barajar_mezcla:{j}'),cap=100)
                self.assertTrue(g.elecciones);self.assertEqual(g.elecciones[0].minimo,0);sel(g,());route(g,cap=100)
                self.assertEqual(len(p.mano),h+1);self.assertIs(alt.zona,Z.MANO);self.assertFalse(offered(g,f,key))

    def test_escarapela_reimpresion_modo_visible_y_colapso(self):
        for j in (0,1):
            for buscar in (False,True):
                with self.subTest(j=j,buscar=buscar):
                    r=1-j;g=escena(j,oro=10,otro=10);f=t(j,4281);col=t(r,4052);a=d(j,1071,Z.CASTILLO);p=g.state.jugadores[j];pr=g.state.jugadores[r]
                    h=len(p.mano);hr=len(pr.mano);wanted='buscar' if buscar else 'robar'
                    poner_oro(g,j,f)
                    route(g,before=lambda gg:bool(gg.elecciones and gg.elecciones[0].tipo.value=='opcion' and wanted in gg.elecciones[0].opciones),cap=100)
                    self.assertTrue(g.elecciones);self.assertEqual(set(g.elecciones[0].opciones),{'buscar','robar'})
                    act(g,next(x for x in g.acciones_legales(g.quien_decide()) if x.tipo is A.ELEGIR_OPCION and x.eleccion==wanted))
                    route(g,before=lambda gg:dh(gg,f,r),cap=100);self.assertTrue(dh(g,f,r));m=resp(g)
                    self.assertEqual(len(p.mano),h-1);self.assertFalse(m.objetivos)
                    ctx=S(g,r).observar().get('responde_a',{})
                    self.assertEqual(ctx.get('modo'),wanted);self.assertEqual(str(ctx.get('numero')),'4281');self.assertEqual(ctx.get('edicion'),'titanes')
                    self.assertNotIn(a.uid,proyectar_asiento(g,r).por_uid)
                    aa=acciones(g,col,A.JUGAR_CARTA);self.assertEqual(bool(aa),buscar)
                    if buscar:act(g,next((x for x in aa if not x.sin_coste),aa[0]))
                    route(g,cap=100)
                    self.assertEqual(len(p.mano)-h+1,0 if buscar else 2)
                    if buscar:self.assertEqual(len(pr.mano),hr);self.assertIs(a.zona,Z.CASTILLO)

    def test_ciudad_reimpresion_entrada_y_salida_blanco_fijo(self):
        for j in (0,1):
            for salida in (False,True):
                with self.subTest(j=j,salida=salida):
                    r=1-j;g=escena(r if salida else j,oro=12,otro=12);f=t(j,4299,Z.LINEA_APOYO if salida else Z.MANO)
                    a=l(r,2018);b=l(r,2025);high=l(r,2052);mine=l(j,2018);p=g.state.jugadores[j];h=len(p.mano)
                    mal=t(r,4057,Z.RESERVA_ORO) if salida else d(r,1129,Z.RESERVA_ORO)
                    if salida:
                        bola=d(r,1159);empieza(g,bola);route(g,prefs=(f.uid,),before=lambda gg:dh(gg,f,r) or bool(gg.elecciones and 'cesares_barajar' in gg.elecciones[0].clave),cap=100)
                        self.assertIs(f.zona,Z.CEMENTERIO)
                    else:empieza(g,f)
                    route(g,before=lambda gg:bool(gg.elecciones and gg.elecciones[0].tipo.value=='cartas' and 'cesares_barajar' in gg.elecciones[0].clave),cap=100)
                    self.assertTrue(g.elecciones);e=g.elecciones[0];self.assertEqual((e.minimo,e.maximo),(0,1));self.assertIn(a.uid,e.candidatos);self.assertIn(b.uid,e.candidatos);self.assertNotIn(high.uid,e.candidatos);self.assertNotIn(mine.uid,e.candidatos)
                    sel(g,(a,));route(g,before=lambda gg:dh(gg,f,r),cap=100);self.assertTrue(dh(g,f,r));m=resp(g)
                    self.assertEqual({x['uid'] for x in m.objetivos},{a.uid});self.assertTrue(a.zona.en_juego and b.zona.en_juego)
                    rr=acciones(g,mal,A.ACTIVAR_HABILIDAD);self.assertTrue(rr)
                    if not salida:act(g,rr[0])
                    route(g,prefs=(b.uid,),cap=100)
                    self.assertEqual(m.cancelada,not salida);self.assertIs(a.zona,Z.CASTILLO if salida else Z.LINEA_DEFENSA);self.assertTrue(b.zona.en_juego)
                    self.assertEqual(len(p.mano)-h+int(not salida),2 if salida else 0)

if __name__=='__main__':unittest.main()