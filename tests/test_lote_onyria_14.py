"""Lote 14 de Onyria (F2): nivel medio.

* 3007 Alicia.
* 3045 Otto Lidenbrock.
* 3047 Noth-Yidik.
* 3127 Come Tiempo.
* 3131 Nyctelios.
* 3132 Angel Eistibus.
* 3135 Oruga Feerica.
* 3141 Randolph Carter.
* 3226 / 3230 / 3231 / 3240 / 3234 variantes Foil de Come Tiempo,
  Nyctelios, Ángel Eistibus, Randolph Carter y Oruga Feérica.

Las variantes repiten literalmente el texto del representante y replican su
programa; cada clausula se prueba sobre la variante con su propio test_cNNNN_*.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, activar_onyria, colocar_onyria, def_de_onyria,
    entrada_de_onyria, jugar_onyria, neutralizar_onyria, partida_onyria,
    responder_onyria,
)

P0, P1 = 0, 1
ALICIA = 3007
OTTO = 3045
NOTH = 3047
COME_TIEMPO = 3127
NYCTELIOS = 3131
EISTIBUS = 3132
ORUGA = 3135
RANDOLPH = 3141
COME_TIEMPO_FOIL = 3226
NYCTELIOS_FOIL = 3230
EISTIBUS_FOIL = 3231
RANDOLPH_FOIL = 3240
ALIADO = 3052          # Nodens, 2/2 sin programa
ALIADO_BARATO = 3128   # Tormenta Feroz, coste 1
ALIADO_CARO = 3129     # Gente Reptil, coste 3
ARMA = 3012            # Estaca, Arma de coste 1
TOTEM = 3155           # Esfinge Antartica, Totem
TOTEM_2 = 3074         # Paris, Totem


def _activo(g, jugador=0, tp=TP.VIGILIA_LIBRE):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = tp
    g.primer_turno = False


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


class LoteOnyria14(unittest.TestCase):
    # ------------------------------------------------------------ 3007
    def test_c3007_no_afectada_por_talismanes(self):
        e = entrada_de_onyria(ALICIA)
        self.assertTrue(e["completo_carta"])
        r = e["restricciones"][0]
        self.assertEqual(r["prohibe"], "ser_afectado")
        self.assertEqual(r["fuentes_bloqueadas"], "talisman")

    def test_c3007_aliado_gana_tres_y_roba_dos(self):
        g = partida_onyria(1)
        alicia = colocar_onyria(g, P0, ALICIA, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        base = g.fuerza_efectiva(aliado)
        _activo(g)
        activar_onyria(g, alicia, 0, aliado.uid)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 3)
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)
        self.assertFalse(activaciones_onyria(g, alicia, P0))

    def _probar_alicia_tasa_habilidad(self, num):
        g = partida_onyria(2)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        card = colocar_onyria(g, P1, 3018, Zone.LINEA_DEFENSA)
        g.state.turno = 1
        self.assertEqual(g.coste_tasa_habilidad(card, P1), 0)
        g._activaciones_jugador_turno[(1, P1)] = 3
        self.assertEqual(g.coste_tasa_habilidad(card, P1), 1)

    def _probar_alicia_tasa_oro(self, num):
        g = partida_onyria(2)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        g.primer_turno = False
        g.state.tp = TP.PONER_ORO
        g.state.registrar_historial(P1, "entrada", tipo_carta="oro")
        self.assertEqual(C.tasas_poner_oro(g, P1), 1)
        oro = colocar_onyria(g, P1, 3014, Zone.MANO)
        with self.assertRaises(GameError):
            g._poner_oro(P1, oro.uid)
        g.state.oro_de_prueba(P1)
        g.state.jugadores[P1].oro_puesto_este_turno = False
        g.state.jugadores[P1].ha_hecho_accion_en_vigilia = False
        g._poner_oro(P1, oro.uid)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(len(g.state.jugadores[P1].oro_pagado), 1)

    def test_c3007_oponente_paga_oro_extra_por_habilidades(self):
        self._probar_alicia_tasa_habilidad(ALICIA)

    def test_c3007_oponente_paga_oro_extra_por_poner_oro(self):
        self._probar_alicia_tasa_oro(ALICIA)

    # ------------------------------------------------------------ 3045
    def test_c3045_muestra_arma_y_convierte_carta_en_juego(self):
        g = partida_onyria(1)
        otto = colocar_onyria(g, P0, OTTO, Zone.LINEA_DEFENSA)
        arma = colocar_onyria(g, P0, ARMA, Zone.CEMENTERIO)
        objetivo = colocar_onyria(g, P1, ALIADO_BARATO, Zone.LINEA_DEFENSA)
        _activo(g)
        g.aplicar(Action.habilidad(otto.uid, objetivo=0,
                                   seleccion=[arma.uid]))
        responder_onyria(g, opcion="en_juego", elegir=[objetivo.uid])
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(objetivo.controller, P0)
        self.assertIs(g.state.tipo_efectivo(objetivo), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(objetivo), 2)
        self.assertTrue(C.silenciada(g, objetivo))
        self.assertIs(arma.zona, Zone.CEMENTERIO)

    def test_c3045_sin_arma_no_se_ofrece(self):
        g = partida_onyria(1)
        otto = colocar_onyria(g, P0, OTTO, Zone.LINEA_DEFENSA)
        _activo(g)
        self.assertEqual(activaciones_onyria(g, otto, P0), [])

    def test_c3045_aliados_sin_limite_de_armas(self):
        e = entrada_de_onyria(OTTO)
        efecto = e["continuas"][0]["efectos"][0]
        self.assertEqual(efecto["tipo"], "capacidad_armas")
        self.assertEqual(efecto["n"], "ilimitada")

    def test_c3045_no_puede_ser_cancelada(self):
        e = entrada_de_onyria(OTTO)
        self.assertIn("cancelar", e["activadas"][0]["inmunidades"])

    # ------------------------------------------------------------ 3047
    def test_c3047_etb_roba_tres(self):
        g = partida_onyria(1)
        noth = colocar_onyria(g, P0, NOTH, Zone.MANO)
        for _ in range(6):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        jugar_onyria(g, noth)
        self.assertEqual(len(g.state.jugadores[P0].mano), 3)

    def test_c3047_aliados_mas2_e_imbloqueable(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, NOTH, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(aliado), 4)
        self.assertTrue(C.keywords_con_auras(g, aliado) & KW_IMBLOQUEABLE)

    def test_c3047_fase_final_destierra_cinco_de_cementerios(self):
        g = partida_onyria(1)
        colocar_onyria(g, P0, NOTH, Zone.LINEA_DEFENSA)
        propios = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                   for _ in range(3)]
        ajenos = [colocar_onyria(g, P1, ALIADO, Zone.CEMENTERIO)
                  for _ in range(3)]
        _activo(g, tp=TP.FASE_FINAL_LIBRE)
        g._disparar_ventana("fase_final")
        responder_onyria(g, elegir=[c.uid for c in propios + ajenos])
        self.assertEqual(
            len(g.state.jugadores[P0].zona(Zone.DESTIERRO)) +
            len(g.state.jugadores[P1].zona(Zone.DESTIERRO)), 5)

    # ------------------------------------------------------------ 3127 / 3226
    def _probar_come_tiempo_coste(self, num):
        g = partida_onyria(1)
        come = colocar_onyria(g, P0, num, Zone.MANO)
        base = def_de_onyria(num).coste_oro
        self.assertEqual(g.coste_efectivo(come, jugador=P0), base)
        _oro(g, P0, 3)
        self.assertEqual(g.coste_efectivo(come, jugador=P0), base - 3)
        _oro(g, P0, 8)
        self.assertEqual(g.coste_efectivo(come, jugador=P0), 2)

    def _probar_come_tiempo_salida(self, num):
        g = partida_onyria(1)
        come = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        for _ in range(4):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        _activo(g)
        g.desterrar_varias([come])
        self.assertEqual(len(g.state.jugadores[P0].mano), 2)

    def test_c3127_reduce_por_oro_controlado_minimo_dos(self):
        self._probar_come_tiempo_coste(COME_TIEMPO)

    def test_c3127_al_salir_roba_dos(self):
        self._probar_come_tiempo_salida(COME_TIEMPO)

    def test_c3226_reduce_por_oro_controlado_minimo_dos(self):
        self._probar_come_tiempo_coste(COME_TIEMPO_FOIL)

    def test_c3226_al_salir_roba_dos(self):
        self._probar_come_tiempo_salida(COME_TIEMPO_FOIL)

    # ------------------------------------------------------------ 3131 / 3230
    def _probar_nyctelios_etb(self, num):
        g = partida_onyria(1)
        nyctelios = colocar_onyria(g, P0, num, Zone.MANO)
        caro = colocar_onyria(g, P0, ALIADO_CARO, Zone.CASTILLO)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO_BARATO, Zone.CASTILLO)
        jugar_onyria(g, nyctelios)
        responder_onyria(g, elegir=[caro.uid])
        self.assertIs(caro.zona, Zone.MANO)

    def _probar_nyctelios_bloqueo(self, num):
        g = partida_onyria(1)
        colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        atacante = colocar_onyria(g, P1, ALIADO, Zone.LINEA_ATAQUE)
        base = g.fuerza_efectiva(aliado)
        self.assertEqual(base, 2)
        g.bloqueos = {aliado.uid: atacante.uid}
        self.assertEqual(g.fuerza_efectiva(aliado), base + 1)

    def test_c3131_etb_busca_carta_de_coste_tres_o_mas(self):
        self._probar_nyctelios_etb(NYCTELIOS)

    def test_c3131_bloqueadores_ganan_uno(self):
        self._probar_nyctelios_bloqueo(NYCTELIOS)

    def test_c3230_etb_busca_carta_de_coste_tres_o_mas(self):
        self._probar_nyctelios_etb(NYCTELIOS_FOIL)

    def test_c3230_bloqueadores_ganan_uno(self):
        self._probar_nyctelios_bloqueo(NYCTELIOS_FOIL)

    # ------------------------------------------------------------ 3132 / 3231
    def _probar_eistibus_coste(self, num):
        g = partida_onyria(1)
        angel = colocar_onyria(g, P0, num, Zone.MANO)
        base = def_de_onyria(num).coste_oro
        self.assertEqual(g.coste_efectivo(angel, jugador=P0), base)
        colocar_onyria(g, P0, TOTEM, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(angel, jugador=P0), base - 1)
        colocar_onyria(g, P0, TOTEM_2, Zone.LINEA_APOYO)
        self.assertEqual(g.coste_efectivo(angel, jugador=P0), base - 2)

    def _probar_eistibus_activada(self, num):
        g = partida_onyria(1)
        angel = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        otra = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        propias = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                   for _ in range(3)]
        _activo(g)
        activar_onyria(g, angel, 0, otra.uid,
                       *[c.uid for c in propias[:2]])
        self.assertEqual(len(g.state.jugadores[P1].zona(Zone.CASTILLO)), 3)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 2)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)

    def test_c3231_identidad_nominal_igual_a_impresion_3132(self):
        a,b=def_de_onyria(EISTIBUS),def_de_onyria(EISTIBUS_FOIL)
        self.assertEqual((a.id,a.numero,b.id,b.numero),(50132,"3132",50231,"3231"))
        self.assertEqual((a.nombre,b.nombre),("Ángel Eistibus","Ángel Eistibus"))
        self.assertEqual(entrada_de_onyria(EISTIBUS_FOIL)["nombre"],a.nombre)

    def test_c3132_reduce_por_totem_minimo_uno(self):
        self._probar_eistibus_coste(EISTIBUS)

    def test_c3132_bota_por_coste_y_baraja_del_cementerio(self):
        self._probar_eistibus_activada(EISTIBUS)

    def test_c3231_reduce_por_totem_minimo_uno(self):
        self._probar_eistibus_coste(EISTIBUS_FOIL)

    def test_c3231_bota_por_coste_y_baraja_del_cementerio(self):
        self._probar_eistibus_activada(EISTIBUS_FOIL)

    # ------------------------------------------------------------ 3135 / 3234
    def _probar_oruga_control(self, num):
        e = entrada_de_onyria(num)
        self.assertTrue(e["completo_carta"])
        self.assertEqual(
            [p["evento"] for p in e["programa"]],
            ["jugada", "control_ganado"])
        g = partida_onyria(1)
        oruga = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        propio = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        neutralizar_onyria(g, def_de_onyria(ALIADO))
        p1 = g.state.jugadores[P1]
        p1.castillo.clear()
        g.state.jugadores[P0].castillo.clear()
        colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        for _ in range(5):
            colocar_onyria(g, P1, ALIADO, Zone.CASTILLO)
        mano_antes = len(g.state.jugadores[P0].zona(Zone.MANO))
        _activo(g, P0)
        g._ganar_control(propio, P1)
        responder_onyria(g, opcion="robar")
        self.assertEqual(propio.controller, P1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)),
                         mano_antes + 1)

    def _probar_oruga_indestructible(self, num):
        g = partida_onyria(1)
        oruga = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, oruga) & KW_INDESTRUCTIBLE)

    def test_c3135_control_rival_dispara_recompensa(self):
        self._probar_oruga_control(ORUGA)

    def test_c3135_indestructible_y_dos_disparadores(self):
        self._probar_oruga_indestructible(ORUGA)

    def test_c3234_control_rival_dispara_recompensa(self):
        self._probar_oruga_control(3234)

    def test_c3234_indestructible_y_dos_disparadores(self):
        self._probar_oruga_indestructible(3234)

    # ------------------------------------------------------------ 3141 / 3240
    def _probar_randolph_furia(self, num):
        g = partida_onyria(1)
        randolph = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        self.assertTrue(C.keywords_con_auras(g, randolph) & KW_FURIA)

    def _probar_randolph_anulable_y_dano(self, num):
        g = partida_onyria(1)
        randolph = colocar_onyria(g, P0, num, Zone.LINEA_DEFENSA)
        e = entrada_de_onyria(num)
        self.assertIn("anular", e["inmunidades"])
        base = g.fuerza_efectiva(randolph)
        self.assertEqual(g.dano_de_combate(randolph, base, bloqueado=False),
                         2 * base)

    def _probar_randolph_etb(self, num):
        g = partida_onyria(1)
        randolph = colocar_onyria(g, P0, num, Zone.MANO)
        jugar_onyria(g, randolph)
        self.assertTrue(any(
            m.get("ambito") == "rival" and m.get("aplica") == "ambos"
            and m.get("n") == 1
            for m in g.state.costes_adicionales_temporales))
        carta_rival = colocar_onyria(g, P1, ALIADO_BARATO, Zone.MANO)
        self.assertEqual(g.coste_adicional_total(carta_rival, P1), 1)
        self.assertEqual(
            g._coste_adicional_temporal(carta_rival, P1, "habilidades"), 1)

    def test_c3141_furia_impresa(self):
        self._probar_randolph_furia(RANDOLPH)

    def test_c3141_no_puede_ser_anulado_y_doble_dano(self):
        self._probar_randolph_anulable_y_dano(RANDOLPH)

    def test_c3141_etb_recarga_al_oponente_por_el_turno(self):
        self._probar_randolph_etb(RANDOLPH)

    def test_c3240_furia_impresa(self):
        self._probar_randolph_furia(RANDOLPH_FOIL)

    def test_c3240_no_puede_ser_anulado_y_doble_dano(self):
        self._probar_randolph_anulable_y_dano(RANDOLPH_FOIL)

    def test_c3240_etb_recarga_al_oponente_por_el_turno(self):
        self._probar_randolph_etb(RANDOLPH_FOIL)


if __name__ == "__main__":
    unittest.main()
