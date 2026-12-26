"""Permanent native regressions for exact Onyria impressions, mixed editions.

Source: official Imperio FAQ,
https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/
(Avaricia + Don de Amma; second Oro entering by effect counts), DAR A/B/D/E,
and exact local printed text/DSL of ONY 3345,3349,3364,3379,3272.
Prior directed probes AMMA3/AMMAAV, DOR-A, NEF-A2, GEN-E; not gold snapshots.
Printed Ally converted by Huevos: only conversion/no-Buscar asserted, not
ordinal or trigger interpretation (CP-087 remains separate).
All arrangements before a declaration are fixtures. Copy invalidation in D
is an explicit fixture of temporal identity, not a claim about a legal play.
No LOTE_HOME, Job, qa_matriz, or external artifact dependency.
"""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, Zone as Z, TP, CardType
from myl.engine import efectos as EF
from myl.engine.marcos import MarcoHabilidad
from myl.engine.vista_jugador import proyectar_asiento
from tools.sesion_agente_estricto import SesionEstricta as S
from tests.plantilla_titanes import colocar_titanes as TT
from plantilla_onyria import colocar_onyria as N
from plantilla_dracula import colocar_dracula as D
from test_auditoria_libertadores_contratos import (
    escena, poner, auto, route, acciones, empieza, resp, invalida,
)


def n(j, numero, zona):
    return poner(j, numero, zona, N)


def act(g, action):
    assert action in g.acciones_legales(g.quien_decide()), action
    g.aplicar(action)
    auto(g)


def top(g, j, cartas):
    deck = g.state.jugadores[j].castillo
    for c in cartas:
        deck.remove(c)
    for c in reversed(cartas):
        deck.appendleft(c)


def count_oro(g, j):
    return g.state.contar_historial(j, "este", "entrada", tipos=("oro",))


def first_oro(g, j, c):
    g.state.tp = TP.PONER_ORO
    g.state.prioridad = j
    g.state.ventana_oro_abierta = True
    aa = acciones(g, c, A.PONER_ORO)
    assert aa, "No ofrece primer Oro ordinario"
    act(g, aa[0])
    route(g, cap=85)


def activate(g, j, c, prefer_cost=None):
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.prioridad = j
    aa = [a for a in acciones(g, c, A.ACTIVAR_HABILIDAD)
          if a.objetivo in (0, None)]
    assert aa, ("No ofrece activada", g.db.get(c.def_id).numero)
    a = next((a for a in aa if prefer_cost is not None and prefer_cost.uid in a.uids), aa[0])
    act(g, a)


def dh(g, c, r):
    m = resp(g)
    return (isinstance(m, MarcoHabilidad) and m.fuente == c.uid
            and g.quien_decide() == r and not m.en_e)


def slot(g, key):
    return bool(g.elecciones and g.elecciones[0].tipo.value == "cartas"
                and key in g.elecciones[0].clave)


