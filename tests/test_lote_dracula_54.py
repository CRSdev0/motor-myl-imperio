"""Lote 53 de la edicion Dracula: #1043 STRIGOI."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    DB_DRACULA, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
STRIGOI = 1043
COSTE2 = 1152
COSTE3 = 1156


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def en_vigilia(g, jugador=0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class Strigoi1043(PlantillaDracula):
    def test_c1043_entrada_del_catalogo(self):
        e = self.assert_entrada(STRIGOI, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        self.assertEqual(e["programa"][1]["cuando"], {"causante": "rival"})
        ids = [o["id"] for o in e["activadas"][0]["opciones"]]
        self.assertEqual(ids, ["descartar", "destruir"])
        self.assertTrue(
            e["activadas"][0]["opciones"][1]["coste"]["excluye_fuente"])

    def test_c1043_etb_destierra_carta_de_coste_3(self):
        g = partida_dracula(1043001)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.MANO)
        victima = poner(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        jugar_dracula(g, strigoi)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c1043_etb_no_destierra_coste_4(self):
        g = partida_dracula(1043002)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.MANO)
        caro = poner(g, P1, 1125, Zone.LINEA_APOYO)   # Totem coste 5
        jugar_dracula(g, strigoi)
        responder_dracula(g)
        self.assertIs(caro.zona, Zone.LINEA_APOYO)

    def test_c1043_salida_por_efecto_oponente(self):
        g = partida_dracula(1043003)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        fuente = poner(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, COSTE3, Zone.LINEA_DEFENSA)
        E.destruir(g, P1, 1, carta=strigoi.uid, a="rival", fuente=fuente)
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(strigoi.zona, Zone.CEMENTERIO)
        self.assertIs(victima.zona, Zone.DESTIERRO)

    def test_c1043_salida_por_efecto_propio_no_dispara(self):
        g = partida_dracula(1043004)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        fuente = poner(g, P0, COSTE2, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        E.destruir(g, P0, 1, carta=strigoi.uid, a="propio", fuente=fuente)
        responder_dracula(g)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)

    def test_c1043_activada_descarta_para_buscar(self):
        g = partida_dracula(1043005)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        descarte = poner(g, P0, COSTE2, Zone.MANO)
        c1 = poner(g, P1, COSTE2, Zone.CASTILLO)
        c2 = poner(g, P1, COSTE3, Zone.CASTILLO)
        en_vigilia(g, P0)
        activar_dracula(g, strigoi, 0, opcion="rival",
                        elegir=[c1.uid, c2.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

    def test_c1043_activada_destruye_otra_carta(self):
        g = partida_dracula(1043006)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        otra = poner(g, P0, COSTE2, Zone.LINEA_DEFENSA)
        c1 = poner(g, P1, COSTE2, Zone.CASTILLO)
        c2 = poner(g, P1, COSTE3, Zone.CASTILLO)
        en_vigilia(g, P0)
        activar_dracula(g, strigoi, 1, opcion="rival",
                        elegir=[c1.uid, c2.uid])
        self.assertIs(otra.zona, Zone.CEMENTERIO)
        self.assertIs(strigoi.zona, Zone.LINEA_DEFENSA)

    def test_c1043_destruir_no_ofrece_la_propia_fuente(self):
        g = partida_dracula(1043007)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        en_vigilia(g, P0)
        self.assertFalse([a for a in activaciones_dracula(g, strigoi)
                          if a.objetivo == 1])

    def test_c1043_busqueda_de_distinto_nombre(self):
        g = partida_dracula(1043008)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        poner(g, P0, COSTE2, Zone.MANO)
        a = poner(g, P1, COSTE2, Zone.CASTILLO)
        b = poner(g, P1, COSTE2, Zone.CASTILLO)
        c = poner(g, P1, COSTE3, Zone.CASTILLO)
        en_vigilia(g, P0)
        activar_dracula(g, strigoi, 0, opcion="rival",
                        elegir=[a.uid, c.uid])
        desterradas = [x for x in (a, b, c) if x.zona is Zone.DESTIERRO]
        self.assertEqual(len(desterradas), 2)
        self.assertEqual(len({DB_DRACULA.get(x.def_id).nombre
                              for x in desterradas}), 2)

    def test_c1043_una_vez_por_turno(self):
        g = partida_dracula(1043009)
        strigoi = colocar_dracula(g, P0, STRIGOI, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(strigoi)
        poner(g, P0, COSTE2, Zone.MANO)
        c1 = poner(g, P1, COSTE2, Zone.CASTILLO)
        c2 = poner(g, P1, COSTE3, Zone.CASTILLO)
        en_vigilia(g, P0)
        activar_dracula(g, strigoi, 0, opcion="rival",
                        elegir=[c1.uid, c2.uid])
        self.assertFalse(activaciones_dracula(g, strigoi))


if __name__ == "__main__":
    unittest.main()
