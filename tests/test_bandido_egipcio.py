"""#127 El Bandido Egipcio: buscar dos Oros y prohibir ACTIVAR los Oros.

La restricción es continua, de alcance «ambos» y con ``prohibe: activar``. No
suprime las habilidades disparadas: un Oro bajo el Bandido sigue disparando su
«cuando entra en juego». Las pruebas unitarias viven aquí; la suite histórica
``test_bandido_127.py`` conserva el recorrido completo del ETB y del ataque.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "tests"))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida,
)
from myl.engine import continuas as C  # noqa: E402


def poner(g, jugador, numero, zona):
    inst = colocar(g, jugador, numero, zona)
    if zona.en_juego:
        g.registrar_habilidades_de(inst)
    return inst


class BandidoEgipcio127(PlantillaCartas):
    def test_c127_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(127, completo_carta=True)
        self.assertEqual(len(e["programa"]), 2)
        self.assertEqual(e["restricciones"][0]["prohibe"], "activar")

    def test_c127_prohibe_activar_los_oros_de_ambos_controladores(self):
        g = partida(401)
        poner(g, 0, 127, Zone.LINEA_DEFENSA)
        corona0 = poner(g, 0, 113, Zone.RESERVA_ORO)
        corona1 = poner(g, 1, 113, Zone.RESERVA_ORO)
        clave = g.habilidades[corona0.def_id]["activadas"][0]["clave"]
        puede0, motivo0 = g.puede_activar_habilidad(corona0, clave)
        puede1, motivo1 = g.puede_activar_habilidad(corona1, clave)
        self.assertFalse(puede0, motivo0)
        self.assertFalse(puede1, motivo1)
        self.assertIn("Bandido", motivo0)

    def test_c127_sin_el_bandido_el_oro_activa(self):
        g = partida(402)
        corona = poner(g, 0, 113, Zone.RESERVA_ORO)
        clave = g.habilidades[corona.def_id]["activadas"][0]["clave"]
        self.assertTrue(g.puede_activar_habilidad(corona, clave)[0])

    def test_c127_no_alcanza_a_los_aliados(self):
        g = partida(403)
        poner(g, 0, 127, Zone.LINEA_DEFENSA)
        aliado = poner(g, 0, 123, Zone.LINEA_DEFENSA)
        clave = g.habilidades[aliado.def_id]["activadas"][0]["clave"]
        self.assertTrue(g.puede_activar_habilidad(aliado, clave)[0])

    def test_c127_no_suprime_las_habilidades_disparadas_de_los_oros(self):
        g = partida(404)
        poner(g, 0, 127, Zone.LINEA_DEFENSA)
        oro = poner(g, 0, 212, Zone.RESERVA_ORO)   # Tetramorfo: ETB «Roba una»
        self.assertTrue(C.puede_disparar_habilidades(g, oro)[0])
        self.assertEqual(C.restricciones_sobre(g, oro, "disparar"), [])
        self.assertFalse(C.puede_activar_habilidades(g, oro)[0])

    def test_c127_la_restriccion_cesa_al_salir_del_juego(self):
        g = partida(405)
        bandido = poner(g, 0, 127, Zone.LINEA_DEFENSA)
        corona = poner(g, 0, 113, Zone.RESERVA_ORO)
        clave = g.habilidades[corona.def_id]["activadas"][0]["clave"]
        self.assertFalse(g.puede_activar_habilidad(corona, clave)[0])
        g.st.mover(bandido, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(g.puede_activar_habilidad(corona, clave)[0])


if __name__ == "__main__":
    unittest.main()
