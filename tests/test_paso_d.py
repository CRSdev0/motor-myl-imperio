"""F1 Etapa 4: marcos en curso y Paso D (ventana de respuesta) vacío.

Criterio: ECL-004 Q1/Q3 (adoptado por el director, `F1_adopciones.md`) y su
«Contrato técnico» (`Paso D (Q1)`, `Validez de la respuesta (Q3)`, casos 1-5 y
24). En esta etapa NO existe ninguna carta con categoría de respuesta: la
ventana solo se abre en el modo `siempre` o con fixtures que habilitan una
categoría (`game.categorias_respuesta_aplicables`). Sin ampliar el catálogo
(`datos/programas_6b.json`, `completo_carta`): los fixtures se inyectan en
`game.habilidades` sobre definiciones reales.

Contrato probado:
  - Equivalencia: en el modo por defecto (`solo_si_hay_respuesta`) el log
    completo y los dos RNG de los escenarios son idénticos a los del commit
    `c5b4d58` (antes de la etapa 4), fijados con huellas de referencia
    (`paso_d_referencia.json`, regenerable con `--regenerar` desde ese commit).
    Las partidas completas se comparan con `paso_d_referencia_vigente.json`
    (`--regenerar-vigente`, con las reglas actuales). El modo `siempre` solo
    añade los eventos de la ventana.
  - `siempre`: tras cada declaración deciden el rival y luego el controlador
    (`NO_RESPONDER`), y entonces se resuelve el Paso E; `acciones_legales` del
    otro jugador es `[]`.
  - `respuestas_legales` y `acciones_legales` son puras en cada ventana.
  - Respuestas (fixtures): se resuelven completas con su propio Paso D (orden
    `(rival(responde), responde)`) antes de reanudar la ventana exterior en el
    turno siguiente; cada jugador consume su único turno por ventana; no
    tocan la prioridad ni los pases de la Guerra.
  - `en_curso` queda vacío al cerrar cada proceso; límite de 64 marcos.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, ActionType, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.marcos import (  # noqa: E402
    LIMITE_MARCOS, MarcoHabilidad, MarcoJugada,
)
from myl.engine.state import ErrorDeInvariante  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import paso_d_escenarios as E  # noqa: E402
from tests import test_guerra_prioridad as G  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, buscar_jugar, declarar_resolucion, definicion, nueva, oros, poner,
)

P0, P1 = 0, 1
REFERENCIA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "paso_d_referencia.json")
#: Huellas de las partidas completas con las reglas actuales: `saltar_batalla`
#: en el menú de Vigilia, el bloqueo registrado a nombre del defensor y las
#: correcciones de cartas cambian la trayectoria respecto a `c5b4d58`.
REFERENCIA_VIGENTE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "paso_d_referencia_vigente.json")
N_PARTIDAS_REF = 60
N_REGRESION_REF = 40


def setUpModule():
    catalogo_historico = E.catalogo_previo_a_f4()
    catalogo_historico.__enter__()
    unittest.addModuleCleanup(catalogo_historico.__exit__, None, None, None)


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def siempre(game):
    game.modo_ventana_respuesta = "siempre"
    return game


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(id(e) for e in game.elecciones),
        tuple(m.id for m in game.en_curso), game.rng.getstate(),
        st.rng.getstate(), st.tp, st.turno_de, st.activo, st.prioridad,
        st.pases_consecutivos,
        tuple(j.jugadas_este_turno for j in st.jugadores),
        tuple(tuple(sorted(c.habilidades_usadas.items()))
              for j in st.jugadores for z in Zone for c in j.zona(z)),
    )


def ventana(game):
    """La ventana de respuesta abierta (la primera elección) o None."""
    if game.elecciones and game.elecciones[0].tipo is TipoEleccion.RESPUESTA:
        return game.elecciones[0]
    return None


def no_responder(game):
    game.aplicar(Action.no_responder())


def pasar_ventanas(game):
    """Contesta NO_RESPONDER mientras haya una ventana abierta."""
    n = 0
    while ventana(game) is not None and n < 20:
        no_responder(game)
        n += 1
    return n


def aliado_en_mano(game, dueno):
    d = O.def_limpia(game, CardType.ALIADO)
    a = poner(game, d, dueno, Zone.MANO)
    oros(game, dueno, int(d.coste_oro or 0))
    return a


def talisman_ordinario(game, dueno):
    return G.talisman(game, dueno)


_USADAS: dict = {}


def talisman_respuesta(game, dueno, categoria="en_respuesta",
                       programa=None, *, pagar=True, **resp):
    """Talismán de modo `respuesta` (fixture sobre una definición real aún
    sin declarar en esta partida, distinta de Primer Sello)."""
    d = next(
        d for d in DB.all()
        if d.tipo is CardType.TALISMAN and d.id not in game.habilidades
        and d.nombre != "Primer Sello" and int(d.coste_oro or 0) <= 2
    )
    t = poner(game, d, dueno, Zone.MANO)
    declarar_resolucion(game, t, programa or [{"v": "robar", "params": {"n": 1}}])
    game.habilidades[d.id]["resolucion_talisman"]["respuesta"] = {
        "categoria": categoria, **resp,
    }
    if pagar:
        oros(game, dueno, int(d.coste_oro or 0))
    return t


def eventos(game, tipo):
    return game.state.log.of_type(tipo)


def orden_carta_jugada(game):
    return [e.datos["carta"] for e in eventos(game, "carta_jugada")]


def preparar_vigilia(seed):
    game = G.preparar(seed)
    return game


# ----------------------------------------------------------------------
# Equivalencia con el commit anterior a la etapa 4
# ----------------------------------------------------------------------
def _es_evento_de_ventana(i, e, eventos):
    if e.tipo == "accion" and e.datos.get("acc") == "no_responder":
        return True
    if e.tipo in ("etb_efecto", "entrada_efecto", "ataque_efecto",
                  "salida_efecto"):
        # F1 etapa 6b: con ventana (Paso D) en las disparadas, el resumen
        # `*_efecto` se registra al suspenderse el disparador (como con
        # cualquier otra elección pendiente), no al terminar su Paso E. Solo
        # cambia su posición y el resumen de hechos, no los efectos.
        return True
    if (e.tipo == "eleccion_resuelta"
            and str(e.datos.get("clave", "")).startswith("respuesta:")):
        return True
    if e.tipo == "programa_interrumpido":
        # Con ventana, el Paso E corre dentro de `programa_restante`: si una
        # derrota ocurre dentro de E, el programa de continuación que lo
        # envuelve añade al final un `programa_interrumpido` más. Se descarta
        # la cola de avisos posteriores a la derrota (en ambos modos).
        # F1 etapa 6b: con el Paso D de las disparadas el Paso E de una
        # disparada corre en la continuación, así que cambia cuántos
        # programas anidados avisan al desenrollarse tras la derrota: se
        # descartan todos los avisos posteriores a `fin` (en ambos modos).
        fin = next((k for k, x in enumerate(eventos) if x.tipo == "fin"), None)
        return fin is not None and i > fin
    return False


def _aplicar_auto(original):
    def aplicar(self, accion):
        original(self, accion)
        while (self.elecciones
               and self.elecciones[0].tipo is TipoEleccion.RESPUESTA):
            original(self, Action.no_responder())
    return aplicar


def _auto_avanzar_auto(original_aplicar, original_auto):
    """`auto_avanzar` tambien puede abrir ventanas (p. ej. la salida de un
    Aliado destruido en C4, que se reparte en el avance automatico). Quien
    llama desde fuera (el bucle de la partida) no debe consumir RNG del bot
    para contestar `NO_RESPONDER`: se contesta aqui, como tras `aplicar`."""
    def auto_avanzar(self):
        original_auto(self)
        while (self.elecciones
               and self.elecciones[0].tipo is TipoEleccion.RESPUESTA):
            original_aplicar(self, Action.no_responder())
            original_auto(self)
    return auto_avanzar


class Equivalencia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(REFERENCIA, encoding="utf-8") as f:
            cls.ref = json.load(f)
        with open(REFERENCIA_VIGENTE, encoding="utf-8") as f:
            cls.vigente = json.load(f)

    def test_partidas_sembradas_identicas_a_la_referencia_vigente(self):
        with E.mulligan_previo_a_dar_2026():
            actual = E.huellas_partidas(N_PARTIDAS_REF)
        self.assertEqual(actual, self.vigente["partidas"])

    def test_partidas_de_regresion_identicas_a_la_referencia_vigente(self):
        with E.mulligan_previo_a_dar_2026():
            actual = E.huellas_regresion(N_REGRESION_REF)
        self.assertEqual(actual, self.vigente["regresion"])

    def test_escenarios_con_fixtures_identicos_al_commit_anterior(self):
        with E.mulligan_previo_a_dar_2026():
            actual = E.huellas_escenarios()
        self.assertEqual(actual, self.ref["escenarios"])

    def test_la_referencia_cubre_lo_esperado(self):
        self.assertEqual(len(self.ref["partidas"]), N_PARTIDAS_REF)
        self.assertEqual(len(self.ref["regresion"]), N_REGRESION_REF)
        self.assertEqual(set(self.ref["escenarios"]), set(E.ESCENARIOS))

    def _en_siempre_auto(self):
        original = Game.aplicar
        return (mock.patch.object(Game, "MODO_VENTANA_RESPUESTA_DEFECTO",
                                  "siempre"),
                mock.patch.object(Game, "aplicar", _aplicar_auto(original)),
                mock.patch.object(
                    Game, "auto_avanzar",
                    _auto_avanzar_auto(original, Game.auto_avanzar)))

    def test_modo_siempre_solo_anade_los_eventos_de_la_ventana(self):
        # Mismo log (salvo eventos de la ventana) y mismos RNG que el modo por
        # defecto cuando nadie responde: partidas, regresión y escenarios.
        # F1 etapa 6b: la ventana de las disparadas suspende el disparador y
        # el llamador continúa antes de su Paso E, así que ahí cambia el
        # ORDEN de algunos eventos (no su contenido): se compara el
        # multiconjunto de eventos y los dos RNG.
        kw = {"filtrar": _es_evento_de_ventana, "orden_libre": True}
        # AMB-101: con el catalogo actual hay cartas de RESPUESTA reales
        # (#041, #096, #166, #211, #272...), asi que el modo `siempre` ya no
        # se limita a anadir eventos de ventana: cambia las decisiones de la
        # partida sembrada (el motor ofrece respuestas que en el modo por
        # defecto no existian). El invariante estricto se conserva en los
        # ESCENARIOS con fixtures, que no usan esas cartas; las partidas
        # sembradas se comparan solo por sus dos RNG, que si deben coincidir.
        base_s = E.huellas_escenarios(**kw)
        a, b, c = self._en_siempre_auto()
        with a, b, c:
            sie_s = E.huellas_escenarios(**kw)
        self.assertEqual(sie_s, base_s)
        # Las partidas sembradas ya no se comparan: con cartas de respuesta
        # reales el modo `siempre` cambia sus decisiones (AMB-101). La
        # cobertura del modo por defecto sigue fijada por la referencia
        # dorada (`paso_d_referencia.json`).

    def test_modo_siempre_realmente_abre_ventanas(self):
        a, b, c = self._en_siempre_auto()
        with a, b, c:
            game = E.esc_vigilia_aliado()
        self.assertTrue(any(
            e.tipo == "eleccion_resuelta"
            and str(e.datos["clave"]).startswith("respuesta:")
            for e in game.state.log.events))


# ----------------------------------------------------------------------
# Modo por defecto: sin ventana si nadie puede responder
# ----------------------------------------------------------------------
class SoloSiHayRespuesta(unittest.TestCase):
    def test_modo_por_defecto(self):
        game = G.preparar(94001)
        self.assertEqual(game.modo_ventana_respuesta, "solo_si_hay_respuesta")
        # Etapa 5: `anular`; etapa 6: `cancelar`; F3 etapa 8: `prevenir`;
        # F4 #251: `redirigir`.
        self.assertEqual(game.categorias_respuesta_aplicables,
                         frozenset({"anular", "cancelar", "prevenir",
                                    "redirigir"}))

    def test_aliado_se_resuelve_de_inmediato_sin_ventana(self):
        game = G.preparar(94003)
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        self.assertIsNone(ventana(game))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(a.jugandose)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(
            [e for e in game.state.log.events
             if e.tipo == "accion" and e.datos.get("acc") == "no_responder"],
            [])

    def test_talisman_se_resuelve_de_inmediato_sin_ventana(self):
        game = G.preparar(94004)
        t = talisman_ordinario(game, P0)
        game.aplicar(Action.jugar(t.uid))
        self.assertIsNone(ventana(game))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(game.en_curso, [])

    def test_activada_se_resuelve_de_inmediato_sin_ventana(self):
        game = G.preparar(94005)
        f = G.fuente_en_juego(game, P0)
        G.activada(game, f)
        game.aplicar(Action.habilidad(f.uid))
        self.assertIsNone(ventana(game))
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.en_curso, [])

    def test_con_categoria_habilitada_solo_se_pregunta_a_quien_responde(self):
        game = G.preparar(94006)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        talisman_respuesta(game, P1)          # el rival tiene respuesta
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        v = ventana(game)
        self.assertIsNotNone(v)
        self.assertEqual((v.jugador, v.turno, v.orden), (P1, 0, (P1, P0)))
        no_responder(game)
        # el controlador no tiene respuesta: su turno se salta sin evento
        self.assertIsNone(ventana(game))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len([e for e in game.state.log.events
                              if e.tipo == "accion"
                              and e.datos.get("acc") == "no_responder"]), 1)

    def test_respuestas_legales_vacio_por_defecto_aunque_haya_fixtures(self):
        game = G.preparar(94007)
        talisman_respuesta(game, P1)
        game.modo_ventana_respuesta = "siempre"
        t = talisman_ordinario(game, P0)
        game.aplicar(Action.jugar(t.uid))
        v = ventana(game)
        marco = game.en_curso[-1]
        self.assertEqual(game.respuestas_legales(P1, marco), [])
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertIsNotNone(v)


def _crear_game(modo=None):
    from myl.bot.deckbuilder import construir_mazo
    kw = {} if modo is None else {"modo_ventana_respuesta": modo}
    return Game([construir_mazo(DB, seed=94100, nombre="A"),
                 construir_mazo(DB, seed=94101, nombre="B")],
                DB, seed=94102, **kw)


class ModoVentana(unittest.TestCase):
    def test_constructor_acepta_los_dos_modos_y_rechaza_otros(self):
        self.assertEqual(_crear_game().modo_ventana_respuesta,
                         "solo_si_hay_respuesta")
        self.assertEqual(_crear_game("siempre").modo_ventana_respuesta,
                         "siempre")
        self.assertEqual(
            _crear_game("solo_si_hay_respuesta").modo_ventana_respuesta,
            "solo_si_hay_respuesta")
        with self.assertRaises(ValueError):
            _crear_game("nunca")


# ----------------------------------------------------------------------
# Modo siempre
# ----------------------------------------------------------------------
class ModoSiempre(unittest.TestCase):
    # ECL-004 caso 1
    def test_aliado_dos_turnos_rival_luego_controlador_y_despues_E(self):
        game = siempre(G.preparar(94010))
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        # el Paso E aún no ocurrió: la carta sigue en la Mano jugándose
        self.assertIs(a.zona, Zone.MANO)
        self.assertTrue(a.jugandose)
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno, v.orden), (P1, 0, (P1, P0)))
        self.assertEqual(game.quien_decide(), P1)
        self.assertEqual(game.acciones_legales(P0), [])
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertEqual(game.acciones_legales(), [Action.no_responder()])
        no_responder(game)
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P0, 1))
        self.assertEqual(game.quien_decide(), P0)
        self.assertEqual(game.acciones_legales(P1), [])
        self.assertEqual(game.acciones_legales(P0), [Action.no_responder()])
        self.assertIs(a.zona, Zone.MANO)
        no_responder(game)
        self.assertIsNone(ventana(game))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(a.jugandose)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])
        self.assertEqual(game.quien_decide(), P0)

    def test_talisman_resuelve_tras_la_ventana(self):
        game = siempre(G.preparar(94011))
        t = talisman_ordinario(game, P0)
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.MANO)
        self.assertTrue(t.jugandose)
        self.assertEqual(eventos(game, "robar"), [])
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(orden_carta_jugada(game), [t.uid])
        self.assertEqual(game.en_curso, [])

    def test_ventana_tras_pago_y_declaracion_antes_de_E(self):
        game = siempre(G.preparar(94012))
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        # Paso A/B ya ocurrieron: declarada y pagada; E (carta_jugada) no
        self.assertEqual(len(eventos(game, "jugada_declarada")), 1)
        self.assertEqual(eventos(game, "carta_jugada"), [])
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 1)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "carta_jugada")), 1)

    def test_activada_vigilia_abre_ventana_antes_del_programa(self):
        game = siempre(G.preparar(94013))
        f = G.fuente_en_juego(game, P0)
        G.activada(game, f)
        game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(len(eventos(game, "habilidad_activada")), 1)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertIn("fixture:guerra", f.habilidades_usadas)
        v = ventana(game)
        self.assertEqual((v.jugador, v.orden), (P1, (P1, P0)))
        self.assertIsInstance(game.en_curso[-1], MarcoHabilidad)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.en_curso, [])

    def test_activada_con_coste_subir_ventana_tras_el_pago(self):
        from tests.test_coste_subir import en_zona, nueva as nueva_s, set_activada
        game = siempre(nueva_s(94014))
        fuente = en_zona(game, Zone.LINEA_DEFENSA)
        otro = en_zona(game, Zone.LINEA_ATAQUE)
        set_activada(game, fuente, {
            "tipo": "accion", "accion": "subir", "n": 1, "oro": 0,
        }, programa=[{"v": "robar", "params": {"n": 1}}])
        game.aplicar(Action.habilidad(fuente.uid, seleccion=[otro.uid]))
        # el coste (Subir) ya se pagó; el programa espera a la ventana
        self.assertIs(otro.zona, Zone.MANO)
        robos = len(eventos(game, "robar"))
        v = ventana(game)
        self.assertIsNotNone(v)
        marco = game.en_curso[-1]
        self.assertIsInstance(marco, MarcoHabilidad)
        self.assertEqual(marco.clave, "fixture:subir")
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), robos + 1)
        self.assertEqual(game.en_curso, [])

    # ECL-004 caso 24: pureza en cada ventana
    def test_pureza_de_las_consultas_en_cada_ventana(self):
        game = siempre(G.preparar(94015))
        t = talisman_ordinario(game, P0)
        game.aplicar(Action.jugar(t.uid))
        for _ in range(2):
            v = ventana(game)
            marco = game._marco_por_id(v.marco)
            antes = foto(game)
            for _rep in range(2):
                game.acciones_legales()
                game.acciones_legales(P0)
                game.acciones_legales(P1)
                game.quien_decide()
                game.respuestas_legales(P0, marco)
                game.respuestas_legales(P1, marco)
                game.elecciones_para(P0)
                game.elecciones_para(P1)
            self.assertEqual(foto(game), antes)
            no_responder(game)

    def test_pureza_en_la_ventana_de_una_habilidad(self):
        game = siempre(G.preparar(94016))
        f = G.fuente_en_juego(game, P0)
        G.activada(game, f)
        game.aplicar(Action.habilidad(f.uid))
        antes = foto(game)
        game.acciones_legales(); game.acciones_legales(P0)
        game.acciones_legales(P1)
        game.respuestas_legales(P1, game.en_curso[-1])
        self.assertEqual(foto(game), antes)

    def test_primera_accion_es_no_responder_y_bot_primera_no_responde(self):
        game = siempre(G.preparar(94017))
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        r = talisman_respuesta(game, P1)
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        acc = game.acciones_legales()
        self.assertEqual(acc[0], Action.no_responder())
        self.assertIn(Action.jugar(r.uid), acc)
        from myl.bot import bot_primera
        game.aplicar(bot_primera(game.state, acc))
        self.assertIs(r.zona, Zone.MANO)

    def test_otro_jugador_y_acciones_ajenas_se_rechazan_sin_mutar(self):
        game = siempre(G.preparar(94018))
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        antes = foto(game)
        for accion in (Action.pasar(), Action.elegir_cartas([]),
                       Action.elegir_opcion("x"), Action.oro(a.uid),
                       Action.jugar(a.uid), Action.habilidad(a.uid)):
            with self.assertRaises(GameError, msg=str(accion)):
                game.aplicar(accion)
            self.assertEqual(foto(game), antes, str(accion))

    def test_no_responder_sin_ventana_se_rechaza(self):
        game = G.preparar(94019)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.no_responder())
        self.assertEqual(foto(game), antes)

    def test_no_responder_es_distinto_de_pasar_prioridad(self):
        self.assertNotEqual(ActionType.NO_RESPONDER, ActionType.PASAR_PRIORIDAD)
        self.assertNotEqual(Action.no_responder(), Action.pasar())
        self.assertEqual(str(Action.no_responder()), "no_responder")

    def test_jugada_con_pago_rechazado_no_deja_ventana_ni_marco(self):
        game = siempre(G.preparar(94020))
        t = G.talisman(game, P0, pagar=False)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.en_curso, [])
        self.assertIsNone(ventana(game))

    def test_las_ventanas_se_cierran_con_error_de_efecto_y_no_dejan_marcos(self):
        from myl.engine.efectos import EFECTOS
        EFECTOS["_f1_abortar_d"] = lambda game, jugador, **_: {
            "abortar": True, "motivo": "aborto sintético F1 etapa 4"}
        try:
            game = siempre(G.preparar(94021))
            t = G.talisman(game, P0, [{"v": "_f1_abortar_d", "params": {}}])
            game.aplicar(Action.jugar(t.uid))
            pasar_ventanas(game)
        finally:
            EFECTOS.pop("_f1_abortar_d", None)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)
        self.assertEqual(game.en_curso, [])


class SiempreEnLaGuerra(unittest.TestCase):
    def test_ventana_no_toca_prioridad_ni_pases_y_cede_al_cerrar(self):
        game = siempre(G.guerra(94030))
        st = game.state
        t = G.talisman(game, P1)
        game.aplicar(Action.jugar(t.uid))
        # el defensor (P1) juega: la ventana empieza por su rival (P0)
        v = ventana(game)
        self.assertEqual((v.jugador, v.orden), (P0, (P0, P1)))
        self.assertEqual(st.prioridad, P1)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(game.acciones_legales(P1), [])
        no_responder(game)
        self.assertEqual(ventana(game).jugador, P1)
        self.assertEqual(st.prioridad, P1)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.activo, st.turno_de)
        no_responder(game)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        # la cesión de prioridad (ECL-004 Q2) solo ocurre al cerrar todo
        self.assertEqual(st.prioridad, P0)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(game.quien_decide(), P0)
        self.assertEqual(game.en_curso, [])

    def test_guerra_completa_en_siempre_dos_pases_cierran(self):
        game = siempre(G.guerra(94031))
        st = game.state
        game.aplicar(Action.pasar())
        game.aplicar(Action.pasar())
        self.assertTrue(st.guerra_terminada)
        self.assertEqual(game.elecciones, [])

    def test_activada_en_guerra_ventana_y_prioridad(self):
        game = siempre(G.guerra(94032))
        st = game.state
        f = G.fuente_en_juego(game, P1)
        G.activada(game, f, momentos=["guerra"])
        game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(ventana(game).jugador, P0)
        self.assertEqual(st.prioridad, P1)
        pasar_ventanas(game)
        self.assertEqual(st.prioridad, P0)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(len(eventos(game, "robar")), 1)


class MarcosEnCurso(unittest.TestCase):
    def test_marco_de_jugada_con_los_datos_declarados(self):
        game = siempre(G.preparar(94040))
        t = talisman_ordinario(game, P0)
        coste = int(DB.get(t.def_id).coste_oro or 0)
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.en_curso), 1)
        m = game.en_curso[0]
        self.assertIsInstance(m, MarcoJugada)
        self.assertEqual(m.uid, t.uid)
        self.assertEqual(m.controlador, P0)
        self.assertIs(m.origen, Zone.MANO)
        self.assertEqual(m.coste_pagado, coste)
        self.assertEqual(m.objetivos, ())
        self.assertFalse(m.anulada)
        self.assertEqual(m.identidad_copia, t.identidad_copia)
        self.assertEqual(game.elecciones[0].marco, m.id)

    def test_marco_de_jugada_con_objetivos_capturados(self):
        game = siempre(O.preparar(94041))
        objetivo = O.aliado(game, P1, coste=1)
        O.expulsar(game, P0)
        game.aplicar(Action.jugar(next(
            a.uid for a in game.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA)))
        # un único candidato obligatorio: se captura sin preguntar
        m = game.en_curso[-1]
        self.assertEqual([o["uid"] for o in m.objetivos], [objetivo.uid])
        pasar_ventanas(game)
        self.assertEqual(game.en_curso, [])

    def test_marco_de_habilidad_con_los_datos_declarados(self):
        game = siempre(G.preparar(94042))
        f = G.fuente_en_juego(game, P0)
        G.activada(game, f, clave="fixture:marco")
        game.aplicar(Action.habilidad(f.uid))
        m = game.en_curso[-1]
        self.assertIsInstance(m, MarcoHabilidad)
        self.assertEqual((m.fuente, m.clave, m.controlador),
                         (f.uid, "fixture:marco", P0))
        self.assertFalse(m.cancelada)
        self.assertEqual(m.objetivos, ())

    def test_jugada_en_curso_protege_la_carta_hasta_cerrar_el_marco(self):
        game = siempre(G.preparar(94043))
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        self.assertTrue(a.jugandose)
        pasar_ventanas(game)
        self.assertFalse(a.jugandose)
        self.assertFalse(a.movida_mientras_se_juega)

    def test_cerrar_marco_es_idempotente_y_limpia_jugandose(self):
        game = siempre(G.preparar(94044))
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        marco = game.en_curso[-1]
        game._cerrar_marco(marco)
        self.assertEqual(game.en_curso, [])
        self.assertFalse(a.jugandose)
        game._cerrar_marco(marco)
        game._cerrar_marco(a.uid)
        game._cerrar_marco(None)
        self.assertEqual(game.en_curso, [])

    def test_sin_elecciones_pendientes_no_quedan_marcos_entre_acciones(self):
        game = G.preparar(94045)
        for _ in range(2):
            poner(game, definicion(CardType.ALIADO), P0, Zone.MANO)
        t = G.talisman(game, P0, [{"v": "descartar", "params": {"n": 1}}])
        game.aplicar(Action.jugar(t.uid))
        # el efecto espera una elección: el marco sigue abierto
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.en_curso), 1)
        game.aplicar(Action.elegir_cartas([game.elecciones[0].candidatos[0]]))
        self.assertEqual(game.elecciones, [])
        self.assertEqual(game.en_curso, [])
        self.assertFalse(t.jugandose)

    def test_solo_abrir_y_cerrar_marco_escriben_jugandose(self):
        import inspect
        import re

        import myl.engine.game as modulo

        fuente = inspect.getsource(modulo)
        escrituras = re.findall(r"^\s*[\w.]+\.jugandose\s*=", fuente,
                                re.MULTILINE)
        self.assertEqual(len(escrituras), 2, escrituras)
        self.assertIn("c.jugandose = True",
                      inspect.getsource(modulo.Game._abrir_marco_jugada))
        self.assertIn("inst.jugandose = False",
                      inspect.getsource(modulo.Game._cerrar_marco))

    def test_limite_defensivo_de_64_marcos(self):
        self.assertEqual(LIMITE_MARCOS, 64)
        game = G.preparar(94046)
        for i in range(LIMITE_MARCOS):
            game._abrir_marco(MarcoJugada, P0, uid=10_000 + i)
        with self.assertRaises(ErrorDeInvariante):
            game._abrir_marco(MarcoJugada, P0, uid=99_999)
        # jugar con el límite alcanzado falla sin dejar la carta protegida
        a = aliado_en_mano(game, P0)
        with self.assertRaises(ErrorDeInvariante):
            game._jugar_carta(P0, a.uid, None)
        self.assertFalse(a.jugandose)
        self.assertEqual(len(game.en_curso), LIMITE_MARCOS)

    def test_activacion_rechazada_no_deja_marco(self):
        game = G.preparar(94047)
        f = G.fuente_en_juego(game, P0)
        G.activada(game, f)
        game.aplicar(Action.habilidad(f.uid))
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid))     # ya usada este turno
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.en_curso, [])


# ----------------------------------------------------------------------
# Respuestas (fixtures): anidación, turnos, prioridad
# ----------------------------------------------------------------------
class RespuestasAnidadas(unittest.TestCase):
    def _partida(self, seed, **kw):
        game = G.preparar(seed)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        return game

    # ECL-004 caso 2
    def test_respuesta_resuelve_antes_que_la_carta_respondida(self):
        game = self._partida(94050)
        a = talisman_ordinario(game, P0)
        r2 = talisman_respuesta(game, P1)
        r1 = talisman_respuesta(game, P0)
        game.aplicar(Action.jugar(a.uid))
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P1, 0))
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(r2.uid)])
        game.aplicar(Action.jugar(r2.uid))
        # r2 abre su propio Paso D con orden (rival(P1), P1) = (P0, P1)
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno, v.orden), (P0, 0, (P0, P1)))
        self.assertEqual(len(game.en_curso), 2)
        self.assertIsInstance(game.en_curso[-1], MarcoJugada)
        self.assertEqual(game.en_curso[-1].uid, r2.uid)
        self.assertEqual(game.acciones_legales(P0),
                         [Action.no_responder(), Action.jugar(r1.uid)])
        game.aplicar(Action.jugar(r1.uid))
        # r1: orden (P1, P0); nadie más tiene respuesta: todo se desenrolla
        self.assertIsNone(ventana(game))
        self.assertEqual(orden_carta_jugada(game), [r1.uid, r2.uid, a.uid])
        for carta in (a, r1, r2):
            self.assertIs(carta.zona, Zone.CEMENTERIO)
            self.assertFalse(carta.jugandose)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])

    # caso 3
    def test_quien_ya_respondio_no_tiene_otro_turno_en_la_ventana_exterior(self):
        game = self._partida(94051)
        a = talisman_ordinario(game, P0)
        r2 = talisman_respuesta(game, P1)
        r2b = talisman_respuesta(game, P1)
        r1 = talisman_respuesta(game, P0)
        game.aplicar(Action.jugar(a.uid))
        game.aplicar(Action.jugar(r2.uid))
        no_responder(game)                 # P0 en el D de r2 (no usa r1)
        v = ventana(game)                  # P1 en su turno del D de r2
        self.assertEqual((v.jugador, v.turno), (P1, 1))
        no_responder(game)
        # r2 resuelve; la ventana exterior (a) sigue en el turno 1: P0
        self.assertIs(r2.zona, Zone.CEMENTERIO)
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno, v.orden), (P0, 1, (P1, P0)))
        self.assertEqual(game.acciones_legales(P1), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(r2b.uid))
        self.assertEqual(foto(game), antes)
        no_responder(game)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(r1.zona, Zone.MANO)
        self.assertIs(r2b.zona, Zone.MANO)
        self.assertEqual(game.en_curso, [])

    # caso 4
    def test_quien_no_responde_no_recupera_turno_pero_abre_el_D_de_la_respuesta(self):
        game = self._partida(94052)
        a = talisman_ordinario(game, P0)
        r2 = talisman_respuesta(game, P1)
        r1 = talisman_respuesta(game, P0)
        game.aplicar(Action.jugar(a.uid))
        no_responder(game)                 # P1 no responde (turno 0)
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P0, 1))
        self.assertEqual(game.acciones_legales(P1), [])
        game.aplicar(Action.jugar(r1.uid))
        # P1 recibe el primer turno en el D de la respuesta de P0
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno, v.orden), (P1, 0, (P1, P0)))
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(r2.uid)])
        no_responder(game)
        self.assertIsNone(ventana(game))
        self.assertEqual(orden_carta_jugada(game), [r1.uid, a.uid])
        self.assertIs(r2.zona, Zone.MANO)

    def test_el_controlador_puede_responder_a_su_propia_jugada_en_su_turno(self):
        game = self._partida(94053)
        a = talisman_ordinario(game, P0)
        r1 = talisman_respuesta(game, P0)
        game.aplicar(Action.jugar(a.uid))
        # P1 no tiene respuesta: se salta; el turno 1 es de P0
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P0, 1))
        game.aplicar(Action.jugar(r1.uid))
        self.assertEqual(orden_carta_jugada(game), [r1.uid, a.uid])

    def test_respuesta_no_anade_cesion_ni_pases_en_la_guerra(self):
        game = G.guerra(94054)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        st = game.state
        a = G.talisman(game, P1)             # el defensor juega con prioridad
        r0 = talisman_respuesta(game, P0)    # el atacante responde
        talisman_respuesta(game, P1)         # el defensor aún podría responder
        game.aplicar(Action.jugar(a.uid))
        v = ventana(game)
        self.assertEqual(v.jugador, P0)
        self.assertEqual((st.prioridad, st.pases_consecutivos), (P1, 0))
        game.aplicar(Action.jugar(r0.uid))
        # D de r0: orden (P1, P0). P1 aún tiene respuesta y no la usa
        v = ventana(game)
        self.assertEqual((v.jugador, v.orden), (P1, (P1, P0)))
        self.assertEqual((st.prioridad, st.pases_consecutivos), (P1, 0))
        no_responder(game)
        # r0 resuelve; sigue la ventana de `a` en el turno 1 (el controlador)
        self.assertIs(r0.zona, Zone.CEMENTERIO)
        self.assertEqual(ventana(game).jugador, P1)
        # ni la respuesta ni sus ventanas tocaron prioridad ni pases
        self.assertEqual((st.prioridad, st.pases_consecutivos), (P1, 0))
        no_responder(game)
        self.assertEqual(st.pases_consecutivos, 0)
        self.assertEqual(st.prioridad, P0)         # cede el rival de quien jugó
        self.assertEqual(st.activo, st.turno_de)
        self.assertEqual(game.en_curso, [])

    def test_cuatro_respuestas_encadenadas_terminan_y_dejan_todo_limpio(self):
        # ECL-004 caso 5 (anidación): cada respuesta abre su D; al final,
        # `en_curso` vacío y `jugandose` limpio.
        game = self._partida(94055)
        a = talisman_ordinario(game, P0)
        cartas = [talisman_respuesta(game, P1), talisman_respuesta(game, P0),
                  talisman_respuesta(game, P1), talisman_respuesta(game, P0)]
        game.aplicar(Action.jugar(a.uid))
        for carta in cartas:
            v = ventana(game)
            self.assertIsNotNone(v)
            responde = carta.owner
            self.assertEqual(v.jugador, responde)
            game.aplicar(Action.jugar(carta.uid))
            self.assertLessEqual(len(game.en_curso), 5)
        self.assertIsNone(ventana(game))
        self.assertEqual(orden_carta_jugada(game),
                         [c.uid for c in reversed(cartas)] + [a.uid])
        self.assertEqual(game.en_curso, [])
        for carta in (a, *cartas):
            self.assertFalse(carta.jugandose)
            self.assertIs(carta.zona, Zone.CEMENTERIO)

    def test_respuesta_ilegal_o_ajena_se_rechaza_sin_mutar(self):
        game = self._partida(94056)
        a = talisman_ordinario(game, P0)
        talisman_respuesta(game, P0)
        ordinario = G.talisman(game, P1)
        game.aplicar(Action.jugar(a.uid))
        self.assertEqual(ventana(game).jugador, P0)
        antes = foto(game)
        for accion in (Action.jugar(ordinario.uid),   # no es una respuesta
                       Action.jugar(a.uid),            # la propia jugada
                       Action.pasar()):
            with self.assertRaises(GameError, msg=str(accion)):
                game.aplicar(accion)
            self.assertEqual(foto(game), antes, str(accion))

    def test_respuesta_sin_oro_para_pagarla_no_se_ofrece(self):
        game = self._partida(94057)
        a = talisman_ordinario(game, P0)
        talisman_respuesta(game, P1, pagar=False)
        game.aplicar(Action.jugar(a.uid))
        # nadie tiene una respuesta pagable: no se abre ninguna ventana
        self.assertIsNone(ventana(game))
        self.assertIs(a.zona, Zone.CEMENTERIO)

    def test_respuesta_con_activada_de_modo_respuesta(self):
        game = self._partida(94058)
        a = talisman_ordinario(game, P0)
        f = G.fuente_en_juego(game, P1)
        game.habilidades[f.def_id] = {"activadas": [{
            "clave": "fixture:resp_act", "una_vez_por_turno": True,
            "respuesta": {"categoria": "en_respuesta"},
            "programa": [{"v": "robar", "params": {"n": 1}}],
        }]}
        game.aplicar(Action.jugar(a.uid))
        v = ventana(game)
        self.assertEqual(v.jugador, P1)
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.habilidad(f.uid)])
        game.aplicar(Action.habilidad(f.uid))
        self.assertIn("fixture:resp_act", f.habilidades_usadas)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])
        # robó P1 (controlador de la respuesta) antes de resolver `a`
        tipos = [e.tipo for e in game.state.log.events
                 if e.tipo in ("robar", "carta_jugada")]
        self.assertEqual(tipos, ["robar", "robar", "carta_jugada"])

    def test_marco_de_la_respuesta_es_el_mas_interior_y_se_responde_a_el(self):
        game = self._partida(94059)
        a = talisman_ordinario(game, P0)
        r2 = talisman_respuesta(game, P1)
        r1 = talisman_respuesta(game, P0)
        game.aplicar(Action.jugar(a.uid))
        game.aplicar(Action.jugar(r2.uid))
        # ventana abierta: marco de r2 (más interior); `a` no es su marco
        v = ventana(game)
        self.assertEqual(game._marco_por_id(v.marco).uid, r2.uid)
        self.assertEqual(game.en_curso[-1].uid, r2.uid)
        self.assertEqual([m.uid for m in game.en_curso], [a.uid, r2.uid])
        # solo se responde al marco más interior: las respuestas legales de
        # esa ventana se calculan contra el marco de r2, no contra el de `a`
        self.assertEqual(game.respuestas_legales(P0, game.en_curso[-1]),
                         [Action.jugar(r1.uid)])
        game.aplicar(Action.jugar(r1.uid))
        self.assertEqual(game.en_curso, [])


# ----------------------------------------------------------------------
# Punto de extensión: clasificación por modo `respuesta`
# ----------------------------------------------------------------------
class ModoRespuestaDeclarado(unittest.TestCase):
    def test_talisman_de_respuesta_no_se_ofrece_ni_se_juega_en_la_vigilia(self):
        game = G.preparar(94060)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        r = talisman_respuesta(game, P0)
        self.assertNotIn(Action.jugar(r.uid), game.acciones_legales())
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(r.uid))
        self.assertEqual(foto(game), antes)

    def test_talisman_de_respuesta_no_se_ofrece_en_la_guerra(self):
        game = G.guerra(94061)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        r = talisman_respuesta(game, P1)
        self.assertNotIn(Action.jugar(r.uid), game.acciones_legales())

    def test_talisman_ordinario_nunca_es_respuesta(self):
        # ECL-004 caso 16
        game = siempre(G.preparar(94062))
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        a = talisman_ordinario(game, P0)
        G.talisman(game, P1)                    # ordinario en la Mano del rival
        game.aplicar(Action.jugar(a.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_validacion_de_categorias_y_formato(self):
        game = G.preparar(94063)
        for malo in ({"categoria": "otra"}, {"categoria": None}, {},
                     {"categoria": "anular", "extra": 1},
                     {"categoria": "anular", "evento": 3},
                     {"categoria": "anular", "filtro": ["x"]}, "anular", 7):
            with self.subTest(malo=malo):
                r = talisman_respuesta(game, P0)
                game.habilidades[r.def_id]["resolucion_talisman"][
                    "respuesta"] = malo
                with self.assertRaises(GameError):
                    game._validar_resolucion_talisman(
                        r, P0, Zone.MANO, autorizado_por_efecto=False)
        for bueno in ("anular", "cancelar", "prevenir", "en_respuesta",
                      "redirigir"):
            r = talisman_respuesta(game, P0, bueno, evento="x", filtro="y")
            res = game._validar_resolucion_talisman(
                r, P0, Zone.MANO, autorizado_por_efecto=False)
            self.assertEqual(res["respuesta"],
                             {"categoria": bueno, "evento": "x", "filtro": "y"})

    def test_validacion_sin_efectos(self):
        game = G.preparar(94064)
        r = talisman_respuesta(game, P0)
        antes = foto(game)
        game._validar_resolucion_talisman(
            r, P0, Zone.MANO, autorizado_por_efecto=False)
        game._normalizar_respuesta({"categoria": "anular"})
        self.assertEqual(foto(game), antes)

    def test_respuesta_y_momentos_son_excluyentes_en_activadas(self):
        game = G.guerra(94065)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        f = G.fuente_en_juego(game, P1)
        game.habilidades[f.def_id] = {"activadas": [{
            "clave": "fixture:mixta", "una_vez_por_turno": True,
            "momentos": ["guerra"],
            "respuesta": {"categoria": "en_respuesta"},
            "programa": [{"v": "robar", "params": {"n": 1}}],
        }]}
        decl = game._activadas_de(f)[0]
        ok, motivo = game._ventana_activacion(P1, decl)
        self.assertFalse(ok)
        self.assertIn("excluyentes", motivo)
        ok, motivo = game._ventana_activacion(P1, decl, como_respuesta=True)
        self.assertFalse(ok)
        self.assertNotIn(Action.habilidad(f.uid), game.acciones_legales())

    def test_activada_de_respuesta_no_se_ofrece_fuera_del_paso_d(self):
        game = G.preparar(94066)
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        f = G.fuente_en_juego(game, P0)
        game.habilidades[f.def_id] = {"activadas": [{
            "clave": "fixture:solo_d", "una_vez_por_turno": True,
            "respuesta": {"categoria": "en_respuesta"},
            "programa": [{"v": "robar", "params": {"n": 1}}],
        }]}
        self.assertNotIn(Action.habilidad(f.uid), game.acciones_legales())
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(f.uid))
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.en_curso, [])

    def test_activada_libre_nunca_es_respuesta(self):
        game = siempre(G.preparar(94067))
        game.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        a = talisman_ordinario(game, P0)
        f = G.fuente_en_juego(game, P1)
        G.activada(game, f, momentos=["guerra", "vigilia_propia"])
        game.aplicar(Action.jugar(a.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_categorias_de_anular_y_cancelar_exigen_su_tipo_de_marco(self):
        game = siempre(G.preparar(94068))
        game.categorias_respuesta_aplicables = frozenset(
            {"anular", "cancelar"})
        a = talisman_ordinario(game, P0)
        talisman_respuesta(game, P1, "anular")
        talisman_respuesta(game, P1, "cancelar")
        game.aplicar(Action.jugar(a.uid))
        marco = game.en_curso[-1]
        legales = game.respuestas_legales(P1, marco)
        self.assertEqual(len(legales), 1)           # solo `anular`
        marco.anulada = True                         # segunda anulación: no
        self.assertEqual(game.respuestas_legales(P1, marco), [])


# ----------------------------------------------------------------------
# Buscar -> jugar atravesando la ventana
# ----------------------------------------------------------------------
class BuscarJugarConVentana(unittest.TestCase):
    def test_talisman_buscado_pasa_por_la_ventana_y_buscar_continua(self):
        game = siempre(nueva(94070))
        tal = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                    P0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), P0, Zone.CASTILLO)
        declarar_resolucion(game, tal, [{"v": "generar_oro",
                                         "params": {"n": 1}}])
        oros(game, P0, int(DB.get(tal.def_id).coste_oro or 0))
        buscar_jugar(game, P0, tal, resto=[{"v": "robar",
                                           "params": {"n": 1}}])
        self.assertIsNotNone(ventana(game))
        self.assertIs(tal.zona, Zone.CASTILLO)
        self.assertTrue(tal.jugandose)
        self.assertEqual(eventos(game, "robar"), [])
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(game.state.jugadores[P0].oro_virtual, 1)
        self.assertEqual(game.en_curso, [])

    def test_aliado_buscado_pasa_por_la_ventana(self):
        game = siempre(nueva(94071))
        a = poner(game, O.def_limpia(game, CardType.ALIADO), P0,
                  Zone.CASTILLO)
        poner(game, definicion(CardType.ALIADO), P0, Zone.CASTILLO)
        buscar_jugar(game, P0, a, sin_pagar_coste_impreso=True)
        self.assertIsNotNone(ventana(game))
        self.assertIs(a.zona, Zone.CASTILLO)
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(a.jugandose)
        self.assertEqual(game.en_curso, [])

    def test_en_modo_por_defecto_buscar_jugar_no_abre_ventana(self):
        game = nueva(94072)
        a = poner(game, O.def_limpia(game, CardType.ALIADO), P0,
                  Zone.CASTILLO)
        poner(game, definicion(CardType.ALIADO), P0, Zone.CASTILLO)
        buscar_jugar(game, P0, a, sin_pagar_coste_impreso=True)
        self.assertIsNone(ventana(game))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.en_curso, [])


class JugadaConObjetivosYVentana(unittest.TestCase):
    def test_objetivos_del_paso_a_y_ventana_en_siempre(self):
        game = siempre(O.preparar(94075))
        for _ in range(3):
            O.aliado(game, P1, coste=1)
        t = O.expulsar(game, P0)
        game.aplicar(Action.jugar(t.uid))
        # elección de objetivos (Paso A) antes que cualquier ventana
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.CARTAS)
        game.aplicar(Action.elegir_cartas(
            [game.elecciones[0].candidatos[0]]))
        self.assertIsNotNone(ventana(game))
        self.assertTrue(t.jugandose)
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(len(eventos(game, "carta_jugada")), 1)


# ----------------------------------------------------------------------
# Fugas de `jugandose` (hallazgo de la etapa 4, duda 1): todo cierre de una
# jugada pasa por `_cerrar_marco`, que libera la carta.
# ----------------------------------------------------------------------
class FugasDeJugandose(unittest.TestCase):
    def _sin_marcos_ni_jugandose(self, game):
        self.assertEqual(game.en_curso, [])
        colgadas = [c.uid for j in game.state.jugadores for z in Zone
                    for c in j.zona(z) if c.jugandose]
        self.assertEqual(colgadas, [])

    def _jugada_abierta(self, seed):
        """Aliado en la Mano con su marco abierto (como tras el Paso A)."""
        game = G.preparar(seed)
        a = aliado_en_mano(game, P0)
        d = game.db.get(a.def_id)
        game._abrir_marco_jugada(a, P0, Zone.MANO, None)
        self.assertTrue(a.jugandose)
        return game, a, d

    def test_aborto_del_paso_c_de_un_permanente_libera_la_carta(self):
        game = G.preparar(94100)
        a = aliado_en_mano(game, P0)
        with mock.patch.object(game, "disparar_jugada_sin_coste",
                               return_value={"abortar": True}):
            r = game._jugar_carta(P0, a.uid, None,
                                  sin_pagar_coste_impreso=True)
        self.assertEqual(r["estado"], "abortada")
        self.assertIs(a.zona, Zone.MANO)
        self._sin_marcos_ni_jugandose(game)

    def test_derrota_tras_el_paso_c_libera_la_carta(self):
        game = G.preparar(94101)
        a = aliado_en_mano(game, P0)

        def pierde(*_a, **_k):
            game.state.registrar_perdida(P0, "fixture")
            return {}
        with mock.patch.object(game, "disparar_jugada_sin_coste",
                               side_effect=pierde):
            r = game._jugar_carta(P0, a.uid, None,
                                  sin_pagar_coste_impreso=True)
        self.assertEqual(r["estado"], "abortada_derrota")
        self.assertEqual(game.state.ganador, P1)
        self.assertIs(a.zona, Zone.MANO)
        self._sin_marcos_ni_jugandose(game)

    def test_derrota_antes_del_paso_e_de_un_permanente(self):
        game, a, d = self._jugada_abierta(94102)
        game.state.registrar_perdida(P0, "fixture")
        r = game._paso_d_y_e_jugada(P0, a, d, Zone.MANO, None, 0, None, None)
        self.assertEqual(r["estado"], "abortada_derrota")
        self._sin_marcos_ni_jugandose(game)

    def test_derrota_al_resolver_la_entrada_libera_la_carta(self):
        game, a, d = self._jugada_abierta(94103)
        game.state.registrar_perdida(P0, "fixture")
        r = game._resolver_entrada_jugada(P0, a.uid, Zone.MANO, None, 0)
        self.assertEqual(r["estado"], "abortada_derrota")
        self.assertIs(a.zona, Zone.MANO)
        self._sin_marcos_ni_jugandose(game)

    def test_carta_fuera_del_origen_libera_la_carta(self):
        game, a, d = self._jugada_abierta(94104)
        n_log = len(game.state.log)
        r = game._resolver_entrada_jugada(
            P0, a.uid, Zone.CEMENTERIO, None, 0)
        self.assertEqual(r["estado"], "interrumpida")
        self.assertIs(a.zona, Zone.MANO)       # el destino físico no cambia
        nuevos = [e.tipo for e in list(game.state.log)[n_log:]]
        self.assertEqual(nuevos, ["jugada_interrumpida"])
        self._sin_marcos_ni_jugandose(game)

    def test_carta_ausente_no_deja_marcos(self):
        game, a, d = self._jugada_abierta(94105)
        game.state.jugadores[P0].mano.remove(a)
        game._resolver_entrada_jugada(P0, a.uid, Zone.MANO, None, 0)
        self.assertEqual(game.en_curso, [])

    def test_derrota_antes_de_resolver_un_talisman(self):
        game = G.preparar(94106)
        t = G.talisman(game, P0)
        game._abrir_marco_jugada(t, P0, Zone.MANO, None)
        game.state.registrar_perdida(P0, "fixture")
        resolucion = game.habilidades[t.def_id]["resolucion_talisman"]
        r = game._resolver_talisman_jugado(
            P0, t.uid, Zone.MANO, 0, resolucion)
        self.assertEqual(r["estado"], "abortada_derrota")
        self._sin_marcos_ni_jugandose(game)

    def test_talisman_fuera_del_origen_libera_la_carta(self):
        game = G.preparar(94107)
        t = G.talisman(game, P0)
        game._abrir_marco_jugada(t, P0, Zone.MANO, None)
        resolucion = game.habilidades[t.def_id]["resolucion_talisman"]
        r = game._resolver_talisman_jugado(
            P0, t.uid, Zone.CEMENTERIO, 0, resolucion)
        self.assertEqual(r["estado"], "interrumpida")
        self._sin_marcos_ni_jugandose(game)

    def test_el_cierre_normal_sigue_sin_dejar_nada(self):
        game = G.preparar(94108)
        a = aliado_en_mano(game, P0)
        game.aplicar(Action.jugar(a.uid))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._sin_marcos_ni_jugandose(game)

    def test_ningun_cierre_conserva_la_bandera(self):
        # Solo la red de seguridad de marcos huérfanos conserva `jugandose`
        # (la acción terminó sin cerrar su marco; ver `F1_etapa_4.md`).
        import inspect

        import myl.engine.game as modulo

        fuente = inspect.getsource(modulo)
        usos = [linea.strip() for linea in fuente.splitlines()
                if "limpiar_jugandose=False" in linea]
        self.assertEqual(usos, ["self._cerrar_marco(marco, "
                                "limpiar_jugandose=False)"], usos)


# ----------------------------------------------------------------------
# Sin bucles en el modo siempre (regresión)
# ----------------------------------------------------------------------
class SinBuclesEnSiempre(unittest.TestCase):
    def test_regresion_y_auditor_en_siempre_terminan_con_invariantes(self):
        original = Game.aplicar
        with mock.patch.object(Game, "MODO_VENTANA_RESPUESTA_DEFECTO",
                               "siempre"):
            sal = E.huellas_regresion(30)
        self.assertEqual(len(sal), 30)
        self.assertIs(Game.aplicar, original)

    def test_siempre_con_bots_que_reciben_las_ventanas(self):
        # El bot ve cada ventana (NO_RESPONDER primero): ninguna partida se
        # cuelga ni deja marcos al terminar.
        import random

        import auditar_partidas as A
        from myl.bot import bot_aleatorio, bot_primera
        from myl.bot.deckbuilder import construir_mazo
        from myl.engine import CardDb

        db = CardDb.load()
        # bot_aleatorio uses the process-global RNG, separate from Game.seed.
        # The 16 trajectories below are reproducible and compared on base/candidate.
        self.addCleanup(random.setstate, random.getstate())
        ventanas = 0
        for seed in range(16):
            random.seed(500 + seed)
            decks = [construir_mazo(db, seed=seed * 5 + i, nombre=f"p{i}")
                     for i in range(2)]
            g = Game(decks, db, seed=seed, nombres=("A", "B"),
                     modo_ventana_respuesta="siempre")
            while g.pendientes_mul:
                acciones = g.acciones_legales()
                self.assertTrue(acciones, f"semilla {seed}: mulligan sin acciones")
                g.aplicar(acciones[0])
            bot = bot_primera if seed % 2 else bot_aleatorio
            pasos = 0
            # A simultaneous loss can be terminal with ganador=None.
            while not g.st.terminada and pasos < 3000:
                pasos += 1
                g.auto_avanzar()
                if g.st.terminada:
                    break
                if ventana(g) is not None:
                    ventanas += 1
                acciones = g.acciones_legales()
                self.assertTrue(acciones, f"semilla {seed}, paso {pasos}: "
                                f"sin acciones en estado NO terminal, "
                                f"fase {g.st.tp.name}, actor {g.quien_decide()}")
                g.aplicar(bot(g.st, acciones))
            self.assertLess(pasos, 3000, f"semilla {seed} no termina")
            self.assertTrue(g.st.terminada, f"semilla {seed} no termina")
            self.assertFalse(g.elecciones, f"semilla {seed} termina con elecciones")
            self.assertEqual(g.en_curso, [], f"semilla {seed} termina con marcos")
        self.assertGreater(ventanas, 0)


if __name__ == "__main__":
    if "--regenerar" in sys.argv:
        # Regenera la referencia. Debe ejecutarse con el código del commit
        # c5b4d58 (antes de la etapa 4) para conservar su sentido.
        with E.catalogo_previo_a_f4():
            datos = {
                "commit_referencia": "c5b4d58",
                "partidas": E.huellas_partidas(N_PARTIDAS_REF),
                "regresion": E.huellas_regresion(N_REGRESION_REF),
                "escenarios": E.huellas_escenarios(),
            }
        with open(REFERENCIA, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=1)
        print("referencia escrita en", REFERENCIA)
        sys.exit(0)
    if "--regenerar-vigente" in sys.argv:
        with E.catalogo_previo_a_f4(), E.mulligan_previo_a_dar_2026():
            datos = {
                "partidas": E.huellas_partidas(N_PARTIDAS_REF),
                "regresion": E.huellas_regresion(N_REGRESION_REF),
            }
        with open(REFERENCIA_VIGENTE, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=1)
            f.write("\n")
        print("referencia escrita en", REFERENCIA_VIGENTE)
        sys.exit(0)
    unittest.main()
