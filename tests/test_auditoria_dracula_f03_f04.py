"""Drácula: cantidades opcionales y restricciones claras de turno."""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, GameError, TP, Zone as Z
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.plantilla_cartas import colocar as V
from tests.test_cruce_titanes_dracula import montar,hasta,hacer,menu,opciones
from tools import laboratorio_ia_estricto as E

class AuditoriaDraculaF03F04(unittest.TestCase):
    def aplicar_cli(self,g,a):
        s,o,vis=menu(g,g.quien_decide())
        self.assertIn(a,vis)
        self.assertEqual(E._rpc(s,o,"elegir",id=vis[a]["id"])["tipo"],"aplicada")
        E._auto(g)

    def test_seduccion_mide_solo_lo_robado_por_el_rival(self):
        # Los dos actores deciden de 0 a 3. Se usa una pareja que antes
        # desterraba también según el robo del controlador.
        for j in (0,1):
            for propio,rival in ((0,0),(1,2),(2,1)):
                g=montar(j)
                r=1-j
                for asiento in (j,r):
                    for _ in range(5):
                        U.carta(V,asiento,65,Z.CASTILLO)
                sed=U.carta(D,j,1203,Z.MANO)
                self.aplicar_cli(g,opciones(g,A.JUGAR_CARTA,sed.uid)[0])
                self.aplicar_cli(g,Action.elegir_opcion("robar_y_desterrar"))
                self.assertIs(sed.zona,Z.DESTIERRO)
                def espera(g):
                    return bool(g.elecciones and g.elecciones[0].clave.startswith("robar_hasta:"))
                hasta(g,espera)
                elegidos={j:propio,r:rival}
                contestados=set()
                for _ in (0,1):
                    asiento=g.quien_decide()
                    s,o,vis=menu(g,asiento)
                    self.assertEqual({i["cantidad"] for i in vis.values()},{0,1,2,3})
                    self.assertFalse(menu(g,1-asiento)[2])
                    self.aplicar_cli(g,Action.elegir_opcion(str(elegidos[asiento])))
                    contestados.add(asiento)
                    if len(contestados)==1:
                        hasta(g,espera)
                hasta(g)
                self.assertEqual(contestados,{j,r})
                self.assertEqual([len(g.state.jugadores[a].mano) for a in (j,r)],[propio,rival])
                self.assertEqual(len(g.state.jugadores[r].destierro),2*rival)

    def test_una_vez_en_tu_turno_no_es_cualquier_turno_con_prioridad(self):
        impresiones={1037:Z.LINEA_DEFENSA,1085:Z.LINEA_APOYO,1134:Z.RESERVA_ORO,1200:Z.LINEA_DEFENSA,1204:Z.LINEA_APOYO}
        for j in (0,1):
            for n,z in impresiones.items():
                for propio in (True,False):
                    with self.subTest(j=j,n=n,propio=propio):
                        g=montar(j if propio else 1-j)
                        g.state.tp=TP.GUERRA_TALISMANES
                        g.state.prioridad=j
                        c=U.carta(D,j,n,z)
                        U.carta(D,1-j,1039,Z.LINEA_DEFENSA)
                        U.carta(D,j,1014,Z.RESERVA_ORO)
                        U.carta(D,j,1039,Z.LINEA_DEFENSA)
                        U.carta(D,j,1050,Z.CEMENTERIO)
                        U.carta(D,1-j,1050,Z.CASTILLO)
                        U.carta(D,j,1050,Z.CASTILLO)
                        activos=g._activadas_de(c)
                        idx=next(i for i,a in enumerate(activos) if "una vez en tu turno" in (a.get("texto") or "").casefold())
                        acts=[a for a in opciones(g,A.ACTIVAR_HABILIDAD,c.uid) if (a.objetivo or 0)==idx]
                        if propio:
                            self.assertEqual(len(acts),1)
                            self.aplicar_cli(g,acts[0])
                        else:
                            self.assertFalse(acts)
                            if n==1037:
                                self.assertTrue(opciones(g,A.ACTIVAR_HABILIDAD,c.uid))
                            h=(E.huella(g),g.rng.getstate(),len(g.log.events))
                            with self.assertRaises(GameError):
                                g.aplicar(Action.habilidad(c.uid,idx))
                            self.assertEqual((E.huella(g),g.rng.getstate(),len(g.log.events)),h)

if __name__=="__main__":
    unittest.main()
