"""U1 (ECL-013 Q1): objetivos de declaración en activadas y disparadas.

Decisión del usuario (U1): en activadas y disparadas los objetivos se eligen
en el Paso A (DAR 07_habilidades.md:50-51), son públicos para el rival en el
Paso D y el efecto (Paso E) usa esos objetivos fijados, revalidándolos al
resolver (regla de los Talismanes: ECL-006 Q6, F1_adopciones Q6, CP-041).

Se prueba con fixtures inyectados en ``game.habilidades`` sobre definiciones
reales sin programa (no se toca el catálogo). Las cartas reales (#212, #134,
#016, #031) tienen su prueba en sus suites de carta.

Contrato probado:
  - Activada: la elección (pública) se abre antes de pagar el coste y de marcar
    el uso; la acción se registra una vez; con un único candidato no se
    pregunta; sin candidatas legales la activación no se ofrece.
  - Paso D: el rival ve `objetivos_declarados` antes de poder responder; el
    efecto aún no se ha aplicado.
  - Paso E: cada objetivo se revalida; si falla solo esa parte se omite, sin
    sustituir ni re-elegir (CP-041).
  - Disparada: el Paso A es lo primero (antes del pago y del Paso D); ECL-019 Q2:
    sin objetivo legal obligatorio la disparada no se utiliza (CP-060).
  - Formato: `ref` sin declaración, ranura sin uso o `ref` dentro de
    `elegir_entre` se rechazan; la consulta de acciones es pura.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import poner  # noqa: E402
from tests.test_paso_d_disparadas import (  # noqa: E402
    ROBAR, aliado_etb, declaracion_etb, eventos, foto, jugar_aliado,
    pasar_ventanas, preparar, ventana,
)

P0, P1 = 0, 1
SILENCIAR = {"v": "perder_habilidad", "params": {"carta": {"ref": "o1"}}}
COSTE_DESTERRAR = {"tipo": "accion", "accion": "desterrar", "n": 1,
                   "zona": "cementerio"}


def activadora(game, programa=None, objetivos=None, coste=None):
    """Aliado propio en la Línea de Defensa con una activada de fixture."""
    d = O.def_limpia(game, CardType.ALIADO)
    f = poner(game, d, P0, Zone.LINEA_DEFENSA)
    decl = {
        "clave": "fix:act", "una_vez_por_turno": True,
        "momentos": ["vigilia_propia"],
        "objetivos_declaracion": objetivos or [O.ranura("o1")],
        "programa": list(programa or [SILENCIAR]),
    }
    if coste is not None:
        decl["coste"] = coste
    game.habilidades[d.id] = {
        "nombre": "Fixture activada", "activadas": [decl],
        "completo": False, "completo_carta": False,
    }
    return f


def activar(game, fuente):
    acc = [a for a in game.acciones_legales(P0)
           if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]
    return acc[0] if acc else None


def idx(game, tipo):
    return [i for i, e in enumerate(game.state.log.events) if e.tipo == tipo]


class ActivadaPasoA(unittest.TestCase):
    def _montar(self, seed, modo="solo_si_hay_respuesta"):
        game = preparar(seed, modo=modo)
        fuente = activadora(game, coste=COSTE_DESTERRAR)
        pagada = O.aliado(game, P0, 1, Zone.CEMENTERIO)
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        return game, fuente, pagada, a, b

    def test_u1_objetivo_se_elige_en_el_paso_a_antes_del_coste_y_del_uso(self):
        game, f, pagada, a, b = self._montar(97001)
        acc = activar(game, f)
        self.assertIsNotNone(acc)
        game.aplicar(acc)
        # Paso A: elección pública abierta; nada pagado, marcado ni declarado.
        self.assertEqual(len(game.elecciones), 1)
        pend = game.elecciones[0]
        self.assertTrue(pend.clave.startswith("habilidad_objetivo:"))
        self.assertFalse(pend.privada)
        self.assertEqual(pend.jugador, P0)
        self.assertEqual(set(pend.candidatos), {a.uid, b.uid})
        self.assertIs(pagada.zona, Zone.CEMENTERIO)
        self.assertEqual(f.habilidades_usadas, {})
        self.assertEqual(eventos(game, "habilidad_activada"), [])
        self.assertEqual(len(eventos(game, "accion")), 1)
        # Se elige: se paga (Paso B), se declara y se resuelve.
        game.aplicar(Action.elegir_cartas([b.uid]))
        self.assertFalse(game.elecciones)
        self.assertIs(pagada.zona, Zone.DESTIERRO)
        self.assertTrue(C.silenciada(game, b))
        self.assertFalse(C.silenciada(game, a))
        self.assertEqual(len(eventos(game, "accion")), 2)    # activar + elegir
        self.assertLess(idx(game, "eleccion_resuelta")[0],
                        idx(game, "habilidad_activada")[0])
        decl = eventos(game, "objetivos_declarados")
        self.assertEqual(len(decl), 1)
        self.assertEqual(decl[0].datos["objetivos"][0]["uid"], b.uid)
        self.assertEqual(decl[0].datos["tipo_habilidad"], "activada")
        self.assertLess(idx(game, "habilidad_activada")[0],
                        idx(game, "objetivos_declarados")[0])

    def test_u1_el_rival_ve_el_objetivo_en_el_paso_d_antes_del_efecto(self):
        game, f, pagada, a, b = self._montar(97002, modo="siempre")
        game.aplicar(activar(game, f))
        game.aplicar(Action.elegir_cartas([a.uid]))
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(v.jugador, P1)
        # El efecto aún no se ha aplicado y el rival conoce el objetivo.
        self.assertFalse(C.silenciada(game, a))
        for jugador in (P0, P1):
            tipos = [e["tipo"] for e in game.eventos_para(jugador)]
            self.assertIn("objetivos_declarados", tipos)
        self.assertIn("objetivos_declarados",
                      [e["tipo"] for e in game.eventos_publicos()])
        pasar_ventanas(game)
        self.assertTrue(C.silenciada(game, a))
        self.assertFalse(C.silenciada(game, b))

    def test_u1_paso_e_revalida_y_omite_solo_esa_parte_sin_sustituir(self):
        game, f, pagada, a, b = self._montar(97003, modo="siempre")
        game.aplicar(activar(game, f))
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertIsNotNone(ventana(game))
        # Entre A y E el objetivo cambia de zona (copia nueva al volver).
        game.state.mover(a, Zone.MANO, razon="test")
        game.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
        pasar_ventanas(game)
        self.assertFalse(C.silenciada(game, a))     # no es la misma copia
        self.assertFalse(C.silenciada(game, b))     # no se sustituye ni re-elige
        omitidos = eventos(game, "objetivo_no_vigente")
        self.assertEqual(len(omitidos), 1)
        self.assertEqual(omitidos[0].datos["objetivo"], a.uid)
        self.assertEqual(omitidos[0].datos["motivo"], "no_vigente")
        self.assertIs(pagada.zona, Zone.DESTIERRO)  # el coste no se devuelve

    def test_u1_un_unico_candidato_no_pregunta(self):
        game = preparar(97004, modo="siempre")
        f = activadora(game)
        solo = O.aliado(game, P1, 1)
        game.aplicar(activar(game, f))
        # Sin decisión: se captura sin preguntar y se abre el Paso D.
        self.assertIsNotNone(ventana(game))
        self.assertEqual(
            [o["uid"] for o in
             eventos(game, "objetivos_declarados")[0].datos["objetivos"]],
            [solo.uid])
        pasar_ventanas(game)
        self.assertTrue(C.silenciada(game, solo))

    def test_u1_sin_candidatas_legales_no_se_ofrece_ni_se_activa(self):
        game = preparar(97005)
        f = activadora(game)
        O.aliado(game, P0, 1)                    # propia: la ranura es «rival»
        self.assertIsNone(activar(game, f))
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid, objetivo=0))
        self.assertEqual(foto(game), antes)

    def test_u1_la_consulta_de_acciones_es_pura(self):
        game, f, pagada, a, b = self._montar(97006)
        antes = foto(game)
        game.acciones_legales(P0)
        game.puede_activar_habilidad(f, "fix:act")
        self.assertEqual(foto(game), antes)

    def test_u1_umbral_la_candidata_inmune_no_cuenta_como_efecto(self):
        """ECL-007 Q2: sin ninguna configuración que supere el 0 % no se
        ofrece (la única candidata es Indesterrable para Desterrar)."""
        from myl.engine.keywords import KW_INDESTERRABLE

        game = preparar(97007)
        f = activadora(
            game, programa=[{"v": "desterrar",
                             "params": {"carta": {"ref": "o1"}}}])
        solo = O.aliado(game, P1, 1)
        solo.texto_flags |= KW_INDESTERRABLE
        self.assertIsNone(activar(game, f))


class DisparadaPasoA(unittest.TestCase):
    def _etb(self, game, *, coste=None, pasos=None):
        decl = declaracion_etb(
            pasos or [SILENCIAR, ROBAR], "fix:etb", coste=coste,
            una_vez=coste is not None)
        decl["objetivos_declaracion"] = [O.ranura("o1")]
        return aliado_etb(game, P0, decl)

    def test_u1_disparada_elige_objetivo_primero_y_el_rival_lo_ve_en_el_paso_d(self):
        game = preparar(97101, modo="siempre")
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        fuente = self._etb(game)
        jugar_aliado(game, fuente)
        pend = game.elecciones[0]
        self.assertTrue(pend.clave.startswith("habilidad_objetivo:"))
        self.assertEqual(set(pend.candidatos), {a.uid, b.uid})
        self.assertEqual(eventos(game, "robar"), [])
        game.aplicar(Action.elegir_cartas([b.uid]))
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual(v.jugador, P1)
        # Visible en el Paso D; el efecto aún no se aplicó.
        tipos = [e["tipo"] for e in game.eventos_para(P1)]
        self.assertIn("objetivos_declarados", tipos)
        decl = eventos(game, "objetivos_declarados")[0]
        self.assertEqual(decl.datos["tipo_habilidad"], "disparada")
        self.assertFalse(C.silenciada(game, b))
        self.assertEqual(eventos(game, "robar"), [])
        pasar_ventanas(game)
        self.assertTrue(C.silenciada(game, b))
        self.assertFalse(C.silenciada(game, a))
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_u1_disparada_revalida_en_el_paso_e_y_el_resto_se_resuelve(self):
        game = preparar(97102, modo="siempre")
        a = O.aliado(game, P1, 1)
        O.aliado(game, P1, 2)
        fuente = self._etb(game)
        jugar_aliado(game, fuente)
        game.aplicar(Action.elegir_cartas([a.uid]))
        game.state.mover(a, Zone.MANO, razon="test")
        game.state.mover(a, Zone.LINEA_DEFENSA, razon="test")
        pasar_ventanas(game)
        self.assertFalse(C.silenciada(game, a))
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)   # otra parte intacta

    def test_u1_disparada_sin_candidatas_no_se_utiliza(self):
        """ECL-019 Q2: sin objetivo legal en el Paso A la disparada
        obligatoria no se utiliza (sin Paso D y sin aplicar el resto)."""
        game = preparar(97103, modo="siempre")
        fuente = self._etb(game)
        jugar_aliado(game, fuente)
        self.assertFalse(game.elecciones)
        self.assertEqual(eventos(game, "objetivos_declarados"), [])
        self.assertEqual(eventos(game, "robar"), [])

    def test_u1_disparada_con_coste_declara_objetivos_antes_de_pagar(self):
        game = preparar(97104, modo="siempre")
        a = O.aliado(game, P1, 1)
        b = O.aliado(game, P1, 2)
        descartable = poner(game, O.def_limpia(game, CardType.ALIADO), P0,
                            Zone.MANO)
        fuente = self._etb(
            game, coste={"tipo": "accion", "accion": "descartar", "n": 1},
            pasos=[{"op": "pagar_coste_disparador"}, SILENCIAR, ROBAR])
        jugar_aliado(game, fuente)
        pend = game.elecciones[0]
        self.assertTrue(pend.clave.startswith("habilidad_objetivo:"))
        self.assertIs(descartable.zona, Zone.MANO)       # aún sin pagar
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertIs(descartable.zona, Zone.CEMENTERIO)  # Paso B tras el A
        pasar_ventanas(game)
        self.assertTrue(C.silenciada(game, a))
        self.assertFalse(C.silenciada(game, b))


def avisos_cp060(game):
    return [e for e in game.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-060" in str(e.datos)]


class AvisoCP060(unittest.TestCase):
    """CP-060 (ECL-019 Q2): disparada con objetivo obligatorio sin candidatas
    no se utiliza. Solo auditoría y solo cuando se omite de verdad."""

    def _etb(self, game):
        decl = declaracion_etb([SILENCIAR, ROBAR], "fix:etb")
        decl["objetivos_declaracion"] = [O.ranura("o1")]
        return aliado_etb(game, P0, decl)

    def test_cp060_se_emite_una_vez_solo_auditoria_si_no_hay_candidatas(self):
        game = preparar(97301)
        fuente = self._etb(game)
        jugar_aliado(game, fuente)
        pasar_ventanas(game)
        avisos = avisos_cp060(game)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0].datos["escenario"],
                         "DISPARADA-SIN-OBJETIVO-LEGAL-NO-SE-UTILIZA")
        for jugador in (P0, P1):                      # no se entrega a clientes
            self.assertFalse([e for e in game.eventos_para(jugador)
                              if "CP-060" in str(e)])

    def test_cp060_no_se_emite_con_candidatas(self):
        game = preparar(97302)
        O.aliado(game, P1, 1)
        fuente = self._etb(game)
        jugar_aliado(game, fuente)
        pasar_ventanas(game)
        self.assertEqual(avisos_cp060(game), [])

    def test_cp060_no_se_emite_desde_la_consulta_de_acciones(self):
        game = preparar(97303)
        self._etb(game)
        game.acciones_legales(P0)
        self.assertEqual(avisos_cp060(game), [])


class FormatoDeObjetivos(unittest.TestCase):
    def setUp(self):
        self.game = preparar(97201)

    def test_u1_ref_sin_declaracion_se_rechaza(self):
        with self.assertRaises(GameError):
            self.game._ranuras_de_habilidad({}, [SILENCIAR])

    def test_u1_ranura_sin_uso_se_rechaza(self):
        with self.assertRaises(GameError):
            self.game._ranuras_de_habilidad(
                {"objetivos_declaracion": [O.ranura("o1"), O.ranura("o2")]},
                [SILENCIAR])

    def test_u1_ref_dentro_de_elegir_entre_se_rechaza(self):
        programa = [{"op": "elegir_entre", "clave": "m", "opciones": [
            {"clave": "x", "pasos": [SILENCIAR]}]}]
        with self.assertRaises(GameError):
            self.game._ranuras_de_habilidad(
                {"objetivos_declaracion": [O.ranura("o1")]}, programa)

    def test_u1_verbo_no_admitido_o_parametro_extra_se_rechaza(self):
        for paso in ({"v": "robar", "params": {"carta": {"ref": "o1"}}},
                     {"v": "barajar",
                      "params": {"carta": {"ref": "o1"}, "n": 1}}):
            with self.assertRaises(GameError):
                self.game._ranuras_de_habilidad(
                    {"objetivos_declaracion": [O.ranura("o1")]}, [paso])

    def test_u1_ranuras_validas_se_normalizan_como_las_de_los_talismanes(self):
        ranuras = self.game._ranuras_de_habilidad(
            {"objetivos_declaracion": [O.ranura("o1", filtro="no_oro")]},
            [SILENCIAR])
        self.assertEqual(ranuras[0]["clase"], "carta")
        self.assertEqual(ranuras[0]["filtro"], "no_oro")

    def test_u1_una_disparada_mal_formada_no_se_registra(self):
        game = preparar(97202)
        decl = declaracion_etb([SILENCIAR], "fix:mal")   # ref sin declaración
        decl["objetivos_declaracion"] = [O.ranura("o1"), O.ranura("o2")]
        a = aliado_etb(game, P0, decl)
        with self.assertRaises(GameError):
            game.registrar_habilidades_de(a)


if __name__ == "__main__":
    unittest.main()
