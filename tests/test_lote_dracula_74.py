"""Lote 74 de la edicion Dracula: #1002/#1021 PALADIN HARKER.

Clausulas:
1. Al entrar en juego o atacar, puedes nombrar una carta por cada Arma que
   controles, hasta un maximo de tres.
2. Esas cartas no pueden ser jugadas hasta tu proximo turno.
3. Una vez por turno, genera un Oro para Armas.
4. Una vez por turno, Destierra hasta una carta de coste 3 o menos.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, colocar_dracula,
    def_de_dracula, jugar_dracula, neutralizar_dracula, partida_dracula,
    responder_dracula,
)

P0, P1 = 0, 1
HARKER = 1002
HARKER_REIMPRESION = 1021
ARMA_1 = 1013
ARMA_2 = 1018
ARMA_3 = 1104
ARMA_4 = 1225
ALIADO_COSTE_3 = 1005
ALIADO_COSTE_4 = 1116


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def nombres(g):
    salida = []
    for jugador in g.state.jugadores:
        for carta in jugador.todas():
            for efecto in getattr(carta, "efectos_temporales", ()):
                if efecto.clave == "nombre_elegido":
                    salida.append((carta.uid, efecto.datos.get("nombre")))
    return salida


class PaladinHarker1002(PlantillaDracula):
    def test_c1002_entrada_del_catalogo(self):
        for numero in (HARKER, HARKER_REIMPRESION):
            e = self.assert_entrada(numero, completo_carta=True)
            self.assertEqual([p["evento"] for p in e["programa"]],
                             ["etb", "ataque"])
            for paso in e["programa"]:
                por_cada = paso["pasos"][0]
                self.assertEqual(por_cada["op"], "por_cada")
                cantidad = por_cada["de"]["cantidad"]
                self.assertEqual(cantidad["tipo"], "conteo")
                self.assertEqual(cantidad["filtro"], "arma")
                self.assertEqual(cantidad["tope"], 3)
                nombrar = por_cada["entonces"][0]["params"]
                self.assertTrue(nombrar["prohibe_jugar"])
                self.assertTrue(nombrar["prohibe_jugar_ambos"])
                self.assertTrue(nombrar["prohibe_jugar_persistente"])
                self.assertEqual(nombrar["duracion"],
                                 "proximo_turno_propio")
            (act,) = e["activadas"]
            self.assertTrue(act["una_vez_por_turno"])
            oro, desterrar = act["programa"]
            self.assertEqual(oro["v"], "generar_oro")
            self.assertEqual(oro["params"]["restriccion"],
                             {"accion": "jugar_carta", "tipo": "Armas"})
            self.assertEqual(desterrar["v"], "desterrar")
            (blanco,) = act["objetivos_declaracion"]
            self.assertEqual(blanco, {
                "clave": "paladin_harker_objetivo", "clase": "carta",
                "zonas": ["en_juego"], "de": "cualquiera",
                "filtro": "coste_3_o_menos", "n": 1, "minimo": 0,
            })
            self.assertEqual(desterrar["params"],
                             {"carta": {"ref": blanco["clave"]}})

    def test_c1002_etb_nombra_hasta_tres_con_cuatro_armas(self):
        g = partida_dracula(1002001)
        harker = colocar_dracula(g, P0, HARKER, Zone.MANO)
        g.registrar_habilidades_de(harker)
        for arma in (ARMA_1, ARMA_2, ARMA_3, ARMA_4):
            poner(g, P0, arma, Zone.LINEA_APOYO)
        jugar_dracula(g, harker)
        responder_dracula(g, opcion="MUMA PADURII")
        self.assertEqual(len(nombres(g)), 3)
        self.assertEqual({n for _u, n in nombres(g)}, {"MUMA PADURII"})

    def test_c1002_etb_sin_armas_no_nombra(self):
        g = partida_dracula(1002002)
        harker = colocar_dracula(g, P0, HARKER, Zone.MANO)
        g.registrar_habilidades_de(harker)
        jugar_dracula(g, harker)
        responder_dracula(g)
        self.assertEqual(nombres(g), [])

    def test_c1002_ataque_nombra_una_por_arma(self):
        g = partida_dracula(1002003)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        poner(g, P0, ARMA_2, Zone.LINEA_APOYO)
        g.disparar_evento_lote("ataque", [harker])
        responder_dracula(g, opcion="MUMA PADURII")
        self.assertEqual(len(nombres(g)), 2)

    def test_c1002_nombre_prohibe_al_oponente_y_caduca(self):
        g = partida_dracula(1002004)
        harker = colocar_dracula(g, P0, HARKER, Zone.MANO)
        g.registrar_habilidades_de(harker)
        poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        jugar_dracula(g, harker)
        responder_dracula(g, opcion="MUMA PADURII")
        (efecto,) = nombres(g)
        self.assertEqual(efecto[1], "MUMA PADURII")
        del_rival = poner(g, P1, ALIADO_COSTE_3, Zone.MANO)
        del_controlador = poner(g, P0, ALIADO_COSTE_3, Zone.MANO)
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, del_rival)[0])
        self.assertTrue(g.jugada_prohibida_por_nombre(
            P0, del_controlador)[0])
        hasta = next(
            e.datos["hasta_turno"]
            for jugador in g.state.jugadores for c in jugador.todas()
            for e in getattr(c, "efectos_temporales", ())
            if e.clave == "nombre_elegido"
        )
        g.state.turno = hasta
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, del_rival)[0])

    def test_c1002_oro_solo_para_armas(self):
        g = partida_dracula(1002005)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        activar = activaciones_dracula(g, harker)[0]
        g.aplicar(activar)
        responder_dracula(g, vaciar=True)
        credito = g.state.jugadores[P0].creditos_oro_virtual[-1]
        self.assertTrue(credito.restriccion.compatible("Armas"))
        self.assertFalse(credito.restriccion.compatible("Aliados"))
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)

    def test_c1002_destierra_hasta_una_carta_de_coste_3(self):
        g = partida_dracula(1002006)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        objetivo = poner(g, P1, ALIADO_COSTE_3, Zone.LINEA_DEFENSA)
        activar = activaciones_dracula(g, harker)[0]
        g.aplicar(activar)
        responder_dracula(g, elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.DESTIERRO)
        self.assertIs(harker.zona, Zone.LINEA_DEFENSA)

    def test_c1002_desterrar_hasta_una_permite_no_elegir(self):
        g = partida_dracula(1002007)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        objetivo = poner(g, P1, ALIADO_COSTE_3, Zone.LINEA_DEFENSA)
        activar = activaciones_dracula(g, harker)[0]
        g.aplicar(activar)
        responder_dracula(g, vaciar=True)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_c1002_no_destierra_cartas_de_coste_4(self):
        g = partida_dracula(1002008)
        harker = colocar_dracula(g, P0, HARKER, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        caro = poner(g, P1, ALIADO_COSTE_4, Zone.LINEA_DEFENSA)
        activar = activaciones_dracula(g, harker)[0]
        g.aplicar(activar)
        (eleccion,) = g.elecciones
        self.assertNotIn(caro.uid, eleccion.candidatos)
        responder_dracula(g, vaciar=True)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def test_c1021_entrada_del_catalogo(self):
        e = self.assert_entrada(HARKER_REIMPRESION, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "ataque"])
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])

    def test_c1021_etb_nombra_una_carta(self):
        g = partida_dracula(1021001)
        harker = colocar_dracula(g, P0, HARKER_REIMPRESION, Zone.MANO)
        g.registrar_habilidades_de(harker)
        poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        jugar_dracula(g, harker)
        responder_dracula(g, opcion="MUMA PADURII")
        self.assertEqual(len(nombres(g)), 1)

    def test_c1021_activada_oro_y_desterrar(self):
        g = partida_dracula(1021002)
        harker = colocar_dracula(
            g, P0, HARKER_REIMPRESION, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(harker)
        objetivo = poner(g, P1, ALIADO_COSTE_3, Zone.LINEA_DEFENSA)
        activar = activaciones_dracula(g, harker)[0]
        g.aplicar(activar)
        responder_dracula(g, elegir=[objetivo.uid])
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c1002_nombre_persiste_si_harker_sale_del_juego(self):
        g = partida_dracula(1002009)
        harker = colocar_dracula(g, P0, HARKER, Zone.MANO)
        g.registrar_habilidades_de(harker)
        poner(g, P0, ARMA_1, Zone.LINEA_APOYO)
        jugar_dracula(g, harker)
        responder_dracula(g, opcion="MUMA PADURII")
        (efecto,) = nombres(g)
        self.assertEqual(efecto[1], "MUMA PADURII")
        rival = poner(g, P1, ALIADO_COSTE_3, Zone.MANO)
        from myl.engine import efectos as E
        E.destruir(g, P0, 1, carta=harker.uid, a="propio")
        responder_dracula(g)
        self.assertIs(harker.zona, Zone.CEMENTERIO)
        self.assertTrue(g.jugada_prohibida_por_nombre(P1, rival)[0])
        hasta = next(
            e["hasta_turno"]
            for e in g.state.prohibiciones_jugar_por_nombre
            if e["nombre"] == "MUMA PADURII"
        )
        g.state.turno = hasta
        self.assertFalse(g.jugada_prohibida_por_nombre(P1, rival)[0])


if __name__ == "__main__":
    unittest.main()
