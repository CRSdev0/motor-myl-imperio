"""F4 lote J: #170 Daga del Bandido.

Un test por cláusula:

* «El portador gana 2 de Fuerza» (aura de portador);
* «si es un Bandido, a tu oponente le cuesta un Oro adicional jugar cartas en tu
  Vigilia» (recargo B2 por fase, condicionado al portador);
* «Cuando entra en juego, cada jugador Bota tres cartas. Si se Botaron Oros, pon
  uno de ellos en tu Oro Pagado» (ETB + recuperación desde las Botadas).

Interpretación de IA (EDE), no ruling oficial: AMB-168.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    CardType, PlantillaCartas, TP, Zone, colocar, def_de, definicion_libre,
    jugar_desde_mano, partida, relleno,
)

P0, P1 = 0, 1
DAGA = 170
BANDIDO = 127      # El Bandido Egipcio (Aliado de nombre Bandido)


def _portador(g, numero=BANDIDO, jugador=P0):
    return colocar(g, jugador, numero, Zone.LINEA_DEFENSA)


def _encarnar(g, portador, jugador=P0):
    daga = colocar(g, jugador, DAGA, Zone.LINEA_DEFENSA)
    portador.armas.append(daga.uid)
    g.registrar_habilidades_de(daga)
    return daga


def _carta_rival(g, coste=2):
    d = definicion_libre(g, CardType.ALIADO, coste=coste)
    return colocar(g, P1, d.numero, Zone.MANO)


class DagaDelBandido170(PlantillaCartas):
    def test_c170_entrada_del_catalogo(self):
        # Pendiente de decisión del usuario (AMB-168 sin canonizar): «uno de
        # ellos» se limita a Oros propios; no se marca completa.
        e = self.assert_entrada(DAGA, completo_carta=True)
        self.assertTrue(e.get("pendiente"))
        self.assertEqual(len(e["continuas"]), 2)
        pasos = e["programa"][0]["pasos"]
        self.assertEqual([p["v"] for p in pasos],
                         ["botar", "poner_en_oro_pagado"])
        self.assertEqual(pasos[1]["params"]["desde"], "botados")

    # -- Aura del portador ---------------------------------------------
    def test_c170_el_portador_gana_dos_de_fuerza(self):
        g = partida(7101)
        portador = _portador(g)
        base = g.db.get(portador.def_id).fuerza
        _encarnar(g, portador)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)

    def test_c170_solo_el_portador_gana_la_fuerza(self):
        g = partida(7102)
        portador = _portador(g)
        otro = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                       Zone.LINEA_DEFENSA)
        base_otro = g.db.get(otro.def_id).fuerza
        _encarnar(g, portador)
        self.assertEqual(g.fuerza_efectiva(otro), base_otro)

    # -- Recargo al rival en tu Vigilia --------------------------------
    def test_c170_recargo_al_jugar_si_el_portador_es_bandido(self):
        g = partida(7103)
        portador = _portador(g)
        _encarnar(g, portador)
        carta = _carta_rival(g, coste=2)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_efectivo(carta, jugador=P1), 3)

    def test_c170_sin_recargo_si_el_portador_no_es_bandido(self):
        g = partida(7104)
        d = definicion_libre(g, CardType.ALIADO,
                             excluir=(def_de(BANDIDO).id,))
        portador = _portador(g, numero=d.numero)
        _encarnar(g, portador)
        carta = _carta_rival(g, coste=2)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_efectivo(carta, jugador=P1), 2)

    def test_c170_sin_recargo_fuera_de_la_vigilia(self):
        g = partida(7105)
        portador = _portador(g)
        _encarnar(g, portador)
        carta = _carta_rival(g, coste=2)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.DECLARAR_ATAQUE
        self.assertEqual(g.coste_efectivo(carta, jugador=P1), 2)

    def test_c170_sin_recargo_en_el_turno_del_rival(self):
        g = partida(7106)
        portador = _portador(g)
        _encarnar(g, portador)
        carta = _carta_rival(g, coste=2)
        g.state.turno_de = g.state.activo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.coste_efectivo(carta, jugador=P1), 2)

    def test_c170_el_recargo_solo_alcanza_a_jugar_cartas(self):
        """La DB dice «jugar cartas»: no recarga activar habilidades."""
        g = partida(7107)
        portador = _portador(g)
        _encarnar(g, portador)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertEqual(g.recargo_por_fase(P1, "jugar"), 1)
        self.assertEqual(g.recargo_por_fase(P1, "habilidades"), 0)

    # -- ETB: Botar y recuperar un Oro --------------------------------
    def _montar_etb(self, seed, oros_propios, oros_rival, *, oro_previo=False):
        g = partida(seed)
        bandido = _portador(g)
        previo = None
        if oro_previo:
            d = definicion_libre(g, CardType.ORO)
            previo = colocar(g, P0, d.numero, Zone.CEMENTERIO)
        propios = []
        # 5 cartas por Castillo: Bota 3 y quedan 2 (con 3 exactas el Castillo
        # se vaciaria y la partida terminaria antes de resolver el resto).
        for _ in range(oros_propios):
            d = definicion_libre(g, CardType.ORO)
            propios.append(colocar(g, P0, d.numero, Zone.CASTILLO))
        relleno(g, P0, Zone.CASTILLO, 5 - oros_propios,
                excluir_numeros=(DAGA,))
        for _ in range(oros_rival):
            d = definicion_libre(g, CardType.ORO)
            colocar(g, P1, d.numero, Zone.CASTILLO)
        relleno(g, P1, Zone.CASTILLO, 5 - oros_rival,
                excluir_numeros=(DAGA,))
        daga = colocar(g, P0, DAGA, Zone.MANO)
        jugar_desde_mano(g, daga, objetivo=bandido.uid)
        return g, bandido, daga, propios, previo

    def test_c170_etb_cada_jugador_bota_tres(self):
        g, bandido, daga, _, _ = self._montar_etb(7110, 1, 0)
        self.assertIn(daga.uid, bandido.armas)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 2)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 3)

    def test_c170_etb_oro_botado_va_a_tu_oro_pagado(self):
        g, _bandido, _daga, propios, _ = self._montar_etb(7111, 1, 0)
        oro = propios[0]
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIn(oro, list(g.state.jugadores[P0].oro_pagado))
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 2)

    def test_c170_etb_sin_oros_botados_no_pone_nada(self):
        g, _bandido, _daga, _, _ = self._montar_etb(7112, 0, 0)
        self.assertFalse([c for c in g.state.jugadores[P0].oro_pagado
                          if c.def_id >= 0])
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 3)

    def test_c170_etb_toma_un_oro_botado_del_rival(self):
        # Dictamen 2026-11-07: «uno de ellos» incluye los Oros botados por el
        # rival; el dueño original se conserva y tu eres el controlador.
        g, _bandido, _daga, _, _ = self._montar_etb(7113, 0, 1)
        pagados = [c for c in g.state.jugadores[P0].oro_pagado
                   if c.def_id >= 0]
        self.assertEqual(len(pagados), 1)
        oro = pagados[0]
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.owner, P1)
        self.assertEqual(oro.controller, P0)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 3)

    def test_c170_el_oro_ajeno_destruido_vuelve_a_su_dueno(self):
        from plantilla_cartas import Zone as Z

        g, _bandido, _daga, _, _ = self._montar_etb(7116, 0, 1)
        oro = next(c for c in g.state.jugadores[P0].oro_pagado
                   if c.def_id >= 0)
        self.assertEqual(oro.owner, P1)
        g.state.mover(oro, Z.CEMENTERIO, razon="destruido")
        self.assertIn(oro, list(g.state.jugadores[P1].cementerio))
        self.assertNotIn(oro, list(g.state.jugadores[P0].cementerio))

    def test_c170_al_agrupar_el_oro_ajeno_va_a_tu_reserva(self):
        g, _bandido, _daga, _, _ = self._montar_etb(7117, 0, 1)
        oro = next(c for c in g.state.jugadores[P0].oro_pagado
                   if c.def_id >= 0)
        self.assertEqual(oro.owner, P1)
        self.assertEqual(oro.controller, P0)
        g.state.turno_de = P0
        g.state.agrupar(P0)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertIn(oro, list(g.state.jugadores[P0].reserva_oro))
        self.assertEqual(oro.owner, P1)

    def test_c170_con_dos_oros_botados_elige_uno(self):
        # Un Oro propio y otro rival: la eleccion queda abierta y el elegido
        # conserva su dueño.
        g, _bandido, _daga, propios, _ = self._montar_etb(7115, 1, 1)
        pendiente = next((e for e in g.elecciones
                          if e.clave.startswith("daga_botados")), None)
        self.assertIsNotNone(pendiente)
        self.assertEqual(len(pendiente.candidatos), 2)
        from plantilla_cartas import Action

        g.aplicar(Action.elegir_cartas((pendiente.candidatos[0],)))
        pagados = [c for c in g.state.jugadores[P0].oro_pagado
                   if c.def_id >= 0]
        self.assertEqual(len(pagados), 1)
        self.assertIs(pagados[0].zona, Zone.ORO_PAGADO)

    def test_c170_etb_no_toma_un_oro_que_ya_estaba_en_el_cementerio(self):
        """Solo cuentan los Oros que ESTE ETB Botó, no cualquier Oro previo."""
        g, _bandido, _daga, _, previo = self._montar_etb(
            7114, 0, 0, oro_previo=True)
        self.assertIs(previo.zona, Zone.CEMENTERIO)
        self.assertFalse([c for c in g.state.jugadores[P0].oro_pagado
                          if c.def_id >= 0])



if __name__ == "__main__":
    unittest.main()
