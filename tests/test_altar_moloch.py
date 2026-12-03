"""F4 lote H: #244 Altar de Moloch.

Un test por cláusula:

* al entrar: Roba una carta y tus Aliados no pueden salir del juego en la
  Batalla Mitológica hasta tu próximo turno (estado ``no_sale_batalla``: solo
  protege durante la fase de Batalla);
* una vez por turno: pagar el coste (EN JUEGO) de una carta oponente de la que
  seas dueño para subirla a tu mano y jugarla sin pagar su coste.

Interpretación de IA (EDE), no ruling oficial: AMB-162 (dictamen E.ALTAR de
F4_adopciones: se paga el coste impreso más los modificadores continuos).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida, poner_oro_en_reserva, relleno,
)
from myl.engine.cards import estado_temporal  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402

P0, P1 = 0, 1
ALTAR = 244
ALIADO2 = 162       # Antipas, Aliado de coste 2
ALIADO3 = 150       # Aliado de coste 3


def montar(seed, *aliados, altar_zona=Zone.RESERVA_ORO):
    g = partida(seed)
    g.primer_turno = False
    relleno(g, P0, Zone.CASTILLO, 6, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 6, permitir_conectadas=True)
    puestos = [colocar(g, P0, a, Zone.LINEA_DEFENSA) for a in aliados]
    altar = colocar(g, P0, ALTAR, altar_zona)
    return g, altar, puestos


def jugar_oro(g, altar):
    """Pone el Altar en la Reserva por la ruta real (dispara su ETB)."""
    from myl.engine.cards import CardInst

    mano = CardInst(uid=g.state.nuevo_uid(), def_id=altar.def_id, owner=P0,
                    controller=None, zona=Zone.MANO,
                    texto_flags=altar.texto_flags)
    g.state.jugadores[P0].zona(Zone.MANO).append(mano)
    poner_oro_en_reserva(g, mano)
    return mano


class AltarDeMoloch244(PlantillaCartas):
    def test_c244_entrada_del_catalogo(self):
        e = self.assert_entrada(ALTAR, completo_carta=True)
        pasos = e["programa"][0]["pasos"]
        self.assertEqual([p["v"] for p in pasos], ["robar", "conceder_estado"])
        self.assertEqual(pasos[1]["params"]["estado"], "no_sale_batalla")
        self.assertEqual(pasos[1]["params"]["duracion"], "proximo_turno")
        self.assertTrue(pasos[1]["params"]["todas"])

    # -- ETB: protección solo en Batalla --------------------------------
    def test_c244_etb_roba_una_carta(self):
        g, altar, _ = montar(5401)
        castillo = len(g.state.jugadores[P0].zona(Zone.CASTILLO))
        oro = jugar_oro(g, altar)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)),
                         castillo - 1)

    def test_c244_los_aliados_no_salen_del_juego_en_batalla(self):
        g, altar, (aliado,) = montar(5402, ALIADO2)
        jugar_oro(g, altar)
        self.assertTrue(estado_temporal(aliado, "no_sale_batalla"))
        g.state.tp = TP.INICIO_BATALLA
        self.assertFalse(g.state.puede_salir_del_juego(aliado))
        self.assertFalse(g.destruir(aliado))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

    def test_c244_fuera_de_la_batalla_si_pueden_salir(self):
        g, altar, (aliado,) = montar(5403, ALIADO2)
        jugar_oro(g, altar)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertTrue(g.state.puede_salir_del_juego(aliado))
        self.assertTrue(g.destruir(aliado))
        self.assertIs(aliado.zona, Zone.CEMENTERIO)

    def test_c244_caduca_al_comenzar_tu_proximo_turno(self):
        g, altar, (aliado,) = montar(5404, ALIADO2)
        jugar_oro(g, altar)
        self.assertTrue(estado_temporal(aliado, "no_sale_batalla"))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(estado_temporal(aliado, "no_sale_batalla"))
        g.state.tp = TP.INICIO_BATALLA
        self.assertTrue(g.state.puede_salir_del_juego(aliado))

    def test_c244_solo_alcanza_a_los_aliados_propios(self):
        g, altar, _ = montar(5405, ALIADO2)
        aliado = g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA)[0]
        rival = colocar(g, P1, ALIADO3, Zone.LINEA_DEFENSA)
        jugar_oro(g, altar)
        self.assertTrue(estado_temporal(aliado, "no_sale_batalla"))
        self.assertFalse(estado_temporal(rival, "no_sale_batalla"))

    # -- Activada: pagar el coste y jugarla sin pagar -------------------
    def test_c244_paga_el_coste_y_juega_la_carta_propia_del_rival(self):
        g, altar, _ = montar(5410)
        carta = colocar(g, P0, ALIADO2, Zone.LINEA_DEFENSA, controlador=P1)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        acc = activaciones(g, altar)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=(carta.uid,))
        # Pagó 2 (coste impreso) y la jugó sin pagar: queda en juego bajo P0.
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.controller, P0)
        pagos = [e for e in g.state.log.events if e.tipo == "coste_pagado"]
        self.assertEqual([p.datos["coste"] for p in pagos], [2])
        self.assertTrue([e for e in g.state.log.events
                         if e.tipo == "jugada_sin_coste"])

    def test_c244_no_se_ofrece_sin_oro_para_el_coste(self):
        g, altar, _ = montar(5411)
        colocar(g, P0, ALIADO2, Zone.LINEA_DEFENSA, controlador=P1)
        # Solo el propio Altar en la Reserva: 1 unidad, el coste es 2.
        self.assertEqual(activaciones(g, altar), [])
        g.state.oro_de_prueba(P0)
        self.assertTrue(activaciones(g, altar))

    def test_c244_el_objetivo_debe_ser_de_tu_propiedad(self):
        g, altar, _ = montar(5412)
        # Controlada por el rival y de su propiedad: no vale.
        colocar(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertEqual(activaciones(g, altar), [])

    def test_c244_el_objetivo_debe_estar_controlado_por_el_rival(self):
        g, altar, (propio,) = montar(5413, ALIADO2)
        for _ in range(2):
            g.state.oro_de_prueba(P0)
        self.assertEqual(activaciones(g, altar), [])

    def test_c244_una_vez_por_turno(self):
        # El Altar en el Oro Pagado no es un recurso con el que pagar: así el
        # limite se mide sobre la propia habilidad y no sobre su salida.
        g, altar, _ = montar(5414, altar_zona=Zone.ORO_PAGADO)
        colocar(g, P0, ALIADO2, Zone.LINEA_DEFENSA, controlador=P1)
        colocar(g, P0, ALIADO3, Zone.LINEA_DEFENSA, controlador=P1)
        for _ in range(4):
            g.state.oro_de_prueba(P0)
        acc = [a for a in activaciones(g, altar)]
        self.assertTrue(acc)
        g.aplicar(acc[0])
        responder(g, elegir=tuple(c.uid for c in
                                 g.state.jugadores[P0].zona(Zone.LINEA_DEFENSA)))
        self.assertEqual(activaciones(g, altar), [])


if __name__ == "__main__":
    unittest.main()
