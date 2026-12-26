"""Portable exact Gobogeg response granted by A Traves del Espejo.
Requires test_auditoria_onyria_objetivos_copia_v1.py installed alongside
this module in repository tests/. No audit job/receipt dependency.
Only printed ONY 091/190 and Espejo 149/248; no general response copying,
ETB granting or other copied roots are certified. The synthetic departures
assert identity expiry, not a representation of a legal response.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, TP
from myl.engine import efectos as EF
from myl.engine.marcos import MarcoJugada, MarcoHabilidad
from myl.engine.cards import conversiones_con_habilidad
from test_auditoria_onyria_objetivos_copia_v1 import (
    escena, put, acts, apply, start, frame, en_j, en_h, route, public,
    visible, gold, purity)

KEY="activada:gobogeg_anula_coste_2"
def turn(g,r):
    g.state.turno_de=g.state.activo=g.state.prioridad=r
    g.state.inactivo=1-r;g.state.tp=TP.VIGILIA_LIBRE
def grant(g,c):
    return [a for a in g.entrada_concedida(c).get("activadas",()) if a.get("clave")==KEY]
def answers(g,c):
    return acts(g,c.uid,A.ACTIVAR_HABILIDAD)
def all_prints():
    for j in (0,1):
        for espejo in (3149,3248):
            for gob in (3091,3190):
                yield j,espejo,gob

class TestAuditoriaOnyriaGobogegConcedido(unittest.TestCase):
    def setup_copy(self,j,n,gob,*,direct=False,stale=None,original=False,native=False):
        g=escena(j,7,7);r=1-j
        g.modo_ventana_respuesta="solo_si_hay_respuesta" if native else "siempre"
        t=put(j,n,Z.MANO);rec=put(j,3040,Z.LINEA_DEFENSA)
        donor=put(j,gob,Z.CEMENTERIO);spare=put(j,3024,Z.CEMENTERIO)
        wrong=put(r,gob,Z.CEMENTERIO)
        # Deck sentinels to detect accidentally triggering Gobogeg's ETB.
        tot=put(j,3074,Z.CASTILLO);oro=put(j,3016,Z.CASTILLO)
        orig=put(j,gob,Z.LINEA_DEFENSA) if original else None
        if not direct:
            start(g,t)
            if native:
                route(g,prefs=(rec.uid,donor.uid))
            else:
                route(g,prefs=(rec.uid,donor.uid),stop=lambda:en_j(g,t))
                self.assertTrue(en_j(g,t))
                m=frame(g)
                self.assertEqual({x.get("uid") for x in m.objetivos},{rec.uid,donor.uid})
                self.assertTrue(public(g,rec));self.assertTrue(public(g,donor))
                if stale=="exit":
                    g.state.mover(donor,Z.DESTIERRO,razon="fixture_donante_sale_D")
                elif stale=="reentry":
                    ident=g.state.identidad_copia(donor)
                    g.state.mover(donor,Z.MANO,razon="fixture_donante_sale_D")
                    g.state.mover(donor,Z.CEMENTERIO,razon="fixture_donante_reentra_D")
                    self.assertNotEqual(ident,g.state.identidad_copia(donor))
                route(g,prefs=(rec.uid,spare.uid))
            self.assertIs(t.zona,Z.DESTIERRO)
        self.assertIs(tot.zona,Z.CASTILLO);self.assertIs(oro.zona,Z.CASTILLO)
        self.assertIs(wrong.zona,Z.CEMENTERIO);self.assertIs(spare.zona,Z.CEMENTERIO)
        self.assertFalse(any(x.get("clave")=="activada:allan_destruye_no_oro" for x in g.entrada_concedida(rec).get("activadas",())))
        return g,rec,donor,orig,t

    def play(self,g,j,cost=2):
        r=1-j;turn(g,r);t=put(r,3002 if cost==3 else 3005,Z.MANO)
        self.assertEqual(g.db.get(t.def_id).coste_oro,cost)
        # Target ETB irrelevant to Anular; suppress only it (native test
        # test_sublote_onyria_f3c uses the same isolation).
        g.habilidades.pop(t.def_id,None)
        start(g,t)
        route(g,stop=lambda:en_j(g,t) and g.quien_decide()==j)
        return t

    def test_copia_raiz_canonica_pago_real_en_D(self):
        for j,n,gob in all_prints():
            with self.subTest(j=j,n=n,gob=gob):
                g,rec,don,_,t=self.setup_copy(j,n,gob)
                raw=g.habilidades[don.def_id]["activadas"][0]
                self.assertEqual(grant(g,rec),[raw])
                self.assertNotEqual(rec.def_id,don.def_id)
                self.assertTrue(any(e.fuente==t.uid and raw in e.datos["concedida"].get("activadas",())
                                    for e in conversiones_con_habilidad(rec)))
                self.assertFalse(answers(g,rec))
                tal=self.play(g,j)
                self.assertTrue(en_j(g,tal));self.assertEqual(g.quien_decide(),j)
                aa=answers(g,rec);self.assertTrue(aa);self.assertTrue(visible(g,aa))
                before=purity(g)
                self.assertFalse(any(a.uid==rec.uid and a.tipo is A.ACTIVAR_HABILIDAD for a in g.respuestas_legales(1-j,frame(g))))
                self.assertEqual(purity(g),before)
                pay=gold(g,j);apply(g,aa[0])
                route(g,stop=lambda:en_h(g,rec,KEY))
                self.assertTrue(en_h(g,rec,KEY));self.assertEqual(pay-gold(g,j),1)
                route(g);self.assertIs(tal.zona,Z.CEMENTERIO);self.assertEqual(pay-gold(g,j),1)

    def test_original_y_copia_cupos_independientes(self):
        for j,n,gob in all_prints():
            with self.subTest(j=j,n=n,gob=gob):
                g,rec,don,orig,_=self.setup_copy(j,n,gob,original=True)
                t1=self.play(g,j);aa=answers(g,rec);bb=answers(g,orig)
                self.assertTrue(aa);self.assertTrue(bb);pay=gold(g,j)
                apply(g,aa[0]);route(g);self.assertIs(t1.zona,Z.CEMENTERIO)
                self.assertEqual(pay-gold(g,j),1)
                t2=self.play(g,j);self.assertFalse(answers(g,rec));bb=answers(g,orig)
                self.assertTrue(bb);self.assertTrue(visible(g,bb))
                apply(g,bb[0]);route(g);self.assertIs(t2.zona,Z.CEMENTERIO)
                self.assertEqual(pay-gold(g,j),2)
                t3=self.play(g,j);self.assertFalse(answers(g,rec));self.assertFalse(answers(g,orig))
                route(g);self.assertTrue(t3.zona.en_juego)

    def test_coste_tres_y_sin_oro_no_oferta(self):
        for j,n,gob in all_prints():
            for k in ("C3","sin_oro"):
                with self.subTest(j=j,n=n,gob=gob,k=k):
                    g,rec,_,_,_=self.setup_copy(j,n,gob);self.assertTrue(grant(g,rec))
                    if k=="sin_oro":
                        for x in list(g.state.jugadores[j].reserva_oro):
                            g.state.mover(x,Z.ORO_PAGADO,razon="fixture_sin_oro")
                    t=self.play(g,j,3 if k=="C3" else 2)
                    self.assertTrue(en_j(g,t));pay=gold(g,j);self.assertFalse(answers(g,rec))
                    route(g);self.assertTrue(t.zona.en_juego);self.assertEqual(gold(g,j),pay)

    def test_donante_sale_o_reentra_en_D(self):
        for j,n,gob in all_prints():
            for stale in ("exit","reentry"):
                with self.subTest(j=j,n=n,gob=gob,stale=stale):
                    g,rec,don,_,_=self.setup_copy(j,n,gob,stale=stale)
                    self.assertFalse(grant(g,rec))
                    self.assertIs(don.zona,Z.DESTIERRO if stale=="exit" else Z.CEMENTERIO)
                    t=self.play(g,j);self.assertFalse(answers(g,rec))
                    route(g);self.assertTrue(t.zona.en_juego)

    def test_receptor_sale_y_reentra_no_permiso(self):
        for j,n,gob in all_prints():
            with self.subTest(j=j,n=n,gob=gob):
                g,rec,_,_,_=self.setup_copy(j,n,gob)
                self.assertTrue(grant(g,rec));ident=g.state.identidad_copia(rec)
                g.state.mover(rec,Z.CEMENTERIO,razon="fixture_receptor_sale")
                self.assertFalse(grant(g,rec))
                g.state.mover(rec,Z.LINEA_DEFENSA,razon="fixture_receptor_reentra")
                self.assertNotEqual(ident,g.state.identidad_copia(rec))
                self.assertFalse(grant(g,rec))
                t=self.play(g,j);self.assertFalse(answers(g,rec))
                route(g);self.assertTrue(t.zona.en_juego)

    def test_sin_contexto_grant_directo_rechazado_puro(self):
        for j,n,gob in all_prints():
            with self.subTest(j=j,n=n,gob=gob):
                g,rec,don,_,_=self.setup_copy(j,n,gob,direct=True)
                raw=g.habilidades[don.def_id]["activadas"][0]
                h={"activadas":[raw],"texto":raw["texto"]}
                before=purity(g)
                with self.assertRaises(EF.ErrorDeEfecto):
                    EF._validar_habilidad_concedida(g,h)
                self.assertEqual(purity(g),before);self.assertFalse(grant(g,rec))
                t=self.play(g,j);self.assertFalse(answers(g,rec))
                route(g);self.assertTrue(t.zona.en_juego)

    def test_ventanas_condicionales_nativo_sin_sesion_estricta(self):
        for j,n,gob in all_prints():
            with self.subTest(j=j,n=n,gob=gob):
                g,rec,_,_,_=self.setup_copy(j,n,gob,native=True)
                self.assertTrue(grant(g,rec));t=self.play(g,j)
                self.assertTrue(en_j(g,t));aa=answers(g,rec);self.assertTrue(aa)
                pay=gold(g,j);apply(g,aa[0]);route(g)
                self.assertIs(t.zona,Z.CEMENTERIO);self.assertEqual(pay-gold(g,j),1)

if __name__=="__main__":unittest.main()
