"""F4 lote A4: Talismanes con `destino_final: destierro` («Al jugarlo, Destierralo»).

Cartas: #020 y #039 Caida del Alba, #138 Intervencion Divina, #192 Amanecer
Oscuro, #254/#292 Fision Nuclear, #259 Golpe Solar, #260 Supremacia Kaiju y #302
Tentaciones Divinas.

Solo se conecta la clausula de destino final, a nivel de carta (politica de
Talismanes parciales: ``Documentacion/jugabilidad/F4_ecl012.md``, Parte 2). Por
cada carta hay dos pruebas (`test_cNNN_*`):

  * ``declara_destierro``: la entrada real del catalogo declara el destino y,
    como el resto del Talisman no esta conectado, la carta NO es jugable (no se
    ofrece y `jugar` lanza GameError sin mutar nada: nunca hay un efecto falso).
  * ``destierra_al_jugarlo``: con una resolucion FIXTURE inyectada sobre la
    entrada real (``robar 1``), el Talisman se juega y va al Destierro de su
    dueno, no al Cementerio; sin la declaracion iria al Cementerio.

Ninguna carta queda con `completo_carta: true`, salvo #192, que F3 etapa 8C-2
conecta por completo, y #259, que ECL-027 P9 completa en F4_ecl027.json.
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


def preparar(numero, seed, con_resolucion=False):
    """Partida real con el Talisman en la mano de J0 y su coste pagado."""
    g = partida(seed)
    g.primer_turno = False
    d = def_de(numero)
    if con_resolucion:
        g.habilidades[d.id] = {
            **g.habilidades[d.id],
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}],
            },
        }
    relleno(g, 0, Zone.CASTILLO, 3)
    t = colocar(g, 0, numero, Zone.MANO)
    for _ in range(d.coste_oro or 0):
        g.state.oro_de_prueba(0)
    g.state.tp = TP.VIGILIA_LIBRE
    return g, t


class A4(PlantillaCartas):
    def _declara(self, numero, seed, *, completo_carta=True):
        # F4 lote L: estos Talismanes ya tienen resolucion completa; el
        # destino final impreso se conserva en la propia resolucion.
        e = self.assert_entrada(numero, completo_carta=completo_carta)
        self.assertIn("resolucion_talisman", e)
        self.assertEqual(
            e["resolucion_talisman"].get("destino_final"), "destierro")
        g, t = preparar(numero, seed)
        self.assertEqual(g.destino_final_declarado(t), "destierro")
        self.assertIn(Action.jugar(t.uid), g.acciones_legales(0))

    def _destierra(self, numero, seed):
        g, t = preparar(numero, seed, con_resolucion=True)
        self.assertIn(Action.jugar(t.uid), g.acciones_legales(0))
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIn(t, g.state.jugadores[0].destierro)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)  # el robar fixture

    def _juega_caida_y_resuelve(self, numero, seed):
        """#020/#039 ya tienen su resolucion real (F4 D.ELIGERIVAL N3)."""
        g, t = preparar(numero, seed)
        self.assertIn(Action.jugar(t.uid), g.acciones_legales(0))
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].parametro, "nombre")
        g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))
        # El OPONENTE elige: aqui «no Destierra ninguna».
        self.assertEqual(g.elecciones[0].parametro, "elige")
        self.assertEqual(g.elecciones[0].jugador, 1)
        g.aplicar(Action.elegir_opcion("no"))
        while g.elecciones:
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos[:2])))
        return g, t

    def _caida_completa(self, numero):
        e = self.assert_entrada(numero, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertIn("resolucion_talisman", e)

    def test_c020_declara_destierro_y_es_jugable(self):
        # Caida del Alba
        self._caida_completa(20)

    def test_c020_destierra_al_jugarlo(self):
        g, t = self._juega_caida_y_resuelve(20, 200)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIn(t, g.state.jugadores[0].destierro)

    def test_c039_declara_destierro_y_es_jugable(self):
        # Caida del Alba
        self._caida_completa(39)

    def test_c039_destierra_al_jugarlo(self):
        g, t = self._juega_caida_y_resuelve(39, 201)
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertIn(t, g.state.jugadores[0].destierro)

    def test_c138_declara_destierro(self):
        # Intervencion Divina
        self._declara(138, 102)

    def test_c138_destierra_al_jugarlo(self):
        self._destierra(138, 202)

    def test_c192_declara_destierro(self):
        # Amanecer Oscuro: conectada por completo en F3 etapa 8C-2 (ver
        # test_cartas_F3_prevenir_8c2.py); sigue declarando su destino final
        # a nivel de carta y ya es jugable (resolucion_talisman real).
        e = self.assert_entrada(192, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertIn("resolucion_talisman", e)
        g, t = preparar(192, 103)
        self.assertEqual(g.destino_final_declarado(t), "destierro")

    def test_c192_destierra_al_jugarlo(self):
        self._destierra(192, 203)

    def test_c254_declara_destierro(self):
        # Fision Nuclear
        self._declara(254, 104, completo_carta=False)

    def test_c254_destierra_al_jugarlo(self):
        self._destierra(254, 204)

    def test_c292_declara_destierro(self):
        # Fision Nuclear (reimpresion de #254)
        self._declara(292, 105, completo_carta=False)

    def test_c292_destierra_al_jugarlo(self):
        self._destierra(292, 205)

    def test_c259_declara_destierro(self):
        # Golpe Solar: desde ECL-027 P9 esta COMPLETA (F4_ecl027.json) y es
        # jugable; su prueba por clausula esta en test_ecl027.py. Aqui solo se
        # comprueba que la entrada real declara el destino.
        e = self.assert_entrada(259, completo_carta=True)
        self.assertEqual(e["destino_final"], "destierro")
        g, t = preparar(259, 106)
        self.assertEqual(g.destino_final_declarado(t), "destierro")

    def test_c259_destierra_al_jugarlo(self):
        self._destierra(259, 206)

    def test_c260_declara_destierro(self):
        # Supremacia Kaiju
        self._declara(260, 107)

    def test_c260_destierra_al_jugarlo(self):
        self._destierra(260, 207)

    def test_c302_declara_destierro(self):
        # Tentaciones Divinas
        self._declara(302, 108)

    def test_c302_destierra_al_jugarlo(self):
        self._destierra(302, 208)


if __name__ == "__main__":
    unittest.main(verbosity=1)
