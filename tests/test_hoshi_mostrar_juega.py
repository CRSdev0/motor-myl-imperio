"""Fortaleza Hoshi: Mostrar y jugar es distinto de Buscar.
Usa impresiones mixtas reales y decisiones del API público; fija la Vigilia
y las cartas del tope, no fuerza habilidades ni inyecta reglas.
"""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, CardType as C, Zone as Z
from plantilla_cartas import colocar as V
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from test_cartera_compuestas import escena


class HoshiMostrarJuega(unittest.TestCase):
    def preparar(self):
        g = escena()
        g.modo_ventana_respuesta = "solo_si_hay_respuesta"
        for actor, oros in ((0, 7), (1, 4)):
            for _ in range(oros):
                g.state.oro_de_prueba(actor)
        return g

    def jugar(self, g, carta):
        opcion = next(a for a in g.acciones_legales()
                      if a.tipo is A.JUGAR_CARTA and a.uid == carta.uid
                      and not a.sin_coste)
        g.aplicar(opcion)

    def drenar(self, g, colapso=None, preferida=None, parar_si_ofrece=False):
        for _ in range(65):
            if not g.elecciones:
                return False
            p = g.elecciones[0]
            acts = g.acciones_legales()
            if colapso and any(a.uid == colapso.uid and a.tipo is A.JUGAR_CARTA
                               for a in acts):
                if parar_si_ofrece:
                    return True
                self.fail(f"Colapso fue ofrecido en {p.clave}")
            if p.tipo.value == "respuesta":
                seleccion = Action.no_responder()
            else:
                preferidas = [a for a in acts if preferida is not None
                              and preferida.uid in a.uids]
                seleccion = preferidas[0] if preferidas else min(acts, key=lambda a: len(a.uids))
            self.assertIn(seleccion, acts)
            g.aplicar(seleccion)
        self.fail("No terminaron las decisiones")

    def montar_hoshi(self, g, n=2):
        hoshi = D(g, 0, 1226, Z.MANO)
        candidatos = sorted(
            (d for d in g.db.all()
             if d.tipo is C.TOTEM and (d.coste_oro or 99) <= 2
             and g.db.ediciones[d.edicion_id]["slug"] == "libertadores"),
            key=lambda d: int(d.numero))
        elegibles = [L(g, 0, int(d.numero), Z.CASTILLO)
                     for d in candidatos[:n]]
        castillo = g.state.jugadores[0].castillo
        for c in reversed(elegibles):
            castillo.remove(c)
            castillo.appendleft(c)
        return hoshi, elegibles

    def comprobar_hoshi(self, g, carta, elegibles, colapso=None):
        self.jugar(g, carta)
        self.drenar(g, colapso)
        self.assertIs(carta.zona, Z.LINEA_APOYO)
        jugadas = {e.datos["carta"]: e.datos for e in g.log.events
                   if e.tipo == "carta_jugada"}
        for t in elegibles:
            self.assertIs(t.zona, Z.LINEA_APOYO)
            self.assertEqual(jugadas[t.uid]["coste"], 0)
        self.assertTrue(any(e.tipo in ("mostrar", "mostrar_resuelto")
                            for e in g.log.events))

    def test_hoshi_bajo_hain_y_con_colapso_en_mano(self):
        g = self.preparar()
        L(g, 1, 2209, Z.CEMENTERIO)
        colapso = V(g, 1, 276, Z.MANO)
        hoshi, elegibles = self.montar_hoshi(g)
        self.comprobar_hoshi(g, hoshi, elegibles, colapso)
        self.assertIs(colapso.zona, Z.MANO)

    def test_hoshi_no_ofrece_colapso_aun_sin_hain(self):
        g = self.preparar()
        colapso = V(g, 1, 276, Z.MANO)
        hoshi, elegibles = self.montar_hoshi(g)
        self.comprobar_hoshi(g, hoshi, elegibles, colapso)
        self.assertIs(colapso.zona, Z.MANO)

    def test_acabar_muestra_sin_ofrecer_colapso(self):
        g = self.preparar()
        acabar = V(g, 0, 277, Z.MANO)
        victima = L(g, 1, 2003, Z.LINEA_DEFENSA)
        g.registrar_habilidades_de(victima)
        victima.turno_entrada_juego = g.state.turno - 1
        colapso = V(g, 1, 276, Z.MANO)
        self.jugar(g, acabar)
        self.drenar(g, colapso, preferida=victima)
        self.assertIs(colapso.zona, Z.MANO)
        self.assertTrue(any(e.tipo in ("mostrar", "mostrar_resuelto")
                            for e in g.log.events))

    def test_control_colapso_si_se_ofrece_con_busqueda_real(self):
        g = self.preparar()
        ignacio = L(g, 0, 2147, Z.MANO)
        colapso = V(g, 1, 276, Z.MANO)
        L(g, 1, 2018, Z.MANO)
        self.jugar(g, ignacio)
        self.assertTrue(self.drenar(g, colapso, parar_si_ofrece=True))
        self.drenar(g)


if __name__ == "__main__":
    unittest.main()

