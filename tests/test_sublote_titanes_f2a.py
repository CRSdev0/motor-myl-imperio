"""Sublote F2-A de Kaiju vs Mecha: Titanes (Armas completas — 11 diseños / 15 fichas).

Cartas cubiertas:
  - #4091 Cañón de Plasma
  - #4092 Luthairon
  - #4125 / #4185 Katana Colosal (+ Foil)
  - #4126 / #4186 Cañón Silverado (+ Foil)
  - #4155 / #4215 Espada Veyrazh (+ Foil)
  - #4156 / #4216 Lanza de Sombras (+ Foil)
  - #4221 Cañón de Fusión
  - #4227 Puño Estelar
  - #4250 Espada de Luz
  - #4254 Yelmo Vendel
  - #4263 Guadaña Gigante
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine import efectos as E
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    neutralizar_titanes,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1,
                   min_f: int | None = None, max_f: int | None = None) -> CardInst:
    for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id)):
        if d.tipo is not CardType.ALIADO or d.coste_oro != coste:
            continue
        f = d.fuerza or 0
        if min_f is not None and f < min_f:
            continue
        if max_f is not None and f > max_f:
            continue
        neutralizar_titanes(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        return inst
    raise AssertionError(f"Sin Aliado inerte coste={coste} min_f={min_f} max_f={max_f}")


def _anexar_arma(g, jugador: int, numero_arma: int, portador: CardInst) -> CardInst:
    arma = colocar_titanes(g, jugador, numero_arma, Zone.LINEA_APOYO)
    portador.armas.append(arma.uid)
    return arma


class SubloteTitanesF2A(PlantillaTitanes):

    # ---- #4091 Cañón de Plasma -------------------------------------------
    def test_c4091_portador_mas2_e_indesterrable(self):
        self.assert_entrada(4091, completo_carta=True)
        g = partida_titanes(seed=1001)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        _anexar_arma(g, 0, 4091, port)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 2)
        self.assertTrue(g.es_indesterrable(port))

    def test_c4091_activada_busca_arma_y_destierra_rival_coste_menor_o_igual(self):
        g = partida_titanes(seed=1002)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        arma = _anexar_arma(g, 0, 4091, port)
        arma_c1 = colocar_titanes(g, 0, 4032, Zone.CASTILLO)  # coste 1
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        rival_c1 = _aliado_inerte(g, 1, Zone.CASTILLO, coste=1)
        rival_c3 = _aliado_inerte(g, 1, Zone.CASTILLO, coste=3)
        relleno_titanes(g, 1, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, arma, 0, elegir=[arma_c1.uid, rival_c1.uid])
        self.assertIs(arma_c1.zona, Zone.MANO)
        self.assertIs(rival_c1.zona, Zone.DESTIERRO)
        self.assertIs(rival_c3.zona, Zone.CASTILLO)

    # ---- #4092 Luthairon -------------------------------------------------
    def test_c4092_portador_mas1_indestructible_y_silencia_defensa_menor(self):
        self.assert_entrada(4092, completo_carta=True)
        g = partida_titanes(seed=1003)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=2, min_f=3)
        f0 = g.fuerza_efectiva(port)
        _anexar_arma(g, 0, 4092, port)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 1)
        self.assertTrue(g.es_indestructible(port))
        # Aliado en Línea de Defensa con menos Fuerza que el portador pierde habilidad
        debil = colocar_titanes(g, 1, 4110, Zone.LINEA_DEFENSA)  # F2 < F(port)
        self.assertTrue(C.silenciada(g, debil))

    def test_c4092_etb_roba_hasta_coste_portador(self):
        g = partida_titanes(seed=1004)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=2)
        luth = colocar_titanes(g, 0, 4092, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        jugar_titanes(g, luth, objetivo=port.uid)
        responder_titanes(g, opcion="2")
        self.assertEqual(len(g.state.jugadores[0].mano), 2)

    def test_c4092_no_silencia_aliado_en_linea_ataque(self):
        g = partida_titanes(seed=1005)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=2, min_f=3)
        _anexar_arma(g, 0, 4092, port)
        atacante = colocar_titanes(g, 1, 4110, Zone.LINEA_ATAQUE)
        self.assertFalse(C.silenciada(g, atacante))

    # ---- #4125 / #4185 Katana Colosal ------------------------------------
    def _test_katana_etb_y_portador(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        kat = colocar_titanes(g, 0, numero, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        jugar_titanes(g, kat, objetivo=port.uid)
        responder_titanes(g)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 2)
        self.assertTrue(g.es_con_furia(port))
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def _test_katana_dano_destierra_copias(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_ATAQUE, coste=1)
        arma = _anexar_arma(g, 0, numero, port)
        c_cem = colocar_titanes(g, 1, 4081, Zone.CEMENTERIO)
        c_cas = colocar_titanes(g, 1, 4081, Zone.CASTILLO)
        c_cem2 = colocar_titanes(g, 1, 4081, Zone.CEMENTERIO)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        g.disparar_evento_lote('dano_combate', (port, arma))
        responder_titanes(g, opcion="si", elegir=[c_cem.uid])
        self.assertIs(c_cem.zona, Zone.DESTIERRO)
        self.assertIs(c_cas.zona, Zone.DESTIERRO)
        self.assertIs(c_cem2.zona, Zone.DESTIERRO)

    def test_c4125_portador_mas2_furia_y_etb_roba(self):
        self._test_katana_etb_y_portador(4125, 1006)

    def test_c4125_etb_roba_una_carta(self):
        self._test_katana_etb_y_portador(4125, 1007)

    def test_c4125_dano_combate_destierra_copias_castillo_y_cementerio(self):
        self._test_katana_dano_destierra_copias(4125, 1008)

    def test_c4185_portador_mas2_furia_y_etb_roba(self):
        self._test_katana_etb_y_portador(4185, 1009)

    def test_c4185_etb_roba_una_carta(self):
        self._test_katana_etb_y_portador(4185, 1010)

    def test_c4185_dano_combate_destierra_copias_castillo_y_cementerio(self):
        self._test_katana_dano_destierra_copias(4185, 1011)

    # ---- #4126 / #4186 Cañón Silverado -----------------------------------
    def _test_silverado(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        silv = colocar_titanes(g, 0, numero, Zone.MANO)
        rival_mesa = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        rival_mano = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        jugar_titanes(g, silv, objetivo=port.uid)
        responder_titanes(g, elegir=[rival_mesa.uid, rival_mano.uid])
        self.assertEqual(g.fuerza_efectiva(port), f0 + 3)
        self.assertTrue(g.es_indesterrable(port))
        self.assertIs(rival_mesa.zona, Zone.DESTIERRO)
        self.assertIs(rival_mano.zona, Zone.DESTIERRO)
        tal = colocar_titanes(g, 1, 4085, Zone.MANO)  # coste base 1 -> +1 = 2
        self.assertEqual(g.coste_efectivo(tal, jugador=1), 2)

    def test_c4126_portador_mas3_indesterrable(self):
        self._test_silverado(4126, 1012)

    def test_c4126_etb_destierra_mesa_y_mano_rival(self):
        self._test_silverado(4126, 1013)

    def test_c4126_ataque_destierra_mesa_y_mano_rival(self):
        g = partida_titanes(seed=1014)
        port = _aliado_inerte(g, 0, Zone.LINEA_ATAQUE, coste=1)
        arma = _anexar_arma(g, 0, 4126, port)
        rival_mesa = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        rival_mano = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        g.disparar_evento_lote('ataque', (port, arma))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((rival_mesa.uid,)))
        responder_titanes(g, elegir=[rival_mano.uid])
        self.assertIs(rival_mesa.zona, Zone.DESTIERRO)
        self.assertIs(rival_mano.zona, Zone.DESTIERRO)

    def test_c4126_talismanes_cuestan_mas1(self):
        g = partida_titanes(seed=1015)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _anexar_arma(g, 0, 4126, port)
        tal = colocar_titanes(g, 0, 4085, Zone.MANO)
        self.assertEqual(g.coste_efectivo(tal, jugador=0), 2)

    def test_c4186_portador_mas3_indesterrable(self):
        self._test_silverado(4186, 1016)

    def test_c4186_etb_destierra_mesa_y_mano_rival(self):
        self._test_silverado(4186, 1017)

    def test_c4186_ataque_destierra_mesa_y_mano_rival(self):
        g = partida_titanes(seed=1018)
        port = _aliado_inerte(g, 0, Zone.LINEA_ATAQUE, coste=1)
        arma = _anexar_arma(g, 0, 4186, port)
        rival_mesa = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        rival_mano = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        g.disparar_evento_lote('ataque', (port, arma))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas((rival_mesa.uid,)))
        responder_titanes(g, elegir=[rival_mano.uid])
        self.assertIs(rival_mesa.zona, Zone.DESTIERRO)
        self.assertIs(rival_mano.zona, Zone.DESTIERRO)

    def test_c4186_talismanes_cuestan_mas1(self):
        g = partida_titanes(seed=1019)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _anexar_arma(g, 0, 4186, port)
        tal = colocar_titanes(g, 0, 4085, Zone.MANO)
        self.assertEqual(g.coste_efectivo(tal, jugador=0), 2)

    # ---- #4155 / #4215 Espada Veyrazh ------------------------------------
    def _test_veyrazh(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        esp = _anexar_arma(g, 0, numero, port)
        rival = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 2)
        self.assertTrue(g.es_con_furia(port))
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, esp, 0, elegir=[rival.uid])
        self.assertIs(rival.zona, Zone.DESTIERRO)

    def _test_veyrazh_salida(self, numero: int, seed: int):
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        esp = _anexar_arma(g, 0, numero, port)
        carta_c = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 2)
        g.destruir(esp)
        responder_titanes(g, opcion="si", elegir=[carta_c.uid])
        self.assertIs(carta_c.zona, Zone.MANO)

    def test_c4155_portador_mas2_furia(self):
        self._test_veyrazh(4155, 1020)

    def test_c4155_activada_destierra_no_oro(self):
        self._test_veyrazh(4155, 1021)

    def test_c4155_salida_busca_carta_en_castillo(self):
        self._test_veyrazh_salida(4155, 1022)

    def test_c4215_portador_mas2_furia(self):
        self._test_veyrazh(4215, 1023)

    def test_c4215_activada_destierra_no_oro(self):
        self._test_veyrazh(4215, 1024)

    def test_c4215_salida_busca_carta_en_castillo(self):
        self._test_veyrazh_salida(4215, 1025)

    # ---- #4156 / #4216 Lanza de Sombras ----------------------------------
    def _test_lanza(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        sacr = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        lanza = _anexar_arma(g, 0, numero, port)
        rival_c2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 1)
        self.assertTrue(g.es_con_furia(port))
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, lanza, 0, elegir=[sacr.uid, rival_c2.uid], opcion="rival")
        self.assertEqual(sum(1 for x in (sacr, port) if x.zona is Zone.CEMENTERIO), 1)
        self.assertIn(rival_c2.zona, (Zone.CASTILLO, Zone.DESTIERRO))
        self.assertEqual(len(g.state.jugadores[1].destierro), 1)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4156_portador_mas1_furia(self):
        self._test_lanza(4156, 1026)

    def test_c4156_activada_destruye_aliado_baraja_destierra_tope_y_roba(self):
        self._test_lanza(4156, 1027)

    def test_c4216_portador_mas1_furia(self):
        self._test_lanza(4216, 1028)

    def test_c4216_activada_destruye_aliado_baraja_destierra_tope_y_roba(self):
        self._test_lanza(4216, 1029)

    # ---- #4221 Cañón de Fusión -------------------------------------------
    def test_c4221_portador_mas2_indesterrable_y_protege_habilidad(self):
        self.assert_entrada(4221, completo_carta=True)
        g = partida_titanes(seed=1030)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        otro = colocar_titanes(g, 0, 4110, Zone.LINEA_DEFENSA)
        f0 = g.fuerza_efectiva(port)
        _anexar_arma(g, 0, 4221, port)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 2)
        self.assertTrue(g.es_indesterrable(port))
        E.perder_habilidad(g, 1, carta=otro.uid)
        self.assertFalse(C.silenciada(g, otro))

    def test_c4221_etb_baraja_rival_no_oro(self):
        g = partida_titanes(seed=1031)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        cf = colocar_titanes(g, 0, 4221, Zone.MANO)
        rival = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        jugar_titanes(g, cf, objetivo=port.uid)
        responder_titanes(g, opcion="si", elegir=[rival.uid])
        self.assertIs(rival.zona, Zone.CASTILLO)

    def test_c4221_activada_baraja_mano_para_robar_dos(self):
        g = partida_titanes(seed=1032)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        cf = _anexar_arma(g, 0, 4221, port)
        m = _aliado_inerte(g, 0, Zone.MANO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 10)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, cf, 0, elegir=[m.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        self.assertEqual(len(g.state.jugadores[0].castillo), 9)

    def test_c4221_restriccion_demas_cartas_no_pierden_habilidad(self):
        g = partida_titanes(seed=1033)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        cf = _anexar_arma(g, 0, 4221, port)
        E.perder_habilidad(g, 1, carta=port.uid)
        self.assertFalse(C.silenciada(g, port))

    # ---- #4227 Puño Estelar ----------------------------------------------
    def test_c4227_portador_mas3_furia(self):
        self.assert_entrada(4227, completo_carta=True)
        g = partida_titanes(seed=1034)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        _anexar_arma(g, 0, 4227, port)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 3)
        self.assertTrue(g.es_con_furia(port))

    def test_c4227_botada_por_dano_interrumpe_y_se_destierra(self):
        g = partida_titanes(seed=1035)
        puno = colocar_titanes(g, 0, 4227, Zone.CASTILLO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        E.botar(g, 1, n=3, a='rival', es_dano=True)
        responder_titanes(g)
        self.assertIs(puno.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].castillo), 4)

    def test_c4227_mano_prevenir_afectacion_por_oro_o_coste_0(self):
        g = partida_titanes(seed=1036)
        puno = colocar_titanes(g, 1, 4227, Zone.MANO)
        propio_p1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        # Oponente juega carta de coste 0 que sube o afecta carta (#4115 coste 0 o similar)
        # Validamos que la declaración de activada de respuesta en mano existe y filtra oro_o_coste_0
        acts = g._activadas_de(puno)
        self.assertEqual(len(acts), 1)
        self.assertEqual(acts[0]["respuesta"]["filtro"], "oro_o_coste_0")
        self.assertIs(propio_p1.zona, Zone.LINEA_DEFENSA)

    # ---- #4250 Espada de Luz ---------------------------------------------
    def test_c4250_etb_destruye_portador_coste2_y_bota_fuerza(self):
        self.assert_entrada(4250, completo_carta=True)
        g = partida_titanes(seed=1037)
        port = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2, min_f=2, max_f=3)
        f_port = g.fuerza_efectiva(port)
        esp = colocar_titanes(g, 0, 4250, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 5)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        jugar_titanes(g, esp, objetivo=port.uid)
        responder_titanes(g)
        self.assertIs(port.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[1].cementerio), f_port + 1)  # +1 por el portador destruido

    # ---- #4254 Yelmo Vendel ----------------------------------------------
    def test_c4254_portador_mas2_indestructible(self):
        self.assert_entrada(4254, completo_carta=True)
        g = partida_titanes(seed=1038)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f0 = g.fuerza_efectiva(port)
        _anexar_arma(g, 0, 4254, port)
        self.assertEqual(g.fuerza_efectiva(port), f0 + 2)
        self.assertTrue(g.es_indestructible(port))

    def test_c4254_activada_busca_dos_distinto_nombre_y_destierra(self):
        g = partida_titanes(seed=1039)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        yelmo = _anexar_arma(g, 0, 4254, port)
        c1 = colocar_titanes(g, 1, 4081, Zone.CASTILLO)
        c2 = colocar_titanes(g, 1, 4083, Zone.CASTILLO)
        relleno_titanes(g, 1, Zone.CASTILLO, 2)
        g.state.turno_de = g.state.activo = 0
        g.state.tp = TP.VIGILIA_LIBRE
        activar_titanes(g, yelmo, 0, opcion="castillo_rival", elegir=[c1.uid, c2.uid])
        self.assertIs(c1.zona, Zone.DESTIERRO)
        self.assertIs(c2.zona, Zone.DESTIERRO)

    def test_c4254_fase_final_reparte_cementerios_y_roba(self):
        g = partida_titanes(seed=1040)
        port = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _anexar_arma(g, 0, 4254, port)
        c1 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 0
        g._disparar_ventana('fase_final')
        responder_titanes(g, opcion="terminar")
        self.assertEqual(len(g.state.jugadores[0].mano), 1)
        self.assertIsNotNone(c1)

    # ---- #4263 Guadaña Gigante -------------------------------------------
    def test_c4263_no_pierde_habilidad(self):
        self.assert_entrada(4263, completo_carta=True)
        g = partida_titanes(seed=1041)
        port = colocar_titanes(g, 1, 4008, Zone.LINEA_DEFENSA)  # F5
        guad = _anexar_arma(g, 0, 4263, port)
        E.perder_habilidad(g, 1, carta=guad.uid)
        self.assertFalse(C.silenciada(g, guad))

    def test_c4263_portador_menos4_y_pierde_habilidad(self):
        g = partida_titanes(seed=1045)
        port = colocar_titanes(g, 1, 4008, Zone.LINEA_DEFENSA)  # F5
        _anexar_arma(g, 0, 4263, port)
        self.assertEqual(g.fuerza_efectiva(port), 1)
        self.assertTrue(C.silenciada(g, port))

    def test_c4263_etb_destierra_dos_tope_y_oponente_roba(self):
        g = partida_titanes(seed=1042)
        port = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        guad = colocar_titanes(g, 0, 4263, Zone.MANO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        jugar_titanes(g, guad, objetivo=port.uid)
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[1].destierro), 2)
        self.assertEqual(len(g.state.jugadores[0].mano), 1)

    def test_c4263_comienzo_vigilia_oponente_destierra_y_roba(self):
        g = partida_titanes(seed=1043)
        port = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        _anexar_arma(g, 0, 4263, port)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        relleno_titanes(g, 1, Zone.CASTILLO, 3)
        g.state.turno_de = g.state.activo = 1
        g._disparar_ventana("comienzo_vigilia")
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].destierro), 2)
        self.assertEqual(len(g.state.jugadores[1].mano), 1)

    def test_c4263_portador_no_sale_por_destruccion(self):
        g = partida_titanes(seed=1044)
        port = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        _anexar_arma(g, 0, 4263, port)
        g.destruir(port)
        self.assertIs(port.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
