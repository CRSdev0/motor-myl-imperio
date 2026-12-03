"""F4 D.RESP/D.COSTE: #272 Sacrificio Solar.

Un test por cláusula:

* como respuesta, Anula una carta de coste 0 o jugada sin pagar su coste este
  turno, o Cancela la habilidad de una carta así;
* desde la mano, por 1 Oro y barajándose a sí mismo, Desierra o Baraja una
  carta de coste 2 o menos y Roba una;

Interpretación de IA (EDE), no ruling oficial. La carta es «Única» por su
propio texto (palabra clave impresa), no por un campo del programa.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, eventos, partida, relleno,
)

P0, P1 = 0, 1
SOLAR = 272
AZAZEL = 133        # coste 3, coste alternativo "sin pagar su coste"
FURFUR = 118        # Aliado de coste 0 con ETB
BARATO = 158        # coste 1
CARO = 162          # coste 2 (sí entra en "coste 2 o menos")
MUY_CARO = 1        # coste 3
HEM_HEM = 223       # Oro de coste 0 con activada (la fuente sigue en juego)
LANZA = 264         # Arma de coste 2 con activada


def montar(seed=9400):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver(g, limite=12):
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
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:e.minimo])))


def ofrecidas(g, jugador, inst):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "JUGAR_CARTA" and a.uid == inst.uid]


class SacrificioSolar272(PlantillaCartas):
    # ------------------------------------------------------------------
    # Cláusula 0: ficha del catálogo
    # ------------------------------------------------------------------
    def test_c272_entrada_del_catalogo(self):
        e = self.assert_entrada(SOLAR, completo_carta=True)
        modos = e["resolucion_talisman"]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["anular", "cancelar"])
        self.assertEqual(modos[0]["respuesta"], {"categoria": "anular"})
        self.assertEqual(modos[1]["respuesta"], {"categoria": "cancelar"})
        for modo in modos:
            ranura = modo["objetivos_declaracion"][0]
            self.assertEqual(ranura["filtro"], "coste_0_o_sin_pagar")
        activada = e["activadas"][0]
        self.assertEqual(activada["zona"], "mano")
        self.assertEqual(activada["coste"],
                         {"tipo": "accion", "accion": "barajar",
                          "fuente": True, "oro": 1})
        self.assertEqual([o["id"] for o in activada["opciones"]],
                         ["desterrar", "barajar"])

    # ------------------------------------------------------------------
    # Cláusula 1a: Anula una carta de coste 0
    # ------------------------------------------------------------------
    def test_c272_anula_una_carta_de_coste_0(self):
        g = montar(9401)
        solar = colocar(g, P1, SOLAR, Zone.MANO)
        furfur = colocar(g, P0, FURFUR, Zone.MANO)
        g.aplicar(Action.jugar(furfur.uid))
        self.assertTrue(ofrecidas(g, P1, solar))
        g.aplicar(ofrecidas(g, P1, solar)[0])
        resolver(g)
        self.assertIs(furfur.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)
        self.assertIs(solar.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Cláusula 1b: Anula una carta jugada sin pagar su coste
    # ------------------------------------------------------------------
    def test_c272_anula_una_carta_jugada_sin_pagar_su_coste(self):
        g = montar(9402)
        solar = colocar(g, P1, SOLAR, Zone.MANO)
        az = colocar(g, P0, AZAZEL, Zone.MANO)
        g.aplicar(Action.jugar(az.uid, sin_coste=True))
        self.assertTrue(ofrecidas(g, P1, solar))
        g.aplicar(ofrecidas(g, P1, solar)[0])
        resolver(g)
        self.assertIs(az.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(g, "jugada_anulada")), 1)

    # ------------------------------------------------------------------
    # Cláusula 1c: no ve las jugadas que pagaron su coste
    # ------------------------------------------------------------------
    def test_c272_no_se_ofrece_contra_una_jugada_que_pago_su_coste(self):
        g = montar(9403)
        solar = colocar(g, P1, SOLAR, Zone.MANO)
        barato = colocar(g, P0, BARATO, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(barato.uid))
        self.assertEqual(ofrecidas(g, P1, solar), [])
        self.assertTrue(barato.zona.en_juego)

    def test_c272_no_se_ofrece_contra_un_coste_2_pagado(self):
        g = montar(9404)
        solar = colocar(g, P1, SOLAR, Zone.MANO)
        caro = colocar(g, P0, CARO, Zone.MANO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(caro.uid))
        self.assertEqual(ofrecidas(g, P1, solar), [])

    # ------------------------------------------------------------------
    # Cláusula 2: Cancela la habilidad de una carta de coste 0
    # ------------------------------------------------------------------
    def test_c272_cancela_la_habilidad_de_una_carta_de_coste_0(self):
        g = montar(9405)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        hem = colocar(g, P1, HEM_HEM, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(hem)
        aliado = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acts = [a for a in g.acciones_legales(P1) if a.uid == hem.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            g.aplicar(Action.elegir_cartas((aliado.uid,)))
        self.assertTrue(ofrecidas(g, P0, solar))
        g.aplicar(ofrecidas(g, P0, solar)[0])
        resolver(g)
        self.assertEqual(len(eventos(g, "habilidad_cancelada")), 1)
        self.assertEqual(eventos(g, "dano_combate_anulado"), [])

    def test_c272_no_cancela_una_habilidad_de_una_carta_de_coste_2(self):
        g = montar(9406)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        # #264 Lanza de Exorcista: Arma de coste 2 cuya activada no la saca
        # del juego, asi que el Paso D ve la fuente en juego.
        lanza = colocar(g, P1, LANZA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(lanza)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        acts = [a for a in g.acciones_legales(P1)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == lanza.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.value == "cartas":
            resolver(g)
        self.assertEqual(ofrecidas(g, P0, solar), [])

    # ------------------------------------------------------------------
    # Cláusula 3: activada desde la mano
    # ------------------------------------------------------------------
    def test_c272_activada_paga_un_oro_y_se_baraja_como_coste(self):
        g = montar(9407)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        acts = [a for a in g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == solar.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(solar.zona, Zone.CASTILLO)      # barajada como coste
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c272_activada_roba_una_carta(self):
        g = montar(9408)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        mano = len(g.state.jugadores[P0].mano)
        acts = [a for a in g.acciones_legales(P0)
                if a.uid == solar.uid and a.tipo.name == "ACTIVAR_HABILIDAD"]
        g.aplicar(acts[0])
        if g.elecciones and g.elecciones[0].tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion("desterrar"))
        resolver(g)
        # −1 (Sacrificio Solar se baraja) +1 (robar)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)

    def test_c272_activada_modo_barajar(self):
        g = montar(9409)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        barato = colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)
        # El modo se elige en el Paso A: objetivo 0 = destierrar, 1 = barajar.
        acts = [a for a in g.acciones_legales(P0)
                if a.uid == solar.uid and a.tipo.name == "ACTIVAR_HABILIDAD"
                and a.objetivo == 1]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        resolver(g)
        self.assertIs(barato.zona, Zone.CASTILLO)

    def test_c272_activada_sin_oro_no_se_ofrece(self):
        g = montar(9410)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        colocar(g, P1, BARATO, Zone.LINEA_DEFENSA)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == solar.uid], [])

    def test_c272_activada_sin_carta_de_coste_2_o_menos_no_se_ofrece(self):
        g = montar(9411)
        solar = colocar(g, P0, SOLAR, Zone.MANO)
        colocar(g, P1, MUY_CARO, Zone.LINEA_DEFENSA)   # coste 3
        g.state.oro_de_prueba(P0)
        self.assertEqual([a for a in g.acciones_legales(P0)
                          if a.uid == solar.uid], [])


if __name__ == "__main__":
    unittest.main()
