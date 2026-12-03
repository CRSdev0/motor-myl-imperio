"""Lote 40 de la edicion Dracula: Estaca y Martillo, Baston de la Bestia y Miedo en Whitby.

Clausulas:
* #1032 Estaca y Martillo: jugable al comienzo de cualquier Fase o en Guerra;
  portador +2 y protegido solo frente a Aliados oponentes; activada de barajar
  un Aliado de coste 2 o menos o buscar una carta no Talisman.
* #1221 Baston de la Bestia: pago de Oro para subir Aliado/Totem del Cementerio;
  en Guerra y sin Oros en Reserva, descartar para cancelar un ataque o dar +1 a
  hasta tres Aliados.
* #1079 Miedo en Whitby: el oponente muestra hasta dos Aliados de distinto
  coste; Bota el mayor coste y el jugador del Talisman Roba el menor.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, CardType, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402

P0, P1 = 0, 1
ESTACA = 1032
BASTON = 1221
MIEDO = 1079


def entra(g, numero, zona=Zone.LINEA_DEFENSA, jugador=0, *, etb=False,
          controlador=None):
    c = colocar_dracula(g, jugador, numero, zona, controlador=controlador)
    g.registrar_habilidades_de(c)
    if etb:
        g._registrar_y_disparar_etb(c)
    return c


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def relleno(g, jugador, zona, n, *, tipo=CardType.ALIADO):
    return relleno_dracula(g, jugador, zona, n, tipo=tipo)


def castillo(g, jugador=0, n=5):
    return relleno(g, jugador, Zone.CASTILLO, n)


def con_oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def equipar(g, portador, arma):
    portador.armas.append(arma.uid)


class EstacaMartillo1032(PlantillaDracula):
    def test_c1032_portador_gana_dos(self):
        g = partida_dracula(1032001)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        arma = entra(g, ESTACA, Zone.LINEA_APOYO)
        equipar(g, host, arma)
        self.assertEqual(g.fuerza_efectiva(host), 4)

    def test_c1032_protege_solo_de_aliados_oponentes(self):
        g = partida_dracula(1032002)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        arma = entra(g, ESTACA, Zone.LINEA_APOYO)
        equipar(g, host, arma)
        rival = poner(g, P1, 1156, Zone.LINEA_DEFENSA)
        propio = poner(g, P0, 1089, Zone.LINEA_DEFENSA)
        talisman = poner(g, P1, 1169, Zone.MANO)
        self.assertFalse(g.puede_ser_afectado(host, rival)[0])
        self.assertTrue(g.puede_ser_afectado(host, propio)[0])
        self.assertTrue(g.puede_ser_afectado(host, talisman)[0])

    def test_c1032_activada_baraja_aliado_coste_dos(self):
        g = partida_dracula(1032003)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        arma = entra(g, ESTACA, Zone.LINEA_APOYO)
        equipar(g, host, arma)
        objetivo = poner(g, P0, 1089, Zone.LINEA_DEFENSA)
        activar_dracula(g, arma, 0, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.CASTILLO)

    def test_c1032_activada_busca_no_talisman(self):
        g = partida_dracula(1032004)
        host = poner(g, P0, 1156, Zone.LINEA_DEFENSA)
        arma = entra(g, ESTACA, Zone.LINEA_APOYO)
        equipar(g, host, arma)
        castillo(g, P0, 3)
        activar_dracula(g, arma, 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1032_momentos_de_juego(self):
        entrada = __import__("plantilla_dracula").entrada_de_dracula(ESTACA)
        self.assertIn("cualquier_fase", entrada["momentos_jugar"])
        self.assertIn("guerra", entrada["momentos_jugar"])


class BastonBestia1221(PlantillaDracula):
    def test_c1221_sube_aliado_del_cementerio(self):
        g = partida_dracula(1221001)
        baston = entra(g, BASTON, Zone.RESERVA_ORO)
        aliado = poner(g, P0, 1068, Zone.CEMENTERIO)
        con_oro(g, P0, 1)
        activar_dracula(g, baston, 0, elegir=[aliado.uid])
        self.assertIs(aliado.zona, Zone.MANO)

    def test_c1221_sube_totem_del_cementerio(self):
        g = partida_dracula(1221002)
        baston = entra(g, BASTON, Zone.RESERVA_ORO)
        totem = poner(g, P0, 1083, Zone.CEMENTERIO)
        con_oro(g, P0, 1)
        activar_dracula(g, baston, 0, elegir=[totem.uid])
        self.assertIs(totem.zona, Zone.MANO)

    def test_c1221_en_guerra_cancela_ataque(self):
        g = partida_dracula(1221003)
        baston = entra(g, BASTON, Zone.RESERVA_ORO)
        atacante = poner(g, P1, 1156, Zone.LINEA_ATAQUE)
        g.atacantes.append(atacante.uid)
        descarte = poner(g, P0, 1089, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        activar_dracula(g, baston, 1, elegir=[atacante.uid])
        self.assertNotIn(atacante.uid, g.atacantes)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_c1221_en_guerra_da_fuerza_a_tres(self):
        g = partida_dracula(1221004)
        baston = entra(g, BASTON, Zone.RESERVA_ORO)
        aliados = [poner(g, P0, 1156, Zone.LINEA_DEFENSA)
                   for _ in range(4)]
        poner(g, P0, 1089, Zone.MANO)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        activar_dracula(g, baston, 2,
                        elegir=[c.uid for c in aliados[:3]])
        self.assertEqual(g.fuerza_efectiva(aliados[0]), 3)
        self.assertEqual(g.fuerza_efectiva(aliados[3]), 2)

    def test_c1221_no_se_ofrece_con_oro_en_reserva(self):
        g = partida_dracula(1221005)
        baston = entra(g, BASTON, Zone.RESERVA_ORO)
        relleno(g, P0, Zone.RESERVA_ORO, 1, tipo=CardType.ORO)
        poner(g, P0, 1089, Zone.MANO)   # descartable: aisla la condicion
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        acts = [a for a in activaciones_dracula(g, baston)
                if a.objetivo == 1]
        self.assertFalse(acts)


class MiedoWhitby1079(PlantillaDracula):
    def test_c1079_bota_mayor_coste_y_roba_menor(self):
        g = partida_dracula(1079001)
        carta = colocar_dracula(g, P0, MIEDO, Zone.MANO)
        barata = poner(g, P1, 1068, Zone.CASTILLO)     # coste 1
        cara = poner(g, P1, 1156, Zone.CASTILLO)       # coste 3
        oro = relleno(g, P1, Zone.CASTILLO, 1, tipo=CardType.ORO)[0]
        castillo(g, P1, 4)
        castillo(g, P0, 4)
        # Orden fisico: barata, oro, cara, resto.
        cast = g.state.jugadores[P1].castillo
        orden = [barata, oro, cara] + [c for c in cast
                                       if c not in (barata, oro, cara)]
        cast.clear(); cast.extend(orden)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(carta.uid))
        responder_dracula(g)
        # Bota 3 (mayor coste 3) y roba 1 (menor coste 1).
        self.assertEqual(len(g.state.jugadores[P1].castillo), len(orden) - 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c1079_no_bota_si_no_hay_dos_costes_distintos(self):
        g = partida_dracula(1079002)
        carta = colocar_dracula(g, P0, MIEDO, Zone.MANO)
        poner(g, P1, 1068, Zone.CASTILLO)
        relleno(g, P1, Zone.CASTILLO, 4, tipo=CardType.ORO)
        castillo(g, P0, 4)
        con_oro(g, P0, 1)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        g.aplicar(Action.jugar(carta.uid))
        responder_dracula(g)
        # Sin dos Aliados de distinto coste, Mostrar no encuentra grupo: no Bota.
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)


if __name__ == "__main__":
    unittest.main()
