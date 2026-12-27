"""F4 lote C: #271 Eva.

Un test por cláusula:

* cuando entra en juego, busca a Adán en tu Castillo y lo pone en tu Mano;
* si no controlas más Aliados que Eva, lo juega sin pagar su coste;
* en tu Vigilia, una vez por turno, pagando un Oro busca un Aliado y un
  Talismán en tu Castillo y los pone en tu Mano;
* la activada solo se ofrece si hay un Aliado y un Talismán en el Castillo y
  Oro para pagarla (AMB-140);
* continua: tus Aliados ganan 1 de Fuerza (cubierta también en
  ``test_cartas_A5.py``).

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, Zone, colocar, eventos, partida,
    relleno,
)

P0, P1 = 0, 1
EVA = 271
ADAN = 270
ALIADO = 158          # coste 1, sin programa
TALISMAN = 24         # Talismán de coste 1
OTRO_ALIADO = 33


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    relleno(g, P0, Zone.CASTILLO, 12, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 12, permitir_conectadas=True)
    return g


def montar_vacio(seed):
    """Partida sin Castillo: para probar solo condiciones de la activada."""
    g = partida(seed)
    g.primer_turno = False
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, prefer=(), limite=12):
    """Contesta elecciones tomando primero las cartas de ``prefer``."""
    prefer = list(prefer)
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        elegidas = [u for u in prefer if u in e.candidatos][:e.maximo]
        if len(elegidas) < e.minimo:
            elegidas += [u for u in e.candidatos
                         if u not in elegidas][:e.minimo - len(elegidas)]
        if not elegidas and e.minimo == 0 and e.clave.startswith("buscar"):
            elegidas = [e.candidatos[0]]
        g.aplicar(Action.elegir_cartas(tuple(elegidas)))


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


class Eva271(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo
    # ------------------------------------------------------------------
    def test_c271_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(EVA, completo_carta=True)
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        buscar = etb["pasos"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["filtro"], "nombre_adan")
        self.assertEqual(buscar["params"]["destino"], "mano")
        cond = etb["pasos"][3]
        self.assertEqual(cond["condicion"],
                         {"tipo": "controlas_como_maximo", "de": "aliado",
                          "n": 1})
        jugar = cond["entonces"][0]["entonces"][0]
        self.assertEqual(jugar["v"], "jugar")
        self.assertTrue(jugar["params"]["sin_coste"])
        self.assertEqual(jugar["params"]["filtro"], "nombre_adan")
        act = e["activadas"][0]
        self.assertEqual(act["momentos"], ["vigilia_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual(act["coste"], {"tipo": "oro", "n": 1})
        # Basta con que haya una de las dos en el Castillo.
        self.assertEqual(act["condiciones"][0]["tipo"], "alguna")
        self.assertEqual(
            [c["de"] for c in act["condiciones"][0]["condiciones"]],
            ["aliado", "talisman"])
        self.assertEqual([p["params"]["filtro"] for p in act["programa"]],
                         ["aliado", "talisman"])

    # ------------------------------------------------------------------
    # Cláusula 1: ETB busca a Adán y lo pone en la Mano
    # ------------------------------------------------------------------
    def test_c271_etb_busca_adan_y_lo_pone_en_la_mano(self):
        g = montar(27101)
        otro = colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        adan = colocar(g, P0, ADAN, Zone.CASTILLO)
        eva = colocar(g, P0, EVA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(eva.uid))
        self.assertEqual(g.elecciones[0].candidatos, (adan.uid,))
        g.aplicar(Action.elegir_cartas((adan.uid,)))
        resolver(g)
        self.assertIs(eva.zona, Zone.LINEA_DEFENSA)
        self.assertIs(adan.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)

    def test_c271_sin_adan_en_el_castillo_no_hace_nada(self):
        g = montar(27102)
        eva = colocar(g, P0, EVA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(eva.uid))
        self.assertFalse(g.elecciones)
        self.assertTrue(eva.zona.en_juego)

    # ------------------------------------------------------------------
    # Cláusula 2: si no controlas más Aliados que Eva, lo juega gratis
    # ------------------------------------------------------------------
    def test_c271_sin_otros_aliados_juega_adan_sin_pagar(self):
        g = montar(27103)
        adan = colocar(g, P0, ADAN, Zone.CASTILLO)
        eva = colocar(g, P0, EVA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(eva.uid))
        resolver(g, prefer=(adan.uid,))
        self.assertIs(eva.zona, Zone.LINEA_DEFENSA)
        self.assertIs(adan.zona, Zone.LINEA_DEFENSA)
        pagos = eventos(g, "coste_pagado")
        self.assertEqual(len(pagos), 1)          # solo el coste de Eva
        self.assertEqual(pagos[0].datos["coste"], 1)

    def test_c271_con_otro_aliado_no_juega_adan(self):
        g = montar(27104)
        colocar(g, P0, OTRO_ALIADO, Zone.LINEA_DEFENSA)
        adan = colocar(g, P0, ADAN, Zone.CASTILLO)
        eva = colocar(g, P0, EVA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(eva.uid))
        resolver(g, prefer=(adan.uid,))
        self.assertIs(adan.zona, Zone.MANO)

    # ------------------------------------------------------------------
    # Cláusula 3: activada de Vigilia, un Oro, un Aliado y un Talismán
    # ------------------------------------------------------------------
    def test_c271_activada_vigilia_paga_oro_y_busca_aliado_y_talisman(self):
        g = montar(27105)
        eva = colocar(g, P0, EVA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(eva)
        aliado = colocar(g, P0, ALIADO, Zone.CASTILLO)
        talisman = colocar(g, P0, TALISMAN, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        acts = activaciones(g, eva)
        self.assertTrue(acts)
        g.aplicar(acts[0])
        self.assertIn(aliado.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        self.assertIn(talisman.uid, g.elecciones[0].candidatos)
        g.aplicar(Action.elegir_cartas((talisman.uid,)))
        resolver(g)
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.MANO)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c271_activada_sin_aliado_ni_talisman_no_se_ofrece(self):
        g = montar_vacio(27106)
        eva = colocar(g, P0, EVA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(eva)
        g.state.oro_de_prueba(P0)
        self.assertEqual(activaciones(g, eva), [])

    def test_c271_activada_se_ofrece_con_uno_de_los_dos(self):
        for semilla, numero in ((27107, ALIADO), (27110, TALISMAN)):
            with self.subTest(numero=numero):
                g = montar_vacio(semilla)
                eva = colocar(g, P0, EVA, Zone.LINEA_DEFENSA)
                g.registrar_habilidades_de(eva)
                colocar(g, P0, numero, Zone.CASTILLO)
                g.state.oro_de_prueba(P0)
                self.assertTrue(activaciones(g, eva))

    def test_c271_activada_sin_oro_no_se_ofrece(self):
        g = montar_vacio(27108)
        eva = colocar(g, P0, EVA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(eva)
        colocar(g, P0, ALIADO, Zone.CASTILLO)
        colocar(g, P0, TALISMAN, Zone.CASTILLO)
        self.assertEqual(activaciones(g, eva), [])

    def test_c271_activada_una_vez_por_turno(self):
        g = montar_vacio(27109)
        eva = colocar(g, P0, EVA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(eva)
        colocar(g, P0, ALIADO, Zone.CASTILLO)
        colocar(g, P0, TALISMAN, Zone.CASTILLO)
        g.state.oro_de_prueba(P0)
        g.aplicar(activaciones(g, eva)[0])
        resolver(g)
        self.assertEqual(activaciones(g, eva), [])


if __name__ == "__main__":
    unittest.main()
