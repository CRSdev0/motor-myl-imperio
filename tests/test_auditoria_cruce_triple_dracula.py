"""Permanent B1 regressions from triple audit. DAR 6.B1 (not payment B2).
No external fixtures, snapshot, or runner required.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, CardType
from myl.engine.marcos import MarcoHabilidad
from tests.plantilla_titanes import colocar_titanes as TT
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from plantilla_onyria import colocar_onyria as N
from test_auditoria_libertadores_contratos import (
    escena, poner, auto, route, resp, acciones, empieza, invalida, dj,
)


class TestDraculaCosteB1Triple(unittest.TestCase):
    def _escenario(self, imp, j, n, plantilla, impreso, coste):
        r=1-j
        g=escena(j,oro=5,otro=5)
        drac=poner(j,imp,Z.RESERVA_ORO if j==0 else Z.ORO_PAGADO,TT)
        aliado=poner(j,n,Z.MANO,plantilla)
        anulador=poner(r,1169,Z.MANO,D)
        pay=poner(r,1139,Z.MANO,D)
        p,q=g.state.jugadores[j],g.state.jugadores[r]
        po,qo=len(p.oro_pagado),len(q.oro_pagado)
        self.assertEqual(g.db.get(aliado.def_id).coste_oro,impreso)
        empieza(g,aliado)
        route(g,before=lambda x:dj(x,aliado,r),cap=100)
        self.assertTrue(dj(g,aliado,r))
        m=resp(g)
        self.assertEqual((m.coste_b1,m.coste_pagado),(coste,coste))
        self.assertEqual(len(p.oro_pagado)-po,coste)
        empieza(g,anulador)
        route(g,prefs=(pay.uid,aliado.uid),before=lambda x:dj(x,anulador,j),cap=100)
        self.assertTrue(dj(g,anulador,j))
        self.assertIs(pay.zona,Z.CASTILLO)
        self.assertEqual(len(q.oro_pagado)-qo,1)
        idx=next(i for i,x in enumerate(g._activadas_de(drac))
                 if x.get("clave")=="activada:dracula_previene_cancelacion_o_anulacion"
                 and x.get("opcion")=="anulacion")
        aa=[a for a in acciones(g,drac,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0)==idx]
        legal=coste==1
        self.assertEqual(bool(aa),legal)
        if legal:
            g.aplicar(aa[0]);auto(g)
            def en_d(x):
                hm=resp(x)
                return isinstance(hm,MarcoHabilidad) and hm.fuente==drac.uid and x.quien_decide()==r and not hm.en_e
            route(g,prefs=(aliado.uid,),before=en_d,cap=100)
            self.assertTrue(en_d(g))
            hm=resp(g)
            self.assertTrue(drac.conversion)
            self.assertIn("cancelar",hm.inmunidades_fijadas)
            self.assertEqual({x["uid"] for x in hm.objetivos},{aliado.uid})
        else:
            self.assertTrue(invalida(g,Action.habilidad(drac.uid,idx)))
        route(g,prefs=(aliado.uid,),cap=100)
        self.assertEqual(bool(drac.conversion),legal)
        self.assertIs(g.state.tipo_efectivo(drac),CardType.ORO)
        self.assertEqual(bool(m.anulada),not legal)
        self.assertEqual(aliado.zona.en_juego,legal)
        if not legal:self.assertIs(aliado.zona,Z.CEMENTERIO)
        self.assertIs(anulador.zona,Z.CEMENTERIO)
        self.assertEqual(len(p.oro_pagado)-po,coste)
        self.assertEqual(len(q.oro_pagado)-qo,1)

    def _impresion(self,imp):
        for j in (0,1):
            for n,pl,printed,b1 in (
                (3042,N,2,1), # Megalosaurus: actual continuous reduction, not cost override
                (2018,L,1,1), # plain Camahueto
                (2113 if imp==4056 else 2090,L,0,0),
                (4012 if imp==4056 else 4011,TT,2,2),
            ):
                with self.subTest(imp=imp,j=j,n=n,printed=printed,b1=b1):
                    self._escenario(imp,j,n,pl,printed,b1)

    def test_c4056_dracula_coste_B1_y_pago_retenido(self):
        self._impresion(4056)

    def test_c4297_dracula_coste_B1_y_pago_retenido(self):
        self._impresion(4297)


if __name__=="__main__":
    unittest.main()
