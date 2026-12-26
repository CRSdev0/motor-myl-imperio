"""Lote 13 de la edicion Dracula: Lucy Westenra y Plaga de Ratas.

* #1073 LUCY WESTENRA — Exhumar; ETB opcional convierte una carta de coste 1 o
  menos en un Aliado Sombra de Fuerza 0 sin habilidad y gana su control; los
  Aliados oponentes pierden Indesterrable.
* #1109 PLAGA DE RATAS — ETB opcional busca una copia en Castillo o Cementerio
  y la juega sin pagar; activada que la Destruye para barajar hasta dos de los
  Cementerios o dar +1 permanente a un Aliado.

Interpretacion conservadora (texto literal), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, activar_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE  # noqa: E402

P0, P1 = 0, 1

ALIADO = 1152          # coste 2 / Fuerza 2
COSTE1 = 1090          # Sir Peter Hawkins, coste 1
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


class LucyWestenra1073(PlantillaDracula):
    def test_c1073_entrada_del_catalogo(self):
        e = self.assert_entrada(1073, completo_carta=True)
        (etb,) = e["programa"]
        self.assertTrue(etb["opcional"])
        conv = etb["pasos"][0]["params"]
        self.assertEqual(conv["a"], "aliado")
        self.assertEqual(conv["fuerza"], 0)
        self.assertEqual(conv["raza"], "Sombra")
        self.assertTrue(conv["sin_habilidad"])

    def test_c1073_convierte_y_gana_el_control(self):
        g = partida_dracula(107301)
        victima = poner(g, P1, COSTE1, Zone.LINEA_DEFENSA)
        lucy = colocar_dracula(g, P0, 1073, Zone.MANO)
        jugar_dracula(g, lucy)
        responder_dracula(g, elegir=[victima.uid])
        self.assertEqual(victima.jugador_de_juego, P0)
        self.assertEqual(g.state.tipo_efectivo(victima).value, "Aliado")
        self.assertEqual(g.state.definicion_efectiva(victima).fuerza, 0)
        self.assertTrue(C.silenciada(g, victima))

    def test_c1073_oponentes_pierden_indesterrable(self):
        g = partida_dracula(107302)
        colocar_dracula(g, P0, 1073, Zone.LINEA_DEFENSA)
        victima = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        victima.texto_flags |= KW_INDESTERRABLE
        self.assertFalse(
            C.keywords_con_auras(g, victima, registrar=False)
            & KW_INDESTERRABLE)


class PlagaDeRatas1109(PlantillaDracula):
    def test_c1109_entrada_del_catalogo(self):
        e = self.assert_entrada(1109, completo_carta=True)
        (disparo,) = e["programa"]
        self.assertTrue(disparo["opcional"])
        castillo, cementerio = disparo["modos_declaracion"]
        self.assertEqual([castillo["id"], cementerio["id"]],
                         ["castillo_propio", "cementerio_propio"])
        privado = castillo["pasos"][0]["params"]
        publico = cementerio["pasos"][0]["params"]
        self.assertEqual(privado["filtro"], "mismo_nombre")
        self.assertNotIn("carta", privado)
        self.assertEqual(publico["filtro"], "nombre_plaga_ratas_exacto")
        self.assertEqual(publico["carta"], {"ref": "plaga_cem"})
        (ranura,) = cementerio["objetivos_declaracion"]
        self.assertEqual((ranura["clave"], ranura["de"], ranura["zonas"]),
                         ("plaga_cem", "propio", ["cementerio"]))
        self.assertEqual((ranura["minimo"], ranura["n"]), (1, 1))
        for buscar in (privado, publico):
            self.assertEqual(buscar["destino"], "jugar")
            self.assertTrue(buscar["sin_pagar_coste_impreso"])
        (act,) = e["activadas"]
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["barajar", "fuerza"])

    def test_c1109_etb_busca_una_copia_y_la_juega_sin_pagar(self):
        g = partida_dracula(110901)
        copia = colocar_dracula(g, P0, 1109, Zone.CEMENTERIO)
        plaga = colocar_dracula(g, P0, 1109, Zone.MANO)
        jugar_dracula(g, plaga)
        # Acepta la disparada opcional.
        e = g.elecciones[0]
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        # Elige el origen Cementerio si se ofrece y luego la copia.
        if g.elecciones and g.elecciones[0].tipo.value == "opcion":
            opcion = ("cementerio_propio"
                      if "cementerio_propio" in g.elecciones[0].opciones
                      else g.elecciones[0].opciones[0])
            g.aplicar(Action.elegir_opcion(opcion))
        responder_dracula(g, elegir=[copia.uid])
        self.assertIs(copia.zona, Zone.LINEA_DEFENSA)
        self.assertIs(plaga.zona, Zone.LINEA_DEFENSA)

    def test_c1109_activada_baraja_dos_de_los_cementerios(self):
        g = partida_dracula(110902)
        plaga = colocar_dracula(g, P0, 1109, Zone.LINEA_DEFENSA)
        propios = relleno_dracula(g, P0, Zone.CEMENTERIO, 2, excluir=(1109,))
        con_castillo(g, P0, 4, excluir=(1109,))
        activar_dracula(g, plaga, 0, *uids(propios))
        self.assertIs(plaga.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)

    def test_c1109_activada_da_1_permanente_a_un_aliado(self):
        g = partida_dracula(110903)
        plaga = colocar_dracula(g, P0, 1109, Zone.LINEA_DEFENSA)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        base = g.db.get(aliado.def_id).fuerza
        activar_dracula(g, plaga, 1, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)


if __name__ == "__main__":
    unittest.main()
