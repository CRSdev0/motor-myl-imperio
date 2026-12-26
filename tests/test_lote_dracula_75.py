"""Lote 75 de la edicion Dracula: #1034 SARCOFAGO IMPIO.

Clausulas:
1. Al entrar, mira cuatro cartas del fondo de tu Castillo.
2. Pon una en tu mano, otra en tu Cementerio y devuelve al fondo el resto en el orden elegido (FAQ 26-10-2026).
3. Una vez por turno, un Aliado gana Indestructible, Indesterrable o No puede
   ser Barajado, hasta tu proximo turno.
4. Los Aliados oponentes pierden 1 de Fuerza.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, jugar_dracula, neutralizar_dracula,
    partida_dracula, poner_oro_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
SARCOFAGO = 1034
T1 = 1119
B1 = 1048
B2 = 1050
B3 = 1152
B4 = 1042
ALIADO = 1214


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador):
    return list(g.state.jugadores[jugador].castillo)


def nombres(g, jugador):
    return [g.state.nombre_de(c) for c in castillo(g, jugador)]


class SarcofagoImpio1034(PlantillaDracula):
    def test_c1034_entrada_del_catalogo(self):
        e = self.assert_entrada(SARCOFAGO, completo_carta=True)
        (etb,) = e["programa"]
        mirar = etb["pasos"][0]["params"]
        self.assertEqual(mirar["n"], 4)
        self.assertEqual(mirar["zona"], "castillo")
        self.assertEqual(mirar["de"], "propio")
        self.assertEqual(mirar["extremo"], "fondo")
        self.assertTrue(mirar["devolver_resto_al_fondo"])
        self.assertEqual(mirar["destinos"], ["mano", "cementerio"])
        (act,) = e["activadas"]
        self.assertTrue(act["una_vez_por_turno"])
        self.assertEqual([o["id"] for o in act["opciones"]],
                         ["indestructible", "indesterrable", "no_barajado"])
        for opcion in act["opciones"]:
            self.assertEqual(opcion["objetivos_declaracion"][0]["de"],
                             "cualquiera")
            duracion = opcion["programa"][0]["params"]["duracion"]
            self.assertEqual(duracion, "proximo_turno")
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_oponentes")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": -1}])

    def test_c1034_mira_cuatro_del_fondo_y_devuelve_el_resto_al_fondo(self):
        g = partida_dracula(1034001)
        t1 = poner(g, P0, T1, Zone.CASTILLO)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        b2 = poner(g, P0, B2, Zone.CASTILLO)
        b3 = poner(g, P0, B3, Zone.CASTILLO)
        b4 = poner(g, P0, B4, Zone.CASTILLO)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.MANO)
        from myl.engine.actions import Action, ActionType
        from myl.engine.timing import TP
        g.state.tp = TP.PONER_ORO
        accion = Action(ActionType.PONER_ORO, uid=sarcofago.uid)
        self.assertIn(accion, g.acciones_legales())
        g.aplicar(accion)
        g.aplicar(Action.elegir_cartas([b4.uid]))
        g.aplicar(Action.elegir_cartas([b3.uid]))
        g.aplicar(Action.elegir_orden(b2.uid))
        g.aplicar(Action.elegir_orden(b1.uid))
        self.assertIs(b4.zona, Zone.MANO)
        self.assertIs(b3.zona, Zone.CEMENTERIO)
        self.assertEqual(castillo(g, P0), [t1, b2, b1])
        self.assertNotIn(b4, castillo(g, P0))

    def test_c1034_con_dos_cartas_una_a_mano_y_otra_al_cementerio(self):
        g = partida_dracula(1034002)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        b2 = poner(g, P0, B2, Zone.CASTILLO)
        E.mirar(g, P0, n=4, zona="castillo", de="propio",
                destinos=["mano", "cementerio"], extremo="fondo")
        responder_dracula(g)
        self.assertIs(b1.zona, Zone.MANO)
        self.assertIs(b2.zona, Zone.CEMENTERIO)
        self.assertEqual(castillo(g, P0), [])

    def test_c1034_con_una_carta_va_a_la_mano(self):
        g = partida_dracula(1034003)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        E.mirar(g, P0, n=4, zona="castillo", de="propio",
                destinos=["mano", "cementerio"], extremo="fondo")
        responder_dracula(g)
        self.assertIs(b1.zona, Zone.MANO)
        self.assertEqual(castillo(g, P0), [])

    def test_c1034_sin_cartas_no_hace_nada(self):
        g = partida_dracula(1034004)
        resultado = E.mirar(g, P0, n=4, zona="castillo", de="propio",
                            destinos=["mano", "cementerio"],
                            extremo="fondo")
        self.assertEqual(resultado["cantidad"], 0)
        self.assertEqual(g.elecciones, [])

    def test_c1034_activada_indestructible(self):
        g = partida_dracula(1034005)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(sarcofago)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, sarcofago, 0, aliado.uid)
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTRUCTIBLE)

    def test_c1034_activada_indesterrable(self):
        g = partida_dracula(1034006)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(sarcofago)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, sarcofago, 1, aliado.uid)
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)

    def test_c1034_activada_no_puede_ser_barajado(self):
        g = partida_dracula(1034007)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(sarcofago)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_dracula(g, sarcofago, 2, aliado.uid)
        self.assertTrue(C.prohibido_por_verbo(
            g, aliado, "ser_barajado"))

    def test_c1034_activada_una_vez_por_turno(self):
        g = partida_dracula(1034008)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(sarcofago)
        aliado = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(len(activaciones_dracula(g, sarcofago)), 3)
        activar_dracula(g, sarcofago, 0, aliado.uid)
        self.assertEqual(activaciones_dracula(g, sarcofago), [])

    def test_c1034_continua_resta_1_a_los_oponentes(self):
        g = partida_dracula(1034009)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(sarcofago)
        propio = poner(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        base = def_de_dracula(ALIADO).fuerza
        self.assertEqual(g.fuerza_efectiva(propio), base)
        self.assertEqual(g.fuerza_efectiva(rival), base - 1)

    def test_c1034_etb_de_la_carta_reparte_fondo_y_mano(self):
        g = partida_dracula(1034010)
        sarcofago = colocar_dracula(g, P0, SARCOFAGO, Zone.MANO)
        g.registrar_habilidades_de(sarcofago)
        poner(g, P0, T1, Zone.CASTILLO)
        for numero in (B1, B2, B3, B4):
            poner(g, P0, numero, Zone.CASTILLO)
        poner_oro_dracula(g, sarcofago)
        responder_dracula(g)
        self.assertIs(sarcofago.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 1)
        self.assertEqual(len(castillo(g, P0)), 3)

    def test_c1034_mirar_fondo_rechaza_barajar_y_destino_fondo(self):
        g = partida_dracula(1034012)
        poner(g, P0, B1, Zone.CASTILLO)
        with self.assertRaises(Exception):
            E.mirar(g, P0, n=1, zona="castillo", de="propio",
                    destinos=["mano"], extremo="fondo",
                    barajar_resto=True)
        with self.assertRaises(Exception):
            E.mirar(g, P0, n=1, zona="castillo", de="propio",
                    destinos=["fondo"], extremo="fondo")
        with self.assertRaises(Exception):
            E.mirar(g, P0, n=1, zona="mano", de="rival", todas=True,
                    extremo="fondo")


if __name__ == "__main__":
    unittest.main()
