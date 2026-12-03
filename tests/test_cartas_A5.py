"""F4 lote A5 (continuas de Fuerza y keyword): #224, #145, #111, #201, #203, #271 y #216.

Un test por clausula conectada (``test_cNNN_*``, ver ``plantilla_cartas.py``).
Clausulas conectadas: la continua de Fuerza «Tus Aliados ganan 1 de Fuerza» (o
«Los Aliados que controlas», o «Si esta en tu Reserva, los Aliados que
controlas ganan 1») y, en #145 y #111, la keyword Indestructible concedida a
los Aliados propios. El resto de clausulas de estas cartas no estan conectadas
(ver ``Documentacion/jugabilidad/F4_lotes_A5_A14.md``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, PlantillaCartas, Zone, colocar, partida,
)
from test_continuas_ampliadas import aliado  # noqa: E402


def fz(g, inst):
    return g.fuerza_efectiva(inst)


def base(inst):
    return DB.get(inst.def_id).fuerza


class ContinuasFuerzaA5(PlantillaCartas):
    """Comprobaciones compartidas: el aura solo suma a los Aliados propios."""

    def _aura_fuerza(self, numero, zona, seed, *, rival_ok=True):
        g = partida(seed)
        # #201 y #145 pasan a completas en F4 oleada 3; #111 en el lote I.
        self.assert_entrada(numero, completo_carta=(numero in (201, 145, 111, 224, 216, 203)))
        fuente = colocar(g, 0, numero, zona)
        propio = aliado(g, 0)
        rival = aliado(g, 1)
        self.assertEqual(fz(g, propio), base(propio) + 1)
        self.assertEqual(fz(g, rival), base(rival))
        return g, fuente, propio

    # --- #224 Abu Simbel (Oro): «Tus Aliados ganan 1 de Fuerza» -------------

    def test_c224_entrada_del_catalogo(self):
        e = self.assert_entrada(224, completo_carta=True)
        self.assertEqual(e["continuas"][0]["efectos"], [{"tipo": "fuerza", "valor": 1}])
        self.assertEqual(e["programa"][0]["clave"], "etb:abu_simbel_devuelve_control")
        self.assertEqual(e["programa"][0]["pasos"][0]["v"], "ganar_control")
        self.assertEqual(
            [r["prohibe"] for r in e["restricciones"]],
            ["perder_habilidad", "ganar_control"])

    def test_c224_aliados_propios_ganan_1_de_fuerza(self):
        self._aura_fuerza(224, Zone.RESERVA_ORO, 2241)

    # --- #145 Llave del Abismo (Oro): Fuerza 1 e Indestructible --------------

    def test_c145_entrada_del_catalogo(self):
        e = self.assert_entrada(145, completo_carta=True)
        tipos = [ef["tipo"] for c in e["continuas"] for ef in c["efectos"]]
        self.assertEqual(tipos, ["fuerza", "keyword"])

    def test_c145_aliados_propios_ganan_1_de_fuerza(self):
        self._aura_fuerza(145, Zone.RESERVA_ORO, 1451)

    def test_c145_aliados_propios_indestructibles(self):
        g = partida(1452)
        colocar(g, 0, 145, Zone.RESERVA_ORO)
        propio = aliado(g, 0)
        rival = aliado(g, 1)
        self.assertTrue(g.es_indestructible(propio))
        self.assertFalse(g.es_indestructible(rival))

    # --- #111 Monte Meguido (Tótem): Fuerza 1 e Indestructible ----------------

    def test_c111_entrada_del_catalogo(self):
        e = self.assert_entrada(111, completo_carta=True)
        tipos = [ef["tipo"] for c in e["continuas"] for ef in c["efectos"]]
        self.assertEqual(tipos, ["fuerza", "keyword"])

    def test_c111_aliados_propios_ganan_1_de_fuerza(self):
        self._aura_fuerza(111, Zone.LINEA_APOYO, 1111)

    def test_c111_aliados_propios_indestructibles(self):
        g = partida(1112)
        colocar(g, 0, 111, Zone.LINEA_APOYO)
        propio = aliado(g, 0)
        rival = aliado(g, 1)
        self.assertTrue(g.es_indestructible(propio))
        self.assertFalse(g.es_indestructible(rival))

    # --- #201 Karakórum (Tótem): «Tus Aliados ganan 1 de Fuerza» -------------

    def test_c201_entrada_del_catalogo(self):
        # Completa desde F4 oleada 3 (D.CANT): ver test_cartas_oleada3_cant.py.
        self.assert_entrada(201, completo_carta=True)

    def test_c201_aliados_propios_ganan_1_de_fuerza(self):
        self._aura_fuerza(201, Zone.LINEA_APOYO, 2011)

    # --- #203 Arco del Triunfo (Tótem): «Los Aliados que controlas» ----------

    def test_c203_entrada_del_catalogo(self):
        self.assert_entrada(203, completo_carta=True)

    def test_c203_aliados_que_controlas_ganan_1_de_fuerza(self):
        self._aura_fuerza(203, Zone.LINEA_APOYO, 2031)

    # --- #271 Eva (Aliado): «Tus Aliados ganan 1 de Fuerza» (incluye a si misma)

    def test_c271_entrada_del_catalogo(self):
        self.assert_entrada(271, completo_carta=True)

    def test_c271_aliados_propios_ganan_1_de_fuerza_incluida_ella(self):
        g = partida(2711)
        eva = colocar(g, 0, 271, Zone.LINEA_DEFENSA)
        otro = aliado(g, 0)
        self.assertEqual(fz(g, eva), base(eva) + 1)
        self.assertEqual(fz(g, otro), base(otro) + 1)

    # --- #216 Legión de Honor (Oro): solo si está en tu Reserva ------------

    def test_c216_entrada_del_catalogo(self):
        e = self.assert_entrada(216, completo_carta=True)
        self.assertEqual(e["continuas"][0]["condiciones"],
                         [{"tipo": "en_zona", "zonas": ["Reserva de Oro"]}])

    def test_c216_en_reserva_aliados_ganan_1_de_fuerza(self):
        self._aura_fuerza(216, Zone.RESERVA_ORO, 2161)

    def test_c216_fuera_de_reserva_no_da_fuerza(self):
        g = partida(2162)
        colocar(g, 0, 216, Zone.ORO_PAGADO)
        propio = aliado(g, 0)
        self.assertEqual(fz(g, propio), base(propio))


if __name__ == "__main__":
    unittest.main()
