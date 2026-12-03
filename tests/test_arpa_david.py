"""#253 Arpa de David: permiso desde el Cementerio, ETB y activada de Vigilia.

Cláusulas (AMB-132/AMB-133/AMB-134):

* «Puedes ponerlo en juego desde tu Cementerio como si estuviera en tu mano»:
  permiso de origen ``jugable_desde: ["cementerio"]``, misma puesta de Oro del
  turno (DAR 5.B.3), opcional y solo para Oros con la cláusula.
* «Cuando entra en juego, Roba una carta».
* «En tu Vigilia, una vez por turno, puedes Barajar una carta que controles
  para Barajar una carta oponente de coste 1 o menos»: coste ``barajar``
  restringido a cartas EN JUEGO propias (``solo_en_juego``) y objetivo rival
  de coste impreso <= 1.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    entrada_de, eventos, partida, relleno,
)

P0, P1 = 0, 1
ARPA = 253


def montar(seed=2530):
    g = partida(seed)
    g.primer_turno = False
    return g


def poner_desde_cementerio(g, inst):
    """Pone ``inst`` desde el Cementerio por la acción real de Oro del turno."""
    p = g.state.jugadores[inst.owner]
    p.oro_puesto_este_turno = False
    p.ha_hecho_accion_en_vigilia = False
    g.state.turno_de = g.state.activo = inst.owner
    g.state.tp = TP.PONER_ORO
    acc = [a for a in g.acciones_legales(inst.owner)
           if a.tipo.name == "PONER_ORO" and a.uid == inst.uid]
    assert len(acc) == 1, acc
    g.aplicar(acc[0])


def activaciones(g, fuente):
    return [a for a in g.acciones_legales(P0)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


class ArpaDeDavid253(PlantillaCartas):
    def test_c253_entrada_del_catalogo(self):
        e = self.assert_entrada(ARPA, completo_carta=True)
        self.assertEqual(e["jugable_desde"], ["cementerio"])
        self.assertEqual([a["clave"] for a in e["activadas"]],
                         ["activada:arpa_david_barajar"])
        coste = e["activadas"][0]["coste"]
        self.assertEqual((coste["accion"], coste["solo_en_juego"]),
                         ("barajar", True))
        self.assertEqual(e["activadas"][0]["momentos"], ["vigilia_propia"])
        self.assertTrue(e["activadas"][0]["una_vez_por_turno"])

    def test_c253_etb_roba_una_carta_al_entrar(self):
        g = montar(2531)
        relleno(g, P0, Zone.CASTILLO, 3)
        d = colocar(g, P0, ARPA, Zone.MANO)
        tope = [c.uid for c in g.state.jugadores[P0].castillo]
        mano = len(g.state.jugadores[P0].mano)
        from plantilla_cartas import poner_oro_en_reserva

        poner_oro_en_reserva(g, d)
        self.assertIs(d.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].mano],
                         [tope[0]])
        self.assertEqual([e.datos["clave"] for e in eventos(g, "etb_efecto")],
                         ["etb:roba1"])

    def test_c253_permiso_pone_el_oro_desde_el_cementerio_y_roba(self):
        g = montar(2532)
        relleno(g, P0, Zone.CASTILLO, 3)
        d = colocar(g, P0, ARPA, Zone.CEMENTERIO)
        tope = [c.uid for c in g.state.jugadores[P0].castillo]
        poner_desde_cementerio(g, d)
        self.assertIs(d.zona, Zone.RESERVA_ORO)
        self.assertIs(d.origen_entrada, Zone.CEMENTERIO)
        self.assertEqual([c.uid for c in g.state.jugadores[P0].mano],
                         [tope[0]])
        self.assertEqual([e.datos["clave"] for e in eventos(g, "etb_efecto")],
                         ["etb:roba1"])

    def test_c253_permiso_no_se_ofrece_para_un_oro_sin_la_clausula(self):
        g = montar(2533)
        d = colocar(g, P0, definicion_libre(g, CardType.ORO).numero,
                    Zone.CEMENTERIO)
        p = g.state.jugadores[P0]
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        g.state.tp = TP.PONER_ORO
        self.assertFalse(any(
            a.tipo.name == "PONER_ORO" and a.uid == d.uid
            for a in g.acciones_legales(P0)))
        self.assertIs(d.zona, Zone.CEMENTERIO)

    def test_c253_permiso_consume_la_puesta_de_oro_del_turno(self):
        g = montar(2534)
        d = colocar(g, P0, ARPA, Zone.CEMENTERIO)
        relleno(g, P0, Zone.CASTILLO, 2)
        poner_desde_cementerio(g, d)
        self.assertTrue(g.state.jugadores[P0].oro_puesto_este_turno)
        self.assertFalse(any(
            a.tipo.name == "PONER_ORO" for a in g.acciones_legales(P0)))

    def test_c253_activada_baraja_una_carta_propia_y_una_rival_de_coste_1(self):
        g = montar(2535)
        arpa = colocar(g, P0, ARPA, Zone.RESERVA_ORO)
        coste = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                        Zone.LINEA_DEFENSA)
        rival = colocar(g, P1,
                        definicion_libre(g, CardType.ALIADO, coste=1).numero,
                        Zone.LINEA_DEFENSA)
        acc = [a for a in activaciones(g, arpa) if coste.uid in a.uids]
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        for _ in range(4):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if "habilidad_objetivo" in e.clave:
                g.aplicar(Action.elegir_cartas((rival.uid,)))
            else:  # pragma: no cover - diagnostico
                self.fail(f"eleccion inesperada: {e.clave}")
        self.assertIs(coste.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertIs(arpa.zona, Zone.RESERVA_ORO)
        self.assertEqual([e.jugador for e in eventos(g, "barajar_castillo")],
                         [P0, P1])

    def test_c253_activada_no_se_ofrece_sin_objetivo_rival_de_coste_1(self):
        g = montar(2536)
        arpa = colocar(g, P0, ARPA, Zone.RESERVA_ORO)
        colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                Zone.LINEA_DEFENSA)
        # Un Aliado rival de coste 2 no cumple «de coste 1 o menos».
        colocar(g, P1,
                definicion_libre(g, CardType.ALIADO, coste=2).numero,
                Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones(g, arpa), [])

    def test_c253_activada_no_toma_como_objetivo_una_carta_propia(self):
        g = montar(2537)
        arpa = colocar(g, P0, ARPA, Zone.RESERVA_ORO)
        colocar(g, P0,
                definicion_libre(g, CardType.ALIADO, coste=1).numero,
                Zone.LINEA_DEFENSA)
        self.assertEqual(activaciones(g, arpa), [])

    def test_c253_activada_una_vez_por_turno(self):
        g = montar(2538)
        arpa = colocar(g, P0, ARPA, Zone.RESERVA_ORO)
        coste = colocar(g, P0, definicion_libre(g, CardType.ALIADO).numero,
                        Zone.LINEA_DEFENSA)
        rival = colocar(g, P1,
                        definicion_libre(g, CardType.ALIADO, coste=1).numero,
                        Zone.LINEA_DEFENSA)
        g.aplicar([a for a in activaciones(g, arpa) if coste.uid in a.uids][0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertIs(arpa.zona, Zone.RESERVA_ORO)
        self.assertEqual(activaciones(g, arpa), [])

    def test_c253_activada_puede_pagar_barajando_la_propia_arpa(self):
        g = montar(2539)
        arpa = colocar(g, P0, ARPA, Zone.RESERVA_ORO)
        rival = colocar(g, P1,
                        definicion_libre(g, CardType.ALIADO, coste=1).numero,
                        Zone.LINEA_DEFENSA)
        acc = activaciones(g, arpa)
        self.assertEqual(len(acc), 1)      # única candidata al coste: la fuente
        g.aplicar(acc[0])
        for _ in range(4):
            if not g.elecciones:
                break
            g.aplicar(Action.elegir_cartas((rival.uid,)))
        self.assertIs(arpa.zona, Zone.CASTILLO)
        self.assertIs(rival.zona, Zone.CASTILLO)

    def test_c253_activada_solo_en_la_vigilia_propia(self):
        g = montar(2540)
        declaracion = entrada_de(ARPA)["activadas"][0]
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.activo = P0
        self.assertTrue(g._ventana_activacion(P0, declaracion)[0])
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertFalse(g._ventana_activacion(P0, declaracion)[0])


if __name__ == "__main__":
    unittest.main()
