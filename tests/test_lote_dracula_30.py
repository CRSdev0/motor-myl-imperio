"""Lote 29 de la edicion Dracula: #1019 Caliz de Sangre.

Clausulas:
* en tu Vigilia, una vez por turno, puedes Barajar un Oro de tu Reserva; si lo
  haces, pon un Oro desde tu mano en tu Reserva;
* en tu Fase Final, puedes Barajar hasta dos cartas de tu Cementerio o
  Desterrar una carta de un Cementerio.

Interpretacion conservadora, no ruling oficial.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula, activar_dracula,
    colocar_dracula, def_de_dracula, neutralizar_dracula, partida_dracula,
    relleno_dracula,
)

P0, P1 = 0, 1
CALIZ = 1019
ORO = 1129
RELLENO = 1155


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(
        g, jugador, numero, zona, controlador=controlador)


def con_cementerio(g, jugador=0, n=1, excluir=()):
    return relleno_dracula(g, jugador, Zone.CEMENTERIO, n, excluir=excluir)


def preparar_fase_final(g, jugador=P0):
    g.state.turno_de = jugador
    g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.FASE_FINAL_LIBRE


class CalizDeSangre1019(PlantillaDracula):
    def test_c1019_entrada_del_catalogo(self):
        e = self.assert_entrada(1019, completo_carta=True)
        vigilia, final = e["activadas"]
        self.assertEqual(vigilia["momentos"], ["vigilia_propia"])
        self.assertTrue(vigilia["una_vez_por_turno"])
        self.assertEqual(vigilia["coste"]["accion"], "barajar")
        self.assertEqual(vigilia["coste"]["zona"], "reserva_oro")
        self.assertEqual(vigilia["programa"][0]["v"], "poner_en_reserva")
        self.assertEqual(vigilia["programa"][0]["params"]["n"], 1)
        self.assertEqual(final["momentos"], ["fase_final_propia"])
        self.assertTrue(final["una_vez_por_turno"])
        opciones = final["opciones"]
        self.assertEqual([o["id"] for o in opciones],
                         ["barajar", "desterrar_propio", "desterrar_rival"])
        for o, verbo, lado, minimo, maximo in zip(
                opciones, ("barajar", "desterrar", "desterrar"),
                ("propio", "propio", "rival"), (0, 1, 1), (2, 1, 1)):
            obj, = o["objetivos_declaracion"]
            paso, = o["programa"]
            self.assertEqual(obj["zonas"], ["cementerio"])
            self.assertEqual(obj["de"], lado)
            self.assertEqual(obj["movimiento_cementerio"], verbo)
            self.assertEqual((obj["minimo"], obj["n"]), (minimo, maximo))
            self.assertEqual(paso["v"], verbo)
            self.assertEqual(paso["params"]["carta"], {"ref": obj["clave"]})

    def _acciones_final(self, g, caliz, modo):
        ds = g._activadas_de(caliz)
        return [a for a in activaciones_dracula(g, caliz, caliz.owner)
                if ds[a.objetivo or 0].get("clave") ==
                "activada:caliz_fase_final_baraja_o_destierra"
                and ds[a.objetivo or 0].get("opcion") == modo]

    def _declarar_final(self, g, caliz, modo, objetivos):
        # F48: el modo se elige en A, ya no como selector en E.
        g.modo_ventana_respuesta = "siempre"
        acc = self._acciones_final(g, caliz, modo)
        self.assertEqual(len(acc), 1, modo)
        uids = tuple(c.uid for c in objetivos)
        lado = 1 - caliz.owner if modo == "desterrar_rival" else caliz.owner
        antes = tuple(c.uid for c in g.state.jugadores[lado].cementerio)
        g.aplicar(acc[0])
        self.assertTrue(g.elecciones)
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            # El árbitro autocaptura un único blanco obligatorio. No vale
            # para "hasta dos" ni para elegir entre múltiples candidatos.
            self.assertIn(modo, ("desterrar_propio", "desterrar_rival"))
            self.assertEqual(len(antes), 1)
            self.assertEqual(antes, uids)
        else:
            self.assertTrue(e.clave.endswith("caliz_" + modo), e.clave)
            self.assertTrue(set(uids) <= set(e.candidatos))
            g.aplicar(Action.elegir_cartas(uids))
            if g.elecciones and g.elecciones[0] is e:
                self.assertTrue(uids)
                self.assertEqual(set(e.eleccion_uids), set(uids))
                g.aplicar(Action.elegir_cartas(uids))
        self.assertTrue(g.elecciones)
        p = g.elecciones[0]
        self.assertEqual(p.tipo.value, "respuesta")
        marco = g._marco_por_id(p.marco)
        self.assertEqual(marco.fuente, caliz.uid)
        self.assertEqual(set(o.get("uid") for o in marco.objetivos), set(uids))
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in objetivos))

    def _resolver_final(self, g):
        # No completar ciegamente nuevos blancos tras D.
        for _ in range(40):
            if not g.elecciones:
                return
            self.assertEqual(g.elecciones[0].tipo.value, "respuesta")
            g.aplicar(Action.no_responder())
        self.fail("respuesta sin terminar")

    def test_c1019_vigilia_baraja_reserva_y_pone_oro_de_la_mano(self):
        g = partida_dracula(101901)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        r1 = poner(g, P0, ORO, Zone.RESERVA_ORO)
        r2 = poner(g, P0, ORO, Zone.RESERVA_ORO)
        mano = poner(g, P0, ORO, Zone.MANO)
        activar_dracula(g, caliz, 0, elegir=[mano.uid])
        self.assertIs(mano.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)
        self.assertIs(caliz.zona, Zone.ORO_PAGADO)

    def test_c1019_vigilia_sin_oro_en_mano_no_falla(self):
        g = partida_dracula(101902)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        poner(g, P0, ORO, Zone.RESERVA_ORO)
        activar_dracula(g, caliz, 0)
        self.assertEqual(len(g.state.jugadores[0].reserva_oro), 0)
        self.assertEqual(len(g.state.jugadores[0].castillo), 1)

    def test_c1019_fase_final_baraja_dos_del_cementerio(self):
        g = partida_dracula(101903)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        propios = con_cementerio(g, P0, 3, excluir=(CALIZ,))
        preparar_fase_final(g)
        self._declarar_final(g, caliz, "barajar", propios[:2])
        self._resolver_final(g)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in propios[:2]))
        self.assertIs(propios[2].zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        self.assertEqual(len(g.state.jugadores[0].castillo), 2)

    def test_c1019_fase_final_destierra_del_cementerio_propio(self):
        g = partida_dracula(101904)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        propio = con_cementerio(g, P0, 1, excluir=(CALIZ,))
        preparar_fase_final(g)
        self._declarar_final(g, caliz, "desterrar_propio", propio)
        self._resolver_final(g)
        self.assertIs(propio[0].zona, Zone.DESTIERRO)

    def test_c1019_fase_final_destierra_del_cementerio_rival(self):
        g = partida_dracula(101905)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        rival = con_cementerio(g, P1, 1)
        preparar_fase_final(g)
        self._declarar_final(g, caliz, "desterrar_rival", rival)
        self._resolver_final(g)
        self.assertIs(rival[0].zona, Zone.DESTIERRO)

    def test_c1019_fase_final_sin_rival_no_ofrece_desterrar_rival(self):
        g = partida_dracula(101906)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        con_cementerio(g, P0, 1, excluir=(CALIZ,))
        preparar_fase_final(g)
        self.assertFalse(self._acciones_final(g, caliz, "desterrar_rival"))
        self.assertTrue(self._acciones_final(g, caliz, "desterrar_propio"))

    def test_c1019_fase_final_blanco_vencido_no_se_redirige(self):
        g = partida_dracula(101907)
        caliz = colocar_dracula(g, P0, CALIZ, Zone.ORO_PAGADO)
        propios = con_cementerio(g, P0, 1, excluir=(CALIZ,))
        rival = con_cementerio(g, P1, 2)
        preparar_fase_final(g)
        self._declarar_final(g, caliz, "desterrar_rival", rival[:1])
        # Fixture explícito de cambio de zona durante D, no una respuesta
        # legal simulada ni una afirmación acerca de otra carta.
        g.state.mover(rival[0], Zone.MANO, razon="fixture vence en D")
        self._resolver_final(g)
        self.assertIs(rival[0].zona, Zone.MANO)
        self.assertIs(rival[1].zona, Zone.CEMENTERIO)
        self.assertIs(propios[0].zona, Zone.CEMENTERIO)


    def test_c1019_fase_final_eleccion_explicita_ambos_asientos(self):
        for jugador in (P0, P1):
            for modo, lado in (("desterrar_propio", jugador),
                               ("desterrar_rival", 1 - jugador)):
                with self.subTest(jugador=jugador, modo=modo):
                    g = partida_dracula(101908 + jugador)
                    caliz = colocar_dracula(g, jugador, CALIZ, Zone.ORO_PAGADO)
                    cartas = con_cementerio(g, lado, 2, excluir=(CALIZ,))
                    otras = con_cementerio(g, 1 - lado, 1, excluir=(CALIZ,))
                    preparar_fase_final(g, jugador)
                    self._declarar_final(g, caliz, modo, cartas[1:])
                    self._resolver_final(g)
                    self.assertIs(cartas[1].zona, Zone.DESTIERRO)
                    self.assertIs(cartas[0].zona, Zone.CEMENTERIO)
                    self.assertIs(otras[0].zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
