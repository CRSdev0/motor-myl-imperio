"""Lote 76 de la edicion Dracula: #1108 RELICARIO DE SAN PANCRACIO.

Clausulas:
1. Al entrar, mira cuatro cartas del tope de tu Castillo.
2. Pon una en tu mano y otra en tu Cementerio o Destierro.
3. Al comienzo de la Vigilia oponente, puedes mirar tres cartas del fondo de
   un Castillo y Desterrar una de ellas.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    neutralizar_dracula, partida_dracula, poner_oro_dracula,
    responder_dracula,
)
from myl.engine import efectos as E  # noqa: E402
from myl.engine.actions import Action  # noqa: E402

P0, P1 = 0, 1
RELICARIO = 1108
T1 = 1119
B1 = 1048
B2 = 1050
B3 = 1152
B4 = 1042


def poner(g, jugador, numero, zona):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def castillo(g, jugador):
    return list(g.state.jugadores[jugador].castillo)


def nombres(g, jugador):
    return [g.state.nombre_de(c) for c in castillo(g, jugador)]


class RelicarioSanPancracio1108(PlantillaDracula):
    def test_c1108_entrada_del_catalogo(self):
        e = self.assert_entrada(RELICARIO, completo_carta=True)
        etb, vigilia = e["programa"]
        self.assertEqual(etb["evento"], "etb")
        mirar = etb["pasos"][0]["params"]
        self.assertEqual(mirar["n"], 4)
        self.assertEqual(mirar["de"], "propio")
        self.assertEqual(mirar["destinos"],
                         ["mano", "cementerio_o_destierro"])
        self.assertEqual(vigilia["evento"], "comienzo_vigilia")
        self.assertEqual(vigilia["turno"], "oponente")
        self.assertTrue(vigilia["opcional"])
        ver = vigilia["pasos"][0]["params"]
        self.assertEqual(ver["n"], 3)
        self.assertEqual(ver["extremo"], "fondo")
        self.assertEqual(ver["de"], "elegir")
        self.assertEqual(ver["destinos"], ["destierro"])

    def test_c1108_etb_mano_y_cementerio_y_resto_al_tope(self):
        g = partida_dracula(1108001)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.MANO)
        g.registrar_habilidades_de(relicario)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        b2 = poner(g, P0, B2, Zone.CASTILLO)
        b3 = poner(g, P0, B3, Zone.CASTILLO)
        b4 = poner(g, P0, B4, Zone.CASTILLO)
        t1 = poner(g, P0, T1, Zone.CASTILLO)
        poner_oro_dracula(g, relicario)
        g.aplicar(Action.elegir_cartas([b4.uid]))
        g.aplicar(Action.elegir_cartas([b3.uid]))
        g.aplicar(Action.elegir_opcion("cementerio"))
        g.aplicar(Action.elegir_orden(b2.uid))
        g.aplicar(Action.elegir_orden(b1.uid))
        self.assertIs(relicario.zona, Zone.RESERVA_ORO)
        self.assertIs(b4.zona, Zone.MANO)
        self.assertIs(b3.zona, Zone.CEMENTERIO)
        self.assertEqual(castillo(g, P0), [b2, b1, t1])

    def test_c1108_etb_mano_y_destierro(self):
        g = partida_dracula(1108002)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.MANO)
        g.registrar_habilidades_de(relicario)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        b2 = poner(g, P0, B2, Zone.CASTILLO)
        b3 = poner(g, P0, B3, Zone.CASTILLO)
        b4 = poner(g, P0, B4, Zone.CASTILLO)
        poner(g, P0, T1, Zone.CASTILLO)
        poner_oro_dracula(g, relicario)
        g.aplicar(Action.elegir_cartas([b4.uid]))
        g.aplicar(Action.elegir_cartas([b3.uid]))
        g.aplicar(Action.elegir_opcion("destierro"))
        responder_dracula(g)
        self.assertIs(b4.zona, Zone.MANO)
        self.assertIs(b3.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].cementerio), 0)
        self.assertEqual(len(castillo(g, P0)), 3)

    def test_c1108_etb_con_una_carta_solo_va_a_la_mano(self):
        g = partida_dracula(1108003)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        E.mirar(g, P0, n=4, zona="castillo", de="propio",
                destinos=["mano", "cementerio_o_destierro"])
        responder_dracula(g)
        self.assertIs(b1.zona, Zone.MANO)
        self.assertEqual(castillo(g, P0), [])

    def test_c1108_etb_con_dos_cartas_reparte_mano_y_destino(self):
        g = partida_dracula(1108004)
        b1 = poner(g, P0, B1, Zone.CASTILLO)
        b2 = poner(g, P0, B2, Zone.CASTILLO)
        E.mirar(g, P0, n=4, zona="castillo", de="propio",
                destinos=["mano", "cementerio_o_destierro"])
        g.aplicar(Action.elegir_cartas([b1.uid]))
        responder_dracula(g, opcion="destierro")
        self.assertIs(b1.zona, Zone.MANO)
        self.assertIs(b2.zona, Zone.DESTIERRO)
        self.assertEqual(castillo(g, P0), [])

    def test_c1108_vigilia_oponente_mira_fondo_y_destierra(self):
        g = partida_dracula(1108005)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(relicario)
        for numero in (B1, B2, B3):
            poner(g, P1, numero, Zone.CASTILLO)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_dracula(g, opcion="rival")
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(len(castillo(g, P1)), 2)
        self.assertEqual(nombres(g, P1),
                         [def_de_dracula(B2).nombre,
                          def_de_dracula(B3).nombre])
        mirado = next(e for e in g.st.log.events
                      if getattr(e, "tipo", "") == "mirar_resuelto")
        self.assertFalse(mirado.datos["publica"])

    def test_c1108_vigilia_oponente_se_puede_declinar(self):
        g = partida_dracula(1108006)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(relicario)
        for numero in (B1, B2):
            poner(g, P1, numero, Zone.CASTILLO)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_dracula(g, aceptar=False)
        self.assertEqual(g.state.jugadores[P1].destierro, [])
        self.assertEqual(len(castillo(g, P1)), 2)

    def test_c1108_vigilia_no_dispara_en_tu_propia_vigilia(self):
        g = partida_dracula(1108007)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(relicario)
        for numero in (B1, B2):
            poner(g, P0, numero, Zone.CASTILLO)
        g.state.turno_de = P0
        g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].destierro, [])
        self.assertEqual(len(castillo(g, P0)), 2)

    def test_c1108_vigilia_con_menos_de_tres_destierra_una(self):
        g = partida_dracula(1108008)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(relicario)
        poner(g, P1, B1, Zone.CASTILLO)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_dracula(g, opcion="rival")
        self.assertEqual(len(g.state.jugadores[P1].destierro), 1)
        self.assertEqual(castillo(g, P1), [])

    def test_c1108_vigilia_sin_cartas_no_destierra(self):
        g = partida_dracula(1108009)
        relicario = colocar_dracula(g, P0, RELICARIO, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(relicario)
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.INICIO_DE_VIGILIA
        g._resolver_no_decision(TP.INICIO_DE_VIGILIA)
        responder_dracula(g, opcion="rival")
        self.assertEqual(g.state.jugadores[P1].destierro, [])


if __name__ == "__main__":
    unittest.main()
