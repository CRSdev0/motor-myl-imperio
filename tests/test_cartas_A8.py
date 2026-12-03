"""F4 lote A8: Talismanes con `inmunidades: ["anular"]` («No puede ser Anulado»).

Cartas: #019/#038 El Gran Descenso, #042 Septimo Sello, #101 Juicio de
Metatron, #135 Despertar de Behemot y #275 Aniquilar Titanes.

Las cuatro primeras se completaron en el lote K (F4_batchK.json) y tienen su
suite por clausula en `test_c019_gran_descenso.py`, `test_c042_septimo_sello.py`,
`test_c101_juicio_metatron.py` y `test_c135_despertar_behemot.py`. Aqui queda la
prueba COMPARTIDA de la inmunidad a Anular:

  * `test_cNNN_no_puede_ser_anulado`: con una resolucion FIXTURE (`robar 1`)
    sobre la entrada real y un Talisman anulador fixture del rival en el Paso D,
    la jugada es inmune (el anulador no se ofrece, la jugada se resuelve); sin
    la declaracion el anulador si se ofrece (contraste).
  * `test_cNNN_entrada`: la entrada real declara la inmunidad y, si esta
    completa, su resolucion; #275 sigue parcial (solo inmunidad) y conserva la
    comprobacion de que NO es jugable.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, def_de, partida, relleno,
)
from myl.engine import Action, GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.test_anular import anulador, pasar_ventanas, ventana  # noqa: E402

#: Talismanes del lote K: ya tienen resolucion completa.
COMPLETAS = (19, 38, 42, 101, 135)


def preparar(numero, seed, con_resolucion=False, sin_inmunidad=False):
    """Partida real con el Talisman en la mano de J0 y su coste pagado."""
    g = partida(seed)
    g.primer_turno = False
    g.modo_ventana_respuesta = "siempre"
    d = def_de(numero)
    entrada = dict(g.habilidades[d.id])
    if sin_inmunidad:
        entrada.pop("inmunidades")
    if con_resolucion:
        entrada["resolucion_talisman"] = {
            "objetivos_declaracion": [],
            "programa": [{"v": "robar", "params": {"n": 1}}],
        }
    g.habilidades[d.id] = entrada
    relleno(g, 0, Zone.CASTILLO, 3)
    t = colocar(g, 0, numero, Zone.MANO)
    for _ in range(d.coste_oro or 0):
        g.state.oro_de_prueba(0)
    g.state.tp = TP.VIGILIA_LIBRE
    return g, t


class A8(PlantillaCartas):
    def _completa(self, numero, seed):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertIn("resolucion_talisman", e)
        g, t = preparar(numero, seed)
        self.assertEqual(g._declaracion_anulacion(t)[1], frozenset({"anular"}))
        self.assertTrue(g.puede_jugar_carta(0, t)[0])

    def _parcial(self, numero, seed):
        # F4 lote L: #275 ya tiene resolucion completa; conserva la inmunidad.
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(e["inmunidades"], ["anular"])
        self.assertIn("resolucion_talisman", e)
        g, t = preparar(numero, seed)
        self.assertEqual(g._declaracion_anulacion(t)[1], frozenset({"anular"}))
        # La oferta real en Vigilia se prueba en test_cartas_batchL; aqui
        # basta con que la resolucion exista y la inmunidad se conserve.

    def _inmune(self, numero, seed):
        # Contraste: sin la declaracion, el rival SI puede anularlo.
        g, t = preparar(numero, seed, con_resolucion=True, sin_inmunidad=True)
        a = anulador(g, 1)
        g.aplicar(Action.jugar(t.uid))
        self.assertIsNotNone(ventana(g))
        self.assertIn(Action.jugar(a.uid), g.acciones_legales(1))
        # Con la declaracion de la carta real: inmune.
        g, t = preparar(numero, seed + 1, con_resolucion=True)
        a = anulador(g, 1)
        g.aplicar(Action.jugar(t.uid))
        marco = g.en_curso[-1]
        self.assertIn("anular", marco.inmunidades_fijadas)
        self.assertNotIn(Action.jugar(a.uid), g.acciones_legales(1))
        self.assertEqual(g.puede_anular_marco(marco), (False, "inmunidad"))
        pasar_ventanas(g)
        self.assertEqual(g.state.log.of_type("jugada_anulada"), [])
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)  # el robar fixture

    def test_c019_entrada(self):
        # El Gran Descenso
        self._completa(19, 300)

    def test_c019_no_puede_ser_anulado(self):
        self._inmune(19, 400)

    def test_c038_entrada(self):
        # El Gran Descenso (reimpresion de #019)
        self._completa(38, 301)

    def test_c038_no_puede_ser_anulado(self):
        self._inmune(38, 402)

    def test_c042_entrada(self):
        # Septimo Sello
        self._completa(42, 302)

    def test_c042_no_puede_ser_anulado(self):
        self._inmune(42, 404)

    def test_c101_entrada(self):
        # Juicio de Metatron
        self._completa(101, 303)

    def test_c101_no_puede_ser_anulado(self):
        self._inmune(101, 406)

    def test_c135_entrada(self):
        # Despertar de Behemot
        self._completa(135, 304)

    def test_c135_no_puede_ser_anulado(self):
        self._inmune(135, 408)

    def test_c275_entrada_solo_inmunidad(self):
        # Aniquilar Titanes sigue parcial: solo la inmunidad.
        self._parcial(275, 305)

    def test_c275_no_puede_ser_anulado(self):
        self._inmune(275, 410)


if __name__ == "__main__":
    unittest.main(verbosity=1)
