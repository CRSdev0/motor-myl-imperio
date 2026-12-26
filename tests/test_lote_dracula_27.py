"""Lote 26 de la edicion Dracula: #1014 Sarcofago.

Clausulas:
* al entrar en juego, Roba una carta;
* una vez por turno, puedes Descartar una carta para Barajar hasta tres cartas
  de los Cementerios y subir hasta un Aliado de coste 2 o menos de tu
  Cementerio a tu mano;
* tu oponente no puede Desterrar Aliados con Exhumar de tu Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, poner_oro_dracula,
    relleno_dracula, uids,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402

P0, P1 = 0, 1
SARCOFAGO = 1014
EXHUMAR = 1052       # Aliado de coste 2 con Exhumar
ALIADO = 1152        # Aliado de coste 2 sin Exhumar
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


class Sarcofago1014(PlantillaDracula):
    def test_c1014_entrada_del_catalogo(self):
        e = self.assert_entrada(1014, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["pasos"][0]["v"], "robar")
        act = e["activadas"][0]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "descartar", "n": 1})
        barajar, subir = act["programa"]
        b, s = act["objetivos_declaracion"]
        self.assertEqual(barajar, {"v": "barajar", "params": {"carta": {"ref": b["clave"]}}})
        self.assertEqual(subir, {"v": "subir", "params": {"carta": {"ref": s["clave"]}}})
        self.assertEqual((b["zonas"], b["de"], b["minimo"], b["n"]),
                         (["cementerio"], "cualquiera", 0, 3))
        self.assertEqual((s["zonas"], s["de"], s["minimo"], s["n"], s["filtro"]),
                         (["cementerio"], "propio", 0, 1, "aliado_coste_2_o_menos"))
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "ser_desterrado")
        self.assertEqual(restr["objetivo_zona"], "cementerio")
        self.assertEqual(restr["fuentes_bloqueadas"], "oponente")
        self.assertEqual(restr["filtro"], {"tipo": "aliado_con_exhumar"})

    def test_c1014_etb_roba_una(self):
        g = partida_dracula(101401)
        con_castillo(g, P0, 3, excluir=(SARCOFAGO,))
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.MANO)
        poner_oro_dracula(g, sarcofago)
        self.assertIs(sarcofago.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1014_activada_descarta_baraja_y_sube(self):
        g = partida_dracula(101402)
        colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        aliado = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        propios = con_cementerio(g, P0, 2, excluir=(SARCOFAGO, ALIADO))
        con_cementerio(g, P1, 2)
        descarte = relleno_dracula(
            g, P0, Zone.MANO, 1, excluir=(SARCOFAGO, ALIADO))
        con_castillo(g, P0, 5, excluir=(SARCOFAGO, ALIADO))
        from plantilla_dracula import activaciones_dracula

        sarcofago = next(
            c for c in g.state.jugadores[0].reserva_oro
            if c.def_id == def_de_dracula(SARCOFAGO).id)
        acc = [a for a in activaciones_dracula(g, sarcofago, P0)
               if a.objetivo == 0 or a.objetivo is None]
        g.aplicar(acc[0])
        for clave, cartas, limites in (
            ("sarcofago_baraja_cem", tuple(c.uid for c in propios), (0, 3)),
            ("sarcofago_sube_aliado", (aliado.uid,), (0, 1)),
        ):
            e = g.elecciones[0]
            self.assertIn(clave, e.clave)
            self.assertEqual((e.minimo, e.maximo), limites)
            self.assertTrue(set(cartas) <= set(e.candidatos))
            g.aplicar(Action.elegir_cartas(cartas))
            if (g.elecciones and g.elecciones[0].clave == e.clave
                    and tuple(g.elecciones[0].eleccion_uids) == cartas):
                g.aplicar(Action.elegir_cartas(cartas))
        for _ in range(6):
            if not g.elecciones:
                break
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
            g.aplicar(Action.no_responder())
        self.assertFalse(g.elecciones)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in propios))
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 7)
        self.assertIs(descarte[0].zona, Zone.CEMENTERIO)

    def test_c1014_oponente_no_desterra_exhumadores(self):
        g = partida_dracula(101403)
        colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        exhumar = poner(g, P0, EXHUMAR, Zone.CEMENTERIO)
        normal = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        fuente_rival = poner(g, P1, RELLENO, Zone.LINEA_DEFENSA)
        self.assertTrue(
            C.keywords_con_auras(g, exhumar, registrar=False) & KW_EXHUMAR)
        self.assertFalse(g.desterrar(exhumar, fuente=fuente_rival))
        self.assertIs(exhumar.zona, Zone.CEMENTERIO)
        self.assertTrue(g.desterrar(normal, fuente=fuente_rival))
        self.assertIs(normal.zona, Zone.DESTIERRO)

    def test_c1014_fuente_propia_si_puede(self):
        g = partida_dracula(101404)
        colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        exhumar = poner(g, P0, EXHUMAR, Zone.CEMENTERIO)
        source = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(exhumar, fuente=source))
        self.assertIs(exhumar.zona, Zone.DESTIERRO)

    def test_c1014_sin_sarcofago_el_oponente_si_desterra(self):
        g = partida_dracula(101405)
        exhumar = poner(g, P0, EXHUMAR, Zone.CEMENTERIO)
        fuente_rival = poner(g, P1, RELLENO, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(exhumar, fuente=fuente_rival))
        self.assertIs(exhumar.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
