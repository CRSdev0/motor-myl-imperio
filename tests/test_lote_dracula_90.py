"""Lote 90 de la edicion Dracula: #1169 TREMPULCAHUE.

Clausulas:
1. Unica (palabra clave impresa).
2. Para jugar este Talisman, Baraja una carta de tu mano.
3. Anula una carta de coste 2 o menos.

El Barajar de Mano es coste de jugada: se declara y paga antes del Paso D.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine.keywords import KW_UNICA, keywords_de  # noqa: E402

P0, P1 = 0, 1
TREMPULCAHUE = 1169
TALISMAN_2 = 1015     # Mordida de Vampiro (coste 2, fixture)
TALISMAN_3 = 1100     # Mortaja (coste 3, fixture)
ALIADO = 1005


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def preparar(seed, coste=2):
    g = partida_dracula(seed)
    tremp = colocar_dracula(g, P0, TREMPULCAHUE, Zone.MANO)
    g.registrar_habilidades_de(tremp)
    mano = poner(g, P0, ALIADO, Zone.MANO)
    numero = TALISMAN_2 if coste == 2 else TALISMAN_3
    x = colocar_dracula(g, P1, numero, Zone.MANO)
    g.habilidades.setdefault(x.def_id, {"nombre": "fixture", "texto": ""})[
        "resolucion_talisman"] = {
            "objetivos_declaracion": [],
            "programa": [{"v": "robar", "params": {"n": 1}}],
        }
    for _ in range(coste):
        g.state.oro_de_prueba(P1)
    for _ in range(2):
        g.state.oro_de_prueba(P0)
    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(x.uid))
    return g, tremp, mano, x


def responder(g, tremp):
    acc = [a for a in g.acciones_legales(P0)
           if a.tipo.name == "JUGAR_CARTA" and a.uid == tremp.uid]
    if not acc:
        return False
    g.aplicar(acc[0])
    responder_dracula(g)
    return True


class Trempulcahue1169(PlantillaDracula):
    def test_c1169_entrada_del_catalogo(self):
        e = self.assert_entrada(TREMPULCAHUE, completo_carta=True)
        d = def_de_dracula(TREMPULCAHUE)
        self.assertTrue(d.texto_flags & KW_UNICA)
        self.assertIn("Única", keywords_de(d.habilidad))
        res = e["resolucion_talisman"]
        self.assertEqual(res["respuesta"], {"categoria": "anular"})
        (ranura,) = res["objetivos_declaracion"]
        self.assertEqual(ranura["clase"], "jugada_en_curso")
        self.assertEqual(ranura["filtro"], "coste_2_o_menos")
        self.assertEqual([p["v"] for p in res["programa"]], ["anular"])
        self.assertEqual(e["coste_jugada"],
                         {"tipo": "accion", "accion": "barajar", "n": 1,
                          "zona": "mano"})

    def test_c1169_anula_una_carta_de_coste_2(self):
        g, tremp, mano, x = preparar(1169001, 2)
        self.assertTrue(responder(g, tremp))
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertIs(tremp.zona, Zone.CEMENTERIO)
        anuladas = eventos_dracula(g, "jugada_anulada")
        self.assertEqual([e.datos["carta"] for e in anuladas], [x.uid])

    def test_c1169_baraja_una_carta_de_la_mano(self):
        g, tremp, mano, x = preparar(1169002, 2)
        castillo_antes = len(g.state.jugadores[P0].castillo)
        self.assertTrue(responder(g, tremp))
        self.assertIs(mano.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), castillo_antes + 1)
        self.assertTrue(any(e.tipo == "mover"
                            and e.datos.get("razon") == "coste_barajar"
                            and e.datos.get("carta_oculta") is True
                            and 'carta' not in e.datos
                            for e in g.st.log.events))

    def test_c1169_no_anula_una_carta_de_coste_3(self):
        g, tremp, mano, x = preparar(1169003, 3)
        self.assertFalse(responder(g, tremp))
        self.assertIs(x.zona, Zone.MANO)
        self.assertIs(tremp.zona, Zone.MANO)

    def test_c1169_sin_otra_carta_en_mano_no_se_ofrece(self):
        g = partida_dracula(1169004)
        tremp = colocar_dracula(g, P0, TREMPULCAHUE, Zone.MANO)
        g.registrar_habilidades_de(tremp)
        x = colocar_dracula(g, P1, TALISMAN_2, Zone.MANO)
        g.habilidades.setdefault(x.def_id, {"nombre": "fixture", "texto": ""})[
            "resolucion_talisman"] = {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}]}
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        for _ in range(2):
            g.state.oro_de_prueba(P1)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(x.uid))
        self.assertFalse(responder(g, tremp))
        self.assertIs(tremp.zona, Zone.MANO)
        self.assertFalse(any(e.tipo == "jugada_anulada" for e in g.log.events))

    def test_c1169_no_se_ofrece_como_jugada_normal(self):
        g = partida_dracula(1169005)
        tremp = colocar_dracula(g, P0, TREMPULCAHUE, Zone.MANO)
        g.registrar_habilidades_de(tremp)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        ofrecidas = [a.uid for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertNotIn(tremp.uid, ofrecidas)

    def test_c1169_elige_que_carta_barajar_con_dos_candidatas(self):
        g, tremp, mano, x = preparar(1169006, 2)
        otra = poner(g, P0, ALIADO, Zone.MANO)
        elegida = otra
        ofertas = [a for a in g.acciones_legales(P0)
                   if a.tipo.name == "JUGAR_CARTA" and a.uid == tremp.uid]
        self.assertEqual({a.uids for a in ofertas}, {(mano.uid,), (elegida.uid,)})
        g.aplicar(next(a for a in ofertas if a.uids == (elegida.uid,)))
        self.assertIs(elegida.zona, Zone.CASTILLO)
        if g.elecciones:
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        responder_dracula(g)
        self.assertIs(elegida.zona, Zone.CASTILLO)
        self.assertIs(mano.zona, Zone.MANO)
        self.assertIs(x.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
