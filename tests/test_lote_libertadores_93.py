"""Lote 93 de Libertadores: Drácula."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores93(unittest.TestCase):
    def test_c2247_etb_roba_dos(self):
        g = partida_libertadores(1)
        dracula = colocar_libertadores(g, P0, 2247, Zone.RESERVA_ORO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        antes = len(g.state.jugadores[P0].mano)
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (dracula,))
        responder_libertadores(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 2)

    def test_c2247_cancela_hasta_dos_ataques(self):
        g = partida_libertadores(1)
        dracula = colocar_libertadores(g, P0, 2247, Zone.MANO)
        uno = colocar_libertadores(g, P1, 2001, Zone.LINEA_ATAQUE)
        dos = colocar_libertadores(g, P1, 2018, Zone.LINEA_ATAQUE)
        g.atacantes.extend([uno.uid, dos.uid])
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        acc = activaciones_libertadores(g, dracula)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder_libertadores(g, elegir=[uno.uid, dos.uid])
        self.assertIs(dracula.zona, Zone.DESTIERRO)
        self.assertIs(uno.zona, Zone.LINEA_DEFENSA)
        self.assertIs(dos.zona, Zone.LINEA_DEFENSA)

    def test_c2247_previene_anulacion_de_aliado_coste_1(self):
        g = partida_libertadores(1)
        dracula = colocar_libertadores(g, P0, 2247, Zone.RESERVA_ORO)
        colocar_libertadores(g, P1, 2013, Zone.LINEA_APOYO)
        colocar_libertadores(g, P1, 2001, Zone.MANO)
        aliado = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(aliado.uid))
        g.aplicar([a for a in g.acciones_legales(P1)
                   if a.tipo.name == "ACTIVAR_HABILIDAD"][0])
        resp = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD"]
        self.assertTrue(resp)
        g.aplicar(resp[0])
        responder_libertadores(g, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, dracula))
        self.assertTrue(any(e.tipo == "anulacion_fallida"
                            for e in g.state.log.events))

    def test_c2247_regla_habilidades_no_cancelables(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2247, Zone.RESERVA_ORO)
        restr = [r for r in C.restricciones_activas(g)
                 if r.prohibe == "ser_cancelado"]
        self.assertTrue(restr)
        self.assertEqual(restr[0].objetivo, "habilidades_de_si_misma")

    def test_c2247_configuracion(self):
        e = entrada_de_libertadores(2247)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["v"], "robar")
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["cancelacion", "anulacion"])
        self.assertIn("cancelar", e["inmunidades"])
        for op in opciones:
            # La conversion es coste B, no un efecto E tras una respuesta.
            self.assertEqual(op["coste"]["tipo"], "accion")
            self.assertEqual(op["coste"]["accion"], "convertir_oro_sin_habilidad")
            self.assertIs(op["coste"]["fuente"], True)
            self.assertEqual(op["programa"], [{"v": "prevenir",
                "params": {"carta": {"ref": "objeto"}}}])
            self.assertEqual(len(op["objetivos_declaracion"]), 1)
            obj = op["objetivos_declaracion"][0]
            self.assertEqual(obj["clase"], "accion_prevenible")
            self.assertEqual(obj["evento"], "cancelar" if op["id"] == "cancelacion" else "anular")
            self.assertEqual(obj.get("filtro"), None if op["id"] == "cancelacion" else "aliado_coste_b1_1_dracula_reimp")
        self.assertEqual(e["activadas"][1]["zona"], ["mano", "cementerio"])


if __name__ == "__main__":
    unittest.main()
