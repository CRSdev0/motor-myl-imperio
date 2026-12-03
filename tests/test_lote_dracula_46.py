"""Lote 45 de la edicion Dracula: coste impreso, Zmeu, Ama y Zana.

* #1111 GUSANO ROJO - solo entra pagando su coste impreso; una vez por turno
  busca un Oro en un Castillo y lo pone en tu Oro Pagado; dano al Destierro.
* #1056 ZMEU ABISMAL - solo entra pagando su coste impreso; ETB opcional
  convierte un Oro en Oro sin habilidad y gana su control; al atacar, hasta una
  carta no Oro pierde su habilidad y es Destruida.
* #1125 AMA DEL TYN - solo entra pagando su coste impreso; ETB busca un Totem
  de coste 3 o menos y lo juega sin coste; los Aliados de coste 1 o menos no
  disparan sus ETB.
* #1093 ZANA - observador de entrada de cartas de coste 1 o mas, una vez por
  turno: los jugadores roban una y barajan una de su mano; baraja hasta dos del
  Cementerio; los Aliados oponentes pierden 1 de Fuerza.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, CardType, PlantillaDracula, TP, Zone, colocar_dracula,
    def_de_dracula, eventos_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.game import GameError  # noqa: E402

P0, P1 = 0, 1
GUSANO = 1111
ZMEU = 1056
AMA = 1125
ZANA = 1093
SALVATORE = 1060         # Aliado coste 1 con ETB
BLAJINI = 1052           # Aliado coste 2 con ETB opcional
ALIADO2 = 1152           # Aliado inerte 2/2
TOTEM3 = 1048            # Abadia de Carfax, Totem coste 1
ORO = 1129
ARMA0 = 1013            # Carruaje Infernal, Arma coste 0


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def en_vigilia(g, jugador=0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def disparos(g, clave):
    return [e for e in eventos_dracula(g, "entrada_efecto")
            if e.datos.get("clave") == clave]


class GusanoRojo1111(PlantillaDracula):
    def test_c1111_entrada_del_catalogo(self):
        e = self.assert_entrada(GUSANO, completo_carta=True)
        self.assertTrue(e["solo_coste_impreso"])
        self.assertEqual(e["continuas"][0]["efectos"][0]["destino"],
                         "destierro")

    def test_c1111_no_se_juega_gratis(self):
        g = partida_dracula(1111001)
        gusano = colocar_dracula(g, P0, GUSANO, Zone.MANO)
        con_castillo(g, P0, 3)
        en_vigilia(g, P0)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(gusano.uid, sin_coste=True))
        self.assertIs(gusano.zona, Zone.MANO)

    def test_c1111_no_entra_por_poner_en_juego(self):
        g = partida_dracula(1111002)
        gusano = colocar_dracula(g, P0, GUSANO, Zone.MANO)
        r = E.poner_en_juego(g, P0, n=1, desde="mano", alcance="propio",
                             filtro="aliado")
        self.assertIn(gusano.uid, r["bloqueadas"])
        self.assertIs(gusano.zona, Zone.MANO)

    def test_c1111_la_reduccion_no_baja_su_coste(self):
        g = partida_dracula(1111003)
        gusano = colocar_dracula(g, P0, GUSANO, Zone.MANO)
        self.assertEqual(
            g.coste_efectivo(gusano, jugador=P0, reduccion_efecto=(1, 0)), 7)

    def test_c1111_busca_oro_del_castillo_propio(self):
        g = partida_dracula(1111004)
        gusano = colocar_dracula(g, P0, GUSANO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(gusano)
        oro = poner(g, P0, ORO, Zone.CASTILLO)
        en_vigilia(g, P0)
        from plantilla_dracula import activar_dracula
        activar_dracula(g, gusano, 0, opcion="castillo_propio")
        self.assertIs(oro.zona, Zone.ORO_PAGADO)

    def test_c1111_busca_oro_del_castillo_rival(self):
        g = partida_dracula(1111005)
        gusano = colocar_dracula(g, P0, GUSANO, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(gusano)
        oro = poner(g, P1, ORO, Zone.CASTILLO)
        en_vigilia(g, P0)
        from plantilla_dracula import activar_dracula
        activar_dracula(g, gusano, 0, opcion="castillo_rival")
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(oro.controller, P0)


class ZmeuAbismal1056(PlantillaDracula):
    def test_c1056_entrada_del_catalogo(self):
        e = self.assert_entrada(ZMEU, completo_carta=True)
        self.assertTrue(e["solo_coste_impreso"])
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque"])

    def test_c1056_no_se_juega_gratis(self):
        g = partida_dracula(1056001)
        zmeu = colocar_dracula(g, P0, ZMEU, Zone.MANO)
        con_castillo(g, P0, 3)
        en_vigilia(g, P0)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(zmeu.uid, sin_coste=True))

    def test_c1056_etb_convierte_oro_rival_y_gana_control(self):
        g = partida_dracula(1056002)
        zmeu = colocar_dracula(g, P0, ZMEU, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zmeu)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        g._registrar_y_disparar_etb(zmeu)
        responder_dracula(g)
        self.assertEqual(oro.controller, P0)
        self.assertTrue(oro.efectos_temporales)

    def test_c1056_etb_es_opcional(self):
        g = partida_dracula(1056003)
        zmeu = colocar_dracula(g, P0, ZMEU, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zmeu)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        g._registrar_y_disparar_etb(zmeu)
        responder_dracula(g, aceptar=False)
        self.assertEqual(oro.controller, P1)
        self.assertFalse(oro.efectos_temporales)

    def test_c1056_al_atacar_destruye_una_carta_no_oro(self):
        g = partida_dracula(1056004)
        zmeu = colocar_dracula(g, P0, ZMEU, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zmeu)
        victima = poner(g, P1, SALVATORE, Zone.LINEA_DEFENSA)
        zmeu.turno_entrada_juego = 0
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([zmeu.uid])
        responder_dracula(g, elegir=[victima.uid])
        self.assertIs(victima.zona, Zone.CEMENTERIO)

    def test_c1056_no_puede_elegir_un_oro(self):
        g = partida_dracula(1056005)
        zmeu = colocar_dracula(g, P0, ZMEU, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zmeu)
        oro = poner(g, P1, ORO, Zone.RESERVA_ORO)
        zmeu.turno_entrada_juego = 0
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([zmeu.uid])
        self.assertFalse([e for e in g.elecciones
                          if oro.uid in e.candidatos])


class AmaDelTyn1125(PlantillaDracula):
    def test_c1125_entrada_del_catalogo(self):
        e = self.assert_entrada(AMA, completo_carta=True)
        self.assertTrue(e["solo_coste_impreso"])
        self.assertEqual(e["restricciones"][0]["prohibe"], "disparar")
        self.assertEqual(e["restricciones"][0]["solo_evento"], "etb")

    def test_c1125_no_se_juega_gratis(self):
        g = partida_dracula(1125001)
        ama = colocar_dracula(g, P0, AMA, Zone.MANO)
        en_vigilia(g, P0)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(ama.uid, sin_coste=True))

    def test_c1125_etb_juega_totem_de_coste_3_o_menos(self):
        g = partida_dracula(1125002)
        ama = colocar_dracula(g, P0, AMA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(ama)
        totem = poner(g, P0, TOTEM3, Zone.CASTILLO)
        g._registrar_y_disparar_etb(ama)
        responder_dracula(g)
        self.assertIs(totem.zona, Zone.LINEA_APOYO)

    def test_c1125_sin_totem_no_juega_nada(self):
        g = partida_dracula(1125003)
        ama = colocar_dracula(g, P0, AMA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(ama)
        con_castillo(g, P0, 3, excluir=(AMA,))
        g._registrar_y_disparar_etb(ama)
        responder_dracula(g)
        self.assertEqual(
            len(g.state.jugadores[P0].zona(Zone.LINEA_APOYO)), 1)

    def test_c1125_aliado_coste_1_no_dispara_etb(self):
        g = partida_dracula(1125004)
        ama = colocar_dracula(g, P0, AMA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(ama)
        salv = colocar_dracula(g, P0, SALVATORE, Zone.MANO)
        g.registrar_habilidades_de(salv)
        con_castillo(g, P0, 4)
        jugar_dracula(g, salv)
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1125_aliado_coste_2_si_dispara(self):
        g = partida_dracula(1125005)
        ama = colocar_dracula(g, P0, AMA, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(ama)
        blajini = colocar_dracula(g, P0, BLAJINI, Zone.MANO)
        g.registrar_habilidades_de(blajini)
        con_castillo(g, P0, 4)
        jugar_dracula(g, blajini)
        self.assertTrue(g.elecciones)


class Zana1093(PlantillaDracula):
    def test_c1093_entrada_del_catalogo(self):
        e = self.assert_entrada(ZANA, completo_carta=True)
        self.assertEqual(e["continuas"][0]["ambito"], "aliados_oponentes")
        self.assertEqual(e["programa"][0]["evento"], "entrada")
        self.assertEqual(e["programa"][0]["cuando"], {"filtro": "coste_1_o_mas"})

    def test_c1093_su_propia_entrada_dispara(self):
        g = partida_dracula(1093001)
        zana = colocar_dracula(g, P0, ZANA, Zone.MANO)
        g.registrar_habilidades_de(zana)
        con_castillo(g, P0, 4)
        con_castillo(g, P1, 4)
        relleno_dracula(g, P0, Zone.CEMENTERIO, 2)
        jugar_dracula(g, zana)
        responder_dracula(g)
        (ev,) = disparos(g, "entrada:zana_roba_y_baraja")
        self.assertEqual(len(ev.datos["hechos"][0]["robar"]), 2)

    def test_c1093_entrada_oponente_de_coste_2_dispara(self):
        g = partida_dracula(1093002)
        zana = colocar_dracula(g, P0, ZANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zana)
        aliado = colocar_dracula(g, P1, ALIADO2, Zone.MANO)
        con_castillo(g, P1, 3)
        con_castillo(g, P0, 3)
        jugar_dracula(g, aliado)
        responder_dracula(g)
        self.assertEqual(len(disparos(g, "entrada:zana_roba_y_baraja")), 1)

    def test_c1093_carta_de_coste_0_no_dispara(self):
        g = partida_dracula(1093003)
        zana = colocar_dracula(g, P0, ZANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zana)
        portador = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        arma = colocar_dracula(g, P1, ARMA0, Zone.MANO)
        jugar_dracula(g, arma, objetivo=portador.uid)
        responder_dracula(g)
        self.assertEqual(disparos(g, "entrada:zana_roba_y_baraja"), [])

    def test_c1093_una_vez_por_turno(self):
        g = partida_dracula(1093004)
        zana = colocar_dracula(g, P0, ZANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zana)
        a1 = colocar_dracula(g, P1, ALIADO2, Zone.MANO)
        con_castillo(g, P1, 4)
        con_castillo(g, P0, 4)
        jugar_dracula(g, a1)
        responder_dracula(g)
        # La segunda entrada ocurre DESPUES del primer disparo (que baraja una
        # carta de cada mano): se crea ya resuelta para no interferir.
        a2 = colocar_dracula(g, P1, ALIADO2, Zone.MANO)
        jugar_dracula(g, a2)
        responder_dracula(g)
        self.assertEqual(len(disparos(g, "entrada:zana_roba_y_baraja")), 1)

    def test_c1093_aliados_oponentes_pierden_uno(self):
        g = partida_dracula(1093005)
        zana = colocar_dracula(g, P0, ZANA, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(zana)
        rival = poner(g, P1, ALIADO2, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(rival), 1)


if __name__ == "__main__":
    unittest.main()
