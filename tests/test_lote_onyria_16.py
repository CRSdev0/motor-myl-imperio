"""Lote 16 de Onyria (F2): nivel medio.

* 3030 Poción del Mal.
* 3038 Viaje al Centro de la Tierra.
* 3057 Sandokán.
* 3086 John Trelawney.
* 3095 Conejo Puntual.
* 3109 Semilla de Destrucción.
* 3130 Kib.
* 3155 Esfinge Antártica.
* 3077 Un Viaje al Centro de la Tierra (variante de 3038), 3229 Kib (Foil)
  y 3254 Esfinge Antártica (Foil).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Zone, Action  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.keywords import KW_FURIA  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    relleno_onyria, responder_onyria,
)

P0, P1 = 0, 1
POCION = 3030
VIAJE = 3038
SANDOKAN = 3057
TRELAWNEY = 3086
TRELAWNEY_FOIL = 3185
CONEJO = 3095
CONEJO_FOIL = 3194
SEMILLA = 3109
SEMILLA_FOIL = 3208
KIB = 3130
ESFINGE = 3155
VIAJE_2 = 3077
KIB_FOIL = 3229
ESFINGE_FOIL = 3254
ALIADO = 3052          # Nodens, 2/2 sin programa
ALIADO_1 = 3128        # Tormenta Feroz, coste 1
ALIADO_2 = 3005        # Peter Pan, coste 2
GUERRERO = 3023        # Hook, coste 1


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteOnyria16(unittest.TestCase):
    # ------------------------------------------------------------ 3130 / 3229
    def _probar_kib_coste(self, num):
        g = partida_onyria(1)
        kib = colocar_onyria(g, P0, num, Zone.MANO)
        base = def_de_onyria(num).coste_oro
        self.assertEqual(g.coste_efectivo(kib, jugador=P0), base)
        _oro(g, P0, 2)
        self.assertEqual(g.coste_efectivo(kib, jugador=P0), base - 2)
        _oro(g, P0, 6)
        self.assertEqual(g.coste_efectivo(kib, jugador=P0), 1)

    def _probar_kib_etb(self, num):
        g = partida_onyria(1)
        kib = colocar_onyria(g, P0, num, Zone.MANO)
        otra = colocar_onyria(g, P0, GUERRERO, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, kib)
        responder_onyria(g, elegir=[otra.uid])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 4)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 2)

    def test_c3130_reduce_por_oro_controlado_minimo_uno(self):
        self._probar_kib_coste(KIB)

    def test_c3130_etb_bota_por_coste_y_roba_dos(self):
        self._probar_kib_etb(KIB)

    def test_c3229_reduce_por_oro_controlado_minimo_uno(self):
        self._probar_kib_coste(KIB_FOIL)

    def test_c3229_etb_bota_por_coste_y_roba_dos(self):
        self._probar_kib_etb(KIB_FOIL)

    # ------------------------------------------------------------ 3155 / 3254
    def _probar_esfinge_etb(self, num):
        g = partida_onyria(1)
        esfinge = colocar_onyria(g, P0, num, Zone.MANO)
        victima = colocar_onyria(g, P1, ALIADO_2, Zone.LINEA_DEFENSA)
        jugar_onyria(g, esfinge)
        responder_onyria(g, aceptar=True, elegir=[victima.uid])
        self.assertEqual(victima.controller, P0)
        self.assertIs(g.state.tipo_efectivo(victima), CardType.ALIADO)
        self.assertTrue(C.silenciada(g, victima))
        self.assertEqual(g.fuerza_efectiva(victima), 3)

    def _probar_esfinge_activada(self, num):
        g = partida_onyria(1)
        esfinge = colocar_onyria(g, P0, num, Zone.LINEA_APOYO)
        propias = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                   for _ in range(2)]
        ajenas = [colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
                  for _ in range(2)]
        _activo(g)
        activar_onyria(g, esfinge, 0, *[c.uid for c in propias[:1] + ajenas[:1]])
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 1)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertFalse(activaciones_onyria(g, esfinge, P0))

    def test_c3155_etb_convierte_aliado_oponente_y_gana_control(self):
        self._probar_esfinge_etb(ESFINGE)

    def test_c3155_activada_baraja_dos_de_cementerios(self):
        self._probar_esfinge_activada(ESFINGE)

    def test_c3254_etb_convierte_aliado_oponente_y_gana_control(self):
        self._probar_esfinge_etb(ESFINGE_FOIL)

    def test_c3254_activada_baraja_dos_de_cementerios(self):
        self._probar_esfinge_activada(ESFINGE_FOIL)

    # ------------------------------------------------------- 3030 / 3174
    def _probar_pocion_momentos(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        carta = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertIn("cualquier_fase",
                      g._momentos_jugar_de(carta, def_de_onyria(num)))

    def _montar_pocion(self, num):
        g = partida_onyria(1)
        pocion = colocar_onyria(g, P0, num, Zone.MANO)
        barajable = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        caro = colocar_onyria(g, P0, 3001, Zone.LINEA_DEFENSA)  # coste 3
        rival_card = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _oro(g, P0, 1)
        _activo(g, P0, tp=TP.VIGILIA_LIBRE)
        return g, pocion, barajable, caro, rival_card

    def _probar_pocion_jugada(self, num):
        g, pocion, barajable, caro, _rival = self._montar_pocion(num)
        self.assertIn("cualquier_fase",
                      g._momentos_jugar_de(pocion, def_de_onyria(num)))
        jugar_onyria(g, pocion)
        responder_onyria(g, elegir=[barajable.uid])
        self.assertIs(pocion.zona, Zone.DESTIERRO)
        self.assertIs(barajable.zona, Zone.CASTILLO)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def _probar_pocion_observador(self, num, modo):
        g, pocion, _barajable, caro, rival_card = self._montar_pocion(num)
        jugar_onyria(g, pocion)
        responder_onyria(g, elegir=[_barajable.uid])
        cem = colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        castillo_antes = len(g.state.jugadores[P0].castillo)
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_onyria(g, rival_card)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].clave,
                         "pocion_del_mal_barajar_o_desterrar")
        self.assertEqual(g.elecciones[0].jugador, P0)
        self.assertEqual(g.elecciones[0].jugador_programa, P0)
        g.aplicar(Action.elegir_opcion(modo))
        g.aplicar(Action.elegir_cartas((cem.uid,)))
        if modo == "barajar":
            self.assertIs(cem.zona, Zone.CASTILLO)
        else:
            self.assertIs(cem.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo),
                         castillo_antes - 1)
        self.assertIs(caro.zona, Zone.LINEA_DEFENSA)

    def _probar_pocion_solo_el_turno(self, num):
        # La jugada propia no dispara «cada vez que tu OPONENTE juegue».
        g, pocion, _barajable, _caro, rival_card = self._montar_pocion(num)
        jugar_onyria(g, pocion)
        responder_onyria(g, elegir=[_barajable.uid])
        propia = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        jugar_onyria(g, propia)
        self.assertFalse(g.elecciones)
        # Y al terminar el turno el observador deja de estar vigente.
        g.state.turno += 1
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_onyria(g, rival_card)
        self.assertFalse(g.elecciones)

    def test_c3030_jugable_al_comienzo_de_cualquier_fase(self):
        self._probar_pocion_momentos(POCION)

    def test_c3030_baraja_coste_2_o_menos_y_se_destierra(self):
        self._probar_pocion_jugada(POCION)

    def test_c3030_observa_jugada_rival_barajar(self):
        self._probar_pocion_observador(POCION, "barajar")

    def test_c3030_observa_jugada_rival_desterrar(self):
        self._probar_pocion_observador(POCION, "desterrar")

    def test_c3030_observador_solo_durante_el_turno(self):
        self._probar_pocion_solo_el_turno(POCION)

    def test_c3174_jugable_al_comienzo_de_cualquier_fase(self):
        self._probar_pocion_momentos(3174)

    def test_c3174_baraja_coste_2_o_menos_y_se_destierra(self):
        self._probar_pocion_jugada(3174)

    def test_c3174_observa_jugada_rival_barajar(self):
        self._probar_pocion_observador(3174, "barajar")

    def test_c3174_observa_jugada_rival_desterrar(self):
        self._probar_pocion_observador(3174, "desterrar")

    def test_c3174_observador_solo_durante_el_turno(self):
        self._probar_pocion_solo_el_turno(3174)

    def _probar_viaje_anulada(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(2)
        colocar_onyria(g, P0, num, Zone.RESERVA_ORO)
        jac = colocar_onyria(g, P1, 3371, Zone.LINEA_DEFENSA)
        victima = colocar_onyria(g, P0, 3128, Zone.MANO)
        neutralizar_onyria(g, def_de_onyria(3128))
        relleno_onyria(g, P0, Zone.CASTILLO, 2)
        jugar_onyria(g, victima)
        ventana = g.elecciones[0]
        marco = g._marco_por_id(ventana.marco)
        accion = next(a for a in g.respuestas_legales(P1, marco)
                      if a.uid == jac.uid)
        g.aplicar(accion)
        responder_onyria(g, aceptar=True)
        self.assertIs(victima.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.DESTIERRO)), 1)

    def _probar_viaje_pago(self, num):
        g = partida_onyria(1)
        viaje = colocar_onyria(g, P0, num, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, 3005, Zone.MANO)  # coste 2
        neutralizar_onyria(g, def_de_onyria(3005))
        relleno_onyria(g, P0, Zone.CASTILLO, 2)
        for carta in list(g.state.jugadores[P0].zona(Zone.RESERVA_ORO)):
            if carta is not viaje:
                g.state.jugadores[P0].zona(Zone.RESERVA_ORO).remove(carta)
        mano = len(g.state.jugadores[P0].zona(Zone.MANO))
        jugar_onyria(g, aliado)
        responder_onyria(g)
        self.assertIs(viaje.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), mano)

    def test_c3038_carta_anulada_destierra_tope_y_la_sube(self):
        self._probar_viaje_anulada(VIAJE)

    def test_c3038_pago_oro_coste_2_roba(self):
        self._probar_viaje_pago(VIAJE)

    def test_c3077_carta_anulada_destierra_tope_y_la_sube(self):
        self._probar_viaje_anulada(VIAJE_2)

    def test_c3077_pago_oro_coste_2_roba(self):
        self._probar_viaje_pago(VIAJE_2)

    def test_c3057_furia_muestra_aliado_y_bota_por_fuerza(self):
        e = entrada_de_onyria(SANDOKAN)
        self.assertTrue(e["completo_carta"])
        g = partida_onyria(1)
        sando = colocar_onyria(g, P0, SANDOKAN, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO_2, Zone.MANO)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        _activo(g, P0)
        self.assertTrue(C.keywords_con_auras(g, sando) & KW_FURIA)
        acc = activaciones_onyria(g, sando, P0)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        e_mostrar = g.elecciones[0]
        self.assertEqual(e_mostrar.parametro, "seleccion")
        g.aplicar(Action.elegir_cartas((aliado.uid,)))
        responder_onyria(g)
        fuerza = g.fuerza_efectiva(aliado)
        self.assertEqual(len(g.state.jugadores[P1].castillo), 5 - fuerza)
        self.assertEqual(activaciones_onyria(g, sando, P0), [])

    def test_c3057_ataque_silencia_cementerios_hasta_proximo_turno(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, SANDOKAN, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P0, ALIADO_1, Zone.LINEA_DEFENSA)
        en_cem = colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        _activo(g, P0, tp=TP.DECLARAR_ATAQUE)
        self.assertFalse(C.silenciada(g, en_cem))
        g._declarar_ataque([atacante.uid])
        self.assertTrue(C.silenciada(g, en_cem))
        nueva = colocar_onyria(g, P0, ALIADO, Zone.MANO)
        g.state.mover(nueva, Zone.CEMENTERIO, razon="prueba")
        self.assertTrue(C.silenciada(g, nueva))
        regla = g.state.cementerio_sin_habilidad
        g.state.turno = regla["hasta_turno"]
        self.assertFalse(C.silenciada(g, en_cem))

    def test_c3057_no_dispara_con_el_ataque_rival(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, SANDOKAN, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P1, ALIADO_1, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO_1))
        _activo(g, P1, tp=TP.DECLARAR_ATAQUE)
        g._declarar_ataque([atacante.uid])
        self.assertIsNone(g.state.cementerio_sin_habilidad)

    # ------------------------------------------------------- 3095 / 3194
    def _probar_conejo_momentos(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["momentos_jugar"], ["cualquier_fase"])
        g = partida_onyria(1)
        conejo = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertIn("cualquier_fase", g._momentos_jugar_de(
            conejo, def_de_onyria(num)))

    def _probar_conejo_etb(self, num):
        g = partida_onyria(1)
        conejo = colocar_onyria(g, P0, num, Zone.MANO)
        c1 = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        jugar_onyria(g, conejo)
        responder_onyria(g)
        self.assertIs(conejo.zona, Zone.LINEA_DEFENSA)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(c1.zona, Zone.CASTILLO)

    def _probar_conejo_ataque(self, num):
        g = partida_onyria(1)
        conejo = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        c1 = colocar_onyria(g, P0, ALIADO_1, Zone.CASTILLO)
        c2 = colocar_onyria(g, P0, ALIADO_2, Zone.CASTILLO)
        _activo(g, P0, tp=TP.DECLARAR_ATAQUE)
        g._declarar_ataque([conejo.uid])
        responder_onyria(g)
        self.assertIs(c2.zona, Zone.MANO)
        self.assertIs(c1.zona, Zone.CASTILLO)

    def _probar_conejo_control_oponente(self, num):
        g = partida_onyria(1)
        conejo = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        descarte = colocar_onyria(g, P1, ALIADO, Zone.MANO)
        _activo(g, P1)
        acc = activaciones_onyria(g, conejo, P1)
        self.assertTrue(acc)
        g.aplicar(Action.habilidad(
            conejo.uid, 0, seleccion=(descarte.uid,)))
        responder_onyria(g)
        self.assertEqual(conejo.controller, P1)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertFalse(activaciones_onyria(g, conejo, P1))
        self.assertFalse(activaciones_onyria(g, conejo, P0))

    # ------------------------------------------------------- 3086 / 3185
    def _probar_trelawney_coste(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        base = def_de_onyria(num).coste_oro
        g = partida_onyria(1)
        tre = colocar_onyria(g, P0, num, Zone.MANO)
        self.assertEqual(g.coste_efectivo(tre, jugador=P0), base)
        colocar_onyria(g, P0, 3114, Zone.LINEA_APOYO)  # Arma controlada
        self.assertEqual(g.coste_efectivo(tre, jugador=P0), max(0, base - 2))
        # Rama historica: Arma jugada en el turno propio anterior.
        g2 = partida_onyria(1)
        tre2 = colocar_onyria(g2, P0, num, Zone.MANO)
        g2.state.turno_de = g2.state.activo = P0
        g2.state.inactivo = P1
        g2.primer_turno = False
        g2.state.turno = 3
        g2.state.registrar_historial(P0, "jugada", tipo_carta="arma")
        g2.state.turno = 5
        self.assertEqual(g2.coste_efectivo(tre2, jugador=P0), max(0, base - 2))

    def _probar_trelawney_coste_mostrando(self, num):
        g = partida_onyria(1)
        tre = colocar_onyria(g, P0, num, Zone.MANO)
        arma = colocar_onyria(g, P0, 3114, Zone.MANO)
        _oro(g, P0, 1)
        _activo(g, P0)
        g.aplicar(Action.jugar(tre.uid))
        self.assertTrue(g.elecciones)
        g.aplicar(Action.elegir_cartas((arma.uid,)))
        responder_onyria(g)
        self.assertIs(tre.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            len(g.state.jugadores[P0].zona(Zone.ORO_PAGADO)), 1)

    def _probar_trelawney_no_anulado(self, num):
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, 3114, Zone.LINEA_APOYO)
        jac = colocar_onyria(g, P1, 3371, Zone.LINEA_DEFENSA)
        a1 = colocar_onyria(g, P0, ALIADO_1, Zone.MANO)
        a2 = colocar_onyria(g, P0, GUERRERO, Zone.MANO)
        _activo(g, P0)
        jugar_onyria(g, a1)                  # primer Aliado: protegido
        self.assertIs(a1.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)
        g.state.tp = TP.VIGILIA_LIBRE
        jugar_onyria(g, a2)                  # segundo Aliado: anulable
        self.assertTrue(g.elecciones)
        marco = g._marco_por_id(g.elecciones[0].marco)
        self.assertTrue(any(a.uid == jac.uid
                            for a in g.respuestas_legales(P1, marco)))

    def _probar_trelawney_no_cancelado(self, num):
        # Primer Aliado: sus habilidades no se pueden cancelar.
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        colocar_onyria(g, P0, 3114, Zone.LINEA_APOYO)
        dod = colocar_onyria(g, P0, 3269, Zone.MANO)
        colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        anf = colocar_onyria(g, P1, 3322, Zone.MANO)
        _activo(g, P0)
        _oro(g, P1, 1)
        jugar_onyria(g, dod)
        responder_onyria(g)
        acc = activaciones_onyria(g, dod, 0)
        g.aplicar(acc[0])
        self.assertFalse(g.elecciones)

        # Segundo Aliado: sus habilidades si se pueden cancelar.
        g2 = partida_onyria(1)
        colocar_onyria(g2, P0, num, Zone.LINEA_DEFENSA)
        colocar_onyria(g2, P0, 3114, Zone.LINEA_APOYO)
        dummy = colocar_onyria(g2, P0, ALIADO_1, Zone.MANO)
        dod2 = colocar_onyria(g2, P0, 3269, Zone.MANO)
        colocar_onyria(g2, P1, ALIADO, Zone.LINEA_DEFENSA)
        anf2 = colocar_onyria(g2, P1, 3322, Zone.MANO)
        _activo(g2, P0)
        _oro(g2, P1, 1)
        jugar_onyria(g2, dummy)
        responder_onyria(g2)
        g2.state.tp = TP.VIGILIA_LIBRE
        jugar_onyria(g2, dod2)
        responder_onyria(g2)
        acc2 = activaciones_onyria(g2, dod2, 0)
        g2.aplicar(acc2[0])
        self.assertTrue(g2.elecciones)
        marco = g2._marco_por_id(g2.elecciones[0].marco)
        self.assertTrue(any(a.uid == anf2.uid
                            for a in g2.respuestas_legales(P1, marco)))

    def test_c3086_reduce_coste_por_arma_o_historial(self):
        self._probar_trelawney_coste(TRELAWNEY)

    def test_c3086_reduce_coste_mostrando_arma(self):
        self._probar_trelawney_coste_mostrando(TRELAWNEY)

    def test_c3086_primer_aliado_no_anulable(self):
        self._probar_trelawney_no_anulado(TRELAWNEY)

    def test_c3086_primer_aliado_habilidades_no_canceladas(self):
        self._probar_trelawney_no_cancelado(TRELAWNEY)

    def test_c3185_reduce_coste_por_arma_o_historial(self):
        self._probar_trelawney_coste(TRELAWNEY_FOIL)

    def test_c3185_reduce_coste_mostrando_arma(self):
        self._probar_trelawney_coste_mostrando(TRELAWNEY_FOIL)

    def test_c3185_primer_aliado_no_anulable(self):
        self._probar_trelawney_no_anulado(TRELAWNEY_FOIL)

    def test_c3185_primer_aliado_habilidades_no_canceladas(self):
        self._probar_trelawney_no_cancelado(TRELAWNEY_FOIL)

    def test_c3095_jugable_al_comienzo_de_cualquier_fase(self):
        self._probar_conejo_momentos(CONEJO)

    def test_c3095_etb_busca_carta_de_coste_2_o_mas(self):
        self._probar_conejo_etb(CONEJO)

    def test_c3095_ataque_busca_carta_de_coste_2_o_mas(self):
        self._probar_conejo_ataque(CONEJO)

    def test_c3095_oponente_descarta_y_gana_control(self):
        self._probar_conejo_control_oponente(CONEJO)

    def test_c3194_jugable_al_comienzo_de_cualquier_fase(self):
        self._probar_conejo_momentos(CONEJO_FOIL)

    def test_c3194_etb_busca_carta_de_coste_2_o_mas(self):
        self._probar_conejo_etb(CONEJO_FOIL)

    def test_c3194_ataque_busca_carta_de_coste_2_o_mas(self):
        self._probar_conejo_ataque(CONEJO_FOIL)

    def test_c3194_oponente_descarta_y_gana_control(self):
        self._probar_conejo_control_oponente(CONEJO_FOIL)

    # ------------------------------------------------------------ 3109 / 3208
    def _montar_semilla(self, num):
        g = partida_onyria(1)
        semilla = colocar_onyria(g, P0, num, Zone.MANO)
        orden = ([ALIADO, ALIADO, 3306]
                 + [3306, ALIADO, ALIADO, 3306, ALIADO] * 3
                 + [ALIADO])
        cartas = [colocar_onyria(g, P1, n, Zone.CASTILLO) for n in orden]
        castillo = g.state.jugadores[P1].castillo
        for c in reversed(cartas):
            castillo.remove(c)
            castillo.appendleft(c)
        neutralizar_onyria(g, def_de_onyria(3306))
        return g, semilla

    def _probar_semilla(self, num, pagar):
        g, semilla = self._montar_semilla(num)
        _oro(g, P0, 2)
        _activo(g, P0)
        jugar_onyria(g, semilla)
        e = g.elecciones[0]
        self.assertEqual(e.clave, f"pagar_hasta:{P0}")
        g.aplicar(Action.elegir_cartas(
            (e.candidatos[0],) if pagar else ()))
        responder_onyria(g)
        self.assertIs(semilla.zona, Zone.DESTIERRO)
        return g

    def test_c3109_muestra_hasta_oro_y_paga_para_repetir(self):
        e = entrada_de_onyria(SEMILLA)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(e["destino_final"], "destierro")
        g = self._probar_semilla(SEMILLA, pagar=True)
        self.assertGreater(
            len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c3109_sin_pagar_no_repite(self):
        g = self._probar_semilla(SEMILLA, pagar=False)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)

    def test_c3208_muestra_hasta_oro_y_paga_para_repetir(self):
        self._probar_semilla(SEMILLA_FOIL, pagar=True)

    def test_c3208_sin_pagar_no_repite(self):
        g = self._probar_semilla(SEMILLA_FOIL, pagar=False)
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CEMENTERIO)), 3)


if __name__ == "__main__":
    unittest.main()
