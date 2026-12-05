"""Lote 20 de Onyria (F2): nivel medio.

* 3382 Sheut.
* 3012 Estaca.
* 3013 Transilvania.
* 3018 Moby Dick (parcial).
* 3025 Van Helsing (parcial).
* 3031 Garfio Pirata (parcial).
* 3051 Muerte Roja (parcial).
* 3073 Espada de Akmallah (parcial).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.efectos import barajar  # noqa: E402
from myl.engine.keywords import KW_EXHUMAR, KW_FURIA  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
SHEUT = 3382
ALIADO_1 = 3023        # Hook, Aliado de coste 1
ALIADO_2 = 3052        # Nodens, Aliado de coste 2
ORO = 3306             # Hem Hem Real, Oro sin programa


def _activo(g, jugador=0):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _jugar(g, jugador, uid):
    return next(a for a in g.acciones_legales(jugador)
                if a.tipo.name == "JUGAR_CARTA" and a.uid == uid)


class LoteOnyria20(unittest.TestCase):
    # ------------------------------------------------------------ 3382
    def test_c3382_reduce_si_controlas_menos_oros(self):
        g = partida_onyria(1)
        sheut = colocar_onyria(g, P0, SHEUT, Zone.MANO)
        base = def_de_onyria(SHEUT).coste_oro
        self.assertEqual(g.coste_efectivo(sheut, jugador=P0), base)
        for _ in range(2):
            oro = colocar_onyria(g, P1, 3306, Zone.RESERVA_ORO)
            neutralizar_onyria(g, def_de_onyria(3306))
        self.assertEqual(g.coste_efectivo(sheut, jugador=P0), base - 1)

    def test_c3382_anula_aliado_barato_oponente(self):
        g = partida_onyria(1)
        sheut = colocar_onyria(g, P0, SHEUT, Zone.MANO)
        _oro(g, P0, def_de_onyria(SHEUT).coste_oro or 0)
        aliado = colocar_onyria(g, P1, ALIADO_1, Zone.MANO)
        _activo(g, P1)
        _oro(g, P1, def_de_onyria(ALIADO_1).coste_oro or 0)
        g.aplicar(_jugar(g, P1, aliado.uid))
        g.aplicar(_jugar(g, P0, sheut.uid))
        responder_onyria(g)
        self.assertIs(sheut.zona, Zone.DESTIERRO)
        self.assertIsNot(aliado.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 3012/3172
    def _estaca_portador(self, numero):
        g = partida_onyria(1)
        estaca = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        aliado.armas.append(estaca.uid)
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO_2))
        return g, aliado, g2.fuerza_efectiva(base)

    def _estaca_activa(self, numero):
        g = partida_onyria(3)
        estaca = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        rival = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        relleno_onyria(g, P0, Zone.CASTILLO, 4)
        mano = [colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
                for _ in range(3)]
        for carta in mano:
            neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        activar_onyria(g, estaca, 0, mano[0].uid, mano[1].uid)
        return rival, mano, estaca

    def _estaca_previene(self, numero):
        g = partida_onyria(1)
        estaca = colocar_onyria(g, P0, numero, Zone.LINEA_DEFENSA)
        objetivo = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza)
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        accion = next(a for a in g.respuestas_legales(P0, marco)
                      if a.uid == estaca.uid)
        g.aplicar(accion)
        responder_onyria(g, elegir=[objetivo.uid])
        return estaca, objetivo

    def test_c3012_portador_gana_dos_y_furia(self):
        e = entrada_de_onyria(3012)
        self.assertTrue(e["completo_carta"])
        g, aliado, base = self._estaca_portador(3012)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)

    def test_c3012_activa_roba_baraja_rival_y_mano(self):
        rival, mano, _estaca = self._estaca_activa(3012)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual([c.zona for c in mano],
                         [Zone.CASTILLO, Zone.CASTILLO, Zone.MANO])

    def test_c3012_desterrarla_previene_carta_afectada(self):
        estaca, objetivo = self._estaca_previene(3012)
        self.assertIs(estaca.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_c3172_portador_gana_dos_y_furia(self):
        e = entrada_de_onyria(3172)
        self.assertTrue(e["completo_carta"])
        g, aliado, base = self._estaca_portador(3172)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_FURIA)

    def test_c3172_activa_roba_baraja_rival_y_mano(self):
        rival, mano, _estaca = self._estaca_activa(3172)
        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual([c.zona for c in mano],
                         [Zone.CASTILLO, Zone.CASTILLO, Zone.MANO])

    def test_c3172_desterrarla_previene_carta_afectada(self):
        estaca, objetivo = self._estaca_previene(3172)
        self.assertIs(estaca.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------ 3013
    def _transilvania_trigger(self, evento):
        g = partida_onyria(1)
        if evento == "etb":
            trans = colocar_onyria(g, P0, 3013, Zone.MANO)
        else:
            trans = colocar_onyria(g, P0, 3013, Zone.LINEA_APOYO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        g.state.oro_de_prueba(P0)
        if evento == "etb":
            jugar_onyria(g, trans)
        else:
            from myl.engine import efectos as E
            E.destruir(g, P0, carta=trans.uid, a="propio")
        responder_onyria(g, elegir=[victima.uid])
        return g, trans, victima

    def test_c3013_etb_convierte_cost_4_en_oro_pagado(self):
        e = entrada_de_onyria(3013)
        self.assertTrue(e["completo_carta"])
        self.assertTrue(def_de_onyria(3013).texto_flags & KW_EXHUMAR)
        g, trans, victima = self._transilvania_trigger("etb")
        self.assertIs(trans.zona, Zone.LINEA_APOYO)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ORO)
        self.assertIn(victima,
                      g.state.jugadores[P0].zona(Zone.ORO_PAGADO))

    def test_c3013_salida_convierte_cost_4_en_oro_pagado(self):
        g, trans, victima = self._transilvania_trigger("salida")
        self.assertIs(trans.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ORO)
        self.assertIn(victima,
                      g.state.jugadores[P0].zona(Zone.ORO_PAGADO))

    def test_c3013_fase_final_agrupa_y_roba(self):
        g = partida_onyria(1)
        trans = colocar_onyria(g, P0, 3013, Zone.LINEA_APOYO)
        aliado = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_ATAQUE)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        oro = colocar_onyria(g, P0, ORO, Zone.ORO_PAGADO)
        relleno_onyria(g, P0, Zone.CASTILLO, 1)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.FASE_FINAL_LIBRE
        g.disparar_evento_lote("fase_final", [trans])
        responder_onyria(g)
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 1)

    def test_c3013_protege_habilidades_coste_2_de_cancelacion(self):
        g = partida_onyria(1)
        trans = colocar_onyria(g, P0, 3013, Zone.LINEA_APOYO)
        coste2 = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        coste1 = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        self.assertTrue(
            g._inmunidad_continua("ser_cancelado", P0, coste2.uid))
        self.assertFalse(
            g._inmunidad_continua("ser_cancelado", P0, coste1.uid))
        self.assertFalse(
            g._inmunidad_continua("ser_cancelado", P0, trans.uid))

    # ------------------------------------------------------------ 3018
    def test_c3018_furia_impresa(self):
        g = partida_onyria(1)
        moby = colocar_onyria(g, P0, 3018, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, moby) & KW_FURIA)

    def test_c3018_descarta_bestia_para_reducir_un_oro(self):
        e = entrada_de_onyria(3018)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["reduccion_por_descarte"]["filtro"], "aliado_bestia")
        g = partida_onyria(1)
        moby = colocar_onyria(g, P0, 3018, Zone.MANO)
        bestia = colocar_onyria(g, P0, 3040, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3040))
        _oro(g, P0, 1)
        _activo(g)
        g.aplicar(Action.jugar(moby.uid))
        self.assertEqual(g.elecciones[0].clave, f"jugar_descarte:{moby.uid}")
        g.aplicar(Action.elegir_cartas((bestia.uid,)))
        self.assertIs(bestia.zona, Zone.CEMENTERIO)
        self.assertIs(moby.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)

    def test_c3018_vigilia_destruye_carta_oponente_de_coste_2(self):
        g = partida_onyria(1)
        moby = colocar_onyria(g, P0, 3018, Zone.LINEA_DEFENSA)
        sacrificio = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        objetivo = colocar_onyria(g, P1, 3005, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3005))
        _activo(g)
        accion = next(a for a in g.acciones_legales(P0)
                      if a.uid == moby.uid and a.uids == (sacrificio.uid,))
        g.aplicar(accion)
        responder_onyria(g, elegir=[objetivo.uid])
        self.assertIs(sacrificio.zona, Zone.CEMENTERIO)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)

    def test_c3018_al_atacar_tus_aliados_ganan_uno(self):
        g = partida_onyria(1)
        moby = colocar_onyria(g, P0, 3018, Zone.LINEA_ATAQUE)
        otro = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        _activo(g)
        g.disparar_ataque(moby)
        self.assertEqual(g.fuerza_efectiva(moby), 4)
        self.assertEqual(g.fuerza_efectiva(otro), 3)

    # ------------------------------------------------------------ 3025
    def test_c3025_sube_del_cementerio_desterrando_otra(self):
        e = entrada_de_onyria(3025)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        van = colocar_onyria(g, P0, 3025, Zone.CEMENTERIO)
        otro = colocar_onyria(g, P0, ALIADO_1, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        activar_onyria(g, van, 0, otro.uid)
        self.assertIs(van.zona, Zone.MANO)
        self.assertIs(otro.zona, Zone.DESTIERRO)

    def test_c3025_sube_del_cementerio_desterrando_de_la_mano(self):
        g = partida_onyria(1)
        van = colocar_onyria(g, P0, 3025, Zone.CEMENTERIO)
        mano = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        activar_onyria(g, van, 1, mano.uid)
        self.assertIs(van.zona, Zone.MANO)
        self.assertIs(mano.zona, Zone.DESTIERRO)

    def test_c3025_desterrar_mano_genera_oro_para_aliados(self):
        g = partida_onyria(1)
        van = colocar_onyria(g, P0, 3025, Zone.LINEA_DEFENSA)
        mano = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        activar_onyria(g, van, 3, mano.uid)
        self.assertIs(mano.zona, Zone.DESTIERRO)
        p0 = g.state.jugadores[P0]
        self.assertEqual(p0.oro_virtual, 1)
        self.assertEqual(
            [(c.cantidad, c.restriccion.accion, c.restriccion.tipos)
             for c in p0.creditos_oro_virtual],
            [(1, "jugar_carta", ("Aliados",))])

    def test_c3025_previene_que_una_carta_salga_del_juego(self):
        g = partida_onyria(3)
        van = colocar_onyria(g, P0, 3025, Zone.LINEA_DEFENSA)
        victima = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        descarte = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        danza = colocar_onyria(g, P1, 3111, Zone.MANO)
        jugar_onyria(g, danza)
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        accion = next(a for a in g.respuestas_legales(P0, marco)
                      if a.uid == van.uid)
        g.aplicar(accion)
        responder_onyria(g, elegir=[descarte.uid])
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(descarte.zona, Zone.DESTIERRO)

    def test_c3025_fuerza_4_no_ataca(self):
        g = partida_onyria(2)
        colocar_onyria(g, P0, 3025, Zone.LINEA_DEFENSA)
        grande = colocar_onyria(g, P1, 3376, Zone.LINEA_DEFENSA)
        pequeno = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3376))
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        self.assertEqual(g.fuerza_efectiva(grande), 4)
        self.assertFalse(C.puede_atacar_con(g, grande)[0])
        self.assertTrue(C.puede_atacar_con(g, pequeno)[0])

    # ------------------------------------------------------------ 3031
    def _garfio_armado(self):
        g = partida_onyria(1)
        garfio = colocar_onyria(g, P0, 3031, Zone.LINEA_DEFENSA)
        portador = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        portador.armas.append(garfio.uid)
        return g, garfio, portador

    def test_c3031_portador_gana_dos_y_furia(self):
        e = entrada_de_onyria(3031)
        self.assertTrue(e["completo_carta"])
        g, _garfio, portador = self._garfio_armado()
        g2 = partida_onyria(2)
        base = colocar_onyria(g2, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g2, def_de_onyria(ALIADO_2))
        self.assertEqual(g.fuerza_efectiva(portador),
                         g2.fuerza_efectiva(base) + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c3031_prioridad_en_guerra(self):
        g, _garfio, _portador = self._garfio_armado()
        self.assertTrue(C.prioridad_guerra_de(g, P0))
        self.assertFalse(C.prioridad_guerra_de(g, P1))

    def test_c3031_etb_portador_no_puede_salir(self):
        from myl.engine.cards import estado_temporal

        g = partida_onyria(3)
        arma = colocar_onyria(g, P0, 3031, Zone.MANO)
        portador = colocar_onyria(g, P0, ALIADO_2, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_2))
        jugar_onyria(g, arma, portador.uid)
        self.assertIn(arma.uid, portador.armas)
        self.assertTrue(estado_temporal(portador, "no_sale"))

    def test_c3031_al_atacar_elige_oro_o_roba(self):
        g, _garfio, portador = self._garfio_armado()
        relleno_onyria(g, P0, Zone.CASTILLO, 2)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.disparar_evento_lote("ataque", g._con_armas([portador]))
        self.assertEqual(g.elecciones[0].opciones, ("oro", "robar"))
        responder_onyria(g, opcion="robar")
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano + 1)

        g2, _g2, portador2 = self._garfio_armado()
        p0 = g2.state.jugadores[P0]
        g2.disparar_evento_lote("ataque", g2._con_armas([portador2]))
        responder_onyria(g2, opcion="oro")
        self.assertEqual(p0.oro_virtual, 1)

    # ------------------------------------------------------------ 3051
    def test_c3051_bota_por_coste_y_reparte_si_bota_aliados(self):
        e = entrada_de_onyria(3051)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        mr = colocar_onyria(g, P0, 3051, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indestructible(mr))
        c1 = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)  # coste 2
        c2 = colocar_onyria(g, P0, 3129, Zone.LINEA_DEFENSA)  # coste 3
        colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)        # robo
        for n in (3052, 3129, 3023, 3128, 3005, 3055):
            colocar_onyria(g, P1, n, Zone.CASTILLO)
        _activo(g, P0)
        g.aplicar(activaciones_onyria(g, mr, P0)[0])
        g.aplicar(Action.elegir_cartas((c1.uid, c2.uid)))
        self.assertEqual(len(g.state.jugadores[P1].castillo), 1)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 5)

        # Reparto: una carta a Barajar y una a Destierro.
        barajar_uid = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas((barajar_uid,)))
        g.aplicar(Action.elegir_cartas((barajar_uid,)))
        dest_uid = g.elecciones[0].candidatos[0]
        g.aplicar(Action.elegir_cartas((dest_uid,)))
        g.aplicar(Action.elegir_cartas((dest_uid,)))
        self.assertIn(barajar_uid,
                      [c.uid for c in g.state.jugadores[P1].castillo])
        self.assertIn(dest_uid,
                      [c.uid for c in g.state.jugadores[P1].destierro])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)

    def test_c3051_no_roba_si_no_bota_aliados(self):
        g = partida_onyria(1)
        mr = colocar_onyria(g, P0, 3051, Zone.LINEA_DEFENSA)
        c1 = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        c2 = colocar_onyria(g, P0, 3129, Zone.LINEA_DEFENSA)
        for n in (3114, 3213, 3288, 3289, 3114, 3288):
            colocar_onyria(g, P1, n, Zone.CASTILLO)  # solo Armas
        _activo(g, P0)
        g.aplicar(activaciones_onyria(g, mr, P0)[0])
        g.aplicar(Action.elegir_cartas((c1.uid, c2.uid)))
        self.assertEqual(g.elecciones, [])
        self.assertEqual(len(g.state.jugadores[P0].mano), 0)
        self.assertEqual(len(g.state.jugadores[P1].cementerio), 5)

    def _equipar_espada(self):
        g = partida_onyria(1)
        espada = colocar_onyria(g, P0, 3073, Zone.MANO)
        portador = colocar_onyria(g, P0, 3052, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(3052))
        _activo(g)
        jugar_onyria(g, espada, portador.uid)
        return g, espada, portador

    def test_c3073_exhumar_impreso(self):
        g, espada, portador = self._equipar_espada()
        self.assertTrue(C.keywords_con_auras(g, espada) & KW_EXHUMAR)

    def test_c3073_portador_gana_dos_y_no_puede_ser_barajado(self):
        e = entrada_de_onyria(3073)
        self.assertTrue(e["completo_carta"])
        g, espada, portador = self._equipar_espada()
        self.assertIn(espada.uid, portador.armas)
        self.assertEqual(g.fuerza_efectiva(portador), 4)
        self.assertTrue(C.restricciones_sobre(g, portador, "ser_barajado"))
        movidas = barajar(g, P0, n=1, objetivo="en_juego", carta=portador.uid)
        self.assertEqual(movidas, [])
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)

    def test_c3073_desterrarla_fuerza_cero_a_dos_aliados(self):
        g, espada, portador = self._equipar_espada()
        propio = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        ajeno = colocar_onyria(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _activo(g)
        activar_onyria(g, espada, 0, propio.uid, ajeno.uid)
        self.assertIs(espada.zona, Zone.DESTIERRO)
        self.assertEqual(g.fuerza_efectiva(propio), 0)
        self.assertEqual(g.fuerza_efectiva(ajeno), 0)

    def test_c3073_fase_final_agrupa_aliados(self):
        g, espada, portador = self._equipar_espada()
        atacante = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_ATAQUE)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _activo(g)
        g.disparar_evento_lote("fase_final", [espada])
        self.assertIs(atacante.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
