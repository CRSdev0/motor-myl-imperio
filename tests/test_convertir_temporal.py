"""F3 etapa 7A: conversion temporal y su expiracion (ECL-008 D4/D5, CP-074).

El verbo ``convertir`` admite ``duracion`` (``fin_de_turno``, ``proximo_turno``).
Al expirar, la carta recupera su tipo, Fuerza y habilidad; si su zona no es la de
su tipo recuperado se reubica (CP-071 en sentido inverso). Al salir del juego el
efecto se purga (ECL-008 P1).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    DB, CardType, Zone, colocar, eventos, partida, relleno,
)
from test_continuas_ampliadas import aliado  # noqa: E402

from myl.engine import continuas as C  # noqa: E402
from myl.engine.cards import EFECTO_CONVERSION, EXP_FIN_TURNO, EXP_PROXIMO_TURNO  # noqa: E402
from myl.engine.efectos import ErrorDeEfecto, convertir  # noqa: E402


def cp074(g):
    return [e for e in g.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and e.datos.get("criterio") == "CP-074"]


class DuracionDelVerbo(unittest.TestCase):
    def test_fin_de_turno_registra_expiracion_de_fin_de_turno(self):
        g = partida(7001)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", duracion="fin_de_turno")
        efecto = next(e for e in al.efectos_temporales
                      if e.clave == EFECTO_CONVERSION)
        self.assertEqual(efecto.expiracion, EXP_FIN_TURNO)
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)

    def test_proximo_turno_usa_al_controlador_del_efecto_como_beneficiario(self):
        g = partida(7002)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="oro", duracion="proximo_turno")
        efecto = next(e for e in al.efectos_temporales
                      if e.clave == EFECTO_CONVERSION)
        self.assertEqual(efecto.expiracion, EXP_PROXIMO_TURNO)
        self.assertEqual(efecto.jugador, 0)

    def test_duracion_desconocida_se_rechaza(self):
        g = partida(7003)
        al = aliado(g, 1, fuerza=3)
        for dur in ("mientras_se_cumpla", "siempre", "", None):
            with self.assertRaises(ErrorDeEfecto):
                convertir(g, 0, carta=al.uid, a="totem", duracion=dur)
        self.assertIsNone(al.conversion)


class ExpiracionRecuperaCaracteristicas(unittest.TestCase):
    def test_fin_de_turno_devuelve_tipo_zona_y_fuerza(self):
        g = partida(7010)
        al = aliado(g, 1, fuerza=3)
        entrada = al.turno_entrada_juego
        convertir(g, 0, carta=al.uid, a="totem", duracion="fin_de_turno")
        self.assertIs(al.zona, Zone.LINEA_APOYO)
        self.assertEqual(g.fuerza_efectiva(al), 0)
        g.state.expirar_efectos_fin_turno()
        self.assertIsNone(al.conversion)
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(al), 3)
        self.assertEqual(al.turno_entrada_juego, entrada)
        self.assertEqual(len(cp074(g)), 1)

    def test_proximo_turno_no_expira_antes_de_tiempo(self):
        g = partida(7011)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="oro", duracion="proximo_turno")
        self.assertIs(al.zona, Zone.RESERVA_ORO)
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(1)       # no es su beneficiario
        self.assertIs(g.state.tipo_efectivo(al), CardType.ORO)
        self.assertIs(al.zona, Zone.RESERVA_ORO)
        self.assertEqual(cp074(g), [])
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(cp074(g)), 1)

    def test_c151_azi_demoniaco_en_oro_pagado_vuelve_a_la_linea_de_defensa(self):
        """#151: «convierte este Aliado hasta tu próximo turno en un Oro ... y
        ponlo en tu Oro Pagado». Solo la parte temporal es de 7A; la habilidad
        concedida es de 7B."""
        g = partida(7012)
        azi = colocar(g, 0, 151, Zone.LINEA_DEFENSA)
        convertir(g, 0, carta=azi.uid, a="oro", duracion="proximo_turno")
        g.state.mover(azi, Zone.ORO_PAGADO, razon="fixture_oro_pagado")
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)   # sobrevive
        g.state.expirar_efectos_fin_turno()
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ALIADO)
        self.assertIs(azi.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(azi), 1)
        self.assertEqual(len(cp074(g)), 1)

    def test_c152_azi_del_abismo_recupera_su_fuerza_impresa(self):
        g = partida(7013)
        azi = colocar(g, 0, 152, Zone.LINEA_DEFENSA)
        azi.fuerza_mod = 2
        convertir(g, 0, carta=azi.uid, a="oro", duracion="proximo_turno")
        self.assertEqual(g.fuerza_efectiva(azi), 0)
        g.state.expirar_efectos_comienzo_turno(0)
        self.assertEqual(g.fuerza_efectiva(azi), 3 + 2)    # impresa + bonos

    def test_sin_habilidad_temporal_devuelve_la_caja_de_texto(self):
        g = partida(7014)
        al = colocar(g, 1, 151, Zone.LINEA_DEFENSA)
        convertir(g, 0, carta=al.uid, a="totem", sin_habilidad=True,
                  duracion="fin_de_turno")
        self.assertTrue(C.silenciada(g, al))
        self.assertEqual(g.state.definicion_efectiva(al).habilidad, "")
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, al))
        self.assertEqual(g.state.definicion_efectiva(al).habilidad,
                         DB.get(al.def_id).habilidad)
        self.assertEqual(al.efectos_temporales, [])

    def test_oro_convertido_en_aliado_vuelve_a_la_reserva(self):
        g = partida(7015)
        oro = relleno(g, 0, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        convertir(g, 0, carta=oro.uid, a="aliado", fuerza=2,
                  duracion="fin_de_turno")
        self.assertIs(oro.zona, Zone.LINEA_DEFENSA)
        g.state.expirar_efectos_fin_turno()
        self.assertIs(g.state.tipo_efectivo(oro), CardType.ORO)
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

    def test_armas_de_un_aliado_temporal_van_al_cementerio_al_expirar(self):
        g = partida(7016)
        oro = relleno(g, 0, Zone.RESERVA_ORO, 1, CardType.ORO)[0]
        convertir(g, 0, carta=oro.uid, a="aliado", fuerza=2,
                  duracion="fin_de_turno")
        arma = relleno(g, 0, Zone.LINEA_APOYO, 1, CardType.ARMA)[0]
        oro.armas.append(arma.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(oro.armas, [])

    def test_expiracion_por_el_flujo_real_de_turnos(self):
        g = partida(7017)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", duracion="proximo_turno")
        g._concluir_efectos_de_turno()
        g._avanzar_turno()                    # turno de P1
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        g._concluir_efectos_de_turno()
        g._avanzar_turno()                    # comienza el turno de P0
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)


class ExpiracionConOtrosEfectos(unittest.TestCase):
    def test_permanente_subyacente_se_conserva_al_expirar_la_temporal(self):
        g = partida(7020)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem")                  # permanente
        convertir(g, 0, carta=al.uid, a="oro", duracion="fin_de_turno")
        self.assertIs(al.zona, Zone.RESERVA_ORO)
        g.state.expirar_efectos_fin_turno()
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertIs(al.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(cp074(g)), 1)

    def test_sin_cambio_de_tipo_no_reubica_ni_avisa(self):
        g = partida(7021)
        oro = next(colocar(g, 0, d.numero, Zone.ORO_PAGADO)
                   for d in DB.by_type(CardType.ORO)
                   if d.habilidad.strip())
        convertir(g, 0, carta=oro.uid, sin_habilidad=True, a="oro",
                  duracion="fin_de_turno")
        self.assertTrue(C.silenciada(g, oro))
        zona = oro.zona
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, oro))
        self.assertIs(oro.zona, zona)
        self.assertEqual(cp074(g), [])
        self.assertEqual(eventos(g, "conversion_expira"), [])

    def test_conversion_permanente_no_expira(self):
        g = partida(7022)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem")
        g.state.expirar_efectos_fin_turno()
        g.state.expirar_efectos_comienzo_turno(0)
        g.state.expirar_efectos_comienzo_turno(1)
        self.assertIs(g.state.tipo_efectivo(al), CardType.TOTEM)
        self.assertEqual(cp074(g), [])


class CambioDeCopia(unittest.TestCase):
    def test_salir_del_juego_purga_la_conversion_temporal(self):
        g = partida(7030)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", duracion="proximo_turno")
        g.state.mover(al, Zone.CEMENTERIO, razon="test")
        self.assertEqual(al.efectos_temporales, [])
        self.assertIsNone(al.conversion)
        g.state.mover(al, Zone.MANO, razon="test")
        g.state.mover(al, Zone.LINEA_DEFENSA, razon="test")
        self.assertIs(g.state.tipo_efectivo(al), CardType.ALIADO)
        g.state.expirar_efectos_comienzo_turno(0)          # nada que expirar
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(cp074(g), [])

    def test_ya_fuera_del_juego_no_se_reubica(self):
        g = partida(7031)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", duracion="fin_de_turno")
        g.state.mover(al, Zone.MANO, razon="test")
        g.state.expirar_efectos_fin_turno()
        self.assertIs(al.zona, Zone.MANO)
        self.assertEqual(cp074(g), [])

    def test_aviso_cp074_es_solo_auditoria(self):
        g = partida(7032)
        al = aliado(g, 1, fuerza=3)
        convertir(g, 0, carta=al.uid, a="totem", duracion="fin_de_turno")
        g.state.expirar_efectos_fin_turno()
        aviso = cp074(g)[0]
        self.assertTrue(aviso.datos.get("solo_auditoria"))
        self.assertEqual(aviso.datos.get("destinatarios"), [])
        for vista in (g.eventos_publicos(), g.eventos_para(0),
                      g.eventos_para(1)):
            self.assertFalse(any(
                e["tipo"] == "criterio_provisional_aplicado"
                and e.get("criterio") == "CP-074" for e in vista))


if __name__ == "__main__":
    unittest.main()
