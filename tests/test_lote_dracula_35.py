"""Lote 34 de la edicion Dracula: #1117 Falso Infante.

Clausulas:
* Exhumar (impresa);
* reduce su coste en un Oro por cada carta con Exhumar que controles, hasta un
  minimo de 1;
* en tu Fase Final, Destierra una carta del fondo de un Castillo y hasta una
  carta de un Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
INFANTE = 1117
EXH1 = 1052          # Aliado coste 2 con Exhumar
EXH2 = 1001          # Aliado coste 3 con Exhumar
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


class FalsoInfante1117(PlantillaDracula):
    def test_c1117_entrada_del_catalogo(self):
        e = self.assert_entrada(1117, completo_carta=True)
        self.assertTrue(
            def_de_dracula(INFANTE).texto_flags & KW_EXHUMAR)
        coste = e["coste_propio"][0]
        self.assertEqual(coste["efecto"], "reducir")
        self.assertEqual(coste["por_cada"],
                         {"contar": "controladas_filtro",
                          "filtro": "con_exhumar"})
        self.assertEqual(coste["minimo"], 1)
        fase = e["programa"][0]
        self.assertEqual(fase["evento"], "fase_final")
        self.assertEqual(fase["turno"], "propio")
        opciones = fase["modos_declaracion"]
        self.assertEqual([o["id"] for o in opciones], ["propio", "rival"])
        for o in opciones:
            (objetivo,) = o["objetivos_declaracion"]
            self.assertEqual((objetivo["zonas"], objetivo["de"]), (["cementerio"], "cualquiera"))
            self.assertEqual((objetivo["minimo"], objetivo["n"]), (0, 1))
            final = o["pasos"][1]
            self.assertEqual(final, {"v":"desterrar",
                                     "params":{"carta":{"ref":objetivo["clave"]}}})

    def test_c1117_reduce_por_cada_exhumar(self):
        g = partida_dracula(111701)
        poner(g, P0, EXH1, Zone.LINEA_DEFENSA)
        poner(g, P0, EXH2, Zone.LINEA_DEFENSA)
        infante = colocar_dracula(g, P0, INFANTE, Zone.MANO)
        self.assertEqual(g.coste_efectivo(infante), 1)

    def test_c1117_sin_exhumar_cuesta_impreso(self):
        g = partida_dracula(111702)
        infante = colocar_dracula(g, P0, INFANTE, Zone.MANO)
        self.assertEqual(g.coste_efectivo(infante),
                         g.db.get(infante.def_id).coste_oro)

    def test_c1117_fase_final_destierra_fondo_y_cementerio(self):
        g = partida_dracula(111703)
        colocar_dracula(g, P0, INFANTE, Zone.LINEA_DEFENSA)
        con_castillo(g, P1, 5)
        fondo = list(g.state.jugadores[1].castillo)[-1]
        cem = con_cementerio(g, P0, 1, excluir=(INFANTE,))
        g.state.turno_de = P0
        g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, opcion="rival", elegir=[cem[0].uid])
        self.assertIs(fondo.zona, Zone.DESTIERRO)
        self.assertIs(cem[0].zona, Zone.DESTIERRO)

    def test_c1117_puede_desterrar_cero_del_cementerio(self):
        g = partida_dracula(111704)
        colocar_dracula(g, P0, INFANTE, Zone.LINEA_DEFENSA)
        con_castillo(g, P1, 5)
        fondo = list(g.state.jugadores[1].castillo)[-1]
        cem = con_cementerio(g, P0, 1, excluir=(INFANTE,))
        g.state.turno_de = P0
        g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g._disparar_ventana("fase_final")
        responder_dracula(g, opcion="rival", vaciar=True)
        self.assertIs(fondo.zona, Zone.DESTIERRO)
        self.assertIs(cem[0].zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
