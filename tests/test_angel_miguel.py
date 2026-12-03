"""F4 D.REST/D.CANT: #299 Ángel Miguel, el Protector.

Un test por cláusula:

* Indestructible (impresa);
* al entrar en juego o al bloquear, Baraja y/o Destierra hasta seis cartas de
  los Cementerios;
* si controlas un Tótem o jugaste uno en tu turno anterior, los Aliados
  oponentes de coste 2 o menos no disparan sus habilidades AL ENTRAR EN JUEGO.

Interpretación de IA (EDE), no ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, DB, PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine.cards import CardType  # noqa: E402

P0, P1 = 0, 1
MIGUEL = 299
TOTEM = 200          # Stonehenge (Tótem de coste 2)
RELLENO = 24


def montar(seed=3000):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def resolver_reparto(g, elegir):
    """Resuelve las dos fases de `repartir`: ``{"barajar": [...], ...}``."""
    for _ in range(10):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if not e.clave.startswith("repartir"):
            return
        verbo = e.clave.rsplit(":", 1)[-1]
        quiero = tuple(elegir.get(verbo, ()))
        g.aplicar(Action.elegir_cartas(quiero))
        if (g.elecciones and g.elecciones[0].clave == e.clave
                and tuple(g.elecciones[0].eleccion_uids) == quiero):
            # No alcanzo el maximo: la misma lista confirma la fase.
            g.aplicar(Action.elegir_cartas(quiero))


def aliado_fixture(g, coste):
    """Aliado real con un ETB fixture que ROBA UNA (para medir si dispara)."""
    usados = {c.def_id for j in g.state.jugadores for c in j.todas()}
    d = next(d for d in DB.by_type(CardType.ALIADO)
             if d.coste_oro == coste and d.id != MIGUEL
             and d.id not in usados)
    g.habilidades[d.id] = {
        "nombre": "fixture ETB", "texto": "roba una",
        "programa": [{"evento": "etb", "clave": "fx:roba",
                      "op": "secuencia",
                      "pasos": [{"v": "robar", "params": {"n": 1}}]}],
    }
    return d


class AngelMiguel299(PlantillaCartas):
    def test_c299_entrada_del_catalogo(self):
        e = self.assert_entrada(MIGUEL, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "bloqueo"])
        for p in e["programa"]:
            repartir = p["pasos"][0]
            self.assertEqual(repartir["op"], "repartir")
            self.assertEqual(repartir["n"], 6)
            self.assertEqual(repartir["zonas"], ["cementerio"])
            self.assertEqual([v["v"] for v in repartir["verbos"]],
                             ["barajar", "desterrar"])
        restr = {r["clave"]: r for r in e["restricciones"]}
        self.assertEqual(len(restr), 2)
        for r in restr.values():
            self.assertEqual(r["prohibe"], "disparar")
            self.assertEqual(r["alcance"], "oponente")
            self.assertEqual(r["filtro"], {"coste_max": 2})
            self.assertEqual(r["solo_evento"], "etb")
        tipos = {r["condiciones"][0]["tipo"] for r in restr.values()}
        self.assertEqual(tipos, {"controlas_al_menos", "historial"})

    def test_c299_tiene_indestructible(self):
        g = montar(3001)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(m))

    def test_c299_etb_reparte_hasta_seis_de_los_cementerios(self):
        g = montar(3002)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        barajada = colocar(g, P0, RELLENO, Zone.CEMENTERIO)
        desterrada = colocar(g, P1, RELLENO, Zone.CEMENTERIO)
        g._registrar_y_disparar_etb(m)
        self.assertTrue(g.elecciones)
        resolver_reparto(g, {"barajar": (barajada.uid,),
                             "desterrar": (desterrada.uid,)})
        self.assertIs(barajada.zona, Zone.CASTILLO)
        self.assertIs(desterrada.zona, Zone.DESTIERRO)

    def test_c299_reparto_limitado_a_seis(self):
        g = montar(3003)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        cartas = [colocar(g, i % 2, RELLENO, Zone.CEMENTERIO)
                  for i in range(8)]
        g._registrar_y_disparar_etb(m)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].maximo, 6)
        resolver_reparto(g, {"barajar": tuple(c.uid for c in cartas[:6])})
        restantes = sum(1 for c in cartas if c.zona is Zone.CEMENTERIO)
        self.assertGreaterEqual(restantes, 2)

    def test_c299_bloquear_tambien_reparte(self):
        g = montar(3004)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        colocar(g, P0, RELLENO, Zone.CEMENTERIO)
        g.disparar_evento_lote("bloqueo", [m])
        self.assertTrue(g.elecciones)
        self.assertTrue(g.elecciones[0].clave.startswith("repartir"))

    def test_c299_con_totem_suprime_el_etb_rival_barato(self):
        g = montar(3005)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        colocar(g, P0, TOTEM, Zone.LINEA_APOYO)
        barato = aliado_fixture(g, 2)
        inst = colocar(g, P1, barato.numero, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        mano = len(g.state.jugadores[P1].mano)
        g._registrar_y_disparar_etb(inst)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)

    def test_c299_sin_totem_el_etb_barato_si_dispara(self):
        g = montar(3006)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        barato = aliado_fixture(g, 2)
        inst = colocar(g, P1, barato.numero, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        mano = len(g.state.jugadores[P1].mano)
        g._registrar_y_disparar_etb(inst)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)

    def test_c299_el_etb_de_coste_3_si_dispara(self):
        g = montar(3007)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        colocar(g, P0, TOTEM, Zone.LINEA_APOYO)
        caro = aliado_fixture(g, 3)
        inst = colocar(g, P1, caro.numero, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        mano = len(g.state.jugadores[P1].mano)
        g._registrar_y_disparar_etb(inst)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)

    def test_c299_totem_jugado_en_el_turno_anterior_tambien_suprime(self):
        g = montar(3008)
        m = colocar(g, P0, MIGUEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(m)
        # Tótem jugado en el turno ANTERIOR propio (turno 1; ahora turno 3).
        totem = colocar(g, P0, TOTEM, Zone.CEMENTERIO)
        g.state.turno = 1
        g.state.registrar_historial(P0, "jugada", inst=totem,
                                    tipo_carta="totem")
        g.state.turno = 3
        barato = aliado_fixture(g, 2)
        inst = colocar(g, P1, barato.numero, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(inst)
        mano = len(g.state.jugadores[P1].mano)
        g._registrar_y_disparar_etb(inst)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)


if __name__ == "__main__":
    unittest.main()
