"""Portable PANRESP exact printed UI responses (not generic response expansion).
Five roots, 18 bilateral subtests: Malevolente, Jaculus, Gersemi annulment;
Gadreel and Wendy prevention of actual nested public annulment. No shared
external audit harness, no player hidden hand disclosed by projection.
Text per impression + DAR A/B/D/E; native motor actually resolves each legal action.
"""
import unittest
import json
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine.marcos import MarcoJugada
from plantilla_onyria import colocar_onyria as N
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
import test_auditoria_libertadores_contratos as H


def poner(j,n,z):return H.poner(j,n,z,N)


def photo(g):
    return (E.huella(g),g.rng.getstate(),E._contar_estado(g),g.state.tp,g.quien_decide(),
        tuple(tuple((c.uid,c.identidad_copia,c.zona,c.controller,c.owner) for c in p.todas()) for p in g.state.jugadores),
        tuple((e.clave,tuple(e.candidatos),tuple(e.opciones),tuple(e.eleccion_uids)) for e in g.elecciones))


class TestAuditoriaOnyriaPanresp(unittest.TestCase):
    def _wait(self,g,c,j,prefs=(),modes=()):
        def at(q):
            m=H.resp(q)
            return isinstance(m,MarcoJugada) and m.uid==c.uid and q.quien_decide()==j and not m.en_e
        H.route(g,prefs=prefs,modes=modes,before=at,cap=75)
        self.assertTrue(at(g),"fixture no llegó a D real")
        return H.resp(g)

    def _ticket(self,g,a):
        self.assertIn(a,g.acciones_legales(g.quien_decide()))
        before=photo(g);s=S(g,g.quien_decide());o=s.observar();d=s._decision()
        rr=[q for q in o.get('opciones',()) if d.opciones.get(q['id'])==a]
        self.assertTrue(rr);self.assertEqual(before,photo(g))
        self.assertEqual(E._rpc(s,o,'elegir',id=rr[0]['id']).get('tipo'),'aplicada')
        H.auto(g)

    def _descriptor(self,g,c,category,target_id,nested_target,hidden,ok):
        before=photo(g);seat=g.quien_decide();allacts=H.acciones(g,c,A.ACTIVAR_HABILIDAD);roots=g._activadas_de(c)
        def filter(a):return a.uid==c.uid and a.tipo is A.ACTIVAR_HABILIDAD and roots[0 if a.objetivo is None else a.objetivo].get('respuesta',{}).get('categoria')==category
        aa=[a for a in allacts if filter(a)]
        self.assertEqual(bool(aa),ok)
        s=S(g,seat);o=s.observar();d=s._decision()
        rows=[q for q in o.get('opciones',()) if q['id'] in d.opciones and filter(d.opciones[q['id']])]
        self.assertEqual(len(rows),len(aa));self.assertTrue(all(any(d.opciones[q['id']]==a for q in rows) for a in aa))
        self.assertEqual(before,photo(g))
        self.assertNotIn(hidden.uid,d.vista.por_uid)
        self.assertTrue(H.invalida(g,Action.habilidad(c.uid,999)))
        if not ok:
            idx=next(i for i,v in enumerate(roots) if v.get('respuesta',{}).get('categoria')==category)
            self.assertTrue(H.invalida(g,Action.habilidad(c.uid,idx)))
            return
        self.assertEqual(len(aa),1)
        q=rows[0];ctx=q.get('objetivo_publico') or {};co=q.get('coste_declarado') or {}
        self.assertEqual(q.get('carta'),d.vista.por_uid[c.uid])
        self.assertEqual(q.get('ventana'),'responder')
        self.assertEqual((co.get('accion'),co.get('consume_fuente'),co.get('oro_declarado')),('desterrar',True,0))
        self.assertEqual((ctx.get('tipo'),ctx.get('edicion'),str(ctx.get('numero'))),('jugada_publica','onyria',str(target_id)))
        self.assertNotIn(g.db.get(hidden.def_id).nombre,json.dumps(ctx,ensure_ascii=False))
        if nested_target is not None:
            z=ctx.get('protegido_publico') or {}
            self.assertEqual((z.get('edicion'),str(z.get('numero'))),('onyria',str(nested_target)))
        # Invalid ID on current decision must not consume cost nor mutate.
        invalid='panresp-inexistent-ticket';self.assertNotIn(invalid,d.opciones)
        self.assertNotEqual(E._rpc(s,o,'elegir',id=invalid).get('tipo'),'aplicada')
        self.assertEqual(before,photo(g))
        self._ticket(g,aa[0])

    def _annul(self,j,n,tid,ok):
        r=1-j;g=H.escena(r,oro=8,otro=8)
        t=poner(r,tid,Z.MANO);c=poner(j,n,Z.LINEA_DEFENSA)
        own=poner(r,3200,Z.LINEA_DEFENSA);enemy=poner(j,3200,Z.LINEA_DEFENSA)
        hidden=poner(r,3306,Z.MANO);poner(j,3306,Z.MANO)
        H.empieza(g,t);m=self._wait(g,t,j,prefs=(enemy.uid,own.uid),modes=('barajar','normal'))
        self.assertEqual(m.coste_b1,{3030:1,3011:2,3110:3,3156:1,3044:1,3043:2}[tid])
        self._descriptor(g,c,'anular',tid,None,hidden,ok)
        H.route(g,prefs=(t.uid,enemy.uid,own.uid),modes=('anular','anular_talisman','normal'),cap=75)
        self.assertEqual(m.anulada,ok)
        if ok:
            self.assertIs(c.zona,Z.DESTIERRO)
            self.assertIs(t.zona,Z.DESTIERRO if tid==3030 else Z.CEMENTERIO)
        else:self.assertIs(c.zona,Z.LINEA_DEFENSA)

    def _nested(self,j,n):
        r=1-j;g=H.escena(j,oro=8,otro=8)
        c=poner(j,n,Z.LINEA_DEFENSA);tid=3156 if n==3049 else 3044
        cid=3382 if n==3049 else 3385
        t=poner(j,tid,Z.MANO);counter=poner(r,cid,Z.MANO);hidden=poner(r,3306,Z.MANO)
        H.empieza(g,t);m=self._wait(g,t,r)
        aa=H.acciones(g,counter,A.JUGAR_CARTA);self.assertTrue(aa)
        self._ticket(g,aa[0]);inner=self._wait(g,counter,j,prefs=(t.uid,),modes=('anular',))
        self.assertEqual(inner.responde_a,m.id)
        self._descriptor(g,c,'prevenir',cid,tid,hidden,True)
        H.route(g,prefs=(t.uid,),modes=('anular',),cap=75)
        self.assertFalse(m.anulada);self.assertTrue(t.zona.en_juego);self.assertIs(c.zona,Z.DESTIERRO)

    def test_malevolente_anula_talisman_C2_no_C3(self):
        for j in (0,1):
            for tid,ok in ((3011,True),(3110,False)):
                with self.subTest(asiento=j,objetivo=tid):self._annul(j,3321,tid,ok)

    def test_jaculus_anula_Talisman_y_Totem_C1_no_C2(self):
        for j in (0,1):
            for tid,ok in ((3030,True),(3156,True),(3043,False)):
                with self.subTest(asiento=j,objetivo=tid):self._annul(j,3371,tid,ok)

    def test_gersemi_anula_aliado_rival_C1_no_C2(self):
        for j in (0,1):
            for tid,ok in ((3044,True),(3043,False)):
                with self.subTest(asiento=j,objetivo=tid):self._annul(j,3372,tid,ok)

    def test_gadreel_y_wendy_anulacion_anidada_publica(self):
        for j in (0,1):
            for n in (3049,3063):
                with self.subTest(asiento=j,numero=n):self._nested(j,n)

if __name__=='__main__':unittest.main()
