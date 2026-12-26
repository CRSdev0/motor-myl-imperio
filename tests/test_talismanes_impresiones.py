"""Acabar y Transformación: impresiones reales en el catálogo mixto.

DAR Imperio: información privada y acciones que afectan al jugador.
FAQ Aclaraciones Imperio: Transformación modo jugador y Chakram/Lady Mina.
"""
from __future__ import annotations
import unittest

from myl.engine.cards import conversion_de
from myl.engine import Action, ActionType as A, Zone as Z, CardType
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from tests.plantilla_titanes import colocar_titanes as TT
import test_meta_siete_reparaciones as U

TRANS={280:V,4001:TT,4027:TT,4302:TT}
ACABAR={1224:D,277:V,293:V,4031:TT}

class RegresionesTalismanesImpresiones(unittest.TestCase):
    @staticmethod
    def jugar(c, exhumar=False):
        U.aplicar(next(a for a in U.por(c.uid,A.JUGAR_CARTA)
                       if not a.sin_coste and a.via_exhumar==exhumar))

    def acabar(self,n,origen,anular,actor):
        g=U.setup(actor)
        j,k=actor,1-actor
        U.oro(j,8); U.oro(k,8)
        c=U.carta(ACABAR[n],j,n,origen)
        m=U.carta(D,k,1166,Z.MANO) if anular else None
        obj=U.carta(V,k,25,Z.RESERVA_ORO)
        r=U.carta(L,j,2018,Z.CASTILLO)
        o1=U.carta(V,j,25,Z.CASTILLO)
        o2=U.carta(V,j,65,Z.CASTILLO)
        p=g.state.jugadores[j]
        for a in (o2,o1,r):
            p.castillo.remove(a);p.castillo.appendleft(a)
        ini=len(g.log.events)
        cant_oro=len(p.reserva_oro)
        virtual=p.oro_virtual
        size=len(p.castillo)
        self.jugar(c, origen is Z.CEMENTERIO)
        if m is not None:
            self.assertTrue(U.sim(hasta=lambda:bool(U.por(m.uid,A.JUGAR_CARTA))))
            self.jugar(m)
        U.sim((obj.uid,o1.uid,o2.uid))
        ev=U.events("robar",inicio=ini)
        self.assertEqual(cant_oro-len(p.reserva_oro),1)
        if anular:
            self.assertEqual(p.oro_virtual-virtual,1)
            self.assertEqual(size-len(p.castillo),1)
            self.assertEqual([(e["jugador"],e["n"]) for e in ev],[(j,1)])
            self.assertIs(r.zona,Z.MANO)
            self.assertIs(o1.zona,Z.CASTILLO)
            self.assertIs(o2.zona,Z.CASTILLO)
            self.assertIsNone(conversion_de(obj))
        else:
            self.assertEqual(p.oro_virtual,virtual)
            self.assertEqual(size-len(p.castillo),2)
            self.assertEqual(ev,[])
            self.assertIs(r.zona,Z.CASTILLO)
            self.assertIs(o1.zona,Z.MANO)
            self.assertIs(o2.zona,Z.MANO)
            self.assertIsNotNone(conversion_de(obj))

    def test_acabar_al_ser_anulada_ambas_zonas_y_cuatro_impresiones(self):
        for n in ACABAR:
            for origen in (Z.MANO,Z.CEMENTERIO):
                with self.subTest(n=n,origen=origen):
                    self.acabar(n,origen,True,int(origen is Z.CEMENTERIO))

    def test_acabar_conservar_rama_normal_sin_cobrar_bono(self):
        for n in ACABAR:
            with self.subTest(n=n):
                self.acabar(n,Z.CEMENTERIO,False,0)

    def enfrentar(self,n,fuente,modo,actor):
        g=U.setup(actor)
        j,k=actor,1-actor
        t=U.carta(TRANS[n],k,n,Z.MANO)
        coste=g.db.get(t.def_id).coste_oro
        U.oro(j,8)
        if modo!="sin_oro": U.oro(k,coste)
        aj=U.carta(L,k,2018,Z.MANO)
        bj=U.carta(L,k,2019,Z.MANO)
        premio=U.carta(L,k,2018,Z.CASTILLO)
        if fuente.startswith("jeremiel"):
            jer=int(fuente.split(":")[1])
            c=U.carta(D,j,jer,Z.MANO)
        else:
            c=U.carta(L,j,2248,Z.MANO)
            port=U.carta(L,j,2019,Z.LINEA_DEFENSA)
            if "publica" in fuente:
                U.carta(D,j,1007,Z.LINEA_DEFENSA)
                self.assertTrue(g.mano_publica_de(k))
            if "terminal" in fuente:
                U.carta(V,k,262,Z.RESERVA_ORO)
                self.assertIsNotNone(g.prohibicion_mirar(j,k,"mano"))
            U.aplicar(next(a for a in U.por(c.uid,A.JUGAR_CARTA)
                           if a.objetivo==port.uid and not a.sin_coste))
            U.sim()
        ini=len(g.log.events)
        p=g.state.jugadores[k]
        antes=len(p.reserva_oro)
        cast=tuple(len(g.state.jugadores[i].castillo) for i in (j,k))
        if fuente.startswith("jeremiel"):
            self.jugar(c)
        else:
            U.aplicar(U.por(c.uid,A.ACTIVAR_HABILIDAD)[0])
        ofrece=U.sim((aj.uid,bj.uid),hasta=lambda:bool(U.por(t.uid,A.JUGAR_CARTA)))
        posible="privada_terminal" not in fuente and modo!="sin_oro"
        self.assertEqual(ofrece,posible,fuente)
        usa=modo=="usar" and posible
        if usa:
            self.jugar(t)
            # La elección se aplica al drenar, sin saltarse su búsqueda propia.
        U.sim((aj.uid,bj.uid,premio.uid),("jugador",))
        ev=U.events("accion_prevenida",inicio=ini)
        self.assertEqual(len([e for e in ev if e.get("jugador")==k and
                              e.get("evento")=="afectar_jugador" and
                              e.get("paso") in ("poner_en_juego","prohibir_jugar_de_mano_rival")]),
                         int(usa))
        self.assertEqual(antes-len(p.reserva_oro),coste if usa else 0)
        if fuente.startswith("jeremiel"):
            self.assertIs(c.zona,Z.LINEA_DEFENSA)
            for a in (aj,bj):
                self.assertIs(a.zona,Z.MANO if usa else Z.LINEA_APOYO)
                if not usa:
                    self.assertEqual(a.controller,j)
                    self.assertEqual(a.owner,k)
                    self.assertIs(g.state.tipo_efectivo(a),CardType.TOTEM)
            self.assertEqual(cast[0]-len(g.state.jugadores[j].castillo),0)
        else:
            self.assertEqual(cast[0]-len(g.state.jugadores[j].castillo),1)
            self.assertEqual(g.jugada_prohibida_por_nombre(k,aj)[0],
                             not usa and "privada_terminal" not in fuente)
            self.assertIs(aj.zona,Z.MANO)
        self.assertEqual(cast[1]-len(g.state.jugadores[k].castillo),int(usa))
        self.assertIs(premio.zona,Z.MANO if usa else Z.CASTILLO)

    def test_transformacion_jeremiel_impresiones_y_control(self):
        for n in TRANS:
            for j in (0,1):
                with self.subTest(n=n,j=j):
                    self.enfrentar(n,"jeremiel:1004" if j==0 else "jeremiel:1023","usar",j)
        for modo in ("declina","sin_oro"):
            with self.subTest(modo=modo):
                self.enfrentar(280,"jeremiel:1004",modo,1)

    def test_transformacion_chakram_impresiones_mano_privada_y_publica(self):
        for n in TRANS:
            for j,fuente in enumerate(("chakram:privada","chakram:publica_terminal")):
                with self.subTest(n=n,fuente=fuente):
                    self.enfrentar(n,fuente,"usar",j)
        for fuente,modo in (("chakram:privada","declina"),
                             ("chakram:publica","sin_oro"),
                             ("chakram:privada_terminal","declina")):
            with self.subTest(fuente=fuente,modo=modo):
                self.enfrentar(280,fuente,modo,0)

if __name__=="__main__":
    unittest.main()