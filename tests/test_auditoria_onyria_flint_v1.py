"""Flint #3098/#3197: real Mostrar paths, A capture and D strict surface.

Portable unittest (tests/), no audit workspace or job-panel dependency.
Oracle: exact printed Flint, DAR 7.3 (declare before D), Mostrar public
witness; Corsario #3097 puts two shown Guerreros in Mano, unlike Sandokan
#3057 which also Bota. Public receipt authorizes only the shown copy.
Proven directed analogues FLINTv3/FLINTUI-v1/FLINTWIT-v1, not golden traces.
"""
import json
import unittest
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine.marcos import MarcoHabilidad
from plantilla_onyria import colocar_onyria as N
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta as S
import test_auditoria_libertadores_contratos as H

K = "mostrada:capitan_flint_destierra_2"


def foto(g):
    return (E.huella(g), g.rng.getstate(), E._contar_estado(g),
            g.quien_decide(), g.state.tp,
            tuple(tuple((c.uid, c.identidad_copia, c.zona, c.owner, c.controller)
                        for c in p.todas()) for p in g.state.jugadores),
            tuple((e.clave, tuple(e.candidatos), tuple(e.opciones),
                   tuple(e.eleccion_uids)) for e in g.elecciones))


def poner(j, n, z):
    return H.poner(j,n,z,N)


