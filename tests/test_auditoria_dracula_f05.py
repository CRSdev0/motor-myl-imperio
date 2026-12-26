"""Elecciones de Castillo visibles antes de Paso D; identidades aún ocultas."""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine.marcos import MarcoHabilidad
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.test_cruce_titanes_dracula import montar, opciones, menu, marco, hasta
from tools import laboratorio_ia_estricto as E


class AuditoriaDraculaF05(unittest.TestCase):
    def cli(self,g,accion):
        s,o,ofer=menu(g,g.quien_decide())
        self.assertIn(accion,ofer)
        self.assertEqual(E._rpc(s,o,"elegir",id=ofer[accion]["id"])["tipo"],"aplicada")
        E._auto(g)

    def test_seis_cartas_castillo_publico_antes_de_D_sin_exponer_tope(self):
        cartas={1038:(Z.MANO,"etb:barachiel_convierte_tope_en_oro",Z.ORO_PAGADO),
                1052:(Z.MANO,"etb:blajini_un_jugador_bota_y_sube",Z.CEMENTERIO),
                1083:(Z.RESERVA_ORO,"activada:bistritz_convierte_tope",Z.LINEA_DEFENSA),
                1106:(Z.MANO,"etb:poveglia_convierte_tope",Z.LINEA_DEFENSA),
                1235:(Z.MANO,"etb:craneos_vivos_dos_tipos",Z.DESTIERRO),
                1236:(Z.LINEA_DEFENSA,"activada:ransom_vigilia_aliado2",Z.LINEA_DEFENSA)}
        for n,(zona,clave,destino) in cartas.items():
            for j in (0,1):
                for destino_asiento in (j,1-j):
                    with self.subTest(carta=n,j=j,castillo=destino_asiento):
                        g=montar(j,oro=6,otro=4)
                        tops=[]
                        for p,ns in ((0,(1123,1012,1216)),(1,(1124,1016,1217))):
                            cs=[U.carta(D,p,k,Z.CASTILLO) for k in ns]
                            z=g.state.jugadores[p].castillo
                            for f in reversed(cs):
                                z.remove(f)
                                z.appendleft(f)
                            tops.append(cs[0])
                        if n==1236:
                            U.carta(D,1-j,1002,Z.LINEA_DEFENSA)
                            U.carta(D,1-j,1039,Z.LINEA_DEFENSA)
                        recupera=U.carta(D,j,1050,Z.CEMENTERIO) if n==1052 else None
                        carta=U.carta(D,j,n,zona)
                        lado="propio" if destino_asiento==j else "rival"
                        if n in {1083,1236}:
                            aa=opciones(g,A.ACTIVAR_HABILIDAD,carta.uid)
                            self.assertEqual(len(aa),2)
                            self.cli(g,aa[0 if lado=="propio" else 1])
                        else:
                            if n==1235:
                                g.state.tp=TP.PONER_ORO
                            jugar=A.PONER_ORO if n==1235 else A.JUGAR_CARTA
                            self.cli(g,opciones(g,jugar,carta.uid)[0])
                            hasta(g,lambda p:bool(p.elecciones) and p.elecciones[0].tipo.value=="opcion")
                            m,_,ops=menu(g,j)
                            modos={a.eleccion:a for a in ops if a.tipo is A.ELEGIR_OPCION}
                            self.assertEqual(set(modos),{"propio","rival"})
                            self.assertEqual(menu(g,1-j)[2],{})
                            self.cli(g,modos[lado])
                        for actor in (1-j,j):
                            m=marco(g)
                            self.assertIsInstance(m,MarcoHabilidad)
                            self.assertEqual(m.clave,clave)
                            self.assertEqual(g.quien_decide(),actor)
                            _,vista,_=menu(g,actor)
                            self.assertEqual(vista["responde_a"]["castillo_asiento"],destino_asiento)
                            for top in tops:
                                self.assertNotIn(g.db.get(top.def_id).nombre,str(vista))
                                self.assertIs(top.zona,Z.CASTILLO)
                            self.cli(g,Action.no_responder())
                        hasta(g,preferidas=(recupera.uid,) if recupera else ())
                        self.assertIs(tops[destino_asiento].zona,destino)
                        self.assertIs(tops[1-destino_asiento].zona,Z.CASTILLO)
                        if recupera:
                            self.assertIs(recupera.zona,Z.MANO)


if __name__=="__main__":
    unittest.main()
