"""F3 etapa 7C: conversion al resolver un Talisman (CP-077; ECL-008 D4).

«Cuando se resuelva, conviertelo en un [tipo] [sin habilidad] y ponlo en tu
[zona]» (#275, #289) se declara como ``destino_final`` del Talisman con la forma
``{"convertir": {"a": ..., "sin_habilidad": ..., "zona": ...}}``. La carta queda
en la zona de su nuevo tipo en lugar de ir al Cementerio; si se anula, se
exhuma, falla o aborta su efecto, vale el destino de siempre. Fixtures sobre
definiciones reales (#275 Aniquilar Titanes, #289 Los Olvidados): no se toca
``datos/programas/``.
"""
from __future__ import annotations

import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import Action, CardType, Zone, eventos  # noqa: E402
from myl.engine import GameError  # noqa: E402
from myl.engine.efectos import EFECTOS, ErrorDeEfecto, _params_destino_convertir  # noqa: E402
from tests import test_anular as A  # noqa: E402
from tests import test_guerra_prioridad as G  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    declarar_resolucion, oros, poner,
)

P0, P1 = 0, 1
A_ORO_PAGADO = {"convertir": {"a": "oro", "sin_habilidad": True,
                              "zona": "oro_pagado"}}
A_TOTEM = {"convertir": {"a": "totem", "sin_habilidad": True}}


def prep(seed, modo="solo_si_hay_respuesta"):
    return A.preparar(seed, P0, modo)


def cp077(g):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-077"]


def apariciones(g, inst):
    """Zonas de cualquier jugador en las que aparece la copia (debe ser 1)."""
    return [(j.indice, z) for j in g.state.jugadores for z in Zone
            if inst in j.zona(z)]


def talisman(g, destino, programa=None, **extra):
    return A.talisman_a(g, P0, destino_final=copy.deepcopy(destino),
                        programa=programa, **extra)


class ConvierteAlResolver(unittest.TestCase):
    def test_oro_sin_habilidad_en_oro_pagado(self):
        g = prep(77001)
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertEqual(t.controller, P0)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(t).habilidad, "")
        self.assertFalse(t.jugandose)
        self.assertEqual(apariciones(g, t), [(P0, Zone.ORO_PAGADO)])
        self.assertNotIn(t, g.state.jugadores[P0].cementerio)

    def test_el_efecto_corre_una_vez_y_la_jugada_se_cuenta_una_vez(self):
        g = prep(77002)
        t = talisman(g, A_ORO_PAGADO)
        mano = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(t.uid))
        # «roba una»: una sola vez; la carta jugada sale de la mano.
        self.assertEqual(len(g.state.jugadores[P0].mano), mano - 1 + 1)
        self.assertEqual(len(eventos(g, "talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(eventos(g, "carta_jugada")), 1)
        self.assertEqual(g.state.jugadores[P0].jugadas_este_turno, 1)
        self.assertEqual(eventos(g, "carta_jugada")[0].datos["destino_final"],
                         Zone.ORO_PAGADO.value)

    def test_el_pago_no_se_duplica(self):
        g = prep(77003)
        t = talisman(g, A_ORO_PAGADO)
        antes = len(g.state.jugadores[P0].oro_pagado)
        g.aplicar(Action.jugar(t.uid))
        # Coste 1 pagado con un Oro + la propia carta convertida en Oro Pagado.
        self.assertEqual(len(g.state.jugadores[P0].oro_pagado), antes + 1 + 1)

    def test_totem_en_la_linea_de_apoyo(self):
        g = prep(77004)
        t = talisman(g, A_TOTEM)
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.TOTEM)
        self.assertEqual(apariciones(g, t), [(P0, Zone.LINEA_APOYO)])

    def test_aliado_con_fuerza_en_la_linea_de_defensa(self):
        g = prep(77005)
        t = talisman(g, {"convertir": {"a": "aliado", "fuerza": 3}})
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_DEFENSA)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(t), 3)

    def test_no_dispara_cuando_entra_en_juego(self):
        g = prep(77006)
        t = talisman(g, {"convertir": {"a": "totem"}})
        g.habilidades[t.def_id]["programa"] = [{
            "evento": "etb", "clave": "fixture:etb_talisman_convertido",
            "op": "secuencia", "pasos": [{"v": "robar", "params": {"n": 1}}]}]
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertEqual(eventos(g, "etb_efecto"), [])

    def test_no_consume_la_entrada_sin_habilidad_pendiente(self):
        g = prep(77007)
        g.state.registrar_entrada_sin_habilidad(
            controlador=P0, tipos=(CardType.TOTEM,), fuente=None, jugador=P0)
        t = talisman(g, {"convertir": {"a": "totem"}})
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(g.state.entradas_sin_habilidad), 1)
        self.assertEqual(eventos(g, "entra_sin_habilidad"), [])

    def test_registra_la_entrada_en_juego_del_turno(self):
        g = prep(77008)
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(t.turno_entrada_juego, g.state.turno)

    def test_resuelta_sin_efecto_se_convierte(self):
        """F1 (ECL-005 Q8): «cuando se resuelva» se aplica aunque no haga nada."""
        g = prep(77009)
        t = talisman(g, A_TOTEM, programa=[{
            "v": "destruir", "params": {"carta": {"ref": "x"}}}],
            objetivos_declaracion=[{
                "clave": "x", "clase": "carta", "zonas": ["en_juego"],
                "de": "rival", "n": 1, "minimo": 0}])
        g.aplicar(Action.jugar(t.uid))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([]))
        self.assertIs(t.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(cp077(g)), 1)

    def test_cp077_se_emite_una_vez_y_solo_auditoria(self):
        g = prep(77010)
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        av = cp077(g)
        self.assertEqual(len(av), 1)
        self.assertTrue(av[0].datos.get("solo_auditoria", True))


