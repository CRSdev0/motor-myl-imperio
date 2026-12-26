"""Lote 85 de la edicion Dracula: #1215 LORD RUTHVEN.

Clausulas:
1. Exhumar (palabra clave impresa).
2. Al entrar en juego o al hacer dano de combate, puedes poner un Oro de tu
   Mano en tu Oro Pagado.
3. Una vez por turno, busca hasta dos cartas de distinto tipo en cada Castillo
   y ponlas en el Cementerio y/o Destierro de su dueno.

La búsqueda y la asignación de destinos son dos decisiones independientes.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action,
    PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    def_de_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine.keywords import keywords_de  # noqa: E402

P0, P1 = 0, 1
RUTHVEN = 1215
ORO = 1019          # Caliz de Sangre (tipo Oro)
ALIADO = 1050       # Aliado de coste 1 (fixture inerte)


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def con_ruthven(seed):
    g = partida_dracula(seed)
    r = colocar_dracula(g, P0, RUTHVEN, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(r)
    return g, r


def tipos(g, jugador, zona):
    return [g.db.get(c.def_id).tipo.value for c in g.state.jugadores[jugador].zona(zona)]


class LordRuthven1215(PlantillaDracula):
    def test_c1215_entrada_del_catalogo(self):
        e = self.assert_entrada(RUTHVEN, completo_carta=True)
        self.assertIn("Exhumar", keywords_de(def_de_dracula(RUTHVEN).habilidad))
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "dano_combate"])
        for rama in e["programa"]:
            self.assertTrue(rama["opcional"])
            self.assertEqual(rama["condiciones"], [{
                "tipo": "carta_en_zona", "zona": "mano", "de": "oro",
                "n": 1, "jugador": "propio"}, {"tipo": "poner_oro_autorizado_propio"}])
            (paso,) = rama["pasos"]
            self.assertEqual(paso["v"], "poner_en_oro_pagado")
            self.assertEqual(paso["params"]["desde"], "mano")
            self.assertEqual(paso["params"]["filtro"], "oro")
            self.assertEqual(paso["params"]["n"], 1)
            self.assertNotIn("hasta", paso["params"])
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(len(act["programa"]), 2)
        for lado,paso in zip(("propio","rival"),act["programa"]):
            self.assertEqual(paso["v"], "buscar")
            self.assertEqual(paso["params"], {
                "n": 2,"hasta": True,"castillo":lado,"origen":"castillo",
                "destino":"cementerio","filtro":"distinto_tipo_entre_ellas",
                "reparto_castillo":{"n_primero":2,"segundo":"destierro","flexible":True},
            })


        # La restricción de Escarapela (LTD #2014, errata julio 2026)
        # opera en la próxima vigilia propia. No reemplaza el texto de
        # Ruthven: ambas disparadas siguen disponibles sin esa prohibición,
        # y la activada de búsqueda permanece independiente.
        from myl.engine import ActionType as A, TP
        from plantilla_libertadores import colocar_libertadores as L
        from test_auditoria_libertadores_contratos import (
            escena, poner as montar, route, empieza,
        )
        for j in (0,1):
            for restricted in (False,True):
                for evento in ("etb","dano_combate"):
                    with self.subTest(j=j,restricted=restricted,evento=evento):
                        r=1-j;g=escena(r,oro=0,otro=0)
                        from plantilla_titanes import colocar_titanes
                        # Ficha real sin habilidad: no pasar Oros sintéticos
                        # def_id=-1 a filtros de otras acciones del menú.
                        for seat in (j,r):
                            for _ in range(12):
                                montar(seat,4286,Zone.RESERVA_ORO,colocar_titanes)
                        esc=montar(j,2014,Zone.MANO,L)
                        gold=montar(j,ORO,Zone.MANO,colocar_dracula)
                        g.state.tp=TP.INICIO_DE_VIGILIA
                        g.auto_avanzar()
                        self.assertTrue(g.elecciones)
                        self.assertEqual(g.elecciones[0].parametro,"declaracion_disparadores")
                        opts=[a for a in g.acciones_legales(g.quien_decide()) if a.tipo is A.ELEGIR_CARTAS]
                        self.assertTrue(any(a.uids for a in opts))
                        self.assertTrue(any(not a.uids for a in opts))
                        g.aplicar(max(opts,key=lambda a:len(a.uids)) if restricted else min(opts,key=lambda a:len(a.uids)))
                        route(g,modes=("robar",),cap=100)
                        self.assertEqual(esc.zona is Zone.RESERVA_ORO,restricted)
                        self.assertFalse(g.prohibe_poner_oro(j))
                        g._concluir_efectos_de_turno()
                        g._avanzar_turno();g.auto_avanzar()
                        route(g,cap=100)
                        self.assertEqual(g.state.turno_de,j)
                        self.assertEqual(g.prohibe_poner_oro(j),restricted)
                        # Frontera real arriba; aislamos la ventana de la prueba.
                        g.state.tp=TP.VIGILIA_LIBRE
                        src=montar(j,RUTHVEN,Zone.MANO if evento=="etb" else Zone.LINEA_DEFENSA,colocar_dracula)
                        if evento=="etb":
                            empieza(g,src)
                            route(g,before=lambda gg:bool(gg.elecciones and gg.elecciones[0].parametro=="declaracion_disparadores"),cap=100)
                        else:
                            # Fixture de evento C de daño, no combate completo.
                            g.disparar_evento_lote("dano_combate",[src])
                        offered=bool(g.elecciones and g.elecciones[0].parametro=="declaracion_disparadores")
                        self.assertEqual(offered,not restricted)
                        route(g,prefs=(gold.uid,),cap=100)
                        self.assertTrue(src.zona.en_juego)
                        self.assertIs(gold.zona,Zone.MANO if restricted else Zone.ORO_PAGADO)
                        self.assertTrue(activaciones_dracula(g,src,jugador=j))

    @staticmethod
    def resolver_busquedas(g,encontradas,cementerio):
        lado=-1
        for _ in range(16):
            if not g.elecciones:
                return
            p=g.elecciones[0]
            if p.tipo.value=="respuesta":
                g.aplicar(Action.no_responder())
            elif p.clave.startswith("buscar:"):
                lado+=1
                g.aplicar(Action.elegir_cartas(encontradas[lado]))
            elif p.clave.startswith("buscar_reparto:"):
                g.aplicar(Action.elegir_cartas(cementerio[lado]))
            else:
                raise AssertionError((p.tipo,p.clave))
        raise AssertionError("Ruthven no cerró la continuación")

    def test_c1215_etb_pone_un_oro_de_la_mano_en_el_oro_pagado(self):
        g, ruthven = con_ruthven(1215001)
        oro = poner(g, P0, ORO, Zone.MANO)
        g._registrar_y_disparar_etb(ruthven)
        responder_dracula(g)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].oro_pagado],
                         [oro.uid])

    def test_c1215_etb_sin_oro_en_la_mano_no_se_ofrece(self):
        g, ruthven = con_ruthven(1215002)
        poner(g, P0, ALIADO, Zone.MANO)
        g._registrar_y_disparar_etb(ruthven)
        self.assertEqual(g.elecciones, [])
        self.assertEqual(g.state.jugadores[P0].oro_pagado, [])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1215_dano_de_combate_pone_un_oro(self):
        g, ruthven = con_ruthven(1215003)
        oro = poner(g, P0, ORO, Zone.MANO)
        g.disparar_evento_lote("dano_combate", [ruthven])
        responder_dracula(g)
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c1215_busca_dos_de_distinto_tipo_en_cada_castillo(self):
        g, ruthven = con_ruthven(1215004)
        a0 = poner(g, P0, ALIADO, Zone.CASTILLO)
        o0 = poner(g, P0, ORO, Zone.CASTILLO)
        relleno_dracula(g, P0, Zone.CASTILLO, 1)
        a1 = poner(g, P1, ALIADO, Zone.CASTILLO)
        o1 = poner(g, P1, ORO, Zone.CASTILLO)
        relleno_dracula(g, P1, Zone.CASTILLO, 1)
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        self.resolver_busquedas(g,[(a0.uid,o0.uid),(a1.uid,o1.uid)],[(a0.uid,o0.uid),()])
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P0].cementerio),
                         sorted([a0.uid, o0.uid]))
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P1].destierro),
                         sorted([a1.uid, o1.uid]))
        self.assertEqual(tipos(g, P0, Zone.CEMENTERIO), ["Aliado", "Oro"])
        self.assertEqual(tipos(g, P1, Zone.DESTIERRO), ["Aliado", "Oro"])

    def test_c1215_si_solo_hay_un_tipo_mueve_una(self):
        g, ruthven = con_ruthven(1215005)
        a0 = poner(g, P0, ALIADO, Zone.CASTILLO)
        a0b = poner(g, P0, ALIADO, Zone.CASTILLO)
        poner(g, P1, ALIADO, Zone.CASTILLO)
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        self.resolver_busquedas(g,[(a0.uid,),()],[(a0.uid,),()])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(g.state.jugadores[P0].cementerio[0].uid, a0.uid)
        self.assertIs(a0b.zona, Zone.CASTILLO)

    def test_c1215_destino_cementerio_del_castillo_rival(self):
        g, ruthven = con_ruthven(1215006)
        poner(g, P0, ALIADO, Zone.CASTILLO)
        a1 = poner(g, P1, ALIADO, Zone.CASTILLO)
        o1 = poner(g, P1, ORO, Zone.CASTILLO)
        relleno_dracula(g, P1, Zone.CASTILLO, 1)
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        self.resolver_busquedas(g,[(),(a1.uid,o1.uid)],[(),(a1.uid,o1.uid)])
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P1].cementerio),
                         sorted([a1.uid, o1.uid]))
        self.assertEqual(g.state.jugadores[P0].cementerio, [])

    def test_c1215_una_vez_por_turno(self):
        g, ruthven = con_ruthven(1215007)
        poner(g, P0, ALIADO, Zone.CASTILLO)
        poner(g, P1, ALIADO, Zone.CASTILLO)
        self.assertIn(None, [a.objetivo for a in activaciones_dracula(g, ruthven)])
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        self.resolver_busquedas(g,[(),()],[(),()])
        self.assertEqual(activaciones_dracula(g, ruthven), [])


if __name__ == "__main__":
    unittest.main()
