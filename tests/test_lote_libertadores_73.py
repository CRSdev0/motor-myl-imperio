"""Lote 73 de Libertadores: Padre de la Patria y Batalla de Rancagua."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    def_de_libertadores, entrada_de_libertadores, neutralizar_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores73(unittest.TestCase):
    # ------------------------------------------------------------ 2017
    def test_c2017_oro_para_armas_o_caballero(self):
        g = partida_libertadores(1)
        padre = colocar_libertadores(g, P0, 2017, Zone.LINEA_DEFENSA)
        activar_libertadores(g, padre)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(1, "Armas").disponible, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Aliados", razas_carta=("caballero",)).disponible, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Aliados", razas_carta=("guerrero",)).disponible, 0)

    def test_c2017_etb_sube_arma_y_juega_otra_de_igual_o_menor_coste(self):
        g = partida_libertadores(1)
        padre = colocar_libertadores(g, P0, 2017, Zone.LINEA_DEFENSA)
        subida = colocar_libertadores(g, P0, 2078, Zone.LINEA_APOYO)  # coste 2
        jugable = colocar_libertadores(g, P0, 2031, Zone.MANO)        # coste 1
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (padre,))
        responder_libertadores(g, elegir=[jugable.uid])
        self.assertNotIn(jugable.zona, (Zone.MANO, Zone.CASTILLO))

    def test_c2017_no_juega_un_arma_de_coste_mayor(self):
        g = partida_libertadores(1)
        padre = colocar_libertadores(g, P0, 2017, Zone.LINEA_DEFENSA)
        subida = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)  # coste 1
        caro = colocar_libertadores(g, P0, 2078, Zone.MANO)           # coste 2
        g.state.tp = TP.VIGILIA_LIBRE
        g.disparar_evento_lote("etb", (padre,))
        responder_libertadores(g, elegir=[caro.uid])
        self.assertIs(caro.zona, Zone.MANO)
        jugadas = [e for e in g.state.log.events
                   if e.tipo == "carta_jugada" and e.datos.get("carta") == caro.uid]
        self.assertEqual(jugadas, [])

    def test_c2017_configuracion(self):
        e = entrada_de_libertadores(2017)
        self.assertTrue(e["completo_carta"])
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])
        restriccion = e["activadas"][0]["programa"][0]["params"]["restriccion"]
        self.assertEqual(restriccion["cualquiera_de"],
                         [{"tipo": "Armas"}, {"raza": "Caballero"}])
        entrada = e["programa"][0]
        self.assertEqual(entrada["condiciones"][0]["de"], "arma")
        self.assertEqual(entrada["coste"]["accion"], "subir")
        self.assertEqual(entrada["pasos"][0]["op"], "pagar_coste_disparador")
        self.assertEqual(
            entrada["pasos"][-1]["params"]["coste_no_mayor_que"],
            "@referencia_coste.impreso")

    # ------------------------------------------------------------ 2028
    def test_c2028_roba_destierra_y_concede_habilidad(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2028, Zone.MANO)
        beneficiario = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(def_de_libertadores(2028).coste_oro or 0):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, elegir=[victima.uid])
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        self.assertIs(victima.zona, Zone.DESTIERRO)
        acciones = [a for a in g.acciones_legales(P0)
                    if a.tipo.name == "ACTIVAR_HABILIDAD"
                    and a.uid == beneficiario.uid]
        self.assertTrue(acciones)

    def test_c2028_habilidad_concedida_baraja_o_destierra(self):
        g = partida_libertadores(1)
        neutralizar_libertadores(g, def_de_libertadores(2018))
        talisman = colocar_libertadores(g, P0, 2028, Zone.MANO)
        beneficiario = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        cementerio = [colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
                      for _ in range(3)]
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(def_de_libertadores(2028).coste_oro or 0):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(talisman.uid))
        responder_libertadores(g, elegir=[victima.uid])
        activar_libertadores(g, beneficiario)
        movidas = [c for c in cementerio
                   if c.zona is not Zone.CEMENTERIO]
        self.assertTrue(movidas)
        self.assertFalse(activaciones_libertadores(g, beneficiario))

    def test_c2028_al_ser_anulado_genera_oro_para_aliados(self):
        e = entrada_de_libertadores(2028)
        self.assertEqual(e["al_ser_anulado"][0]["v"], "generar_oro")
        self.assertEqual(
            e["al_ser_anulado"][0]["params"]["restriccion"]["tipo"],
            "Aliados")

    def test_c2028_configuracion(self):
        e = entrada_de_libertadores(2028)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"],
                         "destierro")
        pasar = e["resolucion_talisman"]["programa"]
        self.assertEqual([p["v"] for p in pasar],
                         ["robar", "desterrar", "convertir"])
        hab = pasar[2]["params"]["habilidad"]
        self.assertTrue(hab["activadas"][0]["una_vez_por_turno"])


if __name__ == "__main__":
    unittest.main()
