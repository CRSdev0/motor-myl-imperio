"""Lote 17 de Onyria (F2): nivel medio.

* 3276 Lamia.
* 3281 De Rodillas.
* 3318 Envidia Mortal.
* 3331 R. L. Stevenson.
* 3345 Huevos de Oro.
* 3347 Flechero.
* 3361 Biblioteca de Caballeria.
* 3371 Jaculus.
* 3033 Londres.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_INDESTERRABLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
LAMIA = 3276
STEVENSON = 3331
ALIADO = 3052          # Nodens, 2/2 sin programa
ALIADO_1 = 3128        # Tormenta Feroz, coste 1
ALIADO_2 = 3005        # Peter Pan, coste 2
SOMBRA = 3026          # Conde Dracula, Sombra de coste 1


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteOnyria17(unittest.TestCase):
    # ------------------------------------------------------------ 3276
    def test_c3276_vigilia_bota_dos_a_cada_uno(self):
        g = partida_onyria(1)
        lamia = colocar_onyria(g, P0, LAMIA, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for j in (P0, P1):
            for _ in range(4):
                colocar_onyria(g, j, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, lamia, 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 2)

    def test_c3276_roba_si_solo_sombras(self):
        g = partida_onyria(1)
        lamia = colocar_onyria(g, P0, LAMIA, Zone.LINEA_DEFENSA)
        sombra = colocar_onyria(g, P0, SOMBRA, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(SOMBRA))
        for j in (P0, P1):
            for _ in range(4):
                colocar_onyria(g, j, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, lamia, 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 1)

    def test_c3276_no_roba_con_aliado_no_sombra(self):
        g = partida_onyria(1)
        lamia = colocar_onyria(g, P0, LAMIA, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for j in (P0, P1):
            for _ in range(4):
                colocar_onyria(g, j, ALIADO, Zone.CASTILLO)
        _activo(g)
        activar_onyria(g, lamia, 0)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 0)

    # ------------------------------------------------------------ 3331
    def test_c3331_convierte_carta_en_totem_y_gana_control(self):
        g = partida_onyria(1)
        stevenson = colocar_onyria(g, P0, STEVENSON, Zone.MANO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        jugar_onyria(g, stevenson, objetivo=victima.uid)
        responder_onyria(g)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.TOTEM)
        self.assertEqual(victima.controller, P0)
        self.assertIs(stevenson.zona, Zone.DESTIERRO)

    def test_c3331_muestra_hasta_un_aliado(self):
        g = partida_onyria(1)
        stevenson = colocar_onyria(g, P0, STEVENSON, Zone.MANO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        jugar_onyria(g, stevenson, objetivo=victima.uid)
        responder_onyria(g)
        self.assertIs(aliado.zona, Zone.MANO)

    # ------------------------------------------------- parciales del lote
    def test_c3281_no_puede_ser_anulado(self):
        e = entrada_de_onyria(3281)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["inmunidades"], ["anular"])

    def test_c3281_hasta_dos_oponentes_pierden_habilidad_y_fuerza(self):
        g = partida_onyria(1)
        de_rodillas = colocar_onyria(g, P0, 3281, Zone.MANO)
        a = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        jugar_onyria(g, de_rodillas)
        responder_onyria(g, elegir=[a.uid, b.uid])
        self.assertEqual(g.fuerza_efectiva(a), 0)
        self.assertEqual(g.fuerza_efectiva(b), 0)
        self.assertTrue(C.silenciada(g, a))
        self.assertTrue(C.silenciada(g, b))
        g.state.expirar_efectos_fin_turno()
        self.assertEqual(g.fuerza_efectiva(a), 3)
        self.assertEqual(g.fuerza_efectiva(b), 2)
        self.assertFalse(C.silenciada(g, a))
        self.assertFalse(C.silenciada(g, b))

    def test_c3318_ofrece_los_cinco_tipos(self):
        e = entrada_de_onyria(3318)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        env = colocar_onyria(g, P0, 3318, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, env)
        self.assertEqual(g.elecciones[0].opciones,
                         ("aliado", "arma", "totem", "talisman", "oro"))

    def test_c3318_si_rival_tiene_mas_busca_y_rival_destierra(self):
        g = partida_onyria(1)
        env = colocar_onyria(g, P0, 3318, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.MANO)
        for _ in range(2):
            colocar_onyria(g, P1, ALIADO, Zone.MANO)
        buscado = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        jugar_onyria(g, env)
        g.aplicar(Action.elegir_opcion("aliado"))
        e_buscar = g.elecciones[0]
        self.assertEqual(e_buscar.parametro, "seleccion")
        g.aplicar(Action.elegir_cartas((buscado.uid,)))
        self.assertIs(buscado.zona, Zone.MANO)
        e_desc = g.elecciones[0]
        self.assertEqual(e_desc.clave, f"desterrar:{P1}")
        g.aplicar(Action.elegir_cartas((e_desc.candidatos[0],)))
        self.assertEqual(
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 1)

    def test_c3318_si_no_tiene_mas_roba_dos(self):
        g = partida_onyria(1)
        env = colocar_onyria(g, P0, 3318, Zone.MANO)
        for _ in range(2):
            colocar_onyria(g, P0, ALIADO, Zone.MANO)
        colocar_onyria(g, P1, ALIADO, Zone.MANO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        mano = len(g.state.jugadores[P0].mano) - 1
        jugar_onyria(g, env)
        g.aplicar(Action.elegir_opcion("aliado"))
        responder_onyria(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano + 2)

    # ------------------------------------------------------------ 3345
    def test_c3345_convierte_la_primera_carta_y_limita_generar(self):
        e = entrada_de_onyria(3345)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        huevos = colocar_onyria(g, P0, 3345, Zone.RESERVA_ORO)
        for _ in range(2):
            colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
        p0 = g.state.jugadores[P0]
        p0.castillo.clear()
        primera = colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _oro(g, P0, 1)
        _activo(g)
        activar_onyria(g, huevos, 0)
        self.assertIs(primera.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(primera), CardType.ORO)

    def test_c3345_limita_generar_oro_por_turno(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, 3345, Zone.RESERVA_ORO)
        p0 = g.state.jugadores[P0]
        E.generar_oro(g, P0, 1)
        self.assertEqual(p0.oro_virtual, 1)
        E.generar_oro(g, P0, 1)
        self.assertEqual(p0.oro_virtual, 1)

    def test_c3345_es_oro_inicial(self):
        self.assertTrue(def_de_onyria(3345).es_oro_inicial)

    # ------------------------------------------------------------ 3361
    def test_c3361_fase_final_oponente_sin_aliados_roba_y_entra(self):
        e = entrada_de_onyria(3361)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        biblioteca = colocar_onyria(g, P0, 3361, Zone.RESERVA_ORO)
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
            g.state.jugadores[P0].zona(zona).clear()
        castillo = g.state.jugadores[P0].castillo
        castillo.clear()
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        carta = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.state.turno_de = P1
        g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.disparar_evento_lote("fase_final", [biblioteca])
        responder_onyria(g, opcion="castillo_propio")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.controller, P0)
        self.assertEqual(g.fuerza_efectiva(carta), 2)
        self.assertTrue(C.silenciada(g, carta))

    def test_c3361_puede_elegir_castillo_oponente(self):
        g = partida_onyria(1)
        biblioteca = colocar_onyria(g, P0, 3361, Zone.RESERVA_ORO)
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE):
            g.state.jugadores[P0].zona(zona).clear()
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        carta_rival = colocar_onyria(g, P1, ALIADO_2, Zone.CASTILLO)
        colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.disparar_evento_lote("fase_final", [biblioteca])
        responder_onyria(g, opcion="castillo_rival")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)
        self.assertIs(carta_rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta_rival.controller, P0)
        self.assertEqual(g.fuerza_efectiva(carta_rival), 2)
        self.assertTrue(C.silenciada(g, carta_rival))

    def test_c3361_aliado_anulado_en_turno_anterior_dispara_con_aliados(self):
        g = partida_onyria(1)
        biblioteca = colocar_onyria(g, P0, 3361, Zone.RESERVA_ORO)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        carta = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        g.state.turno = 1
        g.state.log.add("fase_vigilia", P0)
        g.state.log.add("jugada_anulada", P0, tipo_carta=CardType.ALIADO.value)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.disparar_evento_lote("fase_final", [biblioteca])
        responder_onyria(g, opcion="castillo_propio")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.controller, P0)

    def test_c3361_con_aliados_y_sin_anulacion_no_dispara(self):
        g = partida_onyria(1)
        biblioteca = colocar_onyria(g, P0, 3361, Zone.RESERVA_ORO)
        colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        g.state.turno = 1
        g.state.log.add("fase_vigilia", P0)
        g.state.log.add("carta_jugada", P0, tipo_carta=CardType.ALIADO.value)
        g.state.turno = 2
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.FASE_FINAL_LIBRE
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.disparar_evento_lote("fase_final", [biblioteca])
        self.assertFalse(g.elecciones)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano_antes)

    # ------------------------------------------------------------ 3371
    def test_c3371_etb_busca_dragon_y_lo_juega_con_descuento(self):
        e = entrada_de_onyria(3371)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        jaculus = colocar_onyria(g, P0, 3371, Zone.MANO)
        dragon = colocar_onyria(g, P0, 3088, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(3088))
        _oro(g, P0, 2)
        _activo(g)
        jugar_onyria(g, jaculus)
        responder_onyria(g, elegir=[dragon.uid])
        self.assertIs(dragon.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c3371_desterrarlo_destruye_carta_de_coste_1(self):
        g = partida_onyria(1)
        jaculus = colocar_onyria(g, P0, 3371, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _activo(g)
        activar_onyria(g, jaculus, 1, objetivo.uid)
        self.assertIs(jaculus.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_c3371_desterrarlo_anula_jugada_de_coste_1(self):
        g = partida_onyria(1)
        jaculus = colocar_onyria(g, P0, 3371, Zone.LINEA_DEFENSA)
        barato = colocar_onyria(g, P1, ALIADO_1, Zone.MANO)
        _activo(g, P1)
        _oro(g, P1, 1)
        g.aplicar(Action.jugar(barato.uid))
        acciones = [a for a in g.acciones_legales(P0)
                    if a.uid == jaculus.uid]
        self.assertTrue(acciones)
        g.aplicar(acciones[0])
        responder_onyria(g, elegir=[barato.uid])
        self.assertIs(jaculus.zona, Zone.DESTIERRO)
        self.assertIsNot(barato.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 3033
    def test_c3033_indestructible_y_etb_juega_con_descuento(self):
        e = entrada_de_onyria(3033)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        londres = colocar_onyria(g, P0, 3033, Zone.MANO)
        buscado = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        g.state.oro_de_prueba(P0)
        _activo(g)
        jugar_onyria(g, londres)
        responder_onyria(g, elegir=[buscado.uid])
        # Official ONY 033-160 M front: Indesterrable, not Indestructible
        # SHA 8766C95414B413536AED774E825B4F8D596C87B522AE934F5A042BF097F8A03A.
        self.assertTrue(C.keywords_con_auras(g, londres) & KW_INDESTERRABLE)
        self.assertFalse(C.keywords_con_auras(g, londres) & KW_INDESTRUCTIBLE)
        self.assertIs(buscado.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)
        causa = colocar_onyria(g,P1,3251,Zone.MANO)
        self.assertFalse(g.puede_desterrar(londres,fuente=causa))
        self.assertTrue(g.puede_destruir(londres,fuente=causa))
        self.assertEqual(E.desterrar(g,P1,carta=londres.uid,fuente=causa,a="rival"), [])
        self.assertTrue(londres.zona.en_juego)
        self.assertIn(londres.uid,E.destruir(g,P1,carta=londres.uid,fuente=causa))
        self.assertIs(londres.zona,Zone.CEMENTERIO)

    def test_c3033_activada_debilita_y_silencia(self):
        g = partida_onyria(1)
        londres = colocar_onyria(g, P0, 3033, Zone.LINEA_DEFENSA)
        a = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        b = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g)
        activar_onyria(g, londres, 0, b.uid)
        self.assertEqual(g.fuerza_efectiva(a), 2)
        self.assertEqual(g.fuerza_efectiva(b), 1)
        self.assertTrue(C.silenciada(g, b))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, b))
        self.assertEqual(g.fuerza_efectiva(a), 2)
        self.assertEqual(g.fuerza_efectiva(b), 1)


if __name__ == "__main__":
    unittest.main()
