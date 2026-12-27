"""Lote 3 de Libertadores: reimpresiones con programa ya implementado.

* 2010 / 2176 El Caleuche — respuesta con tres modos.
* 2198 Miguel Grau — ETB de Cementerios y autocoste Barajarlo.
* 2013 Ciudad de los Césares — ETB/salida y activada de tres opciones.
* 2035 Tesoro de los Césares — ETB de mirada y activada de nombrar.
* 2245 Carcosa — ETB, comienzos de turno y salida.

Los programas se reutilizan de la entrada ya probada de la edicion de origen;
aqui se comprueba que la copia carga y resuelve sus clausulas con el catalogo
de Libertadores.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone  # noqa: E402
from plantilla_libertadores import (  # noqa: E402
    activar_libertadores, colocar_libertadores, entrada_de_libertadores,
    jugar_libertadores, partida_libertadores, responder_libertadores,
)

P0, P1 = 0, 1


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteLibertadores03(unittest.TestCase):
    # ------------------------------------------------------ 2010 / 2176
    def _probar_caleuche(self, numero):
        g = partida_libertadores(1)
        caleuche = colocar_libertadores(g, P0, numero, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        _oro(g, P0, 1)
        jugar_libertadores(g, caleuche)
        responder_libertadores(g, opcion="baraja_roba", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)
        e = entrada_de_libertadores(numero)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertEqual(len(e["resolucion_talisman"]["modos_declaracion"]), 3)

    def test_c2010_caleuche_tres_modos_y_baraja_roba(self):
        self._probar_caleuche(2010)

    def test_c2176_caleuche_reimpresion(self):
        self._probar_caleuche(2176)

    # ------------------------------------------------------------ 2198
    def test_c2198_etb_baraja_tres_de_cementerios_y_roba_dos(self):
        g = partida_libertadores(1)
        grau = colocar_libertadores(g, P0, 2198, Zone.MANO)
        a = colocar_libertadores(g, P0, 2001, Zone.CEMENTERIO)
        b = colocar_libertadores(g, P1, 2001, Zone.CEMENTERIO)
        c = colocar_libertadores(g, P0, 2045, Zone.CEMENTERIO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        _oro(g, P0, 1)
        jugar_libertadores(g, grau)
        responder_libertadores(g, elegir=[a.uid, b.uid, c.uid])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(c.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2198_barajarlo_para_destruir_coste_2(self):
        g = partida_libertadores(1)
        grau = colocar_libertadores(g, P0, 2198, Zone.LINEA_DEFENSA)
        barata = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        activar_libertadores(g, grau, elegir=[barata.uid])
        responder_libertadores(g, elegir=[barata.uid])
        self.assertIs(grau.zona, Zone.CASTILLO)
        self.assertIs(barata.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------ 2013
    def test_c2013_etb_baraja_oponente_y_roba_dos(self):
        g = partida_libertadores(1)
        ciudad = colocar_libertadores(g, P0, 2013, Zone.MANO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        _oro(g, P0, 2)
        jugar_libertadores(g, ciudad)
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c2013_salida_repite_barajar_y_robar(self):
        g = partida_libertadores(1)
        ciudad = colocar_libertadores(g, P0, 2013, Zone.LINEA_APOYO)
        for _ in range(5):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g._registrar_y_disparar_etb(ciudad)
        responder_libertadores(g)
        objetivo = colocar_libertadores(g, P1, 2045, Zone.LINEA_DEFENSA)
        g.destruir_varias([ciudad], razon="test")
        responder_libertadores(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 4)

    def test_c2013_activada_tres_opciones(self):
        e = entrada_de_libertadores(2013)
        act = e["activadas"][0]
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["barajar_y_anular", "barajar_y_desterrar",
                          "oro_y_anular"])
        self.assertTrue(act["una_vez_por_turno"])

    # ------------------------------------------------------------ 2035
    def test_c2035_etb_mira_y_pone_dos_en_mano(self):
        e = entrada_de_libertadores(2035)
        paso = e["programa"][0]["pasos"][0]
        self.assertEqual(paso["v"], "mirar")
        # «Pon dos en tu mano y ordena el resto»: el resto se queda en el tope.
        self.assertEqual(paso["params"]["destinos"], ["mano", "mano"])
        self.assertNotIn("reparto_tope_fondo", paso["params"])

    def test_c2035_activada_baraja_para_nombrar(self):
        e = entrada_de_libertadores(2035)
        act = e["activadas"][0]
        self.assertEqual(act["coste"], {"tipo": "accion", "accion": "barajar",
                                        "n": 1})
        self.assertEqual(act["programa"][0]["v"], "nombrar")
        self.assertEqual(act["programa"][0]["params"]["coste_extra"], 1)

    # ------------------------------------------------------------ 2245
    def test_c2245_etb_destierra_carta_que_no_sea_oro_y_roba(self):
        g = partida_libertadores(1)
        carcosa = colocar_libertadores(g, P0, 2245, Zone.LINEA_APOYO)
        objetivo = colocar_libertadores(g, P1, 2001, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_libertadores(g, P0, 2001, Zone.CASTILLO)
        g._registrar_y_disparar_etb(carcosa)
        responder_libertadores(g, opcion="desterrar_no_oro",
                               elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c2245_comienzo_turno_oponente_repite(self):
        e = entrada_de_libertadores(2245)
        claves = {(p["evento"], p.get("turno")): p["clave"]
                  for p in e["programa"]}
        self.assertIn(("comienzo_turno", "oponente"), claves)
        self.assertIn(("comienzo_turno", "propio"), claves)

    def test_c2245_comienzo_propio_oponente_bota_cuatro(self):
        e = entrada_de_libertadores(2245)
        paso = next(p for p in e["programa"]
                    if p["evento"] == "comienzo_turno"
                    and p.get("turno") == "propio")
        self.assertEqual(paso["pasos"][0]["v"], "botar")
        self.assertEqual(paso["pasos"][0]["params"]["n"], 4)

    def test_c2245_salida_oponente_bota_cuatro(self):
        g = partida_libertadores(1)
        carcosa = colocar_libertadores(g, P0, 2245, Zone.LINEA_APOYO)
        for _ in range(6):
            colocar_libertadores(g, P1, 2001, Zone.CASTILLO)
        g.destruir_varias([carcosa], razon="test")
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)


if __name__ == "__main__":
    unittest.main()
