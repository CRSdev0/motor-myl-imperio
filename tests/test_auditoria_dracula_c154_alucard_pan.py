"""C154 #1010 Pan: no futile top mode in A; partial resolution if quota
expires after A. DRAC125 U and DRAC052 P; synthetic quota fixture uses
the real Bota writer, not a modified card or invented counter.
"""
from __future__ import annotations
import unittest
from myl.engine import Action, ActionType as A, TP, Zone as Z, GameError
from myl.engine import efectos as FX
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_dracula import colocar_dracula as D
from tests.test_cruce_titanes_dracula import montar, menu, hasta, marco
from tools import laboratorio_ia_estricto as E

PRIM="activada:alucard_destierra_tope_o_dos"
SEG="activada:alucard_juega_destierro_rival"

def refs(datos,flag=False):
    if type(datos) is int:
        if flag:yield datos
    elif isinstance(datos,dict):
        for k,v in datos.items():
            yield from refs(v,k in ("uid","carta","cartas","movidas","elegidas","objetivo","objetivos","candidatos"))
    elif isinstance(datos,(list,tuple)):
        for v in datos:yield from refs(v,flag)

class AuditoriaAlucardPan(unittest.TestCase):
    def cli(self,g,a):
        s,o,wire=menu(g,g.quien_decide())
        self.assertIn(a,wire)
        self.assertEqual(E._rpc(s,o,"elegir",id=wire[a]["id"])["tipo"],"aplicada")
        E._auto(g)

    def ofertas(self,g,f,clave,modo=None):
        ds=g._activadas_de(f)
        return [a for a in E._legales(g,g.quien_decide())
                if a.tipo is A.ACTIVAR_HABILIDAD and a.uid==f.uid
                and ds[a.objetivo or 0].get("clave")==clave
                and (modo is None or ds[a.objetivo or 0].get("opcion")==modo)]

    def test_alucard_cupo_pan_A_y_D_privacidad(self):
        for j in (0,1):
            for caso in ("cap0","cap1","cap0_D","sin_pan_15"):
                with self.subTest(j=j,caso=caso):
                    r=1-j
                    g=montar(j,oro=0,otro=6)
                    g.state.turno=8
                    g.primer_turno=False
                    g.state.tp=TP.VIGILIA_LIBRE
                    p,q=g.state.jugadores[j],g.state.jugadores[r]
                    f=U.carta(D,j,1010,Z.LINEA_DEFENSA)
                    f.turno_entrada_juego=1
                    if caso!="sin_pan_15":
                        U.carta(D,r,1212,Z.RESERVA_ORO)
                    for _ in range(25):U.carta(D,r,1149,Z.CASTILLO)
                    cuota=15 if caso in ("cap0","sin_pan_15") else 14
                    FX.botar(g,j,n=cuota,a="rival")
                    hasta(g)
                    self.assertEqual(q.botadas_desterradas_castillo_este_turno,cuota)
                    top=[U.carta(D,r,n,Z.CASTILLO) for n in (1050,1050,1152,1149,1156,1019)]
                    for x in reversed(top):
                        q.castillo.remove(x);q.castillo.appendleft(x)
                    self.assertEqual(list(q.castillo)[:6],top)
                    self.assertFalse({x.uid for x in top}&set(proyectar_asiento(g,j).por_uid))
                    self.assertFalse({x.uid for x in top}&set(proyectar_asiento(g,r).por_uid))
                    if caso=="cap0":
                        for _ in range(3):g.state.oro_de_prueba(j)
                        campo=U.carta(D,r,1050,Z.LINEA_DEFENSA)
                        dest=U.carta(D,r,1152,Z.DESTIERRO)
                        ds=g._activadas_de(f)
                        idx=next(i for i,d in enumerate(ds) if d.get("clave")==PRIM and d.get("opcion")=="tope_rival")
                        bad=Action.habilidad(f.uid,idx)
                        def snap():
                            return (E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events),
                                    g._criterio_secuencia_accion,tuple(sorted(f.habilidades_usadas.items())),
                                    len(p.reserva_oro),len(p.oro_pagado),
                                    len(q.reserva_oro),len(q.oro_pagado),
                                    tuple(x.uid for x in q.castillo),
                                    tuple(x.uid for x in q.destierro),
                                    q.botadas_desterradas_castillo_este_turno,
                                    len(g.en_curso),len(g.elecciones))
                        before=snap()
                        self.assertEqual(self.ofertas(g,f,PRIM,"tope_rival"),[])
                        self.assertNotIn(bad,menu(g,j)[2])
                        self.assertFalse(g.puede_activar_habilidad(f,PRIM,ds[idx],jugador=j)[0])
                        self.assertEqual(snap(),before)
                        with self.assertRaises((GameError,ValueError)):
                            g.aplicar(bad)
                        self.assertEqual(snap(),before)
                        aa=self.ofertas(g,f,PRIM,"dos_en_juego")
                        self.assertEqual(len(aa),1)
                        self.assertTrue(self.ofertas(g,f,SEG))
                        self.cli(g,aa[0]);hasta(g,preferidas=(campo.uid,))
                        self.assertIs(campo.zona,Z.DESTIERRO)
                        aa=self.ofertas(g,f,SEG)
                        self.assertEqual(len(aa),1)
                        coste=len(p.oro_pagado)
                        self.cli(g,aa[0]);hasta(g,preferidas=(dest.uid,))
                        self.assertTrue(dest.zona.en_juego)
                        self.assertEqual(dest.controller,j)
                        self.assertEqual(len(p.oro_pagado)-coste,1)
                        self.assertEqual(q.botadas_desterradas_castillo_este_turno,15)
                        self.assertTrue(all(x.zona is Z.CASTILLO for x in top))
                        continue
                    aa=self.ofertas(g,f,PRIM,"tope_rival")
                    self.assertEqual(len(aa),1)
                    i0=[len(g.eventos_publicos())]+[len(g.eventos_para(z)) for z in (0,1)]
                    saldo=q.botadas_desterradas_castillo_este_turno
                    pago=len(p.oro_pagado)
                    self.cli(g,aa[0])
                    self.assertIsInstance(marco(g),MarcoHabilidad)
                    self.assertEqual(marco(g).clave,PRIM)
                    self.assertFalse(marco(g).objetivos)
                    self.assertTrue(all(x.zona is Z.CASTILLO for x in top))
                    if caso=="cap0_D":
                        # Deliberate counterfactual inside a live D window:
                        # use the real writer to change only remaining quota.
                        FX.botar(g,j,n=1,a="rival")
                        self.assertEqual(q.botadas_desterradas_castillo_este_turno,15)
                    hasta(g)
                    n=1 if caso=="cap1" else 0 if caso=="cap0_D" else 5
                    moved={x.uid for x in top if x.zona is Z.DESTIERRO}
                    self.assertEqual(moved,{x.uid for x in top[:n]})
                    self.assertEqual(q.botadas_desterradas_castillo_este_turno-saldo,n+int(caso=="cap0_D"))
                    self.assertEqual(len(p.oro_pagado),pago)
                    self.assertFalse(self.ofertas(g,f,PRIM,"tope_rival"))
                    self.assertFalse(self.ofertas(g,f,PRIM,"dos_en_juego"))
                    hidden={x.uid for x in top if x.zona is Z.CASTILLO}
                    streams=[
                        g.eventos_publicos()[i0[0]:],
                        g.eventos_para(0)[i0[1]:],g.eventos_para(1)[i0[2]:]]
                    for stream in streams:
                        self.assertFalse(any(ev.get("tipo")=="desterrar_castillo_limite"
                                             and hidden&set(refs(ev)) for ev in stream))

if __name__=="__main__":
    unittest.main()