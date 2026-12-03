"""F4 D.FUERZA/D.COSTE: #082 Gog.

Un test por cláusula:

* Furia (impresa);
* al entrar, HASTA dos Aliados ganan 2 de Fuerza permanentemente (0..2);
* cuando hace daño de combate, puede Barajarse a sí mismo (autocoste) para que
  un Oro no pueda ser agrupado el próximo turno.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)
from test_cartas_oleada3_fuerza import responder  # noqa: E402
from test_combate_eventos import preparar as preparar_combate  # noqa: E402

from myl.engine.cards import EFECTO_NO_AGRUPABLE  # noqa: E402

P0, P1 = 0, 1
GOG = 82
ORO = 227


def montar(seed=1900):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    gog = colocar(g, P0, GOG, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(gog)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g, gog


class Gog082(PlantillaCartas):
    def test_c082_entrada_del_catalogo(self):
        e = self.assert_entrada(GOG, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "dano_combate"])
        etb = e["programa"][0]
        ranura = etb["objetivos_declaracion"][0]
        self.assertEqual(ranura["n"], 2)
        self.assertEqual(ranura["minimo"], 0)
        fuerza = etb["pasos"][0]
        self.assertEqual(fuerza["v"], "modificar_fuerza")
        self.assertEqual(fuerza["params"]["duracion"], "permanente")
        dano = e["programa"][1]
        self.assertTrue(dano["opcional"])
        self.assertEqual(dano["coste"]["accion"], "barajar")
        self.assertTrue(dano["coste"]["fuente"])
        efecto = dano["pasos"][1]
        self.assertEqual(efecto["v"], "no_agrupable")
        self.assertEqual(efecto["params"]["ventana"], "proximo_turno")

    def test_c082_hasta_dos_aliados_ganan_2_permanente(self):
        g, gog = montar(1901)
        a1 = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a2 = colocar(g, P1, 33, Zone.LINEA_DEFENSA)
        f1, f2 = g.fuerza_efectiva(a1), g.fuerza_efectiva(a2)
        g._registrar_y_disparar_etb(gog)
        responder(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(g.fuerza_efectiva(a1), f1 + 2)
        self.assertEqual(g.fuerza_efectiva(a2), f2 + 2)

    def test_c082_solo_dos_de_tres(self):
        g, gog = montar(1902)
        a1 = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        a2 = colocar(g, P0, -1, Zone.LINEA_DEFENSA)
        a3 = colocar(g, P0, 24, Zone.RESERVA_ORO)   # no es Aliado
        f1, f2 = g.fuerza_efectiva(a1), g.fuerza_efectiva(a2)
        g._registrar_y_disparar_etb(gog)
        if g.elecciones[0].parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(
                tuple(g.elecciones[0].candidatos)))
        self.assertEqual(g.elecciones[0].maximo, 2)
        self.assertEqual(g.elecciones[0].minimo, 0)
        responder(g, elegir=[a1.uid, a2.uid])
        self.assertEqual(g.fuerza_efectiva(a1), f1 + 2)
        self.assertEqual(g.fuerza_efectiva(a2), f2 + 2)
        self.assertFalse(a3.efectos_temporales)

    def test_c082_puede_elegir_cero(self):
        g, gog = montar(1903)
        a1 = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
        f1 = g.fuerza_efectiva(a1)
        g._registrar_y_disparar_etb(gog)
        responder(g, elegir=[])
        self.assertEqual(g.fuerza_efectiva(a1), f1)

    def test_c082_dano_combate_barajarse_para_no_agrupar_un_oro(self):
        g, gog = montar(1904)
        oro = colocar(g, P0, ORO, Zone.ORO_PAGADO)
        preparar_combate(g, gog)
        g._asignar_dano()
        responder(g)
        self.assertIs(gog.zona, Zone.CASTILLO)
        claves = [e.clave for e in oro.efectos_temporales]
        self.assertIn(EFECTO_NO_AGRUPABLE, claves)
        # La ventana es el turno ordinal siguiente.
        self.assertTrue(g.state.puede_agruparse(oro, por_efecto=True)[0])

    def test_c082_dano_combate_es_opcional(self):
        g, gog = montar(1905)
        oro = colocar(g, P0, ORO, Zone.ORO_PAGADO)
        preparar_combate(g, gog)
        g._asignar_dano()
        # Rechaza la disparada opcional.
        g.aplicar(Action.elegir_cartas(()))
        responder(g)
        self.assertTrue(gog.zona.en_juego)
        self.assertFalse(oro.efectos_temporales)


if __name__ == "__main__":
    unittest.main()