class TestAuditoriaOnyriaEventos(unittest.TestCase):

    def _amma_caliz(self, j, origin):
        # AMMA3: primer Oro normal, segundo/tercero por Caliz DR1019.
        # Historial y disparador son distintos: los dos deben ser correctos.
        r = 1-j
        g = escena(r, oro=0, otro=0)
        amma = n(j, 3379, origin)
        g.registrar_habilidades_de(amma)
        for _ in range(5):
            n(j, 3306, Z.RESERVA_ORO)
        cal1 = poner(r, 1019, Z.RESERVA_ORO, D)
        cal2 = poner(r, 1019, Z.RESERVA_ORO, D)
        n(r, 3345, Z.RESERVA_ORO)
        one, two, three = [n(r, 3306, Z.MANO) for _ in range(3)]
        self.assertEqual(count_oro(g, r), 0)
        first_oro(g, r, one)
        self.assertEqual(count_oro(g, r), 1)
        self.assertIs(amma.zona, origin)
        activate(g, r, cal1, one)
        route(g, prefs=(two.uid,), cap=80)
        self.assertEqual(count_oro(g, r), 2)
        self.assertIs(g.state.tipo_efectivo(two), CardType.ORO)
        self.assertIn(two.zona, (Z.RESERVA_ORO, Z.ORO_PAGADO))
        self.assertIs(amma.zona, Z.ORO_PAGADO)
        late = n(j, 3379, origin)
        g.registrar_habilidades_de(late)
        activate(g, r, cal2, two)
        route(g, prefs=(three.uid,), cap=85)
        self.assertEqual(count_oro(g, r), 3)
        self.assertIs(three.zona, Z.RESERVA_ORO)
        self.assertIs(late.zona, origin)
        self.assertIs(amma.zona, Z.ORO_PAGADO)

    def test_amma_caliz_desde_mano_ordinal_y_tercero_negativo(self):
        for j in (0, 1):
            with self.subTest(j=j):
                self._amma_caliz(j, Z.MANO)

    def test_amma_caliz_desde_cementerio_ordinal_y_tercero_negativo(self):
        for j in (0, 1):
            with self.subTest(j=j):
                self._amma_caliz(j, Z.CEMENTERIO)

    def test_amma_avaricia_real_lote_simultaneo_faq(self):
        # FAQ: primer Oro ordinario + dos Oros que entran simultaneamente
        # por Avaricia #4304, uno de los dos es el segundo del turno.
        for j in (0, 1):
            for origin in (Z.MANO, Z.CEMENTERIO):
                with self.subTest(j=j, origen=origin):
                    r = 1-j
                    g = escena(r, oro=8, otro=0)
                    amma = n(j, 3379, origin)
                    g.registrar_habilidades_de(amma)
                    av = poner(r, 4304, Z.MANO, TT)
                    first = n(r, 3306, Z.MANO)
                    targets = [n(r, 3306, Z.CASTILLO) for _ in range(3)]
                    top(g, r, targets)
                    self.assertEqual(count_oro(g, r), 0)
                    first_oro(g, r, first)
                    self.assertEqual(count_oro(g, r), 1)
                    self.assertIs(amma.zona, origin)
                    g.state.tp = TP.VIGILIA_LIBRE
                    g.state.prioridad = r
                    empieza(g, av)
                    route(g, prefs=tuple(t.uid for t in targets), cap=100)
                    self.assertEqual(count_oro(g, r), 3)
                    self.assertEqual(sum(t.zona is Z.ORO_PAGADO for t in targets), 2)
                    self.assertEqual(sum(t.zona is Z.MANO for t in targets), 1)
                    self.assertIs(amma.zona, Z.ORO_PAGADO)

    def _huevos(self, j, origin, top_num):
        r = 1-j
        g = escena(r, oro=0, otro=0)
        amma = n(j, 3379, origin)
        g.registrar_habilidades_de(amma)
        for _ in range(5):
            n(j, 3306, Z.RESERVA_ORO)
        poner(r, 1019, Z.RESERVA_ORO, D)
        cal2 = poner(r, 1019, Z.RESERVA_ORO, D)
        huevo = n(r, 3345, Z.RESERVA_ORO)
        first, second, third = [n(r, 3306, Z.MANO) for _ in range(3)]
        card = n(r, top_num, Z.CASTILLO)
        top(g, r, [card])
        self.assertEqual(count_oro(g, r), 0)
        first_oro(g, r, first)
        self.assertEqual(count_oro(g, r), 1)
        self.assertIs(amma.zona, origin)
        start = len(g.log.events)
        activate(g, r, huevo, first)
        route(g, prefs=(card.uid,), cap=85)
        self.assertIn(card.zona, (Z.RESERVA_ORO, Z.ORO_PAGADO))
        self.assertIs(g.state.tipo_efectivo(card), CardType.ORO)
        self.assertEqual(card.controller, r)
        # Printed Huevos refers to the top card, not Buscar; no search event.
        self.assertFalse(any(e.tipo == "buscar_dispara" and e.jugador == r
                             for e in g.log.events[start:]))
        self.assertIs(second.zona, Z.MANO)
        return g, amma, card, cal2, second, third

    def test_amma_huevos_oro_impreso_ordinal_sin_buscar(self):
        for j in (0, 1):
            for origin in (Z.MANO, Z.CEMENTERIO):
                with self.subTest(j=j, origen=origin):
                    g, amma, card, cal2, second, third = self._huevos(j, origin, 3306)
                    r = 1-j
                    self.assertEqual(count_oro(g, r), 2)
                    self.assertIs(amma.zona, Z.ORO_PAGADO)
                    late = n(j, 3379, origin)
                    g.registrar_habilidades_de(late)
                    activate(g, r, cal2, second)
                    route(g, prefs=(third.uid,), cap=85)
                    self.assertIs(third.zona, Z.RESERVA_ORO)
                    self.assertEqual(count_oro(g, r), 3)
                    self.assertIs(late.zona, origin)
                    self.assertIs(amma.zona, Z.ORO_PAGADO)

    def test_huevos_aliado_convertido_sin_buscar_no_adjudica_amma(self):
        # CP-087: no afirmar el ordinal del Aliado impreso convertido.
        for j in (0, 1):
            for origin in (Z.MANO, Z.CEMENTERIO):
                with self.subTest(j=j, origen=origin):
                    g, _, card, _, _, _ = self._huevos(j, origin, 3055)
                    self.assertIs(g.db.get(card.def_id).tipo, CardType.ALIADO)
                    self.assertIs(g.state.tipo_efectivo(card), CardType.ORO)
                    self.assertTrue(bool(card.conversion))

    def _dorotea(self, j, salida, stale):
        r = 1-j
        g = escena(j, oro=5, otro=5)
        dor = n(j, 3364, Z.LINEA_DEFENSA if salida else Z.MANO)
        x = n(j, 3055, Z.CEMENTERIO)
        y = n(r, 3055, Z.CEMENTERIO)
        z = n(r, 3041, Z.CEMENTERIO)
        alt = n(j, 3041, Z.CEMENTERIO)
        if salida:
            # Explicit departure fixture to test the genuine native observer.
            EF.desterrar(g, j, carta=dor.uid, a="propio")
        else:
            empieza(g, dor)
        evt = "salida" if salida else "etb"
        kb = "dorotea_3364_"+evt+"_barajar"
        kd = "dorotea_3364_"+evt+"_desterrar"
        stop = lambda gg: dh(gg, dor, r)
        route(g, before=lambda gg: slot(gg, kb) or stop(gg), cap=65)
        self.assertTrue(slot(g, kb))
        self.assertFalse(g.elecciones[0].privada)
        route(g, prefs=(x.uid,), before=lambda gg: slot(gg, kd) or stop(gg), cap=65)
        self.assertTrue(slot(g, kd))
        self.assertEqual(g.elecciones[0].maximo, 2)
        self.assertNotIn(x.uid, g.elecciones[0].candidatos)
        route(g, prefs=(y.uid,z.uid), before=stop, cap=65)
        self.assertTrue(stop(g))
        self.assertEqual({o.get("uid") for o in resp(g).objetivos}, {x.uid,y.uid,z.uid})
        self.assertEqual(len(g.state.jugadores[j].mano), 0)
        if stale:
            identity = y.identidad_copia
            g.state.mover(y,Z.DESTIERRO,razon="fixture_dorotea_sale")
            g.state.mover(y,Z.CEMENTERIO,razon="fixture_dorotea_recopia")
            self.assertNotEqual(y.identidad_copia, identity)
        route(g, prefs=(x.uid,z.uid,alt.uid), cap=80)
        self.assertIs(x.zona,Z.CASTILLO)
        self.assertIs(y.zona,Z.CEMENTERIO if stale else Z.DESTIERRO)
        self.assertIs(z.zona,Z.DESTIERRO)
        self.assertIs(alt.zona,Z.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[j].mano),2)

    def test_dorotea_etb_reparto_compartido_y_robo(self):
        for j in (0,1):
            for stale in (False,True):
                with self.subTest(j=j,stale=stale):
                    self._dorotea(j,False,stale)

    def test_dorotea_salida_reparto_compartido_y_robo(self):
        for j in (0,1):
            for stale in (False,True):
                with self.subTest(j=j,stale=stale):
                    self._dorotea(j,True,stale)

    def _nef(self,j,kind):
        r=1-j
        g=escena(j,oro=5,otro=5)
        source=n(j,3349,Z.LINEA_DEFENSA)
        a=n(j if kind=="mesa" else r,3055,Z.LINEA_DEFENSA)
        alt=n(r,3041,Z.LINEA_DEFENSA)
        prot=n(r,3372,Z.LINEA_DEFENSA)
        cards=[] if kind=="mesa" else [n(p,3055,Z.CEMENTERIO) for p in (j,r,j,r)]
        secret_j=n(j,3041,Z.MANO)
        secret_r=n(r,3041,Z.MANO)
        cancel=poner(r,4253,Z.MANO,TT)
        mode="destruir" if kind in ("mesa","protegido_parcial") else "barajar"
        aa=acciones(g,source,A.ACTIVAR_HABILIDAD)
        defs=g._activadas_de(source)
        named={defs[0 if x.objetivo is None else x.objetivo].get("opcion"):x for x in aa}
        self.assertEqual(set(named),{"barajar","destruir"})
        ses=S(g,j);v=ses.observar();decision=ses._decision()
        for key,x in named.items():
            self.assertTrue(any(decision.opciones.get(q["id"])==x and q.get("modo")=="nefertiti_"+key
                                for q in v.get("opciones",[])))
        self.assertNotIn(secret_r.uid,proyectar_asiento(g,j).por_uid)
        self.assertNotIn(secret_j.uid,proyectar_asiento(g,r).por_uid)
        act(g,named[mode])
        e=g.elecciones[0]
        self.assertFalse(e.privada)
        self.assertNotIn(secret_r.uid,e.candidatos)
        self.assertNotIn(secret_j.uid,e.candidatos)
        prefs=(tuple(x.uid for x in cards[:3]) if kind=="solo_cem"
               else ((prot.uid if kind=="protegido_parcial" else a.uid),)
                    +tuple(x.uid for x in cards[:3]))
        stop=lambda gg:dh(gg,source,r)
        route(g,prefs=prefs,modes=(mode,),before=stop,cap=65)
        self.assertTrue(stop(g))
        self.assertEqual({q.get("uid") for q in resp(g).objetivos if isinstance(q,dict)},set(prefs))
        self.assertNotIn(secret_j.uid,proyectar_asiento(g,r).por_uid)
        self.assertNotIn(secret_r.uid,proyectar_asiento(g,j).por_uid)
        if kind=="caduca_cem":
            old=cards[0].identidad_copia
            g.state.mover(cards[0],Z.DESTIERRO,razon="fixture_nefertiti_sale")
            g.state.mover(cards[0],Z.CEMENTERIO,razon="fixture_nefertiti_recopia")
            self.assertNotEqual(old,cards[0].identidad_copia)
        if kind=="cancelada":
            self.assertTrue(acciones(g,cancel,A.JUGAR_CARTA))
            empieza(g,cancel)
        postprefs=(alt.uid,)+(tuple(x.uid for x in cards[1:]) if kind=="caduca_cem" else prefs)
        route(g,prefs=postprefs,modes=("cancelar",mode,"0" if kind=="solo_cem" else "1"),cap=80)
        self.assertEqual(a.zona in (Z.CEMENTERIO,Z.CASTILLO),kind in ("mesa","caduca_cem"))
        self.assertTrue(alt.zona.en_juego)
        self.assertTrue(prot.zona.en_juego)
        self.assertEqual(sum(x.zona is Z.CASTILLO for x in cards[:3]),
                         {"solo_cem":3,"mesa":0,"caduca_cem":2,"cancelada":0,"protegido_parcial":3}[kind])
        if cards:
            self.assertIs(cards[-1].zona,Z.CEMENTERIO)
        if kind=="mesa":
            self.assertIs(a.zona,Z.CEMENTERIO)
        self.assertIs(secret_j.zona,Z.MANO)
        self.assertIs(secret_r.zona,Z.MANO)

    def test_nefertiti_modos_publicos_solo_mesa_o_solo_cementerios(self):
        for j in (0,1):
            for kind in ("mesa","solo_cem"):
                with self.subTest(j=j,kind=kind):
                    self._nef(j,kind)

    def test_nefertiti_caduca_objetivo_cementerio_sin_reemplazo(self):
        for j in (0,1):
            with self.subTest(j=j):
                self._nef(j,"caduca_cem")

    def test_nefertiti_protegido_parcial_y_cancelada(self):
        # DAR "en medida de lo posible": indestructible is not prohibited
        # as raw target when independent CEM movement still resolves.
        for j in (0,1):
            for kind in ("protegido_parcial","cancelada"):
                with self.subTest(j=j,kind=kind):
                    self._nef(j,kind)

    def test_odiseo_excluye_otras_copias_del_mismo_nombre(self):
        # GEN-E first failed on both seats: "que no sean Odiseo" is printed.
        # Same-name copy must not satisfy the requirement; no distinct HERO
        # names rule is invented.
        for j in (0,1):
            for copies_first in (False,True):
                with self.subTest(j=j,copias_primero=copies_first):
                    g=escena(j)
                    source=n(j,3272,Z.MANO)
                    copy=n(j,3272,Z.CASTILLO)
                    a=n(j,3059,Z.CASTILLO)
                    b=n(j,3139,Z.CASTILLO)
                    gold=n(j,3320,Z.CASTILLO)
                    top(g,j,[copy,a,gold,b] if copies_first else [gold,a,b,copy])
                    empieza(g,source)
                    route(g,cap=80)
                    self.assertIs(source.zona,Z.LINEA_DEFENSA)
                    self.assertIs(a.zona,Z.MANO)
                    self.assertIs(b.zona,Z.MANO)
                    self.assertIs(copy.zona,Z.CASTILLO)
                    self.assertIs(gold.zona,Z.CASTILLO)

if __name__ == "__main__":
    unittest.main()
