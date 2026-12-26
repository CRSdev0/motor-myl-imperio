"""Lote 120 de la edicion Dracula: #1048 ABADÍA DE CARFAX.

Clausulas (texto impreso):
1. «Cuando entra o sale del juego, Roba dos cartas y Baraja o Destierra una
   carta de tu mano».
2. «No puede ser afectado por cartas de coste 1».
3. «tus Aliados ganan 1 de Fuerza».
4. «si no tienes Oros en tu Reserva, a tu oponente le cuesta un Oro adicional
   mirar tu mano o Castillo».

(1) y (3) son data. (2) usa `fuentes_bloqueadas: "coste_N"` (nuevo modo de la
lista cerrada). (4) se modela con la lectura CONSERVADORA: prohibicion de Mirar
(precedente #1206/AMB-205), condicionada a «no Oros en la Reserva»; el pago
alternativo de un Oro no esta modelado (AMB-255).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, neutralizar_dracula, partida_dracula, relleno_dracula,
    responder_dracula,
)

from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
ABADIA = 1048
COSTE1 = 1189      # Vukodlak: Aliado de coste 1
COSTE2 = 1035      # Murcielago: Aliado de coste 2


def base(seed, *, castillo=6):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for numero in (COSTE1, COSTE2):
        neutralizar_dracula(g, def_de_dracula(numero))
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, castillo,
                        excluir=(ABADIA, COSTE1, COSTE2))
    return g


def con_abadia(g):
    ab = colocar_dracula(g, P0, ABADIA, Zone.LINEA_APOYO)
    g.registrar_habilidades_de(ab)
    return ab


def al_entrar(g, opcion="barajar"):
    ab = con_abadia(g)
    g._registrar_y_disparar_etb(ab)
    responder_dracula(g, opcion=opcion)
    return ab


class AbadiaDeCarfax1048(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1048_entrada_del_catalogo(self):
        e = self.assert_entrada(ABADIA, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "salida"])
        eleccion = e["programa"][0]["pasos"][1]
        self.assertEqual(eleccion["op"], "elegir_entre")
        self.assertEqual([o["clave"] for o in eleccion["opciones"]],
                         ["barajar", "desterrar"])
        restricciones = {r["clave"]: r for r in e["restricciones"]}
        self.assertEqual(
            restricciones["restr:abadia_no_afectable_coste_1"]
            ["fuentes_bloqueadas"], "coste_1")
        mirar = restricciones["restr:abadia_mirar_sin_oro_en_reserva"]
        self.assertEqual((mirar["prohibe"], mirar["objetivo"],
                          mirar["alcance"]),
                         ("oro_adicional_para_mirar",
                          "mano_castillo_del_controlador", "oponente"))
        self.assertEqual(mirar["condiciones"], [])
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "aliados_propios")
        self.assertEqual(cont["efectos"], [{"tipo": "fuerza", "valor": 1}])

    # --- clausula 1: roba 2 y Baraja o Destierra ----------------------
    def test_c1048_al_entrar_roba_dos_y_baraja_una(self):
        g = base(120001)
        al_entrar(g, opcion="barajar")
        robos = eventos_dracula(g, "robar")
        self.assertEqual(robos[-1].datos.get("n"), 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 5)

    def test_c1048_al_entrar_puede_desterrar_una(self):
        g = base(120002)
        al_entrar(g, opcion="desterrar")
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].destierro), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 4)

    def test_c1048_al_salir_roba_dos_y_baraja_una(self):
        g = base(120003)
        ab = con_abadia(g)
        E.destruir(g, P0, carta=ab.uid, a="propio")
        self.assertTrue(g.elecciones)
        responder_dracula(g, opcion="barajar")
        robos = eventos_dracula(g, "robar")
        self.assertEqual(robos[-1].datos.get("n"), 2)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    # --- clausula 2: no afectable por cartas de coste 1 ---------------
    def test_c1048_no_puede_ser_afectado_por_coste_1(self):
        g = base(120010)
        ab = con_abadia(g)
        fuente = colocar_dracula(g, P1, COSTE1, Zone.LINEA_DEFENSA)
        self.assertEqual(E.destruir(g, P1, carta=ab.uid, a="rival",
                                    fuente=fuente), [])
        self.assertEqual(ab.zona, Zone.LINEA_APOYO)

    def test_c1048_si_es_afectable_por_coste_2(self):
        g = base(120011)
        ab = con_abadia(g)
        fuente = colocar_dracula(g, P1, COSTE2, Zone.LINEA_DEFENSA)
        self.assertEqual(E.destruir(g, P1, carta=ab.uid, a="rival",
                                    fuente=fuente), [ab.uid])
        self.assertEqual(ab.zona, Zone.CEMENTERIO)

    def test_c1048_otra_carta_si_es_afectable_por_coste_1(self):
        g = base(120012)
        con_abadia(g)
        otra = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                               excluir=(ABADIA, COSTE1, COSTE2))[0]
        fuente = colocar_dracula(g, P1, COSTE1, Zone.LINEA_DEFENSA)
        self.assertEqual(E.destruir(g, P1, carta=otra.uid, a="rival",
                                    fuente=fuente), [otra.uid])

    # --- clausula 3: Aliados +1 de Fuerza -----------------------------
    def test_c1048_tus_aliados_ganan_uno(self):
        g = base(120020)
        con_abadia(g)
        aliado = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                 excluir=(ABADIA, COSTE1, COSTE2))[0]
        impresa = g.db.get(aliado.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(aliado), impresa + 1)

    def test_c1048_no_alcanza_a_los_aliados_oponentes(self):
        g = base(120021)
        con_abadia(g)
        rival = relleno_dracula(g, P1, Zone.LINEA_DEFENSA, 1,
                                excluir=(ABADIA, COSTE1, COSTE2))[0]
        impresa = g.db.get(rival.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(rival), impresa)

    def test_c1048_al_salir_deja_de_dar_fuerza(self):
        g = base(120022)
        ab = con_abadia(g)
        aliado = relleno_dracula(g, P0, Zone.LINEA_DEFENSA, 1,
                                 excluir=(ABADIA, COSTE1, COSTE2))[0]
        impresa = g.db.get(aliado.def_id).fuerza or 0
        E.destruir(g, P0, carta=ab.uid, a="propio")
        responder_dracula(g, opcion="barajar")
        self.assertEqual(g.fuerza_efectiva(aliado), impresa)

    # --- Cláusula 4: peaje en E, no veto ni requisito ligado a la carta ---
    def test_c1048_sin_presupuesto_no_mira_ni_muta_el_castillo(self):
        g = base(120030)
        con_abadia(g)
        self.assertIsNone(g.prohibicion_mirar(P1, P0, "mano"))
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "mano"), 1)
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "castillo"), 1)
        placas = tuple(c.uid for c in g.state.jugadores[P0].castillo)
        previo = [e for e in g.log.events if e.tipo == "mirar_resuelto"]
        self.assertTrue(E.mirar(g, P1, n=1, zona="castillo", de="rival").get("abortar"))
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[P0].castillo), placas)
        self.assertEqual(previo, [e for e in g.log.events if e.tipo == "mirar_resuelto"])

    def test_c1048_con_oro_en_reserva_no_impone_peaje(self):
        g = base(120031)
        con_abadia(g)
        g.state.oro_de_prueba(P0)
        self.assertIsNone(g.prohibicion_mirar(P1, P0, "castillo"))
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "castillo"), 0)
        E.mirar(g, P1, n=1, zona="castillo", de="rival")
        self.assertTrue(any(e.tipo == "mirar_resuelto" and e.jugador == P1
                            for e in g.log.events))

    def test_c1048_el_oro_pagado_no_levanta_el_peaje(self):
        g = base(120032)
        con_abadia(g)
        g.state.oro_de_prueba(P0)
        oro = g.state.jugadores[P0].zona(Zone.RESERVA_ORO)[0]
        g.state.mover(oro, Zone.ORO_PAGADO, razon="test")
        self.assertEqual(g.state.jugadores[P0].zona(Zone.RESERVA_ORO), [])
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "castillo"), 1)

    def test_c1048_al_salir_deja_de_aplicar_peaje(self):
        g = base(120033)
        ab = con_abadia(g)
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "castillo"), 1)
        E.destruir(g, P0, carta=ab.uid, a="propio")
        responder_dracula(g, opcion="barajar")
        self.assertEqual(g.coste_adicional_mirar(P1, P0, "castillo"), 0)


if __name__ == "__main__":
    unittest.main()
