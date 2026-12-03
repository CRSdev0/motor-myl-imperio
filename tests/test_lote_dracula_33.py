"""Lote 32 de la edicion Dracula: #1103 Martillo Sacro.

Clausulas:
* Exhumar (impresa);
* el portador gana 1 de Fuerza e Indestructible;
* en tu Vigilia, una vez por turno, Destruye un Aliado oponente de coste 2 o
  menos; si tiene Exhumar, en vez de eso lo Destierra.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    def_de_dracula, neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
MARTILLO = 1103
PORTADOR = 1152      # Aliado de coste 2
EXHUMAR = 1052       # Aliado de coste 2 con Exhumar
COSTE3 = 1149        # Aliado de coste 3


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_martillo(g):
    martillo = colocar_dracula(g, P0, MARTILLO, Zone.LINEA_APOYO)
    portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
    portador.armas.append(martillo.uid)
    return martillo, portador


def activar_sobre(g, martillo, victima):
    indice = 0 if (
        C.keywords_con_auras(g, victima, registrar=False) & KW_EXHUMAR
    ) else 1
    acc = [a for a in activaciones_dracula(g, martillo, P0)
           if a.objetivo == indice]
    elegida = acc[0]
    g.aplicar(elegida)
    responder_dracula(g, elegir=[victima.uid])


class MartilloSacro1103(PlantillaDracula):
    def test_c1103_entrada_del_catalogo(self):
        e = self.assert_entrada(1103, completo_carta=True)
        self.assertTrue(
            def_de_dracula(MARTILLO).texto_flags & KW_EXHUMAR)
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["efectos"], [
            {"tipo": "fuerza", "valor": 1},
            {"tipo": "keyword", "keyword": "indestructible"},
        ])
        exhumar, normal = e["activadas"]
        for act, filtro in (
                (exhumar, "aliado_coste_2_o_menos_con_exhumar"),
                (normal, "aliado_coste_2_o_menos_sin_exhumar")):
            self.assertEqual(act["momentos"], ["vigilia_propia"])
            self.assertTrue(act["una_vez_por_turno"])
            self.assertEqual(act["grupo_limite"], "martillo_vigilia")
            ranura = act["objetivos_declaracion"][0]
            self.assertEqual(ranura["de"], "rival")
            self.assertEqual(ranura["filtro"], filtro)
        self.assertEqual(exhumar["programa"][0]["v"], "desterrar")
        self.assertEqual(normal["programa"][0]["v"], "destruir")

    def test_c1103_portador_gana_1_e_indestructible(self):
        g = partida_dracula(110301)
        _, portador = con_martillo(g)
        self.assertEqual(g.fuerza_efectiva(portador),
                         g.db.get(portador.def_id).fuerza + 1)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False)
            & KW_INDESTRUCTIBLE)

    def test_c1103_destruye_sin_exhumar(self):
        g = partida_dracula(110302)
        martillo, _ = con_martillo(g)
        victima = poner(g, P1, PORTADOR, Zone.LINEA_DEFENSA)
        activar_sobre(g, martillo, victima)
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1103_destierra_con_exhumar(self):
        g = partida_dracula(110303)
        martillo, _ = con_martillo(g)
        victima = poner(g, P1, EXHUMAR, Zone.LINEA_DEFENSA)
        activar_sobre(g, martillo, victima)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c1103_limite_compartido_entre_los_dos_modos(self):
        g = partida_dracula(110305)
        martillo, _ = con_martillo(g)
        normal = poner(g, P1, PORTADOR, Zone.LINEA_DEFENSA)
        exhumar = poner(g, P1, EXHUMAR, Zone.LINEA_DEFENSA)
        activar_sobre(g, martillo, normal)
        self.assertIs(normal.zona, Zone.CEMENTERIO)
        acc = [a for a in activaciones_dracula(g, martillo, P0)
               if a.objetivo == 0]
        self.assertEqual(acc, [])
        self.assertIs(exhumar.zona, Zone.LINEA_DEFENSA)

    def test_c1103_no_alcanza_coste_3(self):
        g = partida_dracula(110304)
        martillo, _ = con_martillo(g)
        poner(g, P1, COSTE3, Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones_dracula(g, martillo, P0)
               if a.objetivo == 0]
        self.assertEqual(acc, [])


if __name__ == "__main__":
    unittest.main()
