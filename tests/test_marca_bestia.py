"""#056 Marca de la Bestia: una prueba por cláusula.

Cláusulas conectadas (F4 lote R, AMB-197):

* «Puedes jugarlo al comienzo de tu Agrupación»: momento `agrupacion_propia`
  (D.MOMENTOS) y ventana de fase.
* «Muestra cartas del tope de tu Castillo hasta mostrar un Oro y ponlo en tu
  mano»: `mostrar` con filtro `oro`, `barajar_resto`; el resto se baraja.
* «Puedes Desterrarlo de tu Cementerio y pagar el coste de una carta para
  Desterrarla y Robar tantas cartas como su coste»: coste compuesto
  `fuente_propia` + `pagar_coste_de` (coste impreso, Oro) y efecto
  `desterrar` + `robar` con `resultado_paso` de medida coste.

Interpretación conservadora documentada en AMB-197; no es ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, entrada_de, eventos, partida, relleno,
)

P0, P1 = 0, 1
MARCA = 56


def responder(g, limite=20):
    """Responde la cola de elecciones aceptando la primera opción/disparador."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        elif e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.maximo)])))
    raise AssertionError("elección sin terminar")


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def jugar_accion(g, carta, jugador=P0):
    acc = [a for a in g.acciones_legales(jugador)
           if a.tipo.name == "JUGAR_CARTA" and a.uid == carta.uid]
    assert acc, [(a.tipo.name, a.uid) for a in g.acciones_legales(jugador)]
    g.aplicar(acc[0])


def montar_agrupacion(seed):
    """Partida con #056 en Mano y la ventana de Agrupación abierta."""
    g = partida(seed)
    for _ in range(4):
        relleno(g, P0, Zone.CASTILLO, 1)
    t = colocar(g, P0, MARCA, Zone.MANO)
    g.state.tp = TP.AGRUPACION
    g.auto_avanzar()
    return g, t


def montar_cementerio(seed, *, coste_objetivo=2, oro=2):
    """#056 en el Cementerio y un Aliado no Oro en juego para pagar su coste."""
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 6)
    fuente = colocar(g, P0, MARCA, Zone.CEMENTERIO)
    d = definicion_libre(g, CardType.ALIADO, coste=coste_objetivo)
    objetivo = colocar(g, P0, d.numero, Zone.LINEA_DEFENSA)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return g, fuente, objetivo