class DestinosQuePrevalecen(unittest.TestCase):
    def test_anulado_va_a_su_destino_de_anulacion_y_no_se_convierte(self):
        g = prep(77020, "siempre")
        t = talisman(g, A_ORO_PAGADO)
        a = A.anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.TALISMAN)
        self.assertEqual(eventos(g, "robar"), [])
        self.assertEqual(cp077(g), [])
        self.assertFalse(t.jugandose)

    def test_anulado_con_destino_si_anulado_destierro(self):
        g = prep(77021, "siempre")
        t = talisman(g, A_ORO_PAGADO)
        g.habilidades[t.def_id]["resolucion_talisman"][
            "destino_si_anulado"] = "destierro"
        a = A.anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_exhumado_va_al_destierro_y_no_se_convierte(self):
        """F1/ECL-009: un Talisman exhumado va al Destierro (prevalece)."""
        from tests.test_exhumar import cem, HIJO, prep as prep_ex
        g = prep_ex(77022)
        t = cem(g, HIJO, P0)
        g.habilidades[t.def_id] = {
            "nombre": "Fixture Exhumar convertir",
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}],
                "destino_final": copy.deepcopy(A_ORO_PAGADO)},
            "completo": False, "completo_carta": False}
        oros(g, P0, 1)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(cp077(g), [])

    def _con_verbo(self, nombre, fn):
        previo = EFECTOS.get(nombre)
        EFECTOS[nombre] = fn
        self.addCleanup(
            lambda: EFECTOS.pop(nombre, None) if previo is None
            else EFECTOS.__setitem__(nombre, previo))

    def test_efecto_con_error_va_al_cementerio_sin_convertir(self):
        def _falla(game, jugador, **_):
            raise ErrorDeEfecto("fallo sintetico 7C")

        self._con_verbo("_f3_7c_falla", _falla)
        g = prep(77023)
        t = talisman(g, A_ORO_PAGADO, programa=[{"v": "_f3_7c_falla"}])
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.TALISMAN)
        self.assertFalse(t.jugandose)
        self.assertEqual(cp077(g), [])
        self.assertEqual(
            eventos(g, "talisman_resolucion_finalizada")[0].datos["estado"],
            "error_de_efecto")

    def test_efecto_abortado_se_convierte_igual(self):
        """ECL-023 U2: un aborto reglamentario resuelve «en medida de lo posible»."""
        def _aborta(game, jugador, **_):
            return {"abortar": True, "motivo": "aborto sintetico 7C"}

        self._con_verbo("_f3_7c_aborta", _aborta)
        g = prep(77025)
        t = talisman(g, A_ORO_PAGADO, programa=[{"v": "_f3_7c_aborta"}])
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertFalse(t.jugandose)
        self.assertEqual(len(cp077(g)), 1)

    def test_tras_la_conversion_la_carta_no_vuelve_al_cementerio(self):
        g = prep(77024)
        t = talisman(g, A_ORO_PAGADO)
        g.aplicar(Action.jugar(t.uid))
        for _ in range(3):
            if g.elecciones:
                break
        self.assertEqual(
            [c.uid for c in g.state.jugadores[P0].cementerio if c.uid == t.uid],
            [])


