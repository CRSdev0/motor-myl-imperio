"""Lote 40 de Libertadores: Juan Mackenna."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores40(unittest.TestCase):
    def test_c2091_reduce_coste_si_controlas_armas(self):
        g = partida_libertadores(1)
        mackenna = colocar_libertadores(g, P0, 2091, Zone.MANO)
        colocar_libertadores(g, P0, 2012, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(mackenna, jugador=P0), 2 - 1)

    def _activar(self, g, fuente):
        acciones = activaciones_libertadores(g, fuente)
        self.assertEqual(len(acciones), 1, "El modo pertenece a la resolución")
        g.aplicar(acciones[0])

    def _elegir_nombre(self, g, nombre="Mocha Dick"):
        self.assertTrue(g.elecciones[0].clave.startswith("nombrar:"))
        self.assertFalse(any(e["tipo"] == "mirar_carta"
                             for e in g.eventos_para(P0)))
        self.assertIn(Action.elegir_opcion(nombre), g.acciones_legales(P0))
        g.aplicar(Action.elegir_opcion(nombre))
        self.assertTrue(g.elecciones[0].clave.startswith("resolver_nombre_mano:"))
        self.assertTrue(g.elecciones[0].privada)
        self.assertFalse(g.elecciones_para(P1))
        mirar = [e for e in g.eventos_para(P0) if e["tipo"] == "mirar_carta"]
        self.assertFalse(any(e["tipo"] == "mirar_carta"
                             for e in g.eventos_para(P1)))
        self.assertFalse(any(e["tipo"] == "mirar_carta"
                             for e in g.eventos_publicos()))
        return mirar, {a.eleccion for a in g.acciones_legales(P0)}

    def test_c2091_baraja_una_coincidencia_en_privado(self):
        g = partida_libertadores(1)
        fuente = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
        a = colocar_libertadores(g, P1, 2001, Zone.MANO)
        b = colocar_libertadores(g, P1, 2001, Zone.MANO)
        otra = colocar_libertadores(g, P1, 2002, Zone.MANO)
        self._activar(g, fuente)
        vistos, modos = self._elegir_nombre(g)
        self.assertEqual({e["uid"] for e in vistos}, {a.uid, b.uid, otra.uid})
        self.assertEqual(modos, {"barajar_nombrada", "prohibir_nombrada"})
        g.aplicar(Action.elegir_opcion("barajar_nombrada"))
        self.assertTrue(g.elecciones[0].privada)
        self.assertEqual(set(g.elecciones[0].candidatos), {a.uid, b.uid})
        self.assertNotIn(Action.elegir_cartas((otra.uid,)), g.acciones_legales(P0))
        g.aplicar(Action.elegir_cartas((b.uid,)))
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(a.zona, Zone.MANO)
        self.assertIs(otra.zona, Zone.MANO)
        self.assertFalse(g.state.prohibiciones_jugar_por_nombre)
        self.assertFalse(activaciones_libertadores(g, fuente))
        self.assertFalse(any(
            e["tipo"] == "eleccion_resuelta"
            and e.get("clave", "").startswith(("barajar_nombre_mano:",
                                               "resolver_nombre_mano:"))
            for e in g.eventos_publicos()))

    def test_c2091_prohibe_nombre_en_ambos_lados_y_expira(self):
        g = partida_libertadores(1)
        fuente = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
        propio = colocar_libertadores(g, P0, 2001, Zone.MANO)
        ajeno = colocar_libertadores(g, P1, 2001, Zone.MANO)
        self._activar(g, fuente)
        self.assertEqual(self._elegir_nombre(g)[1],
                         {"barajar_nombrada", "prohibir_nombrada"})
        g.aplicar(Action.elegir_opcion("prohibir_nombrada"))
        self.assertTrue(g.jugada_prohibida_por_nombre(P0, propio)[0])
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, ajeno)[0])
        self.assertIs(ajeno.zona, Zone.MANO)
        desde = g.state.turno
        g.state.turno = desde + 1
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, ajeno)[0])
        g.state.turno = desde + 2
        self.assertFalse(g.jugada_prohibida_por_nombre(P0, propio)[0])
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, ajeno)[0])

    def test_c2091_mano_vacia_o_sin_nombre_conserva_la_prohibicion(self):
        for num in (None, 2002):
            with self.subTest(mano=num):
                g = partida_libertadores(1)
                fuente = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
                if num:
                    colocar_libertadores(g, P1, num, Zone.MANO)
                self._activar(g, fuente)
                vistos, modos = self._elegir_nombre(g)
                self.assertEqual(len(vistos), int(num is not None))
                self.assertEqual(modos, {"prohibir_nombrada"})
                g.aplicar(Action.elegir_opcion("prohibir_nombrada"))
                self.assertEqual(g.state.prohibiciones_jugar_por_nombre[0]["nombre"],
                                 "Mocha Dick")

    def _mixta(self):
        from myl.bot.deckbuilder import construir_mazo
        from myl.engine import Game
        from myl.engine.timing import TP
        from tools.simular_torneo_mixto import _cargar_bases
        db, _, _ = _cargar_bases()
        g = Game([construir_mazo(db, seed=i) for i in (21, 22)], db, seed=91)
        while g.pendientes_mul:
            g.aplicar(g.acciones_legales()[0])
        for p in g.state.jugadores:
            for z in Zone:
                p.zona(z).clear()
        g.elecciones.clear()
        g.state.log.clear()
        g.state.turno, g.state.turno_de, g.state.activo, g.state.inactivo = 4, 0, 0, 1
        g.state.tp = TP.VIGILIA_LIBRE
        g.primer_turno = False
        for j in (P0, P1):
            for _ in range(10):
                colocar_libertadores(g, j, 2001, Zone.CASTILLO)
        return g

    def test_c2091_terminal_protege_sin_inferir_si_hay_coincidencia(self):
        from plantilla_cartas import colocar
        for num in (2001, 2002):
            with self.subTest(mano=num):
                g = self._mixta()
                fuente = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
                objetivo = colocar_libertadores(g, P1, num, Zone.MANO)
                colocar(g, P1, 262, Zone.RESERVA_ORO)
                self.assertIsNotNone(g.prohibicion_mirar(P0, P1, "mano"))
                self._activar(g, fuente)
                vistos, modos = self._elegir_nombre(g)
                self.assertEqual(vistos, [])
                self.assertEqual(modos, {"prohibir_nombrada"})
                g.aplicar(Action.elegir_opcion("prohibir_nombrada"))
                self.assertIs(objetivo.zona, Zone.MANO)
                self.assertEqual(len(g.state.prohibiciones_jugar_por_nombre), 1)

    def test_c2091_cancelacion_antes_de_nombrar_o_mirar(self):
        from plantilla_onyria import colocar_onyria
        g = self._mixta()
        fuente = colocar_libertadores(g, P0, 2091, Zone.LINEA_DEFENSA)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.MANO)
        red = colocar_onyria(g, P1, 3385, Zone.MANO)
        g.state.oro_de_prueba(P1)
        self._activar(g, fuente)
        self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
        self.assertFalse(g.elecciones_para(P0))
        resp = [a for a in g.acciones_legales(P1)
                if a.uid == red.uid and a.tipo.value == "jugar_carta"]
        self.assertTrue(resp)
        g.aplicar(resp[0])
        while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        self.assertFalse(g.elecciones)
        self.assertTrue(any(e["tipo"] == "habilidad_cancelada"
                            for e in g.eventos_publicos()))
        self.assertFalse(any(e["tipo"] in ("nombrar", "mirar_carta")
                             for e in g.eventos_para(P0)))
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertFalse(g.state.prohibiciones_jugar_por_nombre)

    def test_c2091_configuracion(self):
        e = entrada_de_libertadores(2091)
        self.assertEqual(e["coste_propio"][0]["condicion"][0]["tipo"],
                         "controlas_al_menos")
        self.assertNotIn("opciones", e["activadas"][0])
        self.assertEqual([p["v"] for p in e["activadas"][0]["programa"]],
                         ["nombrar", "mirar", "elegir_barajar_o_prohibir_nombre"])


if __name__ == "__main__":
    unittest.main()
