"""F4 D.TRIGMOV/D.COSTE: #231 Espada del Orden.

Un test por cláusula:

* jugable en la Guerra de Talismanes (`momentos_jugar: [guerra]`);
* el portador gana 2 de Fuerza e Indesterrable (continua de portador);
* al entrar, sube hasta dos cartas al azar del Cementerio y hasta un Aliado
  oponente de coste 2 o menos a la mano;
* al ser Destruida, puedes Descartar una carta para subirla a tu mano
  (`salida` con `cuando: {causa: destruida}` y `subir` con `fuente_propia`).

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
from test_cartas_oleada3_fuerza import responder  # noqa: E402

from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1
ESPADA = 231


def montar(seed=1300):
    g = partida(seed)
    relleno(g, P0, Zone.CASTILLO, 12)
    relleno(g, P1, Zone.CASTILLO, 12)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.prioridad = P0
    return g


def con_portador(g, seed=0):
    portador = colocar(g, P0, 77, Zone.LINEA_DEFENSA)
    arma = colocar(g, P0, ESPADA, Zone.LINEA_DEFENSA)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    return portador, arma


class EspadaDelOrden231(PlantillaCartas):
    def test_c231_entrada_del_catalogo(self):
        e = self.assert_entrada(ESPADA, completo_carta=True)
        self.assertEqual(e["momentos_jugar"], ["guerra"])
        cont = e["continuas"][0]
        self.assertEqual(cont["ambito"], "portador")
        self.assertEqual(cont["requiere_tipo"], "arma")
        efectos = {i["tipo"]: i for i in cont["efectos"]}
        self.assertEqual(efectos["fuerza"]["valor"], 2)
        self.assertEqual(efectos["keyword"]["keyword"], "indesterrable")
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "salida"])
        salida = e["programa"][1]
        self.assertEqual(salida["cuando"], {"causa": "destruida"})
        self.assertEqual(salida["coste"]["accion"], "descartar")
        subir = salida["pasos"][1]
        self.assertEqual(subir["v"], "subir")
        self.assertTrue(subir["params"]["fuente_propia"])
        etb = e["programa"][0]["pasos"]
        self.assertTrue(etb[0]["params"]["al_azar"])
        self.assertEqual((etb[0]["op"], etb[0]["n"]), ("hasta", 2))
        self.assertEqual(etb[1]["params"]["a"], "rival")
        self.assertTrue(etb[1]["params"]["hasta"])

    def test_c231_el_portador_gana_2_de_fuerza_e_indesterrable(self):
        g = montar(1301)
        portador, arma = con_portador(g)
        self.assertEqual(g.fuerza_efectiva(portador), 2 + 2)
        self.assertTrue(g.es_indesterrable(portador))

    def test_c231_etb_sube_dos_al_azar_del_cementerio(self):
        g = montar(1302)
        _portador, arma = con_portador(g)
        cartas = [colocar(g, P0, n, Zone.CEMENTERIO) for n in (33, 158, 24)]
        g._registrar_y_disparar_etb(arma)
        # «hasta dos»: primero se decide cuantas; cuales salen es al azar.
        responder(g, opcion="2")
        en_mano = [c.uid for c in g.state.jugadores[P0].mano]
        subidas = [c for c in cartas if c.uid in en_mano]
        self.assertEqual(len(subidas), 2)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)

    def test_c231_etb_sube_un_aliado_oponente_de_coste_2_o_menos(self):
        g = montar(1303)
        _portador, arma = con_portador(g)
        barato = colocar(g, P1, 158, Zone.LINEA_DEFENSA)   # Aliado coste 1
        caro = colocar(g, P1, 33, Zone.LINEA_DEFENSA)      # Aliado coste 3
        g._registrar_y_disparar_etb(arma)
        responder(g, elegir=[barato.uid])
        self.assertIn(barato.uid, [c.uid for c in g.state.jugadores[P1].mano])
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c231_jugable_en_la_guerra_de_talismanes(self):
        g = montar(1304)
        colocar(g, P0, 77, Zone.LINEA_DEFENSA)             # portador
        autorizada = colocar(g, P0, ESPADA, Zone.MANO)
        no_autorizada = colocar(g, P0, 108, Zone.MANO)     # Arma sin permiso
        g.state.oro_de_prueba(P0)
        g.state.tp = TP.GUERRA_TALISMANES
        ofrecidas = [a.uid for a in g.acciones_legales(P0)
                     if a.tipo.name == "JUGAR_CARTA"]
        self.assertIn(autorizada.uid, ofrecidas)
        self.assertNotIn(no_autorizada.uid, ofrecidas)

    def test_c231_al_ser_destruida_descarta_y_vuelve_a_la_mano(self):
        g = montar(1305)
        _portador, arma = con_portador(g)
        descarte = colocar(g, P0, 33, Zone.MANO)
        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])
        self.assertTrue(g.elecciones)
        responder(g, elegir=[descarte.uid])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIn(arma.uid, [c.uid for c in g.state.jugadores[P0].mano])

    def test_c231_no_dispara_si_sale_sin_ser_destruida(self):
        g = montar(1306)
        _portador, arma = con_portador(g)
        # Barajada desde la mesa: la causa no es «destruida».
        E.barajar(g, P0, n=1, objetivo="en_juego", controlador="propio",
                  carta=arma.uid)
        self.assertFalse(g.elecciones)
        self.assertIsNot(arma.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main()
