"""Lote 79 de Libertadores: Gran Escape y Macuñ."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_IMBLOQUEABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activaciones_libertadores, activar_libertadores, colocar_libertadores,
    entrada_de_libertadores, jugar_libertadores, partida_libertadores,
    responder_libertadores,
)

P0, P1 = 0, 1


class LoteLibertadores79(unittest.TestCase):
    # ------------------------------------------------------------ 2044
    def test_c2044_concede_habilidad_y_destierro(self):
        g = partida_libertadores(1)
        talisman = colocar_libertadores(g, P0, 2044, Zone.MANO)
        bene = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        victima = colocar_libertadores(g, P1, 2018, Zone.LINEA_DEFENSA)
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_libertadores(g, talisman, bene.uid)
        responder_libertadores(g)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertTrue(C.keywords_con_auras(g, bene) & KW_IMBLOQUEABLE)
        self.assertEqual(C.destino_dano_combate(g, bene), "destierro")
        acciones = activaciones_libertadores(g, bene, P0)
        self.assertTrue(acciones)
        activar_libertadores(g, bene, 1, victima.uid)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c2044_configuracion(self):
        e = entrada_de_libertadores(2044)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["resolucion_talisman"]["destino_final"], "destierro")
        hab = e["resolucion_talisman"]["programa"][0]["params"]["habilidad"]
        self.assertIn("imbloqueable", hab["keywords"])
        self.assertEqual(hab["continuas"][0]["efectos"][0]["destino"], "destierro")

    # ------------------------------------------------------------ 2077
    def test_c2077_gana_exhumar_con_aliado_valido(self):
        g = partida_libertadores(1)
        macuñ = colocar_libertadores(g, P0, 2077, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)  # Caballero
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g)
        self.assertTrue(g._tiene_exhumar(macuñ))

    def test_c2077_sin_aliado_valido_no_gana_exhumar(self):
        g = partida_libertadores(1)
        macuñ = colocar_libertadores(g, P0, 2077, Zone.CEMENTERIO)
        colocar_libertadores(g, P0, 2018, Zone.LINEA_DEFENSA)  # Bestia
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._disparar_ventana("comienzo_vigilia")
        responder_libertadores(g)
        self.assertFalse(g._tiene_exhumar(macuñ))

    def test_c2077_portador_mas2_y_no_convertible(self):
        g = partida_libertadores(1)
        portador = colocar_libertadores(g, P0, 2048, Zone.LINEA_DEFENSA)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        self.assertEqual(g.fuerza_efectiva(portador), 2 + 2)
        self.assertTrue(C.prohibido_por_verbo(g, portador, "ser_convertido"))

    def test_c2077_destierra_de_cementerio(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        mio = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        rival = colocar_libertadores(g, P1, 2018, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 1, elegir=[rival.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)
        self.assertIs(mio.zona, Zone.CEMENTERIO)

    def test_c2077_baraja_de_cementerio(self):
        g = partida_libertadores(1)
        arma = colocar_libertadores(g, P0, 2077, Zone.LINEA_APOYO)
        mio = colocar_libertadores(g, P0, 2018, Zone.CEMENTERIO)
        g.state.tp = TP.VIGILIA_LIBRE
        activar_libertadores(g, arma, 0, elegir=[mio.uid])
        self.assertIs(mio.zona, Zone.CASTILLO)

    def test_c2077_configuracion(self):
        e = entrada_de_libertadores(2077)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["programa"][0]["desde_zonas"], ["Cementerio"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "ser_convertido")
        self.assertEqual([o["id"] for o in e["activadas"][0]["opciones"]],
                         ["barajar", "desterrar"])


if __name__ == "__main__":
    unittest.main()
