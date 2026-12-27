"""#284 Estrella de Kirin: ETB de Mostrar y activada de conversión.

Cláusulas (AMB-133):

* «Cuando entra en juego, muestra cartas del tope de tu Castillo hasta mostrar
  un Oro y un Arma o Tótem y ponlos en tu mano».
* «Puedes pagarlo y convertirlo en un Oro sin habilidad para convertir un Oro o
  carta de coste 2 o menos en una carta del mismo tipo sin habilidad»: el pago
  de la propia fuente es un autocoste ``pagar`` (pasa al Oro Pagado); el
  objetivo es cualquier carta EN JUEGO (de cualquier jugador) que sea Oro o de
  coste impreso <= 2, excluida la fuente por el propio pago, y la conversión es
  permanente y sin habilidad.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    eventos, partida, poner_oro_en_reserva, relleno,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
KIRIN = 284
ORO = 190          # Oro real de relleno (Laboratorio Maldito)
MISS = 56          # Talismán de relleno, no cumple ningún requisito


def montar(seed=2840):
    g = partida(seed)
    g.primer_turno = False
    return g


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


class EstrellaDeKirin284(PlantillaCartas):
    def test_c284_entrada_del_catalogo(self):
        e = self.assert_entrada(KIRIN, completo_carta=True)
        self.assertEqual([a["clave"] for a in e["activadas"]],
                         ["activada:kirin_pagar_convertir"])
        # «Puedes pagarlo y convertirlo en un Oro sin habilidad para...».
        coste = e["activadas"][0]["coste"]
        self.assertEqual(coste["tipo"], "compuesto")
        self.assertEqual([a["accion"] for a in coste["acciones"]],
                         ["pagar", "convertir_oro_sin_habilidad"])
        self.assertTrue(all(a["fuente"] for a in coste["acciones"]))
        self.assertEqual(
            e["activadas"][0]["objetivos_declaracion"][0]["filtro"],
            "oro_o_coste_2_o_menos")

    def test_c284_etb_muestra_un_oro_y_un_arma_o_totem(self):
        g = montar(2841)
        miss = colocar(g, P0, MISS, Zone.CASTILLO)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        arma = colocar(g, P0, 43, Zone.CASTILLO)       # Arma real
        d = colocar(g, P0, KIRIN, Zone.MANO)
        poner_oro_en_reserva(g, d)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(miss.zona, Zone.CASTILLO)
        self.assertIn("mostrar_carta", [e.tipo for e in eventos(g, "mostrar_carta")])
        self.assertEqual([e.datos["uid"] for e in eventos(g, "mostrar_carta")],
                         [miss.uid, oro.uid, arma.uid])

    def test_c284_etb_sin_arma_ni_totem_toma_solo_el_oro(self):
        g = montar(2842)
        miss = colocar(g, P0, MISS, Zone.CASTILLO)
        oro = colocar(g, P0, ORO, Zone.CASTILLO)
        d = colocar(g, P0, KIRIN, Zone.MANO)
        poner_oro_en_reserva(g, d)
        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(miss.zona, Zone.CASTILLO)
        self.assertEqual([e.datos["uid"] for e in eventos(g, "mostrar_carta")],
                         [miss.uid, oro.uid])

    def test_c284_activada_paga_la_fuente_y_convierte_un_aliado_de_coste_2(self):
        g = montar(2843)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        objetivo = colocar(g, P1,
                           definicion_libre(g, CardType.ALIADO, coste=2).numero,
                           Zone.LINEA_DEFENSA)
        tipo_impreso = g.db.get(objetivo.def_id).tipo
        g.aplicar(activaciones(g, kirin)[0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(kirin.zona, Zone.ORO_PAGADO)      # autocoste `pagar`
        self.assertIs(g.state.tipo_efectivo(objetivo), tipo_impreso)
        self.assertIsNotNone(objetivo.conversion)
        self.assertEqual(objetivo.conversion.habilidad, "sin_habilidad")
        self.assertTrue(C.silenciada(g, objetivo))
        costes = [e for e in eventos(g, "coste_accion")
                  if e.datos.get("accion") == "pagar"]
        self.assertEqual(costes[0].datos["cartas"], [kirin.uid])

    def test_c284_activada_puede_convertir_un_oro_de_cualquier_jugador(self):
        g = montar(2844)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        # Oro real con caja de texto: la conversion a «sin habilidad» cambia
        # algo (umbral ECL-007 Q2). #227 Vigilantes, sin texto, seria un no-op.
        objetivo = colocar(g, P1, 190, Zone.RESERVA_ORO)
        g.aplicar(activaciones(g, kirin)[0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ORO)
        self.assertIsNotNone(objetivo.conversion)
        self.assertTrue(C.silenciada(g, objetivo))

    def test_c284_activada_no_se_ofrece_sin_objetivo(self):
        g = montar(2845)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        self.assertEqual(activaciones(g, kirin), [])

    def test_c284_activada_no_toma_una_carta_de_coste_3_que_no_sea_oro(self):
        g = montar(2846)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        colocar(g, P1,
                definicion_libre(g, CardType.ALIADO, coste=3).numero,
                Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones(g, kirin), [])

    def test_c284_activada_excluye_la_fuente_como_objetivo(self):
        g = montar(2847)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        # La propia fuente no es un objetivo legal: ya se paga como coste.
        self.assertEqual(activaciones(g, kirin), [])

    def test_c284_activada_deja_de_ofrecerse_tras_pagarla(self):
        g = montar(2848)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        objetivo = colocar(g, P1,
                           definicion_libre(g, CardType.ALIADO, coste=2).numero,
                           Zone.LINEA_DEFENSA)
        g.aplicar(activaciones(g, kirin)[0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(kirin.zona, Zone.ORO_PAGADO)
        self.assertEqual(activaciones(g, kirin), [])

    def test_c284_activada_es_una_habilidad_activada_no_una_entrada(self):
        g = montar(2849)
        kirin = colocar(g, P0, KIRIN, Zone.RESERVA_ORO)
        objetivo = colocar(g, P1,
                           definicion_libre(g, CardType.ALIADO, coste=2).numero,
                           Zone.LINEA_DEFENSA)
        g.aplicar(activaciones(g, kirin)[0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn("etb_efecto", [e.tipo for e in eventos(g, "etb_efecto")])


if __name__ == "__main__":
    unittest.main()
