"""Portable original Cthulhu #3009/#3169 regressions; LAB only.
DAR Imperio April 2026 sec. 7.3 A/E, Objetivo/Hasta/Afectar.
Printed API 160/009,169. Public zone and CEM choices fixed before D.
Stable N=2 only: N changes during D and copied Cthulhu remain partial.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z, GameError
from myl.engine.vista_jugador import proyectar_asiento
from test_auditoria_onyria_objetivos_copia_v1 import (
    escena, put, acts, apply, route, frame, en_h, public, visible, purity,
    start, N, TT, E, S)

KEY="activada:cthulhu_destierra_y_baraja_por_aliado"

class TestAuditoriaOnyriaCthulhu(unittest.TestCase):
    def scenario(self,n,j,castle,cem,kind):
        r=1-j
        g=escena(j,oro=6,otro=5)
        f=put(j,n,Z.LINEA_DEFENSA,N)
        put(j,3018,Z.LINEA_DEFENSA,N)
        top={i:list(g.state.jugadores[i].castillo)[:2] for i in (j,r)}
        cs={i:[put(i,3123,Z.CEMENTERIO,N) for _ in range(5)] for i in (j,r)}
        selected=cs[cem][:2] if kind!="zero" else []
        spare=cs[cem][2:]
        sheut=put(r,4253,Z.MANO,TT) if kind=="cancel" else None
        mode="castillo_"+("propio" if castle==j else "rival")+"__cem_"+("propio" if cem==j else "rival")
        roots=g._activadas_de(f)
        actions=[a for a in acts(g,f.uid,A.ACTIVAR_HABILIDAD)
                 if roots[0 if a.objetivo is None else a.objetivo].get("clave")==KEY]
        self.assertEqual(len(actions),4)
        self.assertEqual({roots[0 if a.objetivo is None else a.objetivo]["opcion"] for a in actions},
            {"castillo_"+x+"__cem_"+y for x in ("propio","rival") for y in ("propio","rival")})
        self.assertTrue(visible(g,actions))
        a=next(a for a in actions if roots[0 if a.objetivo is None else a.objetivo]["opcion"]==mode)
        apply(g,a)
        def cem_pending():
            e=g.elecciones[0] if g.elecciones else None
            return bool(e and e.tipo.value=="cartas" and set(e.candidatos)=={c.uid for c in cs[cem]})
        route(g,stop=lambda:en_h(g,f,KEY) or cem_pending())
        self.assertTrue(cem_pending())
        self.assertEqual(g.elecciones[0].minimo,0)
        self.assertEqual(g.elecciones[0].maximo,4)
        self.assertTrue(all(x.zona is Z.CASTILLO for xs in top.values() for x in xs))
        for illegal in (tuple(c.uid for c in cs[cem]),(cs[1-cem][0].uid,)):
            prior=purity(g)
            with self.assertRaises((GameError,ValueError)):g.aplicar(Action.elegir_cartas(illegal))
            self.assertEqual(purity(g),prior)
        # Compact legal selector: add precisely the requested UIDs and
        # confirm when the accumulated set is complete. No fallback target.
        from test_auditoria_onyria_dhampir_eistibus_v1 import sel
        sel(g,selected,por_puente=False)
        route(g,stop=lambda:en_h(g,f,KEY))
        self.assertTrue(en_h(g,f,KEY))
        m=frame(g)
        self.assertEqual({x.get("uid") for x in m.objetivos if isinstance(x,dict)},
                         {c.uid for c in selected})
        self.assertTrue(all(public(g,c) for c in selected))
        ctx=S(g,g.quien_decide()).observar()["responde_a"]
        self.assertEqual(ctx["castillo_asiento"],castle)
        self.assertEqual(ctx["cementerio_asiento"],cem)
        for i in (0,1):
            view=proyectar_asiento(g,i)
            self.assertTrue(all(c.uid not in view.por_uid for xs in top.values() for c in xs))
        self.assertTrue(all(c.zona is Z.CEMENTERIO for xs in cs.values() for c in xs))
        self.assertTrue(all(c.zona is Z.CASTILLO for xs in top.values() for c in xs))
        if kind=="stale":
            g.state.mover(selected[0],Z.DESTIERRO,razon="fixture_cem_sale_D")
        if kind=="cancel":
            self.assertTrue(acts(g,sheut.uid,A.JUGAR_CARTA))
            start(g,sheut)
        route(g,prefs=tuple(c.uid for c in spare))
        self.assertTrue(all(c.zona is (Z.CASTILLO if kind=="cancel" else Z.DESTIERRO) for c in top[castle]))
        self.assertTrue(all(c.zona is Z.CASTILLO for c in top[1-castle]))
        for c in selected:
            expected=Z.CEMENTERIO if kind=="cancel" else Z.DESTIERRO if kind=="stale" and c is selected[0] else Z.CASTILLO
            self.assertIs(c.zona,expected)
        self.assertTrue(all(c.zona is Z.CEMENTERIO for c in cs[cem] if c not in selected))
        self.assertTrue(all(c.zona is Z.CEMENTERIO for c in cs[1-cem]))
        self.assertFalse(acts(g,f.uid,A.ACTIVAR_HABILIDAD))

    def test_cuatro_combinaciones_A_ambos_asientos_impresiones(self):
        for n in (3009,3169):
            for j in (0,1):
                for castle in (j,1-j):
                    for cem in (j,1-j):
                        with self.subTest(n=n,j=j,castle=castle,cem=cem):
                            self.scenario(n,j,castle,cem,"normal")

    def _edge(self,kind):
        for n in (3009,3169):
            for j in (0,1):
                with self.subTest(n=n,j=j,kind=kind):
                    self.scenario(n,j,1-j,1-j,kind)

    def test_hasta_cero_sin_seleccion_oculta(self):self._edge("zero")
    def test_cementerio_caduca_no_retarget(self):self._edge("stale")
    def test_cancelacion_y_cupo_consumido(self):self._edge("cancel")

    def _restriction_cross(self,n,j,origin,kind):
        from myl.engine import TP
        from test_auditoria_onyria_dhampir_eistibus_v1 import sel
        r=1-j
        rey=kind=="rey"
        # Play the actual opponent's Talismán and then advance its turn,
        # mirroring the successful native LAB fixture, not a fabricated aura.
        oro=0 if kind=="impagable" else 2 if kind in ("pagar","declinar") else 7
        g=escena(r if rey else j,oro=13 if rey else oro,otro=oro if rey else 4)
        if rey:
            card=put(r,4261,Z.MANO,TT)
            start(g,card);route(g)
            self.assertIs(card.zona,Z.DESTIERRO)
            g._avanzar_turno();route(g)
            g.state.tp=TP.VIGILIA_LIBRE;g.state.prioridad=j
            self.assertEqual(g.quien_decide(),j)
        elif kind=="rey_tardio":
            rey_oculto=put(r,4261,Z.MANO,TT)
        else:
            put(r,4127,Z.LINEA_APOYO,TT)
        f=put(j,n,Z.LINEA_DEFENSA,N);put(j,3007,Z.LINEA_DEFENSA,N)
        cem=j if origin=="propio" else r
        top={i:list(g.state.jugadores[i].castillo)[:2] for i in (j,r)}
        cs={i:[put(i,3123,Z.CEMENTERIO,N) for _ in range(5)] for i in (j,r)}
        initial_gold=list(g.state.jugadores[j].reserva_oro)
        paid0=len(g.state.jugadores[j].oro_pagado)
        roots=g._activadas_de(f)
        options=[a for a in acts(g,f.uid,A.ACTIVAR_HABILIDAD)
                 if roots[0 if a.objetivo is None else a.objetivo].get("clave")==KEY]
        by_mode={roots[0 if a.objetivo is None else a.objetivo]["opcion"]:a for a in options}
        self.assertEqual(set(by_mode),{"castillo_"+x+"__cem_"+y
                         for x in ("propio","rival") for y in ("propio","rival")})
        self.assertEqual(len(options),4)
        self.assertTrue(visible(g,options))
        apply(g,by_mode["castillo_rival__cem_"+origin])
        def pending():
            return bool(g.elecciones and g.elecciones[0].tipo.value=="cartas"
                        and "cthulhu_cem_" in g.elecciones[0].clave)
        route(g,stop=lambda:en_h(g,f,KEY) or pending())
        selected=[]
        if rey:
            self.assertFalse(pending(),"absolute veto on both Cemeteries")
        elif kind in ("pagar","declinar","impagable","rey_tardio"):
            self.assertTrue(pending(),"payable Espira escape is not absolute veto")
            e=g.elecciones[0]
            self.assertEqual(set(e.candidatos),{c.uid for c in cs[cem]})
            self.assertEqual(e.minimo,0)
            self.assertEqual(e.maximo,4)
            self.assertTrue(visible(g,acts(g,tipo=A.ELEGIR_CARTAS)))
            for forbidden in ((cs[1-cem][0].uid,),tuple(c.uid for c in cs[cem])):
                prior=purity(g)
                with self.assertRaises((GameError,ValueError)):
                    g.aplicar(Action.elegir_cartas(forbidden))
                self.assertEqual(purity(g),prior)
            selected=[] if kind=="declinar" else cs[cem][:2]
            sel(g,selected,por_puente=False)
        route(g,stop=lambda:en_h(g,f,KEY))
        self.assertTrue(en_h(g,f,KEY))
        m=frame(g)
        self.assertEqual({q.get("uid") for q in m.objetivos if "uid" in q},
                         {c.uid for c in selected})
        self.assertTrue(all(public(g,c) for c in selected))
        ctx=S(g,g.quien_decide()).observar()["responde_a"]
        self.assertEqual(ctx["castillo_asiento"],r)
        self.assertEqual(ctx["cementerio_asiento"],cem)
        self.assertTrue(all(c.zona is Z.CASTILLO for xs in top.values() for c in xs))
        self.assertTrue(all(c.zona is Z.CEMENTERIO for xs in cs.values() for c in xs))
        self.assertEqual(len(g.state.jugadores[j].oro_pagado),paid0,"no peaje before D")
        for i in (0,1):
            v=proyectar_asiento(g,i)
            self.assertTrue(all(c.uid not in v.por_uid for xs in top.values() for c in xs))
        if rey:
            prior=purity(g)
            with self.assertRaises((GameError,ValueError)):
                g.aplicar(Action.elegir_cartas((cs[cem][0].uid,)))
            self.assertEqual(purity(g),prior)
        if kind=="rey_tardio":
            # Contrafactual state: exercise the exact printed restriction
            # supplying the Destierro source after A, not a legal response.
            g.state.mover(rey_oculto,Z.DESTIERRO,razon="fixture_rey_aparece_D")
            self.assertIs(rey_oculto.zona,Z.DESTIERRO)
        route(g,prefs=tuple(c.uid for c in cs[cem][2:]))
        self.assertTrue(all(c.zona is Z.DESTIERRO for c in top[r]))
        self.assertTrue(all(c.zona is Z.CASTILLO for c in top[j]))
        moved=selected if kind=="pagar" else []
        for c in cs[cem]:
            self.assertIs(c.zona,Z.CASTILLO if c in moved else Z.CEMENTERIO)
        self.assertTrue(all(c.zona is Z.CEMENTERIO for c in cs[1-cem]))
        self.assertEqual(len(g.state.jugadores[j].oro_pagado)-paid0,2 if kind=="pagar" else 0)
        self.assertEqual(sum(c.zona is Z.ORO_PAGADO for c in initial_gold),2 if kind=="pagar" else 0)
        self.assertFalse(acts(g,f.uid,A.ACTIVAR_HABILIDAD))

    def test_rey_veto_ambos_cementerios_con_destierro_independiente(self):
        for n in (3009,3169):
            for j in (0,1):
                for origin in ("propio","rival"):
                    with self.subTest(n=n,j=j,origin=origin):
                        self._restriction_cross(n,j,origin,"rey")

    def test_espira_peaje_pagable_declina_e_impagable(self):
        for n in (3009,3169):
            for j in (0,1):
                for kind in ("pagar","declinar","impagable"):
                    with self.subTest(n=n,j=j,kind=kind):
                        self._restriction_cross(n,j,"rival",kind)
    def test_rey_aparece_d_revalida_sin_redireccion(self):
        for n in (3009,3169):
            for j in (0,1):
                for origin in ("propio","rival"):
                    with self.subTest(n=n,j=j,origin=origin):
                        self._restriction_cross(n,j,origin,"rey_tardio")