class MarcaDeLaBestia56(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada de catálogo
    # ------------------------------------------------------------------
    def test_c056_entrada_del_catalogo(self):
        e = self.assert_entrada(MARCA, completo_carta=True)
        self.assertEqual(e["texto"], def_de(MARCA).habilidad)
        r = e["resolucion_talisman"]
        self.assertEqual(r["momentos"], ["agrupacion_propia"])
        paso = r["programa"][0]
        self.assertEqual(paso["v"], "mostrar")
        self.assertEqual(paso["params"]["n"], 1)
        self.assertEqual(paso["params"]["objetivo"], "castillo")
        self.assertEqual(paso["params"]["filtro"], "oro")
        self.assertEqual(paso["params"]["destino"], "mano")
        self.assertIs(paso["params"]["barajar_resto"], True)
        activada = e["activadas"][0]
        self.assertEqual(activada["zona"], "cementerio")
        self.assertEqual(activada["coste"]["accion"], "desterrar")
        self.assertIs(activada["coste"]["fuente"], True)
        self.assertEqual(activada["coste"]["pagar_coste_de"], "carta")
        self.assertEqual(activada["objetivos_declaracion"][0]["filtro"],
                         "no_oro")
        self.assertEqual(activada["programa"][1]["v"], "desterrar")
        self.assertEqual(activada["programa"][3]["v"], "robar")

    # ------------------------------------------------------------------
    # Cláusula 1: se juega al comienzo de tu Agrupación
    # ------------------------------------------------------------------
    def test_c056_se_juega_al_comienzo_de_la_agrupacion(self):
        g, t = montar_agrupacion(5601)
        self.assertEqual(g.state.ventana_fase, "agrupacion_propia")
        ofrecidas = {(a.tipo.name, a.uid) for a in g.acciones_legales(P0)}
        self.assertIn(("JUGAR_CARTA", t.uid), ofrecidas)
        jugar_accion(g, t)
        responder(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIsNone(g.state.ventana_fase)

    def test_c056_no_se_ofrece_en_la_vigilia_libre(self):
        g = partida(5602)
        t = colocar(g, P0, MARCA, Zone.MANO)
        ofrecidas = {(a.tipo.name, a.uid) for a in g.acciones_legales(P0)}
        self.assertNotIn(("JUGAR_CARTA", t.uid), ofrecidas)

    # ------------------------------------------------------------------
    # Cláusula 2: muestra del tope hasta un Oro y lo pone en la mano
    # ------------------------------------------------------------------
    def test_c056_muestra_hasta_un_oro_y_lo_pone_en_la_mano(self):
        g = partida(5603)
        d_no_oro = definicion_libre(g, CardType.ALIADO)
        d_oro = definicion_libre(g, CardType.ORO)
        primera = colocar(g, P0, d_no_oro.numero, Zone.CASTILLO)
        oro = colocar(g, P0, d_oro.numero, Zone.CASTILLO)
        relleno(g, P0, Zone.CASTILLO, 3)
        t = colocar(g, P0, MARCA, Zone.MANO)
        g.state.tp = TP.AGRUPACION
        g.auto_avanzar()
        jugar_accion(g, t)
        responder(g)

        self.assertIs(oro.zona, Zone.MANO)
        self.assertIs(primera.zona, Zone.CASTILLO)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        ev = eventos(g, "mostrar_resuelto")
        self.assertTrue(ev)
        self.assertEqual(ev[-1].datos["reveladas"][0], primera.uid)
        self.assertIn(oro.uid, ev[-1].datos["movidas"])
        self.assertIs(ev[-1].datos["barajado"], True)

    def test_c056_sin_oro_revela_toda_la_ventana_y_no_mueve_nada(self):
        g = partida(5604)
        d_no_oro = definicion_libre(g, CardType.ALIADO)
        cartas = [colocar(g, P0, d_no_oro.numero, Zone.CASTILLO)
                  for _ in range(4)]
        t = colocar(g, P0, MARCA, Zone.MANO)
        g.state.tp = TP.AGRUPACION
        g.auto_avanzar()
        jugar_accion(g, t)
        responder(g)

        ev = eventos(g, "mostrar_resuelto")[-1]
        self.assertEqual(set(ev.datos["reveladas"]),
                         {c.uid for c in cartas})
        self.assertEqual(ev.datos["movidas"], [])
        self.assertTrue(ev.datos["barajado"])
        self.assertIs(t.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # Cláusula 3: activada desde el Cementerio
    # ------------------------------------------------------------------
    def test_c056_activada_desterrarlo_paga_el_coste_y_roba(self):
        g, fuente, objetivo = montar_cementerio(5605, coste_objetivo=2, oro=2)
        base = len(g.state.jugadores[P0].mano)
        acc = activaciones(g, fuente)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g)

        self.assertIs(fuente.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), base + 2)
        coste = [e for e in eventos(g, "coste_accion") if e.datos["cartas"]]
        self.assertTrue(coste)
        self.assertEqual(coste[-1].datos["oro"], 2)
        self.assertEqual(eventos(g, "robar")[-1].datos["n"], 2)

    def test_c056_activada_roba_cero_si_el_coste_impreso_es_cero(self):
        g, fuente, objetivo = montar_cementerio(
            5606, coste_objetivo=0, oro=0)
        base = len(g.state.jugadores[P0].mano)
        acc = activaciones(g, fuente)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].mano), base)
        self.assertFalse([e for e in eventos(g, "robar")
                          if e.datos.get("n")])

    def test_c056_activada_no_se_ofrece_sin_oro_para_el_coste(self):
        g, fuente, objetivo = montar_cementerio(
            5607, coste_objetivo=2, oro=0)
        self.assertEqual(activaciones(g, fuente), [])
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_c056_un_oro_no_es_objetivo_pagable(self):
        g = partida(5608)
        relleno(g, P0, Zone.CASTILLO, 4)
        fuente = colocar(g, P0, MARCA, Zone.CEMENTERIO)
        d_oro = definicion_libre(g, CardType.ORO)
        colocar(g, P0, d_oro.numero, Zone.RESERVA_ORO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertEqual(activaciones(g, fuente), [])

    def test_c056_el_objetivo_pagado_debe_seguir_en_juego(self):
        g, fuente, objetivo = montar_cementerio(5609)
        # El objetivo se mueve fuera del juego entre la oferta y el Paso A.
        g.state.mover(objetivo, Zone.CEMENTERIO, razon="fixture_sale")
        self.assertEqual(activaciones(g, fuente), [])


    def test_c056_solo_ofrece_objetivos_cuyo_coste_puede_pagar(self):
        g = partida(5610)
        relleno(g, P0, Zone.CASTILLO, 6)
        fuente = colocar(g, P0, MARCA, Zone.CEMENTERIO)
        barato = colocar(
            g, P0, definicion_libre(g, CardType.ALIADO, coste=1).numero,
            Zone.LINEA_DEFENSA)
        caro = colocar(
            g, P0, definicion_libre(g, CardType.ALIADO, coste=3).numero,
            Zone.LINEA_DEFENSA)
        g.state.oro_de_prueba(P0)          # 1 Oro: solo alcanza el coste 1
        acc = activaciones(g, fuente)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        # El filtro deja solo el objetivo pagable; con una unica candidata el
        # motor la autocaptura y no abre eleccion.
        if g.elecciones:
            e = g.elecciones[0]
            self.assertIn(barato.uid, e.candidatos)
            self.assertNotIn(caro.uid, e.candidatos)
            g.aplicar(Action.elegir_cartas((barato.uid,)))
        responder(g)
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c056_la_eleccion_no_ofrece_objetivo_impagable_por_recargo_accion(self):
        # Regresión (auditoría 4b7af04, semilla 714609): la elección del
        # objetivo se filtraba con una base que no incluía el recargo por
        # ACCIÓN (#286) que el pago sí cobra; ofrecía un objetivo de coste 1
        # con 2 Oro y el pago pedía 3.
        g = partida(5612)
        relleno(g, P0, Zone.CASTILLO, 6)
        fuente = colocar(g, P0, MARCA, Zone.CEMENTERIO)
        # P1 controla Angelus (#286) y 2+ Armas/Tótem: recargo por ACCIÓN.
        ang = colocar(g, P1, 286, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(ang)
        caro = colocar(
            g, P1, definicion_libre(g, CardType.ARMA, coste=2).numero,
            Zone.LINEA_DEFENSA)
        barato = colocar(
            g, P1, definicion_libre(g, CardType.TOTEM, coste=1).numero,
            Zone.LINEA_APOYO)
        barato2 = colocar(
            g, P1, definicion_libre(g, CardType.TOTEM, coste=1).numero,
            Zone.LINEA_APOYO)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        acc = activaciones(g, fuente)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        e = g.elecciones[0]
        self.assertIn(barato.uid, e.candidatos)
        self.assertIn(barato2.uid, e.candidatos)
        self.assertNotIn(caro.uid, e.candidatos)
        g.aplicar(Action.elegir_cartas((barato.uid,)))
        responder(g)
        self.assertIs(barato.zona, Zone.DESTIERRO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c056_no_se_ofrece_si_el_pago_total_supera_el_oro(self):
        g = partida(5611)
        relleno(g, P0, Zone.CASTILLO, 6)
        fuente = colocar(g, P0, MARCA, Zone.CEMENTERIO)
        colocar(g, P0, definicion_libre(
            g, CardType.ALIADO, coste=0).numero, Zone.LINEA_DEFENSA)
        # Recargo real de una carta (+1 Oro por usar habilidades) sin Oro.
        g.state.costes_adicionales_temporales.append({
            "turno": g.state.turno, "tipo": "*", "aplica": "habilidades",
            "n": 1, "jugador": P0,
        })
        self.assertEqual(activaciones(g, fuente), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
