"""F4 D.FILTRO: #168 Purificar Alma.

Un test por cláusula:

* elige un tipo de carta (5 tipos);
* elige si las Baraja o las Destierra (AMB-053);
* «todas las cartas de ese tipo de los Cementerios de los jugadores» incluye
  los dos Cementerios y respeta el tipo (no toca otros tipos);
* sin cartas de ese tipo no hace nada (en la medida de lo posible).

Interpretación de IA (EDE), no ruling oficial. Ver
`Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md` (AMB-053).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

P0, P1 = 0, 1


def montar(seed=1150):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 6)
    relleno(g, P1, Zone.CASTILLO, 6)
    return g


class PurificarAlma168(PlantillaCartas):
    def _preparar(self, seed):
        g = montar(seed)
        t = colocar(g, P0, 168, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        return g, t

    def test_c168_entrada_del_catalogo(self):
        e = self.assert_entrada(168, completo_carta=True)
        res = e["resolucion_talisman"]
        self.assertEqual(res["elige"], 1)
        modos = res["modos_declaracion"]
        self.assertEqual(len(modos), 10)
        ids = [m["id"] for m in modos]
        for tipo in ("aliado", "arma", "totem", "talisman", "oro"):
            self.assertIn(f"{tipo}_barajar", ids)
            self.assertIn(f"{tipo}_desterrar", ids)
        por_id = {m["id"]: m for m in modos}
        barajar = por_id["aliado_barajar"]["programa"][0]
        self.assertEqual(barajar["v"], "barajar")
        self.assertTrue(barajar["params"]["todas"])
        self.assertEqual(barajar["params"]["objetivo"], "cementerio")
        self.assertEqual(barajar["params"]["de"], "cualquiera")
        self.assertEqual(barajar["params"]["filtro"], "aliado")
        desterrar = por_id["aliado_desterrar"]["programa"][0]
        self.assertEqual(desterrar["v"], "desterrar")
        self.assertTrue(desterrar["params"]["todas"])
        self.assertEqual(desterrar["params"]["zonas"], ["cementerio"])
        self.assertEqual(desterrar["params"]["a"], "ambos")

    def test_c168_baraja_todas_las_del_tipo_de_los_dos_cementerios(self):
        g, t = self._preparar(1151)
        a0 = colocar(g, P0, 77, Zone.CEMENTERIO)        # Aliado
        a1 = colocar(g, P1, 158, Zone.CEMENTERIO)       # Aliado
        otro = colocar(g, P0, 24, Zone.CEMENTERIO)      # Talisman
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(g.elecciones[0].parametro, "_modo_talisman")
        self.assertEqual(len(g.elecciones[0].opciones), 10)
        g.aplicar(Action.elegir_opcion("aliado_barajar"))
        self.assertFalse(g.elecciones)
        self.assertIs(a0.zona, Zone.CASTILLO)
        self.assertIs(a1.zona, Zone.CASTILLO)
        self.assertIn(a0, g.state.jugadores[P0].castillo)
        self.assertIn(a1, g.state.jugadores[P1].castillo)
        self.assertIs(otro.zona, Zone.CEMENTERIO)

    def test_c168_destierra_todas_las_del_tipo_de_los_dos_cementerios(self):
        g, t = self._preparar(1152)
        a0 = colocar(g, P0, 77, Zone.CEMENTERIO)
        a1 = colocar(g, P1, 158, Zone.CEMENTERIO)
        otro = colocar(g, P0, 24, Zone.CEMENTERIO)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("aliado_desterrar"))
        self.assertIs(a0.zona, Zone.DESTIERRO)
        self.assertIs(a1.zona, Zone.DESTIERRO)
        self.assertIs(otro.zona, Zone.CEMENTERIO)

    def test_c168_no_toca_otros_tipos(self):
        g, t = self._preparar(1153)
        arma = colocar(g, P0, 141, Zone.CEMENTERIO)     # Arma
        aliado = colocar(g, P0, 77, Zone.CEMENTERIO)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("arma_desterrar"))
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c168_regresion_no_alcanza_a_la_carta_que_se_esta_jugando(self):
        # REG: un Talisman jugado desde el Cementerio no puede ser candidato de
        # su propio efecto (DAR 6.34-36). Antes solo se filtraba la Mano y
        # `desterrar todas` lo alcanzaba -> ErrorDeInvariante en partidas reales.
        from myl.engine import efectos as E

        g = montar(1155)
        fuente = colocar(g, P0, 168, Zone.CEMENTERIO)
        fuente.jugandose = True
        otro = colocar(g, P0, 168, Zone.CEMENTERIO)
        movidas = E.desterrar(g, P0, zonas=("cementerio",), todas=True,
                              filtro="talisman", fuente=fuente)
        self.assertEqual(movidas, [otro.uid])
        self.assertIs(fuente.zona, Zone.CEMENTERIO)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c168_sin_cartas_de_ese_tipo_no_hace_nada(self):
        g, t = self._preparar(1154)
        otro = colocar(g, P0, 24, Zone.CEMENTERIO)      # Talisman
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_opcion("oro_barajar"))
        self.assertFalse(g.elecciones)
        self.assertIs(otro.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
