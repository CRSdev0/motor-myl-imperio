"""Lote 76 de Libertadores: Bernardo O'Higgins y Plaza de Armas."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores76(unittest.TestCase):
    # ------------------------------------------------------------ 2002/2168
    def test_c2002_talisman_y_totem_cuestan_un_oro_mas(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        totem = colocar_libertadores(g, P0, 2013, Zone.MANO)
        arma = colocar_libertadores(g, P0, 2031, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        self.assertEqual(g.coste_adicional_total(totem, P0), 1)
        self.assertEqual(g.coste_adicional_total(arma, P0), 0)

    def test_c2002_no_se_barajan_aliados_con_arma(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        otro = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))
        self.assertFalse(C.prohibido_por_verbo(g, otro, "ser_barajado"))

    def test_c2002_baraja_para_desterrar_coste_3(self):
        g = partida_libertadores(1)
        bernardo = colocar_libertadores(g, P0, 2002, Zone.LINEA_DEFENSA)
        coste = colocar_libertadores(g, P0, 2031, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, bernardo, 1,
                             elegir=[coste.uid, victima.uid])
        self.assertIs(coste.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c2002_configuracion(self):
        e = entrada_de_libertadores(2002)
        self.assertTrue(e["completo_carta"])
        opciones = e["activadas"][0]["opciones"]
        self.assertEqual([o["id"] for o in opciones], ["cancelar", "desterrar"])
        self.assertEqual(opciones[0]["respuesta"]["categoria"], "cancelar")
        self.assertEqual(
            e["activadas"][0]["opciones"][0]["coste"]["filtro"],
            "arma_o_aliado_caballero")

    def test_c2168_costes_y_barajado(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2168, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2031, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_barajado"))

    def test_c2168_replica_la_misma_entrada(self):
        self.assertEqual(entrada_de_libertadores(2168)["activadas"],
                         entrada_de_libertadores(2002)["activadas"])
        self.assertEqual(entrada_de_libertadores(2168)["continuas"],
                         entrada_de_libertadores(2002)["continuas"])

    def test_c2168_baraja_para_desterrar(self):
        g = partida_libertadores(1)
        bernardo = colocar_libertadores(g, P0, 2168, Zone.LINEA_DEFENSA)
        coste = colocar_libertadores(g, P0, 2031, Zone.MANO)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, bernardo, 1,
                             elegir=[coste.uid, victima.uid])
        self.assertIs(coste.zona, Zone.CASTILLO)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    # ------------------------------------------------------------ 2080/2179
    def test_c2080_no_puede_ser_anulado(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        self.assertTrue(C.prohibido_por_verbo(g, plaza, "ser_anulado"))

    def test_c2080_muestra_arma_y_genera_oro(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, plaza)
        self.assertIs(arma.zona, Zone.MANO)
        p = g.state.jugadores[P0]
        self.assertEqual(p.oro_virtual, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Armas", coste_impreso=2).disponible, 1)
        self.assertEqual(
            p.planificar_consumo_oro_virtual(
                1, "Armas", coste_impreso=1).disponible, 0)

    def test_c2080_talismanes_en_vigilia_cuestan_mas_con_aliados(self):
        g = partida_libertadores(1)
        colocar_libertadores(g, P0, 2080, Zone.LINEA_APOYO)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_adicional_total(talisman, P0), 0)
        aliado = colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)
        self.assertEqual(g.coste_adicional_total(talisman, P1), 1)
        g.state.mover(aliado, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.coste_adicional_total(talisman, P0), 0)

    def test_c2179_no_anulado_y_recargo(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2179, Zone.LINEA_APOYO)
        self.assertTrue(C.prohibido_por_verbo(g, plaza, "ser_anulado"))
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)
        talisman = colocar_libertadores(g, P0, 2011, Zone.MANO)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_adicional_total(talisman, P0), 1)

    def test_c2179_configuracion(self):
        e = entrada_de_libertadores(2179)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_anulado")
        efecto = e["continuas"][0]["efectos"][0]
        self.assertEqual(efecto["tipo"], "recargo_jugar")
        self.assertEqual(efecto["fases"], ["VIGILIA"])

    def test_c2179_muestra_arma_y_genera_oro(self):
        g = partida_libertadores(1)
        plaza = colocar_libertadores(g, P0, 2179, Zone.LINEA_APOYO)
        arma = colocar_libertadores(g, P0, 2031, Zone.CASTILLO)
        for _ in range(3):
            colocar_libertadores(g, P0, 2018, Zone.CASTILLO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, plaza)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)


if __name__ == "__main__":
    unittest.main()