class TestAuditoriaOnyriaFlint(unittest.TestCase):
    def _ticket(self, g, a, required=True, bad=False):
        seat=g.quien_decide()
        self.assertIn(a,g.acciones_legales(seat))
        before=foto(g)
        s=S(g,seat);o=s.observar();decision=s._decision()
        rows=[q for q in o.get("opciones",[]) if decision.opciones.get(q["id"])==a]
        self.assertEqual(before,foto(g),"consulta no es pura")
        if required:
            self.assertTrue(rows,"falta ticket de declaracion/modo")
        if rows:
            if bad:
                # Same live decision, impossible ID; no turn/choice/log mutation.
                miss="flint-ticket-inexistente"
                self.assertNotIn(miss,decision.opciones)
                rc=E._rpc(s,o,"elegir",id=miss)
                self.assertNotEqual(rc.get("tipo"),"aplicada")
                self.assertEqual(before,foto(g),"rechazo del ticket muta")
                s=S(g,seat);o=s.observar();decision=s._decision()
                rows=[q for q in o.get("opciones",[]) if decision.opciones.get(q["id"])==a]
                self.assertTrue(rows)
            self.assertEqual(E._rpc(s,o,"elegir",id=rows[0]["id"])["tipo"],"aplicada")
        else:
            # Only unrelated fixture continuations may use direct engine calls.
            g.aplicar(a)
        H.auto(g)
        return bool(rows)

    def _case(self,j,n,origin,empty):
        r=1-j;g=H.escena(j,oro=8,otro=4)
        hidden=poner(j,3044,Z.MANO)
        if origin=="mano":
            maker=poner(j,3057,Z.LINEA_DEFENSA)
            fl=poner(j,n,Z.MANO)
        else:
            maker=poner(j,3097,Z.MANO)
            fl=poner(j,n,Z.CASTILLO)
            second=poner(j,3057,Z.CASTILLO)
            deck=g.state.jugadores[j].castillo
            for c in (second,fl):
                deck.remove(c);deck.appendleft(c)
        own=[];rival=[]
        if not empty:
            own=[poner(j,3040,Z.CEMENTERIO) for _ in range(3)]
            rival=[poner(r,3040,Z.CEMENTERIO) for _ in range(3)]
        else:
            self.assertTrue(all(not p.cementerio for p in g.state.jugadores))
        typ=A.ACTIVAR_HABILIDAD if origin=="mano" else A.JUGAR_CARTA
        self._ticket(g,H.acciones(g,maker,typ)[0])
        wanted=tuple(c.uid for c in rival[:2]);prefs=(fl.uid,*wanted)
        rank={u:i for i,u in enumerate(prefs)}
        decl=[];mode=[]
        def in_d():
            m=H.resp(g)
            return isinstance(m,MarcoHabilidad) and m.fuente==fl.uid and m.clave==K and g.quien_decide()==r
        for _ in range(70):
            if in_d() or not g.elecciones:break
            e=g.elecciones[0];aa=g.acciones_legales(g.quien_decide())
            is_decl=e.clave.startswith("carta_mostrada:declarar_entrada:")
            is_mode=e.clave.startswith("habilidad_modo:") and K in e.clave
            if e.tipo.value=="respuesta":
                a=Action.no_responder()
            elif e.tipo.value=="orden":
                a=next(x for x in aa if x.tipo is A.ELEGIR_ORDEN)
            elif e.tipo.value=="opcion":
                opts=[x for x in aa if x.tipo is A.ELEGIR_OPCION]
                if is_mode:
                    self.assertEqual({x.eleccion for x in opts},{"propio","rival"})
                    self.assertTrue(H.invalida(g,Action.elegir_opcion("castillo")))
                a=next((x for name in ("rival","si","aceptar") for x in opts if x.eleccion==name),opts[0])
            elif e.tipo.value=="cartas":
                cards=[x for x in aa if x.tipo is A.ELEGIR_CARTAS]
                if e.parametro in ("declaracion_disparadores","declaracion_salida"):
                    a=max(cards,key=lambda x:len(x.uids))
                else:
                    a=max(cards,key=lambda x:(sum(u in rank for u in x.uids),
                            -sum(rank.get(u,100) for u in x.uids),-len(x.uids)))
            else:
                self.fail("continuacion inesperada: "+e.tipo.value)
            ticket=self._ticket(g,a,required=is_decl or is_mode,bad=is_mode)
            if is_decl:decl.append(ticket)
            if is_mode:mode.append((a.eleccion,ticket))
        else:self.fail("continuaciones no concluyen")
        self.assertIs(fl.zona,Z.MANO)
        ev=list(g.eventos_publicos())
        show=[x for x in ev if x.get("tipo")=="mostrar_carta" and x.get("uid")==fl.uid
              and x.get("publica") is True and x.get("destinatarios")==[0,1]]
        self.assertTrue(show)
        self.assertEqual(show[-1].get("zona_origen"),{"castillo":Z.CASTILLO.value,"mano":Z.MANO.value}[origin])
        if origin=="castillo":
            close=[x for x in ev if x.get("tipo")=="mostrar_resuelto"
                   and x.get("motivo")=="corsario_guerreros" and fl.uid in (x.get("movidas") or ())]
            self.assertTrue(close)
            self.assertEqual(len(close[-1]["movidas"]),2)
        if empty:
            # No Sandokan here: its Bota would create an eligible CEM after Mostrar.
            self.assertFalse(in_d());self.assertFalse(decl);self.assertFalse(mode)
            self.assertTrue(all(not p.cementerio for p in g.state.jugadores))
            self.assertFalse(any(x.get("tipo")=="mover" and x.get("de")==Z.CEMENTERIO.value
                                 and x.get("a")==Z.DESTIERRO.value for x in ev))
            self.assertTrue(H.invalida(g,Action.elegir_opcion("rival")))
            return
        self.assertTrue(in_d());self.assertTrue(decl and all(decl));self.assertEqual(mode,[("rival",True)])
        m=H.resp(g)
        self.assertEqual({x["uid"] for x in m.objetivos},set(wanted))
        self.assertTrue(all(c.zona is Z.CEMENTERIO for c in (*own,*rival)))
        before=foto(g);s=S(g,r);o=s.observar();dd=s._decision();ctx=o.get("responde_a") or {}
        self.assertEqual(before,foto(g))
        self.assertEqual((ctx.get("tipo"),ctx.get("numero"),ctx.get("edicion"),ctx.get("modo")),
                         ("habilidad_publica",str(n),"onyria","rival"))
        refs={dd.vista.por_uid.get(uid) for uid in wanted}
        self.assertNotIn(None,refs)
        self.assertEqual(set(ctx.get("objetivos_publicos") or ()),refs)
        self.assertNotIn(hidden.uid,dd.vista.por_uid)
        self.assertNotIn(g.db.get(hidden.def_id).nombre,json.dumps(ctx,ensure_ascii=False))
        self.assertTrue(fl.uid in dd.vista.por_uid or not ctx.get("fuente"))
        self.assertTrue(H.invalida(g,Action.elegir_opcion("propio")))
        H.route(g,prefs=wanted,cap=70)
        self.assertTrue(all(c.zona is Z.DESTIERRO for c in rival[:2]))
        self.assertIs(rival[2].zona,Z.CEMENTERIO)
        self.assertTrue(all(c.zona is Z.CEMENTERIO for c in own))

    def test_sandokan_mano_publica_capturas_D(self):
        for n in (3098,3197):
            for j in (0,1):
                with self.subTest(numero=n,asiento=j):self._case(j,n,"mano",False)

    def test_corsario_castillo_a_mano_publica_capturas_D(self):
        for n in (3098,3197):
            for j in (0,1):
                with self.subTest(numero=n,asiento=j):self._case(j,n,"castillo",False)

    def test_corsario_sin_cem_no_declara_no_destierra(self):
        for n in (3098,3197):
            for j in (0,1):
                with self.subTest(numero=n,asiento=j):self._case(j,n,"castillo",True)


if __name__=="__main__":
    unittest.main()
