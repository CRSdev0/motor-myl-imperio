"""Lote 95 de la edicion Dracula: #1229 TAMALES.

Clausulas:
1. Oro Inicial.
2. No puede ser afectado por Aliados.
3. Tu oponente solo puede utilizar las habilidades de Oros y cartas de coste 2
   o mas si no controla otra copia de esa carta.
4. En tu Fase Final, puedes Barajar hasta tres cartas de los Cementerios.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula, jugar_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402

P0, P1 = 0, 1
TAMALES = 1229
ALIADO = 1152
ALIADO_2 = 1050
ORO_CON_HABILIDAD = 1087     # Ajo Protector: Oro con activada
ALIADO_COSTE_2 = 1011        # Jonathan Harker: Aliado coste 2 con activadas
TALISMAN_COSTE_2 = 1045


def poner(g, jugador, numero, zona, *, controlador=None):
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona, controlador=controlador)


def montar(seed):
    g = partida_dracula(seed)
    tamales = colocar_dracula(g, P0, TAMALES, Zone.RESERVA_ORO)
    g.registrar_habilidades_de(tamales)
    return g, tamales


class Tamales1229(PlantillaDracula):
    def test_c1229_entrada_del_catalogo(self):
        e = self.assert_entrada(TAMALES, completo_carta=True)
        self.assertTrue(def_de_dracula(TAMALES).es_oro_inicial)
        (ff,) = e["programa"]
        self.assertEqual(ff["evento"], "fase_final")
        self.assertTrue(ff["opcional"])
        self.assertEqual(ff["turno"], "propio")
        (barajar,) = ff["pasos"]
        self.assertEqual(barajar["v"], "barajar")
        self.assertEqual(barajar["params"]["n"], 3)
        self.assertTrue(barajar["params"]["hasta"])
        self.assertEqual(barajar["params"]["objetivo"], "cementerio")
        self.assertEqual(barajar["params"]["de"], "cualquiera")
        proteccion, activacion, disparada = e["restricciones"]
        self.assertEqual(proteccion["objetivo"], "propia")
        self.assertEqual(proteccion["prohibe"], "ser_afectado")
        self.assertEqual(proteccion["fuentes_bloqueadas"], "aliado")
        self.assertEqual(activacion["objetivo"], "carta")
        self.assertEqual(activacion["prohibe"], "activar")
        self.assertEqual(activacion["alcance"], "oponente")
        self.assertEqual(activacion["filtro"],
                         {"tipo": "oro_o_coste_2_o_mas"})
        self.assertTrue(activacion["otra_copia"])
        self.assertEqual(disparada["prohibe"], "disparar")
        for campo in ("objetivo", "alcance", "filtro", "otra_copia"):
            self.assertEqual(disparada[campo], activacion[campo])

    def test_c1229_no_puede_ser_afectado_por_aliados(self):
        g, tamales = montar(1229001)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(
            tamales, aliado, registrar=False)[0])
        talisman = colocar_dracula(g, P1, TALISMAN_COSTE_2, Zone.MANO)
        self.assertTrue(g.puede_ser_afectado(
            tamales, talisman, registrar=False)[0])

    def test_c1229_la_proteccion_cesa_fuera_del_juego(self):
        g, tamales = montar(1229002)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(
            tamales, aliado, registrar=False)[0])
        g.state.mover(tamales, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(g.puede_ser_afectado(
            tamales, aliado, registrar=False)[0])

    def test_c1229_oponente_con_dos_copias_no_activa(self):
        g, tamales = montar(1229003)
        a1 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a2)
        self.assertFalse(C.puede_activar_habilidades(g, a1)[0])
        self.assertFalse(C.puede_activar_habilidades(g, a2)[0])
        g.state.mover(a2, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(C.puede_activar_habilidades(g, a1)[0])

    def test_c1229_la_restriccion_es_solo_del_oponente(self):
        g, tamales = montar(1229004)
        b1 = colocar_dracula(g, P0, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(b1)
        b2 = colocar_dracula(g, P0, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(b2)
        self.assertTrue(C.puede_activar_habilidades(g, b1)[0])
        self.assertTrue(C.puede_activar_habilidades(g, b2)[0])

    def test_c1229_oponente_con_dos_copias_de_coste_2_tampoco_activa(self):
        g, tamales = montar(1229005)
        a1 = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a2)
        self.assertFalse(C.puede_activar_habilidades(g, a1)[0])
        self.assertFalse(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_las_reimpresiones_cuentan_como_copias(self):
        g, tamales = montar(1229010)
        a1 = colocar_dracula(g, P1, 1002, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, 1021, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a2)
        self.assertEqual(g.state.nombre_de(a1), g.state.nombre_de(a2))
        self.assertFalse(C.puede_activar_habilidades(g, a1)[0])
        self.assertFalse(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_dos_cartas_distintas_no_son_copias(self):
        g, tamales = montar(1229011)
        a1 = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, 1002, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(a2)
        self.assertNotEqual(g.state.nombre_de(a1), g.state.nombre_de(a2))
        self.assertTrue(C.puede_activar_habilidades(g, a1)[0])
        self.assertTrue(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_la_restriccion_cesa_si_tamales_sale_del_juego(self):
        g, tamales = montar(1229006)
        a1 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a2)
        self.assertFalse(C.puede_activar_habilidades(g, a1)[0])
        g.state.mover(tamales, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(C.puede_activar_habilidades(g, a1)[0])

    def test_c1229_fase_final_baraja_hasta_tres_de_los_cementerios(self):
        g, tamales = montar(1229007)
        c1 = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        c2 = poner(g, P0, ALIADO_2, Zone.CEMENTERIO)
        c3 = poner(g, P1, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[c1.uid, c3.uid])
        self.assertIs(c1.zona, Zone.CASTILLO)
        self.assertIs(c3.zona, Zone.CASTILLO)
        self.assertIs(c2.zona, Zone.CEMENTERIO)
        self.assertIn(c1.uid, [c.uid for c in g.state.jugadores[P0].castillo])
        self.assertIn(c3.uid, [c.uid for c in g.state.jugadores[P1].castillo])

    def test_c1229_fase_final_se_puede_declinar(self):
        g, tamales = montar(1229008)
        c1 = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        c2 = poner(g, P1, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        responder_dracula(g, aceptar=False)
        self.assertIs(c1.zona, Zone.CEMENTERIO)
        self.assertIs(c2.zona, Zone.CEMENTERIO)

    def test_c1229_no_se_dispara_en_la_fase_final_oponente(self):
        g, tamales = montar(1229009)
        poner(g, P0, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._disparar_ventana("fase_final")
        self.assertEqual(g.elecciones, [])

    def test_c1229_un_aliado_propio_tambien_queda_bloqueado(self):
        g, tamales = montar(1229012)
        propio = poner(g, P0, ALIADO_COSTE_2, Zone.LINEA_DEFENSA)
        self.assertFalse(g.puede_ser_afectado(
            tamales, propio, registrar=False)[0])

    def test_c1229_un_talisman_de_coste_1_si_puede_afectar(self):
        g, tamales = montar(1229013)
        talisman = colocar_dracula(g, P1, 1012, Zone.MANO)
        self.assertTrue(g.puede_ser_afectado(
            tamales, talisman, registrar=False)[0])

    def test_c1229_los_verbos_reales_respetan_la_proteccion(self):
        g, tamales = montar(1229014)
        aliado = poner(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        self.assertFalse(g.desterrar(tamales, fuente=aliado))
        self.assertIs(tamales.zona, Zone.RESERVA_ORO)
        g2, tamales2 = montar(1229015)
        talisman = colocar_dracula(g2, P1, TALISMAN_COSTE_2, Zone.MANO)
        self.assertTrue(g2.desterrar(tamales2, fuente=talisman))
        self.assertIs(tamales2.zona, Zone.DESTIERRO)

    def test_c1229_copia_en_cementerio_con_copia_en_juego(self):
        g, tamales = montar(1229016)
        en_cementerio = colocar_dracula(
            g, P1, ALIADO_COSTE_2, Zone.CEMENTERIO)
        g.registrar_habilidades_de(en_cementerio)
        self.assertTrue(C.puede_activar_habilidades(g, en_cementerio)[0])
        en_juego = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(en_juego)
        self.assertFalse(C.puede_activar_habilidades(g, en_cementerio)[0])

    def test_c1229_dos_copias_en_cementerio_se_permiten(self):
        g, tamales = montar(1229017)
        a1 = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.CEMENTERIO)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ALIADO_COSTE_2, Zone.CEMENTERIO)
        g.registrar_habilidades_de(a2)
        self.assertTrue(C.puede_activar_habilidades(g, a1)[0])
        self.assertTrue(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_dos_copias_de_coste_1_se_permiten(self):
        g, tamales = montar(1229018)
        a1 = colocar_dracula(g, P1, 1039, Zone.LINEA_DEFENSA)
        a2 = colocar_dracula(g, P1, 1039, Zone.LINEA_DEFENSA)
        self.assertTrue(C.puede_activar_habilidades(g, a1)[0])
        self.assertTrue(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_dos_oros_uno_en_reserva_y_otro_pagado(self):
        g, tamales = montar(1229019)
        a1 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.ORO_PAGADO)
        g.registrar_habilidades_de(a2)
        self.assertFalse(C.puede_activar_habilidades(g, a1)[0])
        self.assertFalse(C.puede_activar_habilidades(g, a2)[0])

    def test_c1229_acciones_legales_sin_activar_con_dos_copias(self):
        from myl.engine import ActionType

        g, tamales = montar(1229020)
        a1 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a1)
        a2 = colocar_dracula(g, P1, ORO_CON_HABILIDAD, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(a2)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        acciones = [a for a in g.acciones_legales(P1)
                    if a.tipo is ActionType.ACTIVAR_HABILIDAD
                    and a.uid in (a1.uid, a2.uid)]
        self.assertEqual(acciones, [])
        g.state.mover(a2, Zone.CEMENTERIO, razon="prueba")
        acciones = [a for a in g.acciones_legales(P1)
                    if a.tipo is ActionType.ACTIVAR_HABILIDAD
                    and a.uid == a1.uid]
        self.assertEqual(len(acciones), 1)

    def test_c1229_fase_final_como_maximo_tres(self):
        g, tamales = montar(1229021)
        cartas = [poner(g, P0, ALIADO, Zone.CEMENTERIO),
                  poner(g, P0, ALIADO_2, Zone.CEMENTERIO),
                  poner(g, P1, ALIADO, Zone.CEMENTERIO),
                  poner(g, P1, ALIADO_2, Zone.CEMENTERIO)]
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        responder_dracula(g, elegir=[c.uid for c in cartas])
        movidas = [c for c in cartas if c.zona is Zone.CASTILLO]
        self.assertEqual(len(movidas), 3)
        self.assertEqual(
            len([c for c in cartas if c.zona is Zone.CEMENTERIO]), 1)

    def test_c1229_fase_final_aceptar_y_elegir_cero(self):
        g, tamales = montar(1229022)
        c1 = poner(g, P0, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        responder_dracula(g, vaciar=True)
        self.assertIs(c1.zona, Zone.CEMENTERIO)

    def test_c1229_fuera_del_juego_no_dispara(self):
        g, tamales = montar(1229023)
        poner(g, P0, ALIADO, Zone.CEMENTERIO)
        g.state.mover(tamales, Zone.CEMENTERIO, razon="prueba")
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g._disparar_ventana("fase_final")
        self.assertEqual(g.elecciones, [])

    def test_c1229_el_controlador_del_rival_si_dispara(self):
        g = partida_dracula(1229024)
        tamales = colocar_dracula(
            g, P0, TAMALES, Zone.RESERVA_ORO, controlador=P1)
        g.registrar_habilidades_de(tamales)
        poner(g, P0, ALIADO, Zone.CEMENTERIO)
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g._disparar_ventana("fase_final")
        self.assertTrue(g.elecciones)

    def test_c1229_oro_de_prueba_no_rompe_la_consulta(self):
        g, tamales = montar(1229025)
        oro = g.state.oro_de_prueba(P1)
        self.assertIsInstance(C.puede_activar_habilidades(g, oro), tuple)


if __name__ == "__main__":
    unittest.main()