class Validacion(unittest.TestCase):
    def test_parametros_validos(self):
        p = _params_destino_convertir(A_ORO_PAGADO["convertir"])
        self.assertEqual((p["a"], p["sin_habilidad"], p["zona"]),
                         ("oro", True, "oro_pagado"))

    def test_parametros_invalidos(self):
        for malo in ({}, {"a": "mismo_tipo"}, {"a": "arma_inexistente"},
                     {"a": "totem", "zona": "oro_pagado"},
                     {"a": "totem", "duracion": "fin_de_turno"},
                     {"a": "totem", "habilidad": "x"},
                     {"a": "totem", "extra": 1},
                     {"a": "totem", "sin_habilidad": "si"}):
            with self.assertRaises(ErrorDeEfecto, msg=str(malo)):
                _params_destino_convertir(malo)

    def test_destino_final_invalido_no_es_jugable(self):
        for malo in ({"convertir": {"a": "mismo_tipo"}}, {"otra": {}},
                     {"convertir": {"a": "totem"}, "otra": 1}, "aliado"):
            g = prep(77030)
            t = talisman(g, malo)
            ofrecidas = [a for a in g.acciones_legales()
                         if getattr(a, "uid", None) == t.uid]
            self.assertEqual(ofrecidas, [], msg=str(malo))
            with self.assertRaises(GameError, msg=str(malo)):
                g.aplicar(Action.jugar(t.uid))

    def test_la_oferta_de_jugar_es_pura(self):
        g = prep(77031)
        talisman(g, A_ORO_PAGADO)
        antes = A.foto(g)
        g.acciones_legales()
        self.assertEqual(A.foto(g), antes)

    def test_destino_cementerio_y_destierro_siguen_igual(self):
        for dest, zona in (("cementerio", Zone.CEMENTERIO),
                           ("destierro", Zone.DESTIERRO)):
            g = prep(77032)
            t = talisman(g, dest)
            g.aplicar(Action.jugar(t.uid))
            self.assertIs(t.zona, zona)
            self.assertEqual(cp077(g), [])


class CartasReales(unittest.TestCase):
    def test_c275_aniquilar_titanes_se_convierte_en_oro_sin_habilidad(self):
        """#275: «Cuando se resuelva, conviertelo en un Oro sin habilidad y
        ponlo en tu Oro Pagado» (fixture: el efecto modal no esta conectado)."""
        g = prep(77040)
        t = poner(g, A.ANIQUILAR, P0, Zone.MANO)
        declarar_resolucion(g, t, [{"v": "robar", "params": {"n": 1}}],
                            destino_final=copy.deepcopy(A_ORO_PAGADO))
        oros(g, P0, int(A.ANIQUILAR.coste_oro or 0))
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.ORO_PAGADO)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ORO)
        self.assertEqual(g.state.definicion_efectiva(t).habilidad, "")

    def test_c275_no_puede_ser_anulado_y_se_convierte(self):
        g = prep(77041, "siempre")
        t = poner(g, A.ANIQUILAR, P0, Zone.MANO)
        declarar_resolucion(g, t, [{"v": "robar", "params": {"n": 1}}],
                            destino_final=copy.deepcopy(A_ORO_PAGADO))
        g.habilidades[t.def_id]["resolucion_talisman"]["inmunidades"] = [
            "anular"]
        oros(g, P0, int(A.ANIQUILAR.coste_oro or 0))
        a = A.anulador(g, P1)
        g.aplicar(Action.jugar(t.uid))
        if A.ventana(g) is not None:
            self.assertNotIn(Action.jugar(a.uid), g.acciones_legales())
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.ORO_PAGADO)


if __name__ == "__main__":
    unittest.main()
