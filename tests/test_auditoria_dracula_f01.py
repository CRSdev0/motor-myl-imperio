"""Regresiones reglamentarias internas de Drácula, con cinco catálogos y JSONL local."""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine import continuas as C
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.plantilla_titanes import colocar_titanes as T
from tests.test_cruce_titanes_dracula import montar, opciones, menu, hacer, hasta, marco
from tools import laboratorio_ia_estricto as E


class AuditoriaDraculaF01(unittest.TestCase):
    def elegir_cli(self,g,a):
        s,o,ofertas=menu(g,g.quien_decide())
        self.assertIn(a,ofertas)
        rec=E._rpc(s,o,"elegir",id=ofertas[a]["id"])
        self.assertEqual(rec["tipo"],"aplicada")
        E._auto(g)
        return s,o,ofertas[a]

    def test_lobo_ofrece_cero_uno_y_dos_sin_perder_el_aumento(self):
        # Texto oficial edición Drácula: https://blog.myl.cl/wp-content/uploads/2026/09/plkmn.png
        for j in (0,1):
            for nro in (1001,1020):
                for cant in (0,1,2):
                    with self.subTest(j=j,nro=nro,cant=cant):
                        g=montar(j)
                        l=U.carta(D,j,nro,Z.MANO)
                        a=U.carta(D,j,1039,Z.LINEA_DEFENSA)
                        b=U.carta(D,j,1005,Z.LINEA_DEFENSA)
                        poder={f.uid:g.fuerza_efectiva(f) for f in (a,b)}
                        hacer(g,opciones(g,A.JUGAR_CARTA,l.uid)[0])
                        hasta(g,lambda g: bool(g.elecciones) and g.elecciones[0].clave==f"robar_hasta:{j}",
                              (a.uid,b.uid))
                        _,obs,visible=menu(g,j)
                        cuantias={x["cantidad"] for x in visible.values()}
                        self.assertEqual(cuantias,{0,1,2})
                        _,obs_rival,rival=menu(g,1-j)
                        self.assertEqual(rival,{})
                        self.assertNotIn("cantidad_robar_lobo",str(obs_rival))
                        choice=next(k for k,x in visible.items() if x["cantidad"]==cant)
                        before=len(g.state.jugadores[j].mano)
                        ss,oo,fff=self.elegir_cli(g,choice)
                        hasta(g)
                        self.assertEqual(len(g.state.jugadores[j].mano),before+cant)
                        self.assertEqual(len(g.state.jugadores[1-j].mano),0)
                        self.assertEqual([g.fuerza_efectiva(f)-poder[f.uid] for f in (a,b)],[2,2])
                        self.assertNotIn("cantidad_robar_lobo",str(menu(g,j)[1]))
                        huella=(E.huella(g),g.rng.getstate())
                        stale=E._rpc(ss,oo,"elegir",id=fff["id"])
                        self.assertNotEqual(stale["tipo"],"aplicada")
                        self.assertEqual((E.huella(g),g.rng.getstate()),huella)

    def test_craneos_oro_sin_habilidad_antes_de_responder_no_antes_de_pagar(self):
        for j in (0,1):
            with self.subTest(j=j):
                g=montar(j,oro=0)
                oro=U.carta(D,j,1235,Z.RESERVA_ORO)
                U.carta(D,j,1005,Z.DESTIERRO)
                U.carta(D,1-j,1078,Z.DESTIERRO)
                self.assertFalse(C.silenciada(g,oro))
                self.elegir_cli(g,opciones(g,A.ACTIVAR_HABILIDAD,oro.uid)[0])
                m=marco(g)
                self.assertIsNotNone(m)
                self.assertFalse(m.en_e)
                self.assertIs(oro.zona,Z.ORO_PAGADO)
                self.assertTrue(C.silenciada(g,oro))
                total=len(g.state.jugadores[1-j].castillo)
                hasta(g)
                self.assertEqual(len(g.state.jugadores[1-j].castillo),total-2)
                self.assertEqual(opciones(g,A.ACTIVAR_HABILIDAD,oro.uid),[])

    def test_murcielago_dos_destinos_publicos_y_un_solo_cupo(self):
        for j in (0,1):
            for lado in ("propio","rival"):
                with self.subTest(j=j,lado=lado):
                    g=montar(j)
                    m=U.carta(D,j,1035,Z.LINEA_DEFENSA)
                    U.carta(D,1-j,1035,Z.LINEA_DEFENSA)
                    U.carta(D,1-j,1001,Z.LINEA_DEFENSA)
                    ds=j if lado=="propio" else 1-j
                    antes=[len(p.castillo) for p in g.state.jugadores]
                    _,_,visibles=menu(g,j)
                    ambos={o.get("modo"):a for a,o in visibles.items() if a.uid==m.uid and a.tipo is A.ACTIVAR_HABILIDAD}
                    self.assertEqual(set(ambos),{"murcielago_propio","murcielago_rival"})
                    self.elegir_cli(g,ambos["murcielago_"+lado])
                    self.assertIsNotNone(marco(g))
                    self.assertEqual(menu(g,1-j)[1]["responde_a"]["castillo_asiento"],ds)
                    hasta(g)
                    self.assertEqual([antes[i]-len(g.state.jugadores[i].castillo) for i in (0,1)],
                                     [2 if i==ds else 0 for i in (0,1)])
                    self.assertEqual(opciones(g,A.ACTIVAR_HABILIDAD,m.uid),[])


if __name__=="__main__":
    unittest.main()
