"""Lote 05 de Onyria (F1): cartas base y simples.

* 3260 Sabuesos de Arawn
* 3288 Ama-no-Saka-hoko
* 3340 ¡Aquí Están Todos Locos!
* 3043 Watson
* 3150 / 3249 Invocar Ángeles
* 3287 Capilla de los Susurros
* 3094 / 3193 Dulgruss
* 3114 / 3213 Espada de San Jerónimo
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_INDESTERRABLE  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
BESTIA = 3261          # Cerbero, Aliado Bestia
ALIADO = 3020          # Jabberwocky, Aliado Dragón 2/3
ANGEL = 3049           # Angel Gadreel, Aliado coste 1
ORO = 3296             # Salmón del Saber (Oro)


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


class LoteOnyria05(unittest.TestCase):
    # ------------------------------------------------------------ 3260
    def test_c3260_busca_bestia_al_cementerio_y_gana_2(self):
        g = partida_onyria(1)
        sabuesos = colocar_onyria(g, P0, 3260, Zone.LINEA_DEFENSA)
        bestia = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(BESTIA))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        base = g.fuerza_efectiva(sabuesos)
        _activo(g)
        activar_onyria(g, sabuesos, 0, bestia.uid)
        self.assertIs(bestia.zona, Zone.CEMENTERIO)
        self.assertEqual(g.fuerza_efectiva(sabuesos), base + 2)

    def test_c3260_sin_bestia_no_gana_fuerza(self):
        g = partida_onyria(1)
        sabuesos = colocar_onyria(g, P0, 3260, Zone.LINEA_DEFENSA)
        base = g.fuerza_efectiva(sabuesos)
        _activo(g)
        if activaciones_onyria(g, sabuesos, P0):
            activar_onyria(g, sabuesos, 0)
        self.assertEqual(g.fuerza_efectiva(sabuesos), base)

    def test_c3260_una_vez_por_turno(self):
        g = partida_onyria(1)
        sabuesos = colocar_onyria(g, P0, 3260, Zone.LINEA_DEFENSA)
        bestia = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        otra = colocar_onyria(g, P0, BESTIA, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(BESTIA))
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, sabuesos, 0, bestia.uid)
        self.assertEqual(activaciones_onyria(g, sabuesos, P0), [])
        self.assertIs(otra.zona, Zone.CASTILLO)

    # ------------------------------------------------------------ 3288
    def test_c3288_portador_gana_1_e_indestructible(self):
        g = partida_onyria(1)
        ama = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        aliado.armas.append(ama.uid)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(base) + 1)
        # Stable historical test identifier; official INM-079 front says
        # Indesterrable, SHA CE34430604C945646AFBBCE60EB40857B4D32C438077D426F26D61885CF46551.
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)
        self.assertFalse(C.keywords_con_auras(g, aliado) & KW_INDESTRUCTIBLE)
        causa = colocar_onyria(g, P1, 3251, Zone.MANO)  # Jauria, both verbs.
        self.assertFalse(g.puede_desterrar(aliado, fuente=causa))
        self.assertTrue(g.puede_destruir(aliado, fuente=causa))
        self.assertEqual(E.desterrar(g,P1,carta=aliado.uid,fuente=causa,a="rival"), [])
        self.assertTrue(aliado.zona.en_juego)
        self.assertIn(aliado.uid,E.destruir(g,P1,carta=aliado.uid,fuente=causa))
        self.assertIs(aliado.zona,Zone.CEMENTERIO)

    def test_c3288_fase_final_roba_una(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, tp=TP.FASE_FINAL_LIBRE)
        g._disparar_ventana("fase_final")
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    # ------------------------------------------------------------ 3340
    def test_c3340_copia_otro_aliado_del_mismo_coste(self):
        g = partida_onyria(1)
        locos = colocar_onyria(g, P0, 3340, Zone.MANO)
        a = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)   # coste 2
        b = colocar_onyria(g, P0, 3005, Zone.LINEA_DEFENSA)   # coste 2
        neutralizar_onyria(g, def_de_onyria(3052))
        neutralizar_onyria(g, def_de_onyria(3005))
        _oro(g, P0, 1)
        _activo(g)
        jugar_onyria(g, locos)
        g.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertIs(locos.zona, Zone.DESTIERRO)
        self.assertEqual(g.state.nombre_de(a), "Peter Pan")
        self.assertEqual(entrada_de_onyria(3340)["destino_final"], "destierro")

    def test_c3340_estructura_de_resolucion(self):
        e = entrada_de_onyria(3340)
        self.assertTrue(e["completo_carta"])
        self.assertIn("resolucion_talisman", e)
        self.assertEqual(e["destino_final"], "destierro")

    # ------------------------------------------------------------ 3043
    def test_c3043_reduce_coste_si_controla_armas(self):
        g = partida_onyria(1)
        watson = colocar_onyria(g, P0, 3043, Zone.MANO)
        self.assertEqual(g.coste_efectivo(watson), 2)
        arma = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        aliado.armas.append(arma.uid)
        self.assertEqual(g.coste_efectivo(watson), 1)

    def test_c3043_destierra_del_tope_tanta_fuerza_como_el_armado(self):
        g = partida_onyria(1)
        watson = colocar_onyria(g, P0, 3043, Zone.LINEA_DEFENSA)
        arma = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        armado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        armado.armas.append(arma.uid)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g)
        n = g.fuerza_efectiva(armado)
        activar_onyria(g, watson, 0, armado.uid)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), n)

    def test_c3043_una_vez_en_tu_turno(self):
        g = partida_onyria(1)
        watson = colocar_onyria(g, P0, 3043, Zone.LINEA_DEFENSA)
        arma = colocar_onyria(g, P0, 3288, Zone.LINEA_DEFENSA)
        armado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        armado.armas.append(arma.uid)
        for _ in range(10):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, watson, 0, armado.uid)
        self.assertEqual(activaciones_onyria(g, watson, P0), [])

    def test_c3043_aliado_armado_oponente(self):
        g = partida_onyria(1)
        watson = colocar_onyria(g, P0, 3043, Zone.LINEA_DEFENSA)
        arma = colocar_onyria(g, P1, 3288, Zone.LINEA_DEFENSA)
        armado_rival = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        armado_rival.armas.append(arma.uid)
        for _ in range(8):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g)
        n = g.fuerza_efectiva(armado_rival)
        activar_onyria(g, watson, 0, armado_rival.uid)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), n)

    # ------------------------------------------------------------ 3150 / 3249
    def _invocar_estructura(self, numero):
        e = entrada_de_onyria(numero)
        self.assertEqual(e["condicion_jugar"],
                         {"tipo": "fuente_en_zona", "zonas": ["mano"]})
        self.assertIs(e.get("solo_coste_impreso"), True)
        objetivo = e["resolucion_talisman"]["objetivos_declaracion"][0]
        self.assertEqual(objetivo["filtro"], "nombre_angel_impreso")
        self.assertEqual(objetivo["zonas"], ["cementerio"])

    def _invocar_juega_angel(self, numero):
        self.assertTrue(entrada_de_onyria(numero)["completo_carta"])
        g = partida_onyria(1)
        invocar = colocar_onyria(g, P0, numero, Zone.MANO)
        angel = colocar_onyria(g, P0, ANGEL, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(ANGEL))
        _oro(g, P0, 3)
        _activo(g)
        jugar_onyria(g, invocar)
        responder_onyria(g, elegir=[angel.uid])
        self.assertIs(angel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(angel.controller, P0)
        self.assertTrue(g.mano_publica_de(P1))
        g.state.turno += 5
        self.assertTrue(g.mano_publica_de(P1))

    def test_c3150_solo_desde_la_mano_y_pagando(self):
        self._invocar_estructura(3150)

    def test_c3150_juega_angel_del_cementerio_con_descuento(self):
        self._invocar_juega_angel(3150)

    def test_c3249_solo_desde_la_mano_y_pagando(self):
        self._invocar_estructura(3249)

    def test_c3249_juega_angel_del_cementerio_con_descuento(self):
        self._invocar_juega_angel(3249)

    # ------------------------------------------------------------ 3287
    def test_c3287_aliados_propios_ganan_1(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3287, Zone.LINEA_APOYO)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        ajeno = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        base_ajena = colocar_onyria(g2, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(propio),
                         g2.fuerza_efectiva(base) + 1)
        self.assertEqual(g.fuerza_efectiva(ajeno),
                         g2.fuerza_efectiva(base_ajena))

    def test_c3287_tiene_exhumar(self):
        d = def_de_onyria(3287)
        self.assertIn("Exhumar", d.palabras_clave)
        self.assertIs(entrada_de_onyria(3287)["completo_carta"], True)

    def test_c3287_atacante_oponente_pierde_1(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3287, Zone.LINEA_APOYO)
        atacante = colocar_onyria(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        no_ataco = colocar_onyria(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        g.state.registrar_historial(P1, "ataque", inst=atacante)
        base = def_de_onyria(ALIADO).fuerza
        self.assertEqual(g.fuerza_efectiva(atacante), base - 1)
        self.assertEqual(g.fuerza_efectiva(no_ataco), base)
        # «Hasta la Fase Final»: en el turno siguiente deja de aplicarse.
        g.state.turno += 1
        self.assertEqual(g.fuerza_efectiva(atacante), base)

    # ------------------------------------------------------------ 3094 / 3193
    def _dulgruss_salida(self, numero):
        g = partida_onyria(1)
        dul = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        robada = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA,
                                controlador=P1)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        g.destruir_varias([dul], razon="test")
        responder_onyria(g, elegir=[robada.uid])
        self.assertEqual(robada.controller, P0)

    def _dulgruss_busca_bajo_control_rival(self, numero):
        e = entrada_de_onyria(numero)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        dul = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _oro(g, P0, 1)
        _activo(g)
        activar_onyria(g, dul, 0, aliado.uid)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(aliado.controller, P1)

    def test_c3094_salida_recupera_carta_propia(self):
        self._dulgruss_salida(3094)

    def test_c3094_busca_aliado_bajo_control_del_oponente(self):
        self._dulgruss_busca_bajo_control_rival(3094)

    def test_c3193_salida_recupera_carta_propia(self):
        self._dulgruss_salida(3193)

    def test_c3193_busca_aliado_bajo_control_del_oponente(self):
        self._dulgruss_busca_bajo_control_rival(3193)

    # ------------------------------------------------------------ 3114 / 3213
    def _espada_portador(self, numero):
        g = partida_onyria(1)
        espada = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        aliado.armas.append(espada.uid)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO))
        self.assertEqual(g.fuerza_efectiva(aliado),
                         g2.fuerza_efectiva(base) + 2)

    def _espada_fuerza_cero(self, numero):
        g = partida_onyria(1)
        espada = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        portador = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        portador.armas.append(espada.uid)
        bajo = colocar_onyria(g, P1, 3020, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3020))
        _activo(g)
        activar_onyria(g, espada, 0, bajo.uid)
        self.assertEqual(g.fuerza_efectiva(bajo), 0)
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertEqual(g.fuerza_efectiva(bajo), 3)

    def test_c3114_portador_gana_2(self):
        self._espada_portador(3114)

    def test_c3114_fuerza_cero_hasta_tu_proximo_turno(self):
        self._espada_fuerza_cero(3114)

    def test_c3213_portador_gana_2(self):
        self._espada_portador(3213)

    def test_c3213_fuerza_cero_hasta_tu_proximo_turno(self):
        self._espada_fuerza_cero(3213)


if __name__ == "__main__":
    unittest.main()
