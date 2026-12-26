"""Permanent focused regressions: Dracu/Colapso and Estaca search UI.

Synthetic initial board; public Game actions and real strict tickets.
DRAC013 P, DRAC013-109 U, KVM Colapso #4052. No external audit paths.
"""
from __future__ import annotations
import unittest

from myl.engine import Action, ActionType as A, CardType, TP, Zone as Z, GameError
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from myl.engine.vista_jugador import proyectar_asiento
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.plantilla_titanes import colocar_titanes as T
from tests.test_cruce_titanes_dracula import montar, menu, hasta, marco
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta


def disponibles(g, tipo, uid=None):
    return [a for a in E._legales(g, g.quien_decide())
            if a.tipo is tipo and (uid is None or a.uid == uid)]


def huella(g):
    return E.huella(g), g.rng.getstate(), E._contar_estado(g), len(g.log.events)


class AuditoriaDraculaC138C139(unittest.TestCase):
    def cli(self, g, a):
        s, ob, wire = menu(g, g.quien_decide())
        self.assertIn(a, wire)
        self.assertEqual(E._rpc(s, ob, "elegir", id=wire[a]["id"])["tipo"], "aplicada")
        E._auto(g)

    def ventana(self, g, fuente, clave, actor):
        hasta(g, lambda x: isinstance(marco(x), MarcoHabilidad)
              and marco(x).fuente == fuente.uid
              and marco(x).clave == clave and x.quien_decide() == actor)
        m = marco(g)
        self.assertIsNotNone(m)
        return m

    def test_dracu_cementerio_vacio_colapso_pago_en_D_y_declinar(self):
        # C138: a truly empty public Cemetery leaves a reachable Castle search.
        # Both OR modes, both seats, pay or deliberately let the search resolve.
        for j in (0, 1):
            for tipo, nro in (("oro", 1019), ("aliado", 1009)):
                for impedir in (False, True):
                    with self.subTest(j=j, tipo=tipo, impedir=impedir):
                        k = 1-j
                        g = montar(j, oro=6, otro=6)
                        g.state.turno=7
                        g.primer_turno=False
                        g.state.tp=TP.VIGILIA_LIBRE
                        p, r = g.state.jugadores[j], g.state.jugadores[k]
                        fuente = U.carta(D,j,1190,Z.MANO)
                        destino = U.carta(D,j,nro,Z.CASTILLO)
                        misma = U.carta(D,j,1190,Z.CASTILLO)
                        otro = U.carta(D,j,1009 if tipo=="oro" else 1019,Z.CASTILLO)
                        contra = U.carta(T,k,4052,Z.MANO)
                        U.carta(D,k,1019,Z.MANO)   # alternative source deliberately not used
                        self.assertFalse(p.cementerio)
                        cobro_pre=len(r.oro_pagado)
                        buscar_pre=g.busquedas_de_jugador(j)
                        mark=len(g.log.events)
                        self.cli(g,next(a for a in disponibles(g,A.JUGAR_CARTA,fuente.uid) if not a.sin_coste))
                        hasta(g,lambda z:bool(z.elecciones) and z.elecciones[0].tipo.value=="opcion"
                              and {a.eleccion for a in disponibles(z,A.ELEGIR_OPCION)}=={"oro","aliado"})
                        self.cli(g,next(a for a in disponibles(g,A.ELEGIR_OPCION) if a.eleccion==tipo))
                        m=self.ventana(g,fuente,"etb:dracu_busca_oro_o_aliado",k)
                        self.assertFalse(p.cementerio)
                        self.assertFalse(m.objetivos)
                        self.assertNotIn(destino.uid,proyectar_asiento(g,k).por_uid)
                        pre=huella(g)
                        self.assertTrue(any(x.get("evento")=="buscar" and x.get("castillo")
                                            for x in g.acciones_previstas(m)))
                        pagadas=[a for a in disponibles(g,A.JUGAR_CARTA,contra.uid) if not a.sin_coste]
                        self.assertEqual(len(pagadas),1)
                        self.assertIn(pagadas[0],menu(g,k)[2])
                        self.assertEqual(huella(g),pre)
                        if impedir:
                            precio=g.coste_efectivo(contra,jugador=k)
                            self.cli(g,pagadas[0])
                            hasta(g,lambda z:isinstance(marco(z),MarcoJugada)
                                  and marco(z).uid==contra.uid)
                            self.assertEqual(marco(g).coste_pagado,precio)
                            hasta(g)
                            self.assertFalse(m.cancelada)
                            self.assertIs(contra.zona,Z.CEMENTERIO)
                            self.assertEqual(len(r.oro_pagado)-cobro_pre,precio)
                            self.assertEqual(g.busquedas_de_jugador(j)-buscar_pre,0)
                            self.assertIs(destino.zona,Z.CASTILLO)
                            self.assertEqual(sum(ev.datos.get("n",0) for ev in g.log.events[mark:]
                                                 if ev.tipo=="robar" and ev.jugador==k),1)
                        else:
                            self.cli(g,Action.no_responder())
                            hasta(g,preferidas=(destino.uid,),modos=("castillo_propio",))
                            self.assertEqual(len(r.oro_pagado),cobro_pre)
                            self.assertEqual(g.busquedas_de_jugador(j)-buscar_pre,1)
                            self.assertIs(destino.zona,Z.MANO)
                            self.assertIs(contra.zona,Z.MANO)
                        self.assertIs(fuente.zona,Z.LINEA_DEFENSA)
                        self.assertIs(misma.zona,Z.CASTILLO)
                        self.assertIs(otro.zona,Z.CASTILLO)

    def test_estaca_buscar_paridad_privada_y_rechazos(self):
        # C139: real no-Talismán Castle choices, including zero, all targets in
        # authorized menu; not an offer just because a hidden card exists.
        for j in (0,1):
            for tomar in (False,True):
                with self.subTest(j=j,tomar=tomar):
                    k=1-j
                    g=montar(j,oro=0,otro=0)
                    g.state.turno=8
                    g.primer_turno=False
                    p=g.state.jugadores[j]
                    host=U.carta(D,j,1002,Z.LINEA_DEFENSA)
                    host.turno_entrada_juego=1
                    arma=U.carta(D,j,1032,Z.LINEA_APOYO)
                    host.armas.append(arma.uid)
                    g.registrar_habilidades_de(arma)
                    U.carta(D,k,1058,Z.LINEA_DEFENSA)
                    ajena=U.carta(D,k,1084,Z.CASTILLO)
                    tal=U.carta(D,j,1234,Z.CASTILLO)
                    candidata=U.carta(D,j,1149,Z.CASTILLO)
                    U.carta(D,j,1032,Z.CASTILLO)
                    U.carta(D,j,1143,Z.CASTILLO)
                    U.carta(D,j,1084,Z.CASTILLO)
                    contenido=list(p.castillo)
                    validas={c.uid for c in contenido if g.db.get(c.def_id).tipo is not CardType.TALISMAN}
                    self.assertIn(candidata.uid,validas)
                    self.assertNotIn(tal.uid,validas)
                    self.assertFalse({c.uid for c in contenido}&set(proyectar_asiento(g,j).por_uid))
                    decl=g._activadas_de(arma)
                    acciones=[a for a in disponibles(g,A.ACTIVAR_HABILIDAD,arma.uid)
                              if decl[a.objetivo or 0].get("opcion")=="buscar"]
                    self.assertEqual(len(acciones),1)
                    self.cli(g,acciones[0])
                    m=self.ventana(g,arma,"activada:estaca_martillo_baraja_o_busca",k)
                    self.assertFalse(m.objetivos)
                    self.assertEqual(list(p.castillo),contenido)
                    hasta(g,lambda x:bool(x.elecciones) and x.elecciones[0].clave.startswith(f"buscar:{j}:"))
                    q=g.elecciones[0]
                    self.assertEqual(q.jugador,j)
                    self.assertTrue(q.privada)
                    self.assertEqual((q.minimo,q.maximo),(0,1))
                    self.assertEqual(set(q.candidatos),validas)
                    ses,obs,wire=menu(g,j)
                    aa=disponibles(g,A.ELEGIR_CARTAS)
                    self.assertEqual(set(wire),set(aa))
                    self.assertEqual({u for a in aa for u in a.uids},validas)
                    self.assertTrue(any(not a.uids for a in aa))
                    self.assertEqual(menu(g,k)[2],{})
                    self.assertFalse({c.uid for c in contenido}&set(proyectar_asiento(g,k).por_uid))
                    for prohibida in (tal,ajena):
                        a=Action.elegir_cartas((prohibida.uid,))
                        self.assertNotIn(a,wire)
                        base=huella(g)
                        with self.assertRaises((GameError,ValueError)):
                            g.aplicar(a)
                        self.assertEqual(huella(g),base)
                    want=(candidata.uid,) if tomar else ()
                    a=next(a for a in aa if tuple(a.uids)==want)
                    tok=wire[a]["id"]
                    base=huella(g)
                    self.assertEqual(E._rpc(SesionEstricta(g,k),dict(obs,asiento=k),"elegir",id=tok)["tipo"],"rechazada")
                    self.assertEqual(huella(g),base)
                    self.cli(g,a)
                    if g.elecciones and g.elecciones[0] is q:
                        self.cli(g,next(a for a in disponibles(g,A.ELEGIR_CARTAS) if tuple(a.uids)==want))
                    base=huella(g)
                    self.assertEqual(E._rpc(ses,obs,"elegir",id=tok)["tipo"],"rechazada")
                    self.assertEqual(huella(g),base)
                    self.assertIs(candidata.zona,Z.MANO if tomar else Z.CASTILLO)
                    self.assertTrue(all(c.zona is Z.CASTILLO for c in contenido if c is not candidata))
                    self.assertIs(ajena.zona,Z.CASTILLO)
                    self.assertFalse(disponibles(g,A.ACTIVAR_HABILIDAD,arma.uid))


if __name__ == "__main__":
    unittest.main()