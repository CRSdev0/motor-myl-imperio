"""F4 D.KWTEMP/D.REST: #287 Espada Divina.

Un test por cláusula:

* el portador gana 2 de Fuerza y Furia;
* al entrar en juego o cuando su portador ataque, elige entre Destruir una
  carta en juego que no sea Oro o hasta dos Tótem cuyos costes sumen hasta 3;
* después Roba una carta y tu oponente Bota tres;
* si controlas dos o más Armas, esta habilidad no puede ser cancelada.

Interpretación de IA (EDE), no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, PlantillaCartas, Zone, colocar, partida, relleno,
)

from myl.engine import GameError, efectos as E  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ESPADA = 287
PORTADOR = 4           # Uriel: Aliado normal sin keywords ni auras
VICTIMA = 158          # Cush: Aliado normal sin Indestructible
OTRA_ARMA = 231        # Espada del Orden
ORO = 227
TOTEM_2 = 200          # Stonehenge, coste 2
TOTEM_3 = 144          # Magog, coste 3
TOTEM_1 = 143          # Puerta del Firmamento, coste 1


def montar(seed=4000):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 20, permitir_conectadas=True)
    relleno(g, P1, Zone.CASTILLO, 20, permitir_conectadas=True)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    return g


def equipar(g, *, portador=True):
    espada = colocar(g, P0, ESPADA, Zone.MANO)
    g.state.oro_de_prueba(P0)
    p = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA) if portador else None
    g.aplicar(Action.jugar(espada.uid, objetivo=p.uid if p else None))
    return g, espada, p


def elegir_modo(g, modo):
    g.aplicar(Action.elegir_opcion(modo))
    return g.elecciones[0] if g.elecciones else None


def resolver_modo(g, modo, uids=()):
    """Elige el modo y confirma la selecci?n si el verbo la abri?."""
    g.aplicar(Action.elegir_opcion(modo))
    if g.elecciones and g.elecciones[0].clave.startswith("destruir"):
        g.aplicar(Action.elegir_cartas(tuple(uids)))


class EspadaDivina287(PlantillaCartas):
    def test_c287_entrada_del_catalogo(self):
        e = self.assert_entrada(ESPADA, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "ataque"])
        for p in e["programa"]:
            modo = p["pasos"][0]
            self.assertEqual(modo["op"], "elegir_entre")
            self.assertEqual(
                [o["clave"] for o in modo["opciones"]],
                ["carta", "totems"])
            carta = modo["opciones"][0]["pasos"][0]
            self.assertEqual(carta["v"], "destruir")
            self.assertEqual(carta["params"]["filtro"], "no_oro")
            totems = modo["opciones"][1]["pasos"][0]
            self.assertEqual(totems["params"]["filtro"], "totem")
            self.assertEqual(totems["params"]["n"], 2)
            self.assertTrue(totems["params"]["hasta"])
            self.assertEqual(totems["params"]["suma_coste_max"], 3)
            self.assertEqual(p["pasos"][1]["v"], "robar")
            self.assertEqual(p["pasos"][2]["v"], "botar")
            self.assertEqual(p["pasos"][2]["params"]["n"], 3)
            self.assertEqual(p["pasos"][2]["params"]["a"], "rival")
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["requiere_tipo"], "arma")
        self.assertEqual(cont["efectos"], [
            {"tipo": "fuerza", "valor": 2},
            {"tipo": "keyword", "keyword": "furia"},
        ])
        restr = e["restricciones"][0]
        self.assertEqual(restr["prohibe"], "ser_cancelado")
        self.assertEqual(restr["objetivo"], "habilidades_de_si_misma")
        self.assertEqual(restr["condiciones"],
                         [{"tipo": "controlas_al_menos", "de": "arma",
                           "n": 2}])

    def test_c287_el_portador_gana_2_de_fuerza_y_furia(self):
        g = montar(4001)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        base = g.db.get(portador.def_id).fuerza
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        self.assertIs(espada.zona, Zone.LINEA_APOYO)
        self.assertIn(espada.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)
        # Al salir el Arma cesa el aura.
        E.destruir(g, P0, carta=espada.uid, a="propio")
        self.assertEqual(g.fuerza_efectiva(portador), base)
        self.assertFalse(
            C.keywords_con_auras(g, portador, registrar=False) & KW_FURIA)

    def test_c287_etb_destruye_una_carta_que_no_sea_oro(self):
        g = montar(4002)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        victima = colocar(g, P1, VICTIMA, Zone.LINEA_DEFENSA)
        oro = colocar(g, P1, ORO, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        eleccion = elegir_modo(g, "carta")
        self.assertIn(victima.uid, eleccion.candidatos)
        self.assertNotIn(oro.uid, eleccion.candidatos)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        self.assertIs(victima.zona, Zone.CEMENTERIO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_c287_el_modo_totems_respeta_la_suma_de_costes(self):
        g = montar(4003)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        t2 = colocar(g, P1, TOTEM_2, Zone.LINEA_APOYO)
        t3 = colocar(g, P1, TOTEM_3, Zone.LINEA_APOYO)
        t1 = colocar(g, P1, TOTEM_1, Zone.LINEA_APOYO)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        eleccion = elegir_modo(g, "totems")
        self.assertEqual(eleccion.minimo, 0)
        self.assertEqual(eleccion.maximo, 2)
        # 2 + 3 = 5 > 3: el conjunto no es legal.
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_cartas((t2.uid, t3.uid)))
        # 2 + 1 = 3: legal.
        g.aplicar(Action.elegir_cartas((t2.uid, t1.uid)))
        self.assertIs(t2.zona, Zone.CEMENTERIO)
        self.assertIs(t1.zona, Zone.CEMENTERIO)
        self.assertIs(t3.zona, Zone.LINEA_APOYO)

    def test_c287_el_modo_totems_permite_no_destruir_ninguno(self):
        g = montar(4004)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        t3 = colocar(g, P1, TOTEM_3, Zone.LINEA_APOYO)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        elegir_modo(g, "totems")
        g.aplicar(Action.elegir_cartas(()))
        self.assertIs(t3.zona, Zone.LINEA_APOYO)

    def test_c287_roba_una_y_el_oponente_bota_tres(self):
        g = montar(4005)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        colocar(g, P1, TOTEM_1, Zone.LINEA_APOYO)
        castillo_rival = len(g.state.jugadores[P1].castillo)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        elegir_modo(g, "totems")
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 1)
        self.assertEqual(len(g.state.jugadores[P1].castillo),
                         castillo_rival - 3)

    def test_c287_se_dispara_cuando_su_portador_ataca(self):
        g = montar(4006)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        resolver_modo(g, "totems")
        portador.turno_entrada_juego = g.state.turno - 1
        g.state.tp = TP.DECLARAR_ATAQUE
        g._declarar_ataque([portador.uid])
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].clave, "espada_divina_modo")
        self.assertEqual(set(g.elecciones[0].opciones), {"carta", "totems"})

    def test_c287_con_dos_armas_la_habilidad_no_puede_cancelarse(self):
        g = montar(4007)
        espada = colocar(g, P0, ESPADA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        g.aplicar(Action.jugar(espada.uid, objetivo=portador.uid))
        resolver_modo(g, "totems")
        # Solo una Arma: la habilidad sí podría cancelarse.
        self.assertFalse(
            g._inmunidad_continua("ser_cancelado", P0, espada.uid))
        colocar(g, P0, OTRA_ARMA, Zone.LINEA_APOYO)
        self.assertTrue(
            g._inmunidad_continua("ser_cancelado", P0, espada.uid))


if __name__ == "__main__":
    unittest.main()
