"""Lote 27 de la edicion Dracula: #1013 Carruaje Infernal.

Clausulas:
* no puedes controlar mas copias de esta carta;
* el portador gana 1 de Fuerza y tu oponente no puede ganar su control;
* en tu Vigilia o al comienzo de tu Fase Final, puedes Desterrar una carta de
  un Cementerio;
* en la Fase Final oponente, el Bota dos cartas o tu Barajas hasta dos cartas
  de tu Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula, responder_dracula,
)

P0, P1 = 0, 1
CARRUAJE = 1013
PORTADOR = 1152
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_castillo(g, jugador=0, n=6, excluir=()):
    return relleno_dracula(g, jugador, Zone.CASTILLO, n, excluir=excluir)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


def con_carruaje(g, *, portador=None):
    carruaje = colocar_dracula(g, P0, CARRUAJE, Zone.LINEA_APOYO)
    if portador is None:
        portador = poner(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
    portador.armas.append(carruaje.uid)
    return carruaje, portador


class CarruajeInfernal1013(PlantillaDracula):
    def test_c1013_entrada_del_catalogo(self):
        e = self.assert_entrada(1013, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])
        restr = e["restricciones"][0]
        self.assertEqual(restr["objetivo"], "portador")
        self.assertEqual(restr["prohibe"], "ganar_control")
        act = e["activadas"][0]
        self.assertEqual(act["momentos"],
                         ["vigilia_propia", "fase_final_propia"])
        self.assertTrue(act["una_vez_por_turno"])
        trigger = e["programa"][0]
        self.assertEqual(trigger["evento"], "fase_final")
        self.assertEqual(trigger["turno"], "oponente")
        opciones = trigger["modos_declaracion"]
        self.assertEqual([o["id"] for o in opciones], ["bota", "baraja"])
        self.assertEqual(opciones[0]["pasos"], [{"v":"botar", "params":{"n":2,"a":"rival"}}])
        (ranura,) = opciones[1]["objetivos_declaracion"]
        self.assertEqual(ranura, {"clave":"carruaje_baraja_final", "clase":"carta",
            "zonas":["cementerio"], "de":"propio", "n":2, "minimo":0,
            "movimiento_cementerio":"barajar"})
        self.assertEqual(opciones[1]["pasos"], [{"v":"barajar", "params":{
            "carta":{"ref":ranura["clave"]}}}])

    def test_c1013_portador_gana_1(self):
        g = partida_dracula(101301)
        _, portador = con_carruaje(g)
        self.assertEqual(g.fuerza_efectiva(portador),
                         g.db.get(portador.def_id).fuerza + 1)

    def test_c1013_oponente_no_gana_el_control(self):
        g = partida_dracula(101302)
        _, portador = con_carruaje(g)
        self.assertTrue(g.prohibe_ganar_control(portador, P1)[0])
        self.assertFalse(g.prohibe_ganar_control(portador, P0)[0])

    def test_c1013_activada_destierra_de_un_cementerio(self):
        g = partida_dracula(101303)
        carruaje, _ = con_carruaje(g)
        propio = con_cementerio(g, P0, 1, excluir=(CARRUAJE, PORTADOR))
        rival = con_cementerio(g, P1, 1)
        activar_dracula(g, carruaje, 0, elegir=[rival[0].uid])
        self.assertIs(rival[0].zona, Zone.DESTIERRO)
        self.assertIs(propio[0].zona, Zone.CEMENTERIO)

    def test_c1013_fase_final_oponente_bota_dos(self):
        g = partida_dracula(101304)
        con_carruaje(g)
        con_castillo(g, P1, 5)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g._disparar_ventana("fase_final")
        responder_dracula(g, opcion="bota")
        self.assertEqual(len(g.state.jugadores[1].castillo), 3)

    def test_c1013_fase_final_oponente_baraja_dos(self):
        g = partida_dracula(101305)
        con_carruaje(g)
        propios = con_cementerio(g, P0, 2, excluir=(CARRUAJE, PORTADOR))
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g._disparar_ventana("fase_final")
        responder_dracula(g, opcion="baraja",
                          elegir=[c.uid for c in propios])
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1013_no_dispara_en_tu_propia_fase_final(self):
        g = partida_dracula(101306)
        con_carruaje(g)
        con_castillo(g, P1, 5)
        g.state.turno_de = P0
        g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[1].castillo), 5)


if __name__ == "__main__":
    unittest.main()
