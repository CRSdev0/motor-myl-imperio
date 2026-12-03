"""F4 D.COMPUESTA/D.CANT: #022 El Arca (cláusulas nuevas).

* Al entrar, elige Robar dos o pagar un Oro para buscar un Oro del Castillo y
  ponerlo en tu Oro Pagado (modos con coste propio).
* En tu Fase Final, Baraja hasta dos cartas de los Cementerios por cada Tótem
  que controles (cantidad dinámica con multiplicador).

La activada de prevenir ya estaba. Interpretación de IA (EDE).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ARCA = 22
ORO = 212
TOTEM = 200       # Stonehenge
ALIADO = 158


def montar(seed):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def aceptar(g):
    if g.elecciones and g.elecciones[0].parametro == "declaracion_disparadores":
        g.aplicar(Action.elegir_cartas(tuple(g.elecciones[0].candidatos)))


def avanzar(g, modo=None, limite=10):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(modo or e.opciones[0]))
            modo = None
            continue
        n = max(e.minimo, 1) if e.clave.startswith("buscar") else e.minimo
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:n])))


class ElArca022(PlantillaCartas):
    def test_c022_robar_dos(self):
        g = montar(1960)
        arca = colocar(g, P0, ARCA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(arca.uid))
        avanzar(g, modo="robar_dos")
        # -1 (Arca) +2 (robo)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)

    def test_c022_pagar_un_oro_para_buscar_un_oro(self):
        g = montar(1961)
        arca = colocar(g, P0, ARCA, Zone.MANO)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        for _ in range(3):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(arca.uid))
        avanzar(g, modo="pagar_oro_y_buscar")
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c022_fase_final_baraja_dos_por_cada_totem(self):
        g = montar(1962)
        arca = colocar(g, P0, ARCA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(arca)
        colocar(g, P0, TOTEM, Zone.LINEA_APOYO)     # 2 Tótems con el Arca
        for _ in range(6):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        cem = len(g.state.jugadores[P1].cementerio)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        aceptar(g)
        e = g.elecciones[0]
        self.assertEqual(e.clave, "barajar:0:cementerio:cualquiera")
        self.assertEqual((e.minimo, e.maximo), (0, 4))   # 2 Tótems x 2
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:4])))
        avanzar(g)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), cem - 4)

    def test_c022_con_un_totem_solo_dos(self):
        g = montar(1963)
        arca = colocar(g, P0, ARCA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(arca)
        for _ in range(3):
            colocar(g, P1, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.INICIO_FASE_FINAL
        g.auto_avanzar()
        aceptar(g)
        e = g.elecciones[0]
        self.assertEqual(e.clave, "barajar:0:cementerio:cualquiera")
        self.assertEqual((e.minimo, e.maximo), (0, 2))

    def test_c022_entry_del_catalogo(self):
        e = self.assert_entrada(ARCA, completo_carta=True)
        etb = e["programa"][0]
        self.assertTrue(etb["opcional"])
        modos = etb["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos],
                         ["robar_dos", "pagar_oro_y_buscar"])
        self.assertEqual(modos[1]["coste"], {"tipo": "oro", "n": 1})
        fase = e["programa"][1]
        self.assertEqual(fase["evento"], "fase_final")
        self.assertEqual(
            fase["pasos"][0]["params"]["n"]["multiplicador"], 2)


if __name__ == "__main__":
    unittest.main()
