"""Lote 74 de Libertadores: Pistolas de Duelo y Tempilcahue."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    def_de_libertadores, entrada_de_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores74(unittest.TestCase):
    # ------------------------------------------------------------ 2031
    def test_c2031_portador_gana_2_e_imbloqueable(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 2 + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_IMBLOQUEABLE)

    def test_c2031_portador_barato_dispara_su_etb(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        descarte = colocar_libertadores(g, P0, 2018, Zone.MANO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 0, elegir=[descarte.uid])
        robos = [e for e in g.state.log.events
                 if e.tipo == "robar" and e.datos.get("n") == 2]
        self.assertEqual(len(robos), 1)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_c2031_portador_caro_roba_dos(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 1)
        robos = [e for e in g.state.log.events
                 if e.tipo == "robar" and e.datos.get("n") == 2]
        self.assertEqual(len(robos), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2031_configuracion(self):
        e = entrada_de_libertadores(2031)
        self.assertTrue(e["completo_carta"])
        ids = [o["id"] for o in e["activadas"][0]["opciones"]]
        self.assertEqual(ids, ["disparar", "robar"])
        self.assertEqual(
            e["activadas"][0]["opciones"][0]["coste"]["accion"], "descartar")

    # ------------------------------------------------------------ 2011
    def test_c2011_modo_buscar_y_no_jugar_mas(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        objetivo = colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, opcion="buscar", elegir=[objetivo.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertTrue(C.prohibicion_global(g, P0, "jugar"))
        self.assertEqual(C.prohibicion_global(g, P1, "jugar"), "")

    def test_c2011_modo_barajar_suma_4_y_robar_dos(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        barato = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        caro = colocar_libertadores(g, P0, 2003, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.oro_de_prueba(P0)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, opcion="barajar",
                               elegir=[barato.uid, caro.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        barajadas = {e.datos.get("carta") for e in g.state.log.events
                     if e.tipo == "mover"
                     and e.datos.get("razon") == "barajada"}
        self.assertTrue({barato.uid, caro.uid} <= barajadas)
        robos = [e for e in g.state.log.events
                 if e.tipo == "robar" and e.datos.get("n") == 2]
        self.assertEqual(len(robos), 1)

    def test_c2011_configuracion(self):
        e = entrada_de_libertadores(2011)
        self.assertTrue(e["completo_carta"])
        rt = e["resolucion_talisman"]
        self.assertEqual(rt["destino_final"], "destierro")
        self.assertEqual([m["id"] for m in rt["modos_declaracion"]],
                         ["buscar", "barajar"])
        self.assertEqual(rt["modos_declaracion"][1]["coste"],
                         {"tipo": "oro", "n": 2})


if __name__ == "__main__":
    unittest.main()
