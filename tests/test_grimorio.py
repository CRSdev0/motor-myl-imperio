"""#220 Grimorio: una prueba por cláusula.

Cláusulas conectadas (F4 lote R, AMB-198):

* «Puedes pagar este Oro y Barajar una carta de tu mano»: coste compuesto
  `pagar_fuente` (la fuente va de la Reserva al Oro Pagado) + `barajar` con
  `deja_referencia`.
* «para buscar en el Castillo oponente una carta del mismo tipo»: el tipo de
  la carta barajada sustituye `@referencia_coste.tipo` en el filtro del
  `buscar`.
* «Destierra esa carta y todas sus copias del Castillo oponente»:
  `desterrar_copias` por nombre normalizado (Glosario «Copia», AMB-060).

Interpretación conservadora documentada en AMB-198; no es ruling oficial.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardType, PlantillaCartas, Zone, colocar, def_de,
    definicion_libre, entrada_de, eventos, partida, relleno,
)

P0, P1 = 0, 1
GRIMORIO = 220


def responder(g, limite=20):
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:max(1, e.maximo)])))
    raise AssertionError("elección sin terminar")


def activaciones(g, fuente, jugador=P0):
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def montar(seed, *, tipo_mano=CardType.ALIADO, copias=2, otro_tipo=True):
    """Grimorio en la Reserva, una carta en Mano y candidatas en el rival."""
    g = partida(seed)
    grimorio = colocar(g, P0, GRIMORIO, Zone.RESERVA_ORO)
    d_mano = definicion_libre(g, tipo_mano)
    mano = colocar(g, P0, d_mano.numero, Zone.MANO)
    copias_inst = [
        colocar(g, P1, d_mano.numero, Zone.CASTILLO) for _ in range(copias)
    ]
    otras = []
    if otro_tipo:
        d_otro = definicion_libre(g, tipo_mano, excluir=[d_mano])
        otras.append(colocar(g, P1, d_otro.numero, Zone.CASTILLO))
    return g, grimorio, mano, copias_inst, otras


def activar(g, grimorio, mano):
    acc = [a for a in activaciones(g, grimorio)
           if not a.uids or mano.uid in a.uids]
    assert acc, activaciones(g, grimorio)
    g.aplicar(acc[0])


class Grimorio220(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada de catálogo
    # ------------------------------------------------------------------
    def test_c220_entrada_del_catalogo(self):
        e = self.assert_entrada(GRIMORIO, completo_carta=True)
        self.assertEqual(e["texto"], def_de(GRIMORIO).habilidad)
        activada = e["activadas"][0]
        coste = activada["coste"]
        self.assertEqual(coste["accion"], "barajar")
        self.assertEqual(coste["n"], 1)
        self.assertIs(coste["deja_referencia"], True)
        self.assertIs(coste["pagar_fuente"], True)
        buscar = activada["programa"][1]
        self.assertEqual(buscar["v"], "buscar")
        self.assertEqual(buscar["params"]["origen"], "castillo_rival")
        self.assertEqual(buscar["params"]["destino"], "destierro")
        self.assertEqual(buscar["params"]["filtro"],
                         {"tipo": "@referencia_coste.tipo"})
        self.assertEqual(activada["programa"][3]["v"], "desterrar_copias")

    # ------------------------------------------------------------------
    # Cláusula 1: pagar este Oro + Barajar una carta de la Mano
    # ------------------------------------------------------------------
    def test_c220_paga_el_oro_y_baraja_la_carta_elegida(self):
        g, grimorio, mano, copias, _otras = montar(2201)
        activar(g, grimorio, mano)
        responder(g)
        self.assertIs(grimorio.zona, Zone.ORO_PAGADO)
        self.assertIs(mano.zona, Zone.CASTILLO)
        self.assertIn(mano.uid,
                      [c.uid for c in g.state.jugadores[P0].castillo])
        ev = [e for e in eventos(g, "coste_accion")
              if e.datos["accion"] == "barajar"]
        self.assertTrue(ev)
        self.assertEqual(ev[-1].datos["referencia"],
                         DB.get(mano.def_id).nombre)
        # La búsqueda encontró una copia y el Destierro se llevó todas.
        self.assertIs(copias[0].zona, Zone.DESTIERRO)
        self.assertIs(copias[1].zona, Zone.DESTIERRO)
        self.assertEqual(
            [e.datos["movidas"] for e in eventos(g, "desterrar_copias")],
            [[copias[1].uid]],
        )

    def test_c220_sin_cartas_en_la_mano_no_se_ofrece(self):
        g, grimorio, mano, _copias, _otras = montar(2202)
        g.state.mover(mano, Zone.CEMENTERIO, razon="fixture_sin_mano")
        self.assertEqual(activaciones(g, grimorio), [])

    def test_c220_una_carta_protegida_no_paga_el_coste(self):
        g, grimorio, mano, _copias, _otras = montar(2203)
        mano.jugandose = True
        self.assertEqual(activaciones(g, grimorio), [])

    def test_c220_el_oro_debe_estar_en_la_reserva_para_pagarse(self):
        g, grimorio, mano, _copias, _otras = montar(2204)
        g.state.mover(grimorio, Zone.ORO_PAGADO, razon="fixture_ya_pagado")
        self.assertEqual(activaciones(g, grimorio), [])

    # ------------------------------------------------------------------
    # Cláusula 2: buscar una carta del mismo tipo que la barajada
    # ------------------------------------------------------------------
    def test_c220_busca_solo_cartas_del_tipo_de_la_carta_barajada(self):
        g, grimorio, mano, copias, otras = montar(2205)
        activar(g, grimorio, mano)
        # La búsqueda abre una elección entre las candidatas del tipo.
        election = g.elecciones[0]
        self.assertEqual(set(election.candidatos),
                         {c.uid for c in copias + otras})
        g.aplicar(Action.elegir_cartas((copias[0].uid,)))
        responder(g)
        self.assertIs(copias[0].zona, Zone.DESTIERRO)

    def test_c220_el_tipo_sale_de_la_carta_barajada_no_del_buscado(self):
        """Si barajo un Oro, solo busca Oros; un Aliado no es candidato."""
        g = partida(2206)
        grimorio = colocar(g, P0, GRIMORIO, Zone.RESERVA_ORO)
        d_oro = definicion_libre(g, CardType.ORO)
        mano = colocar(g, P0, d_oro.numero, Zone.MANO)
        oro_rival = colocar(g, P1, d_oro.numero, Zone.CASTILLO)
        d_aliado = definicion_libre(g, CardType.ALIADO, excluir=[d_oro])
        aliado_rival = colocar(g, P1, d_aliado.numero, Zone.CASTILLO)

        activar(g, grimorio, mano)
        election = g.elecciones[0]
        self.assertEqual(set(election.candidatos), {oro_rival.uid})
        self.assertNotIn(aliado_rival.uid, election.candidatos)
        g.aplicar(Action.elegir_cartas((oro_rival.uid,)))
        responder(g)
        self.assertIs(oro_rival.zona, Zone.DESTIERRO)
        self.assertIs(aliado_rival.zona, Zone.CASTILLO)

    def test_c220_sin_candidatas_del_tipo_no_destierra_nada(self):
        g = partida(2207)
        grimorio = colocar(g, P0, GRIMORIO, Zone.RESERVA_ORO)
        d_aliado = definicion_libre(g, CardType.ALIADO)
        mano = colocar(g, P0, d_aliado.numero, Zone.MANO)
        d_oro = definicion_libre(g, CardType.ORO, excluir=[d_aliado])
        otro = colocar(g, P1, d_oro.numero, Zone.CASTILLO)

        activar(g, grimorio, mano)
        responder(g)
        self.assertIs(otro.zona, Zone.CASTILLO)
        self.assertIs(grimorio.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(g, "desterrar_copias"), [])

    # ------------------------------------------------------------------
    # Cláusula 3: Destierra la carta y todas sus copias del Castillo rival
    # ------------------------------------------------------------------
    def test_c220_destierra_todas_las_copias_del_mismo_nombre(self):
        g, grimorio, mano, copias, otras = montar(2208, copias=3)
        activar(g, grimorio, mano)
        g.aplicar(Action.elegir_cartas((copias[1].uid,)))
        responder(g)

        for c in copias:
            self.assertIs(c.zona, Zone.DESTIERRO)
        self.assertEqual(otras[0].zona, Zone.CASTILLO)
        ev = eventos(g, "desterrar_copias")[-1]
        self.assertEqual(ev.datos["nombre"], DB.get(mano.def_id).nombre)
        self.assertEqual(set(ev.datos["movidas"]),
                         {c.uid for c in copias if c is not copias[1]})

    def test_c220_las_copias_de_otro_tipo_o_nombre_no_se_tocan(self):
        g, grimorio, mano, copias, otras = montar(2209, copias=1)
        d_tercero = definicion_libre(
            g, CardType.ALIADO, excluir=[mano.def_id, otras[0].def_id])
        tercero = colocar(g, P1, d_tercero.numero, Zone.CASTILLO)
        activar(g, grimorio, mano)
        g.aplicar(Action.elegir_cartas((copias[0].uid,)))
        responder(g)
        self.assertIs(copias[0].zona, Zone.DESTIERRO)
        self.assertIs(otras[0].zona, Zone.CASTILLO)
        self.assertIs(tercero.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main(verbosity=1)
