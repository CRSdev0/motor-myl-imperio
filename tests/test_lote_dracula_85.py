"""Lote 85 de la edicion Dracula: #1215 LORD RUTHVEN.

Clausulas:
1. Exhumar (palabra clave impresa).
2. Al entrar en juego o al hacer dano de combate, puedes poner un Oro de tu
   Mano en tu Oro Pagado.
3. Una vez por turno, busca hasta dos cartas de distinto tipo en cada Castillo
   y ponlas en el Cementerio y/o Destierro de su dueno.

El motor no admite un destino compuesto en `buscar` ni una eleccion de destino
por carta sin anidar elecciones: se ofrecen las cuatro combinaciones de destino
por Castillo (propio x rival). Ver `DRACULA_DECISIONES.md`, lote 85.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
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
                "n": 1, "jugador": "propio"}])
            (paso,) = rama["pasos"]
            self.assertEqual(paso["v"], "poner_en_oro_pagado")
            self.assertEqual(paso["params"]["desde"], "mano")
            self.assertEqual(paso["params"]["filtro"], "oro")
            self.assertEqual(paso["params"]["n"], 1)
            self.assertNotIn("hasta", paso["params"])
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        (elegir,) = act["programa"]
        self.assertEqual(elegir["op"], "elegir_entre")
        opciones = {o["clave"]: o for o in elegir["opciones"]}
        self.assertEqual(set(opciones), {
            "propio_cementerio_rival_cementerio",
            "propio_cementerio_rival_destierro",
            "propio_destierro_rival_cementerio",
            "propio_destierro_rival_destierro",
        })
        for clave, opcion in opciones.items():
            propio, rival = opcion["pasos"]
            self.assertEqual(propio["params"]["castillo"], "propio")
            self.assertEqual(rival["params"]["castillo"], "rival")
            self.assertEqual(propio["params"]["destino"],
                             "cementerio" if "propio_cementerio" in clave
                             else "destierro")
            self.assertEqual(rival["params"]["destino"],
                             "cementerio" if "rival_cementerio" in clave
                             else "destierro")
            for paso in (propio, rival):
                self.assertEqual(paso["params"]["n"], 2)
                self.assertTrue(paso["params"]["hasta"])
                self.assertEqual(paso["params"]["filtro"],
                                 "distinto_tipo_entre_ellas")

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
        responder_dracula(g, opcion="propio_cementerio_rival_destierro",
                          elegir=[a0.uid, o0.uid, a1.uid, o1.uid])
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
        responder_dracula(g, opcion="propio_cementerio_rival_cementerio",
                          elegir=[a0.uid])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertIs(g.state.jugadores[P0].cementerio[0].uid, a0.uid)
        self.assertIs(a0b.zona, Zone.CASTILLO)

    def test_c1215_destino_cementerio_del_castillo_rival(self):
        g, ruthven = con_ruthven(1215006)
        poner(g, P0, ALIADO, Zone.CASTILLO)
        a1 = poner(g, P1, ALIADO, Zone.CASTILLO)
        o1 = poner(g, P1, ORO, Zone.CASTILLO)
        relleno_dracula(g, P1, Zone.CASTILLO, 1)
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        responder_dracula(g, opcion="propio_cementerio_rival_cementerio",
                          elegir=[a1.uid, o1.uid])
        self.assertEqual(sorted(c.uid for c in g.state.jugadores[P1].cementerio),
                         sorted([a1.uid, o1.uid]))
        self.assertEqual(g.state.jugadores[P0].cementerio, [])

    def test_c1215_una_vez_por_turno(self):
        g, ruthven = con_ruthven(1215007)
        poner(g, P0, ALIADO, Zone.CASTILLO)
        poner(g, P1, ALIADO, Zone.CASTILLO)
        self.assertIn(None, [a.objetivo for a in activaciones_dracula(g, ruthven)])
        g.aplicar(activaciones_dracula(g, ruthven)[0])
        responder_dracula(g, opcion="propio_cementerio_rival_cementerio")
        self.assertEqual(activaciones_dracula(g, ruthven), [])


if __name__ == "__main__":
    unittest.main()
