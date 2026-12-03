"""Complemento de ECL-019 (director, 2026-10-12) y modo elegido en el Paso A.

* (a) Una disparada OPCIONAL sin objetivo legal no se ofrece en la declaración
  opcional del coordinador APNAP (se filtra antes de preguntar; mismo evento y
  aviso CP-060 que una obligatoria). No rompe la pureza de `acciones_legales`.
* (b) El umbral del 0 % (07:46-48, ECL-007 Q2) se aplica también a las
  disparadas: si ninguna parte tendría efecto real, no se utiliza
  (`disparada_no_utilizada`, motivo ``sin_efecto``, aviso CP-060).
* Modo en el Paso A (ECL-012 Q7): una disparada con ``modos_declaracion`` elige
  su modo junto con sus objetivos, antes del coste y del Paso D; un modo sin
  objetivo legal (o sin efecto) no se ofrece. #246 Arcanistas migra a
  ``opciones`` (activada) y #032 Cain a ``modos_declaracion`` (disparada).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, GameError, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, aliado_etb, correr, declaracion_etb, eventos, foto, jugar_aliado,
    preparar, ventana,
)
from tests.test_u1_objetivos import SILENCIAR, avisos_cp060  # noqa: E402
import plantilla_cartas as PC  # noqa: E402

P0, P1 = 0, 1
ROBAR_0 = {"v": "robar", "params": {"n": 0}}
DESTRUIR = {"v": "destruir", "params": {"carta": {"ref": "o1"}}}
BARAJAR = {"v": "barajar", "params": {"carta": {"ref": "o1"}}}


def _etb(game, ranura=None, *, clave="fix:etb", pasos=None, opcional=False,
         coste=None):
    decl = declaracion_etb(pasos or [SILENCIAR, ROBAR], clave, coste=coste,
                           una_vez=coste is not None)
    if ranura is not False:
        decl["objetivos_declaracion"] = [ranura or O.ranura("o1")]
    if opcional:
        decl["opcional"] = True
    return decl


def _declaracion(game):
    e = game.elecciones[0] if game.elecciones else None
    if e is not None and e.parametro == "declaracion_disparadores":
        return e
    return None


class OpcionalSinObjetivoNoSeOfrece(unittest.TestCase):
    """(a) Filtrar antes de ofrecer."""

    def test_sin_objetivo_no_se_abre_la_declaracion(self):
        game = preparar(99101, modo="siempre")
        fuente = aliado_etb(game, P0, _etb(game, opcional=True))
        jugar_aliado(game, fuente)
        self.assertIsNone(_declaracion(game))
        self.assertIsNone(ventana(game))
        self.assertEqual(eventos(game, "robar"), [])
        no_util = eventos(game, "disparada_no_utilizada")
        self.assertEqual(len(no_util), 1)
        self.assertEqual(no_util[0].datos["motivo"], "sin_objetivos")
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_con_objetivo_si_se_ofrece(self):
        game = preparar(99102, modo="siempre")
        O.aliado(game, P1, 1)
        fuente = aliado_etb(game, P0, _etb(game, opcional=True))
        jugar_aliado(game, fuente)
        self.assertIsNotNone(_declaracion(game))
        self.assertEqual(avisos_cp060(game), [])

    def test_solo_se_ofrece_la_utilizable(self):
        game = preparar(99103, modo="siempre")
        a = _etb(game, clave="fix:a", opcional=True)             # sin objetivo
        b = declaracion_etb([ROBAR], "fix:b")
        b["opcional"] = True
        fuente = aliado_etb(game, P0, a, b)
        jugar_aliado(game, fuente)
        e = _declaracion(game)
        self.assertIsNotNone(e)
        self.assertEqual(len(e.candidatos), 1)
        etiqueta = list(e.candidatos_etiquetas.values())[0]
        self.assertIn("fix:b", etiqueta)
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_la_consulta_de_acciones_no_cambia_nada(self):
        game = preparar(99104, modo="siempre")
        fuente = aliado_etb(game, P0, _etb(game, opcional=True))
        antes = foto(game)
        game.acciones_legales(P0)
        self.assertEqual(foto(game), antes)
        self.assertEqual(avisos_cp060(game), [])
        jugar_aliado(game, fuente)
        despues = foto(game)
        game.acciones_legales(P0)
        game.acciones_legales(P1)
        self.assertEqual(foto(game), despues)


class UmbralDelCeroPorCientoEnDisparadas(unittest.TestCase):
    """(b) Ninguna parte con efecto real: la disparada no se utiliza."""

    def test_solo_robar_cero_no_se_utiliza(self):
        game = preparar(99201, modo="siempre")
        decl = declaracion_etb([ROBAR_0], "fix:cero")
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertIsNone(ventana(game))
        no_util = eventos(game, "disparada_no_utilizada")
        self.assertEqual(len(no_util), 1)
        self.assertEqual(no_util[0].datos["motivo"], "sin_efecto")
        self.assertEqual(len(avisos_cp060(game)), 1)
        self.assertEqual(eventos(game, "robar"), [])

    def test_robar_cero_opcional_no_se_ofrece(self):
        game = preparar(99202, modo="siempre")
        decl = declaracion_etb([ROBAR_0], "fix:cero")
        decl["opcional"] = True
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertIsNone(_declaracion(game))
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_unico_objetivo_indestructible_y_nada_mas_no_se_utiliza(self):
        game = preparar(99203, modo="siempre")
        solo = O.aliado(game, P1, 1)
        solo.texto_flags |= KW_INDESTRUCTIBLE
        decl = _etb(game, pasos=[DESTRUIR])
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertIsNone(ventana(game))
        self.assertIs(solo.zona, Zone.LINEA_DEFENSA)
        no_util = eventos(game, "disparada_no_utilizada")
        self.assertEqual([e.datos["motivo"] for e in no_util], ["sin_efecto"])
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_indestructible_con_otra_parte_efectiva_si_se_utiliza(self):
        game = preparar(99204, modo="siempre")
        solo = O.aliado(game, P1, 1)
        solo.texto_flags |= KW_INDESTRUCTIBLE
        decl = _etb(game, pasos=[DESTRUIR, ROBAR])
        jugar_aliado(game, aliado_etb(game, P0, decl))
        correr(game)
        self.assertIs(solo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(avisos_cp060(game), [])

    def test_no_paga_el_coste_ni_cuenta_como_usada(self):
        game = preparar(99205, modo="siempre")
        descartable = PC.relleno(game, P0, Zone.MANO, 1)[0]
        decl = declaracion_etb(
            [{"op": "pagar_coste_disparador"}, ROBAR_0], "fix:cero",
            coste={"tipo": "accion", "accion": "descartar", "n": 1},
            una_vez=True)
        fuente = aliado_etb(game, P0, decl)
        jugar_aliado(game, fuente)
        self.assertIs(descartable.zona, Zone.MANO)
        identidad = game.state.identidad_copia(fuente)
        self.assertEqual(
            game._usos_disparador_en_copia(identidad, "fix:cero"), 0)
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_robar_uno_se_utiliza_con_normalidad(self):
        game = preparar(99206, modo="siempre")
        jugar_aliado(game, aliado_etb(
            game, P0, declaracion_etb([ROBAR], "fix:uno")))
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "disparada_no_utilizada"), [])
        self.assertEqual(avisos_cp060(game), [])


# ----------------------------------------------------------------------
# Modo elegido en el Paso A (disparadas con ``modos_declaracion``)
# ----------------------------------------------------------------------
def _modal(*, hasta=False, clave="fix:modal", opcional=False):
    decl = {
        "evento": "etb", "clave": clave,
        "modos_declaracion": [
            {"id": "barajar",
             "objetivos_declaracion": [
                 O.ranura("o1", de="cualquiera", minimo=0 if hasta else 1)],
             "pasos": [BARAJAR]},
            {"id": "robar", "pasos": [ROBAR]},
        ],
    }
    if opcional:
        decl["opcional"] = True
    return decl


def _hay_modo(game):
    e = game.elecciones[0] if game.elecciones else None
    return e is not None and e.tipo is TipoEleccion.OPCION


class ModoEnElPasoA(unittest.TestCase):
    def test_el_modo_se_elige_antes_del_paso_d_y_del_efecto(self):
        game = preparar(99301, modo="siempre")
        objetivo = O.aliado(game, P1, 1)
        jugar_aliado(game, aliado_etb(game, P0, _modal()))
        self.assertTrue(_hay_modo(game))
        e = game.elecciones[0]
        self.assertEqual(e.opciones, ("barajar", "robar"))
        self.assertFalse(e.privada)
        self.assertIsNone(ventana(game))
        self.assertEqual(eventos(game, "robar"), [])
        game.aplicar(Action.elegir_opcion("barajar"))
        e = game.elecciones[0]
        self.assertTrue(e.clave.startswith("habilidad_objetivo:"))
        self.assertIn(objetivo.uid, e.candidatos)
        game.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertIsNotNone(ventana(game))          # Paso D tras el Paso A
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        decl = eventos(game, "objetivos_declarados")
        self.assertEqual(decl[0].datos["objetivos"][0]["uid"], objetivo.uid)
        correr(game)
        self.assertIs(objetivo.zona, Zone.CASTILLO)
        self.assertEqual(eventos(game, "robar"), [])  # solo el modo elegido

    def test_el_otro_modo_no_toca_los_objetivos(self):
        game = preparar(99302, modo="siempre")
        objetivo = O.aliado(game, P1, 1)
        jugar_aliado(game, aliado_etb(game, P0, _modal()))
        game.aplicar(Action.elegir_opcion("robar"))
        self.assertFalse([e for e in game.elecciones
                          if e.clave.startswith("habilidad_objetivo:")])
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)

    def test_modo_sin_objetivo_legal_no_se_ofrece(self):
        game = preparar(99303, modo="siempre")
        # Sin cartas ajenas ni propias elegibles distintas de la fuente: la
        # ranura obligatoria del modo «barajar» no tiene candidata alguna.
        decl = _modal()
        decl["modos_declaracion"][0]["objetivos_declaracion"] = [
            O.ranura("o1", de="rival")]
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertFalse(_hay_modo(game))            # un solo modo: sin preguntar
        correr(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(avisos_cp060(game), [])

    def test_ningun_modo_ofrecible_no_se_utiliza(self):
        game = preparar(99304, modo="siempre")
        decl = _modal()
        decl["modos_declaracion"][0]["objetivos_declaracion"] = [
            O.ranura("o1", de="rival")]
        decl["modos_declaracion"][1]["pasos"] = [ROBAR_0]
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "disparada_no_utilizada")), 1)
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_modo_hasta_sin_candidatas_sigue_ofrecido(self):
        game = preparar(99305, modo="siempre")
        decl = _modal(hasta=True)
        decl["modos_declaracion"][0]["objetivos_declaracion"] = [
            O.ranura("o1", de="rival", minimo=0)]
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertTrue(_hay_modo(game))
        self.assertEqual(game.elecciones[0].opciones, ("barajar", "robar"))

    def test_modo_hasta_permite_elegir_cero(self):
        game = preparar(99306, modo="siempre")
        objetivo = O.aliado(game, P1, 1)
        jugar_aliado(game, aliado_etb(game, P0, _modal(hasta=True)))
        game.aplicar(Action.elegir_opcion("barajar"))
        game.aplicar(Action.elegir_cartas(()))
        correr(game)
        self.assertIs(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(eventos(game, "robar"), [])

    def test_modal_opcional_sin_modo_ofrecible_no_se_ofrece(self):
        game = preparar(99307, modo="siempre")
        decl = _modal(opcional=True)
        decl["modos_declaracion"][0]["objetivos_declaracion"] = [
            O.ranura("o1", de="rival")]
        decl["modos_declaracion"][1]["pasos"] = [ROBAR_0]
        jugar_aliado(game, aliado_etb(game, P0, decl))
        self.assertIsNone(_declaracion(game))
        self.assertEqual(len(avisos_cp060(game)), 1)

    def test_formato_invalido_se_rechaza(self):
        game = preparar(99308, modo="siempre")
        # ref sin ranura en el modo
        malo = _modal()
        del malo["modos_declaracion"][0]["objetivos_declaracion"]
        fuente = aliado_etb(game, P0, malo)
        with self.assertRaises(GameError):
            game.registrar_habilidades_de(fuente)
        # coste junto con modos
        game2 = preparar(99309, modo="siempre")
        con_coste = _modal()
        con_coste["coste"] = {"tipo": "accion", "accion": "descartar", "n": 1}
        fuente2 = aliado_etb(game2, P0, con_coste)
        with self.assertRaises(GameError):
            game2.registrar_habilidades_de(fuente2)


if __name__ == "__main__":
    unittest.main()
