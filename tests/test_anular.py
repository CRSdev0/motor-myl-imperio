"""F1 Etapa 5: `anular` (ECL-005, adoptado por el director; CP-042).

Criterio: ECL-005 Q5, Q7-Q10 y Q13 («Contrato técnico» y casos 1-18), más
ECL-004 Q1/Q3 para el Paso D. Sin ampliar el catálogo (`datos/programas_6b.json`
y `completo_carta` no se tocan): los fixtures se inyectan en `game.habilidades`
sobre definiciones reales (#041 Visión de Enoc, #199 Voces de Hielo, #275
Aniquilar Titanes, #169 Primer Sello, #273 Pecado Original).

Contrato probado:
  - Clase de ranura `jugada_en_curso`: solo el marco más interior (el que abrió
    la ventana), con `de`, `filtro` y `sin_pagar_coste`.
  - `anular` marca `marco.anulada` en el Paso E del anulador, tras revalidar
    (no anulada ya, no inmune AHORA). La inmunidad impresa o dada por la
    instrucción queda fijada desde el Paso A; la continua de otra fuente se
    evalúa en cada momento.
  - Paso E de la carta anulada: sin programa ni ETB; destino del anulador, o
    `destino_si_anulado`, o Cementerio; cuenta como jugada; sin devolución.
  - La categoría `anular` solo se ofrece en el Paso D de una jugada anulable.
"""
from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.marcos import MarcoJugada  # noqa: E402
from tests import test_guerra_prioridad as G  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, agregar_etb, buscar_jugar, declarar_resolucion, definicion, nueva,
    oros, poner,
)

P0, P1 = 0, 1


def _def(nombre):
    return next(d for d in DB.all() if d.nombre == nombre
                and d.tipo is CardType.TALISMAN)


ENOC = _def("Visión de Enoc")             # #041, coste 1
VOCES = _def("Voces de Hielo")            # #199, coste 1
ANIQUILAR = _def("Aniquilar Titanes")     # #275, coste 1 («No puede ser Anulado»)
PECADO = _def("Pecado Original")          # #273, coste 2 (anulador extra)


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def preparar(seed, turno_de=P0, modo="siempre"):
    game = O.preparar(seed, turno_de)
    game.modo_ventana_respuesta = modo
    return game


def ventana(game):
    if game.elecciones and game.elecciones[0].tipo is TipoEleccion.RESPUESTA:
        return game.elecciones[0]
    return None


def no_responder(game):
    game.aplicar(Action.no_responder())


def pasar_ventanas(game):
    n = 0
    while ventana(game) is not None and n < 30:
        no_responder(game)
        n += 1
    return n


def eventos(game, tipo):
    return game.state.log.of_type(tipo)


def cp042(game):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-042"]


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(id(e) for e in game.elecciones),
        tuple((m.id, getattr(m, "anulada", None)) for m in game.en_curso),
        game.rng.getstate(), st.rng.getstate(), st.tp, st.turno_de,
        st.prioridad, st.pases_consecutivos,
        tuple(j.jugadas_este_turno for j in st.jugadores),
    )


def talisman_a(game, dueno, **extra):
    """Primer Sello (#169, coste 1) con programa «roba una»."""
    return G.talisman(game, dueno, **extra)


def aliado_a(game, dueno, etb=False):
    d = O.def_limpia(game, CardType.ALIADO)
    a = poner(game, d, dueno, Zone.MANO)
    if etb:
        agregar_etb(game, a, [{"v": "robar", "params": {"n": 1}}])
    oros(game, dueno, int(d.coste_oro or 0))
    return a


def totem_a(game, dueno):
    d = O.def_limpia(game, CardType.TOTEM, 1)
    t = poner(game, d, dueno, Zone.MANO)
    oros(game, dueno, 1)
    return t


def anulador(game, dueno, d=ENOC, *, filtro=None, de="rival", destino=None,
             extra=None, sin_pagar_coste=False, pagar=True, **decl):
    """Talismán de respuesta `anular` (fixture sobre una definición real)."""
    t = poner(game, d, dueno, Zone.MANO)
    ranura = {"clave": "a", "clase": "jugada_en_curso", "de": de,
              "filtro": filtro}
    if sin_pagar_coste:
        ranura["sin_pagar_coste"] = True
    paso = {"v": "anular", "params": {
        "carta": {"ref": "a"}, **({"destino": destino} if destino else {})}}
    game.habilidades[d.id] = {
        "nombre": "Fixture anulador",
        "resolucion_talisman": {
            "objetivos_declaracion": [ranura],
            "programa": [paso, *(extra or [])],
            "respuesta": {"categoria": "anular"},
            **decl,
        },
        "completo": False, "completo_carta": False,
    }
    if pagar:
        oros(game, dueno, int(d.coste_oro or 0))
    return t


def jugar_y_responder(game, objetivo, respuesta, rival=P1):
    """P0 juega ``objetivo``; ``rival`` responde con ``respuesta``."""
    game.aplicar(Action.jugar(objetivo.uid))
    if respuesta is not None and ventana(game) is not None:
        game.aplicar(Action.jugar(respuesta.uid))
    pasar_ventanas(game)


def oro_pagado(game, j):
    return len(game.state.jugadores[j].zona(Zone.ORO_PAGADO))


def reserva(game, j):
    return len(game.state.jugadores[j].zona(Zone.RESERVA_ORO))


# ----------------------------------------------------------------------
# Anular un Talismán (caso 1) y simetría P0/P1
# ----------------------------------------------------------------------
class AnularTalisman(unittest.TestCase):
    def _caso(self, seed, turno_de, modo="siempre"):
        game = preparar(seed, turno_de, modo)
        j, r = turno_de, 1 - turno_de
        x = talisman_a(game, j)
        a = anulador(game, r)
        return game, x, a, j, r

    def test_caso1_talisman_anulado_va_al_cementerio_sin_resolverse(self):
        game, x, a, j, r = self._caso(95001, P0)
        game.aplicar(Action.jugar(x.uid))
        # El contador sube al completarse el Paso B, aunque luego se anule.
        self.assertEqual(game.state.jugadores[j].jugadas_este_turno, 1)
        self.assertTrue(x.jugandose)
        self.assertEqual(game.acciones_legales(r),
                         [Action.no_responder(), Action.jugar(a.uid)])
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertIn(x, game.state.jugadores[j].zona(Zone.CEMENTERIO))
        self.assertFalse(x.jugandose)
        self.assertIs(a.zona, Zone.CEMENTERIO)       # el anulador se resolvió
        self.assertEqual(eventos(game, "robar"), [])     # el efecto de x no corre
        fin_x = [e for e in eventos(game, "talisman_resolucion_finalizada")
                 if e.datos["carta"] == x.uid]
        self.assertEqual(fin_x, [])
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)
        ev = eventos(game, "jugada_anulada")[0]
        self.assertEqual((ev.datos["carta"], ev.datos["destino"],
                          ev.datos["por"]), (x.uid, Zone.CEMENTERIO.value, a.uid))
        jugadas = [e for e in eventos(game, "carta_jugada")
                   if e.datos["carta"] == x.uid]
        self.assertEqual(len(jugadas), 1)
        self.assertIs(jugadas[0].datos["anulada"], True)
        self.assertIs(jugadas[0].datos["resolucion_completa"], False)
        self.assertEqual(game.en_curso, [])
        self.assertEqual(game.elecciones, [])

    def test_simetria_p1_anula_a_p0_y_p0_anula_a_p1(self):
        for seed, turno_de in ((95002, P0), (95003, P1)):
            with self.subTest(turno_de=turno_de):
                game, x, a, j, r = self._caso(seed, turno_de)
                game.aplicar(Action.jugar(x.uid))
                self.assertEqual(ventana(game).jugador, r)
                game.aplicar(Action.jugar(a.uid))
                pasar_ventanas(game)
                self.assertIs(x.zona, Zone.CEMENTERIO)
                self.assertEqual(x.owner, j)
                self.assertEqual(game.state.jugadores[j].jugadas_este_turno, 1)
                self.assertEqual(len(cp042(game)), 1)

    def test_modo_por_defecto_solo_pregunta_a_quien_responde(self):
        game, x, a, j, r = self._caso(95004, P0, modo="solo_si_hay_respuesta")
        game.aplicar(Action.jugar(x.uid))
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P1, 0))
        game.aplicar(Action.jugar(a.uid))
        # nadie más tiene respuesta: todo se desenrolla en la misma acción
        self.assertIsNone(ventana(game))
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(game.en_curso, [])

    def test_no_responder_deja_resolverse_la_carta(self):
        game, x, a, j, r = self._caso(95005, P0)
        game.aplicar(Action.jugar(x.uid))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "jugada_anulada"), [])
        self.assertEqual(cp042(game), [])
        self.assertIs(a.zona, Zone.MANO)

    def test_costes_no_se_devuelven_y_la_jugada_cuenta(self):
        game, x, a, j, r = self._caso(95006, P0)
        game.aplicar(Action.jugar(x.uid))
        antes = (oro_pagado(game, j), reserva(game, j))
        self.assertEqual(antes, (1, 0))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertEqual((oro_pagado(game, j), reserva(game, j)), (1, 0))
        self.assertEqual((oro_pagado(game, r), reserva(game, r)), (1, 0))
        self.assertEqual(game.state.jugadores[j].jugadas_este_turno, 1)
        self.assertEqual(game.state.jugadores[r].jugadas_este_turno, 1)

    def test_caso2_contador_cuenta_la_anulada_y_la_siguiente(self):
        game = preparar(95007)
        x = talisman_a(game, P0)
        y = G.talisman(game, P0)           # otra copia de la misma definición
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 1)
        game.aplicar(Action.jugar(y.uid))
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 2)
        pasar_ventanas(game)
        self.assertEqual([e.datos["carta"] for e in eventos(game, "carta_jugada")
                          if e.datos["carta"] in (x.uid, y.uid)],
                         [x.uid, y.uid])
        self.assertEqual(len(eventos(game, "robar")), 1)   # solo la de y

    def test_cp042_una_sola_vez_y_solo_auditoria(self):
        game, x, a, j, r = self._caso(95008, P0)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        avisos = cp042(game)
        self.assertEqual(len(avisos), 1)
        self.assertIs(avisos[0].datos.get("solo_auditoria"), True)
        self.assertEqual(avisos[0].datos["version_documental"], "2026-10-06")
        self.assertEqual(
            avisos[0].datos["escenario"],
            "ANULAR-PASO-D-DESTINO-CUENTA-COMO-JUGADA-SIN-DEVOLUCION")

    def test_auditor_sin_hallazgos(self):
        game, x, a, j, r = self._caso(95009, P0)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        auditor = Auditor()
        auditor.revisar(game.state.log.events)
        self.assertEqual(auditor.hallazgos, [])


# ----------------------------------------------------------------------
# Aliados, Tótems y Armas anulados (casos 8-10)
# ----------------------------------------------------------------------
class AnularPermanentes(unittest.TestCase):
    def test_aliado_anulado_no_entra_ni_dispara_etb(self):
        game = preparar(95010)
        al = aliado_a(game, P0, etb=True)
        a = anulador(game, P1)
        jugar_y_responder(game, al, a)
        self.assertIs(al.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual([e for e in eventos(game, "mover")
                          if e.datos.get("razon") == "aliado_jugado"], [])
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 1)
        self.assertFalse(al.jugandose)

    def test_control_aliado_sin_anular_si_dispara_etb(self):
        game = preparar(95011)
        al = aliado_a(game, P0, etb=True)
        anulador(game, P1)
        game.aplicar(Action.jugar(al.uid))
        pasar_ventanas(game)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_totem_anulado_no_entra_en_juego(self):
        game = preparar(95012)
        t = totem_a(game, P0)
        a = anulador(game, P1, filtro="totem_coste_2_o_menos")
        jugar_y_responder(game, t, a)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[P0].zona(Zone.LINEA_APOYO), [])
        carta = [e for e in eventos(game, "carta_jugada")
                 if e.datos["carta"] == t.uid][0]
        self.assertIs(carta.datos["anulada"], True)

    def test_arma_anulada_no_se_equipa(self):
        game = preparar(95013)
        portador = O.aliado(game, P0)
        d = O.def_limpia(game, CardType.ARMA)
        arma = poner(game, d, P0, Zone.MANO)
        oros(game, P0, int(d.coste_oro or 0))
        a = anulador(game, P1)
        game.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
        self.assertIsNotNone(ventana(game))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(portador.armas, [])
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)

    def test_voces_de_hielo_anula_un_totem_de_coste_2_o_menos(self):
        # Fixture de #199: «Anula un Tótem de coste 2 o menos» (el modo
        # «Destruye» y «Baraja» no se modelan aquí).
        game = preparar(95014)
        t = totem_a(game, P0)
        v = anulador(game, P1, VOCES, filtro="totem_coste_2_o_menos")
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(v.uid)])
        game.aplicar(Action.jugar(v.uid))
        pasar_ventanas(game)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_voces_de_hielo_no_se_ofrece_contra_un_aliado(self):
        game = preparar(95015)
        al = aliado_a(game, P0)
        v = anulador(game, P1, VOCES, filtro="totem_coste_2_o_menos")
        game.aplicar(Action.jugar(al.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertNotIn(Action.jugar(v.uid), game.acciones_legales(P1))


# ----------------------------------------------------------------------
# Destino de la carta anulada (casos 5-7)
# ----------------------------------------------------------------------
class DestinoDeLaAnulada(unittest.TestCase):
    def _anular(self, seed, *, extra_x=None, **kw):
        game = preparar(seed)
        x = talisman_a(game, P0, **(extra_x or {}))
        a = anulador(game, P1, **kw)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        return game, x, a

    def test_destino_por_defecto_cementerio_del_dueno(self):
        game, x, _ = self._anular(95020)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(x.owner, P0)

    def test_destino_si_anulado_destierro_de_la_definicion(self):
        game = preparar(95021)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["resolucion_talisman"][
            "destino_si_anulado"] = "destierro"
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.DESTIERRO)
        self.assertEqual(eventos(game, "jugada_anulada")[0].datos["destino"],
                         Zone.DESTIERRO.value)

    def test_destino_del_anulador_prevalece_sobre_el_declarado(self):
        game = preparar(95022)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["resolucion_talisman"][
            "destino_si_anulado"] = "destierro"
        a = anulador(game, P1, destino="cementerio")
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_destino_destierro_fijado_por_el_anulador(self):
        game, x, _ = self._anular(95023, destino="destierro")
        self.assertIs(x.zona, Zone.DESTIERRO)

    def test_destino_final_de_la_resolucion_no_se_aplica_si_se_anula(self):
        # «Cuando se resuelva, ...» (#041, #289) no se aplica: la carta no se
        # resuelve; va al Cementerio aunque su destino al resolver sea otro.
        game, x, _ = self._anular(95024, extra_x={"destino_final": "destierro"})
        self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_destino_final_si_no_se_anula(self):
        game = preparar(95025)
        x = talisman_a(game, P0, destino_final="destierro")
        game.aplicar(Action.jugar(x.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.DESTIERRO)

    def test_validacion_de_destinos_e_inmunidades(self):
        game = preparar(95026)
        x = talisman_a(game, P0)
        for campo, malo in (("destino_si_anulado", "mano"),
                            ("inmunidades", ["otra"]),
                            ("inmunidades", "anular")):
            with self.subTest(campo=campo, malo=malo):
                game.habilidades[x.def_id]["resolucion_talisman"][campo] = malo
                with self.assertRaises(GameError):
                    game._validar_resolucion_talisman(
                        x, P0, Zone.MANO, autorizado_por_efecto=False)
                game.habilidades[x.def_id]["resolucion_talisman"].pop(campo)
        a = anulador(game, P1)
        game.habilidades[a.def_id]["resolucion_talisman"]["programa"][0][
            "params"]["destino"] = "mano"
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                a, P1, Zone.MANO, autorizado_por_efecto=False)


# ----------------------------------------------------------------------
# Desde el Castillo (casos 3-4) y Buscar -> jugar + Luego (caso 9)
# ----------------------------------------------------------------------
class AnularDesdeElCastillo(unittest.TestCase):
    def _preparar(self, seed, resto_castillo):
        game = preparar(seed)
        for jug in (P0, P1):
            game.state.jugadores[jug].zona(Zone.CASTILLO).clear()
        tal = poner(game, definicion(CardType.TALISMAN, coste_min=1), P0,
                    Zone.CASTILLO)
        for _ in range(resto_castillo):
            poner(game, definicion(CardType.ALIADO), P0, Zone.CASTILLO)
        declarar_resolucion(game, tal, [{"v": "generar_oro",
                                         "params": {"n": 1}}])
        oros(game, P0, int(game.db.get(tal.def_id).coste_oro or 0))
        a = anulador(game, P1, PECADO if tal.def_id == ENOC.id else ENOC)
        return game, tal, a

    def test_caso3_ultima_carta_del_castillo_derrota_al_moverla_en_E(self):
        game, tal, a = self._preparar(95030, 0)
        buscar_jugar(game, P0, tal, resto=[{"v": "robar",
                                           "params": {"n": 1}}])
        v = ventana(game)
        self.assertIsNotNone(v)
        game.aplicar(Action.jugar(a.uid))
        self.assertIsNone(game.state.ganador)          # no hay derrota en D
        self.assertIs(tal.zona, Zone.CASTILLO)
        pasar_ventanas(game)
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.ganador, P1)
        self.assertEqual(eventos(game, "robar"), [])    # «y Roba» no se ejecuta
        self.assertEqual(game.en_curso, [])

    def test_caso4_castillo_con_mas_cartas_no_hay_derrota_y_luego_continua(self):
        game, tal, a = self._preparar(95031, 3)
        buscar_jugar(game, P0, tal, resto=[{"v": "robar",
                                           "params": {"n": 1}}])
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertIsNone(game.state.ganador)
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 1)
        # Buscar reporta la jugada como realizada: la parte posterior corre.
        self.assertEqual(len(eventos(game, "robar")), 1)
        buscar = eventos(game, "buscar_resuelto")[0]
        self.assertTrue(buscar.datos["completado"])
        self.assertEqual(buscar.datos["estado"], "realizada_con_movimientos")
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)

    def test_caso9_luego_tras_buscar_jugar_anulado_continua(self):
        game, tal, a = self._preparar(95032, 3)
        aplicar_programa(game, [{
            "op": "luego", "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "castillo_propio", "destino": "jugar",
            "seleccion": [tal.uid], "jugador_juega": P0,
            "autorizar_jugar_desde_origen": True,
        }], P0)
        self.assertIsNotNone(ventana(game))
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertIs(tal.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "luego_primera_completa")), 1)
        self.assertEqual(eventos(game, "luego_no_se_resuelve"), [])
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_luego_tras_buscar_jugar_que_atraviesa_la_ventana_sin_anular(self):
        # Control (defecto de la etapa 4 corregido aquí): «Luego» recibe el
        # resultado de Buscar aunque la jugada pase por el Paso D.
        game, tal, a = self._preparar(95034, 3)
        aplicar_programa(game, [{
            "op": "luego", "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "castillo_propio", "destino": "jugar",
            "seleccion": [tal.uid], "jugador_juega": P0,
            "autorizar_jugar_desde_origen": True,
        }], P0)
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertEqual(eventos(game, "jugada_anulada"), [])
        self.assertEqual(len(eventos(game, "luego_primera_completa")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_buscar_jugar_aliado_anulado_cuenta_como_jugado(self):
        game = preparar(95033)
        for jug in (P0, P1):
            game.state.jugadores[jug].zona(Zone.CASTILLO).clear()
        al = poner(game, O.def_limpia(game, CardType.ALIADO), P0, Zone.CASTILLO)
        for _ in range(3):
            poner(game, definicion(CardType.ALIADO), P0, Zone.CASTILLO)
        a = anulador(game, P1)
        buscar_jugar(game, P0, al, sin_pagar_coste_impreso=True,
                     resto=[{"v": "robar", "params": {"n": 1}}])
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        while game.elecciones:
            game.aplicar(game.acciones_legales()[0])
        self.assertIs(al.zona, Zone.CEMENTERIO)
        self.assertEqual([e for e in eventos(game, "mover")
                          if e.datos.get("razon") == "aliado_jugado"], [])
        self.assertTrue(eventos(game, "buscar_resuelto")[0].datos["completado"])
        self.assertEqual(len(eventos(game, "robar")), 1)


# ----------------------------------------------------------------------
# Contrarrespuesta (caso 13 adaptado) y segunda anulación (Q5)
# ----------------------------------------------------------------------
class Contrarrespuesta(unittest.TestCase):
    def test_anular_la_anulacion_deja_resolverse_la_carta_original(self):
        game = preparar(95040)
        x = talisman_a(game, P0)
        r1 = anulador(game, P1)
        r2 = anulador(game, P0, PECADO, filtro="talisman_coste_2_o_menos")
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(r1.uid))
        # ventana de r1: empieza su rival (P0), que contraresponde a r1
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P0, 0))
        marco_r1 = game.en_curso[-1]
        self.assertEqual(marco_r1.uid, r1.uid)
        self.assertEqual(game.acciones_legales(P0),
                         [Action.no_responder(), Action.jugar(r2.uid)])
        game.aplicar(Action.jugar(r2.uid))
        self.assertEqual(game.elecciones[0].tipo, TipoEleccion.RESPUESTA)
        pasar_ventanas(game)
        # r2 anuló a r1; r1 no anuló a x: x se resuelve
        self.assertIs(r1.zona, Zone.CEMENTERIO)
        self.assertEqual(r1.owner, P1)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "robar")), 1)          # el de x
        anuladas = [e.datos["carta"] for e in eventos(game, "jugada_anulada")]
        self.assertEqual(anuladas, [r1.uid])
        carta_x = [e for e in eventos(game, "carta_jugada")
                   if e.datos["carta"] == x.uid][0]
        self.assertNotIn("anulada", carta_x.datos)
        self.assertIs(carta_x.datos["resolucion_completa"], True)
        # costes no devueltos: P1 pagó r1 aunque fue anulada
        self.assertEqual(oro_pagado(game, P1), 1)
        self.assertEqual(game.en_curso, [])

    def test_captura_del_objetivo_es_el_marco_interior_de_la_ventana(self):
        game = preparar(95041)
        x = talisman_a(game, P0)
        r1 = anulador(game, P1)
        r2 = anulador(game, P0, PECADO)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(r1.uid))
        marco_x, marco_r1 = game.en_curso[0], game.en_curso[-1]
        game.aplicar(Action.jugar(r2.uid))
        marco_r2 = game.en_curso[-1]
        captura = marco_r2.objetivos[0]
        self.assertEqual(captura["marco"], marco_r1.id)
        self.assertEqual(captura["uid"], r1.uid)
        self.assertNotEqual(captura["marco"], marco_x.id)

    def test_la_respuesta_no_alcanza_al_marco_exterior(self):
        # r1 se juega en la ventana de x; en la ventana de r1 el único
        # objetivo posible es r1, nunca x.
        game = preparar(95042)
        x = talisman_a(game, P0)
        r1 = anulador(game, P1)
        r2 = anulador(game, P0, PECADO)
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(r1.uid))
        marco_x = game.en_curso[0]
        cands = game._candidatas_ranura_talisman(
            P0, game._validar_resolucion_talisman(
                r2, P0, Zone.MANO, autorizado_por_efecto=False,
                exigir_candidatas=False)["objetivos_declaracion"][0])
        self.assertEqual([c.uid for c in cands], [r1.uid])
        self.assertNotEqual(marco_x.uid, r1.uid)

    def test_segunda_anulacion_de_la_misma_carta_no_es_respuesta_legal(self):
        game = preparar(95043)
        x = talisman_a(game, P0)
        r1 = anulador(game, P1)
        r_p0 = anulador(game, P0, PECADO, de="cualquiera")
        game.aplicar(Action.jugar(x.uid))
        game.aplicar(Action.jugar(r1.uid))
        game.aplicar(Action.no_responder())          # P0 en la ventana de r1
        game.aplicar(Action.no_responder())          # P1 en la ventana de r1
        # r1 anuló a x: en la ventana de x, P0 ya no puede anularla de nuevo
        v = ventana(game)
        self.assertEqual((v.jugador, v.turno), (P0, 1))
        self.assertTrue(game.en_curso[-1].anulada)
        self.assertEqual(game.respuestas_legales(P0, game.en_curso[-1]), [])
        self.assertEqual(game.acciones_legales(P0), [Action.no_responder()])
        self.assertNotIn(Action.jugar(r_p0.uid), game.acciones_legales(P0))
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)
        self.assertEqual(len(cp042(game)), 1)

    def test_anulada_ya_no_es_candidata_aunque_se_consulte_directamente(self):
        game = preparar(95044)
        x = talisman_a(game, P0)
        anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        marco = game.en_curso[-1]
        self.assertEqual(game.puede_anular_marco(marco), (True, ""))
        marco.anulada = True
        self.assertEqual(game.puede_anular_marco(marco), (False, "ya_anulada"))


# ----------------------------------------------------------------------
# Inmunidad (casos 11, 12, 14, 15; ECL-005 Q13)
# ----------------------------------------------------------------------
class Inmunidad(unittest.TestCase):
    def test_caso11_inmune_no_se_ofrece_y_acciones_legales_es_pura(self):
        game = preparar(95050)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["inmunidades"] = ["anular"]
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        marco = game.en_curso[-1]
        self.assertIn("anular", marco.inmunidades_fijadas)
        antes = foto(game)
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertEqual(game.respuestas_legales(P1, marco), [])
        self.assertEqual(game.puede_anular_marco(marco), (False, "inmunidad"))
        self.assertEqual(foto(game), antes)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(a.uid))
        self.assertEqual(foto(game), antes)
        pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_aniquilar_titanes_no_puede_ser_anulado_en_modo_por_defecto(self):
        game = preparar(95051, modo="solo_si_hay_respuesta")
        x = poner(game, ANIQUILAR, P0, Zone.MANO)
        declarar_resolucion(game, x, [{"v": "robar", "params": {"n": 1}}])
        game.habilidades[ANIQUILAR.id]["resolucion_talisman"][
            "inmunidades"] = ["anular"]
        oros(game, P0, 1)
        anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        # nadie puede responder: no se abre ventana y la carta se resuelve
        self.assertIsNone(ventana(game))
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "jugada_anulada"), [])

    def test_caso12_inmunidad_impresa_fijada_en_A_aunque_pierda_su_habilidad(self):
        game = preparar(95052)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["inmunidades"] = ["anular"]
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        # entre A y D la carta «pierde su habilidad»
        game.habilidades[x.def_id]["inmunidades"] = []
        marco = game.en_curso[-1]
        self.assertEqual(game.puede_anular_marco(marco), (False, "inmunidad"))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        self.assertNotIn(Action.jugar(a.uid), game.acciones_legales(P1))

    def test_inmunidad_dada_por_la_instruccion_que_juega_la_carta(self):
        game = preparar(95053)
        al = aliado_a(game, P0)
        a = anulador(game, P1)
        game._jugar_carta(P0, al.uid, None, inmunidades_fijadas=("anular",))
        marco = game.en_curso[-1]
        self.assertEqual(marco.inmunidades_fijadas, frozenset({"anular"}))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
        with self.assertRaises(GameError):
            game._jugar_carta(P0, al.uid, None, inmunidades_fijadas=("otra",))
        pasar_ventanas(game)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a.zona, Zone.MANO)

    def _inmunidad_continua(self, game, activa):
        """Fuente en juego de P0: «tus jugadas no pueden ser Anuladas» mientras
        la condición de fixture sea cierta (se evalúa en cada consulta)."""
        fuente = G.fuente_en_juego(game, P0)
        decl = _Declaracion(
            clave="fixture:no_anular", texto="Tus cartas no pueden ser Anuladas",
            condiciones=[{"tipo": "fixture_no_anular"}], objetivo="jugadas_propias",
            prohibe="ser_anulado",
        )
        decl.alcance = "controlador"
        game.restricciones_declaradas.setdefault(fuente.def_id, []).append(decl)
        return fuente

    def test_caso14_inmunidad_continua_ganada_entre_D_y_E_la_anulacion_falla(self):
        activa = [False]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_anular": lambda g, j: activa[0]}):
            game = preparar(95054)
            x = talisman_a(game, P0)
            a = anulador(game, P1)
            self._inmunidad_continua(game, activa)
            game.aplicar(Action.jugar(x.uid))
            game.aplicar(Action.jugar(a.uid))      # declarada con x anulable
            marco_x = game.en_curso[0]
            self.assertEqual(game.puede_anular_marco(marco_x), (True, ""))
            activa[0] = True                       # inmunidad ganada entre D y E
            pasar_ventanas(game)
        self.assertEqual(len(eventos(game, "anulacion_fallida")), 1)
        fallo = eventos(game, "anulacion_fallida")[0]
        self.assertEqual((fallo.datos["carta"], fallo.datos["por"],
                          fallo.datos["motivo"]), (x.uid, a.uid, "inmunidad"))
        self.assertEqual(eventos(game, "jugada_anulada"), [])
        self.assertEqual(cp042(game), [])
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "robar")), 1)        # x se resolvió
        # los costes de la respuesta se pierden y su uso queda consumido
        self.assertEqual(oro_pagado(game, P1), 1)
        self.assertIs(a.zona, Zone.CEMENTERIO)
        fin_a = [e for e in eventos(game, "talisman_resolucion_finalizada")
                 if e.datos["carta"] == a.uid][0]
        self.assertIs(fin_a.datos.get("sin_efecto"), True)
        self.assertEqual(game.en_curso, [])

    def test_caso15_inmunidad_continua_perdida_antes_de_declarar_es_anulable(self):
        activa = [True]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_anular": lambda g, j: activa[0]}):
            game = preparar(95055)
            x = talisman_a(game, P0)
            a = anulador(game, P1)
            self._inmunidad_continua(game, activa)
            game.aplicar(Action.jugar(x.uid))
            self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])
            self.assertEqual(game.puede_anular_marco(game.en_curso[-1]),
                             (False, "inmunidad"))
            activa[0] = False
            self.assertEqual(game.acciones_legales(P1),
                             [Action.no_responder(), Action.jugar(a.uid)])
            game.aplicar(Action.jugar(a.uid))
            pasar_ventanas(game)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)

    def test_inmunidad_continua_perdida_entre_D_y_E_la_anulacion_se_aplica(self):
        activa = [True]
        with mock.patch.dict(C.CONDICIONES,
                             {"fixture_no_anular": lambda g, j: activa[0]}):
            game = preparar(95056)
            x = talisman_a(game, P0)
            a = anulador(game, P1)
            self._inmunidad_continua(game, activa)
            # inmune al declarar: la respuesta no se ofrece; cuando deja de
            # serlo, se evalúa en vivo.
            game.aplicar(Action.jugar(x.uid))
            self.assertNotIn(Action.jugar(a.uid), game.acciones_legales(P1))
            activa[0] = False
            self.assertIn(Action.jugar(a.uid), game.acciones_legales(P1))

    def test_inmunidad_se_comprueba_tambien_en_el_verbo_directo(self):
        game = preparar(95057)
        al = aliado_a(game, P0)
        game._jugar_carta(P0, al.uid, None, inmunidades_fijadas=("anular",))
        from myl.engine.efectos import anular
        self.assertEqual(anular(game, P1, carta=al.uid), [])
        self.assertEqual(eventos(game, "anulacion_fallida")[0].datos["motivo"],
                         "inmunidad")
        self.assertFalse(game.en_curso[-1].anulada)
        pasar_ventanas(game)
        self.assertIs(al.zona, Zone.LINEA_DEFENSA)


# ----------------------------------------------------------------------
# Ámbito, ranuras y filtros
# ----------------------------------------------------------------------
class RanurasJugadaEnCurso(unittest.TestCase):
    def test_no_se_ofrece_en_vigilia_ni_en_guerra_fuera_del_paso_d(self):
        game = preparar(95060)
        a = anulador(game, P0)
        self.assertNotIn(Action.jugar(a.uid), game.acciones_legales())
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(a.uid))
        self.assertEqual(foto(game), antes)
        game = G.guerra(95061)
        b = anulador(game, P1)
        self.assertNotIn(Action.jugar(b.uid), game.acciones_legales())
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(b.uid))

    def test_en_la_guerra_el_paso_d_ofrece_la_anulacion_y_cede_la_prioridad(self):
        game = G.guerra(95062)
        game.modo_ventana_respuesta = "siempre"
        x = talisman_a(game, P1)           # el defensor empieza la Guerra
        a = anulador(game, P0)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P0),
                         [Action.no_responder(), Action.jugar(a.uid)])
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "robar"), [])
        # la jugada original cierra por completo: la prioridad pasa a P0
        self.assertEqual(game.state.prioridad, P0)
        self.assertEqual(game.state.pases_consecutivos, 0)

    def test_filtro_de_tipo_y_coste(self):
        game = preparar(95063)
        x = talisman_a(game, P0)
        a = anulador(game, P1, filtro="aliado")
        game.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(a.uid), game.acciones_legales(P1))
        game2 = preparar(95064)
        al = aliado_a(game2, P0)
        b = anulador(game2, P1, filtro="aliado")
        game2.aplicar(Action.jugar(al.uid))
        self.assertIn(Action.jugar(b.uid), game2.acciones_legales(P1))

    def _totem_con_coste(self, game, impreso, *, mod=0, adicional=0):
        """Tótem de coste impreso ``impreso`` con una reducción/aumento de B1
        (``coste_mod``) y un recargo B2 (``coste_adicional``)."""
        try:
            d = O.def_limpia(game, CardType.TOTEM, impreso)
        except StopIteration:
            # El unico Totem de ese coste (p. ej. #144 Magog, coste 3) puede
            # estar conectado en el catalogo: se usa sin su programa.
            d = next(x for x in DB.all() if x.tipo is CardType.TOTEM
                     and x.coste_oro == impreso and x.texto_flags == 0)
            game.habilidades.pop(d.id, None)
        t = poner(game, d, P0, Zone.MANO)
        t.coste_mod, t.coste_adicional = mod, adicional
        oros(game, P0, game.coste_efectivo(t, jugador=P0))
        return t

    def test_filtro_de_coste_usa_el_coste_b1_de_la_jugada_no_el_impreso(self):
        # ECL-005 Q13 / ECL-009 Q15: «Anula un Tótem de coste 2 o menos».
        casos = (
            # impreso, mod B1, recargo B2, ¿es candidato?
            (1, 2, 0, False),     # impreso 1 pero B1 = 3
            (3, -2, 0, True),     # impreso 3 pero B1 = 1
            (1, 0, 3, True),      # el recargo B2 no forma parte del coste
            (3, 0, 0, False),     # control
            (2, 0, 0, True),      # control
        )
        for i, (impreso, mod, adic, candidato) in enumerate(casos):
            with self.subTest(impreso=impreso, mod=mod, adicional=adic):
                game = preparar(95160 + i)
                t = self._totem_con_coste(game, impreso, mod=mod, adicional=adic)
                a = anulador(game, P1, filtro="totem_coste_2_o_menos")
                game.aplicar(Action.jugar(t.uid))
                self.assertEqual(
                    Action.jugar(a.uid) in game.acciones_legales(P1), candidato)
                self.assertEqual(game.en_curso[-1].coste_b1,
                                 max(0, impreso + mod))
                if candidato:
                    game.aplicar(Action.jugar(a.uid))
                    pasar_ventanas(game)
                    self.assertIs(t.zona, Zone.CEMENTERIO)
                    self.assertEqual(len(eventos(game, "jugada_anulada")), 1)

    def test_el_coste_b1_queda_fijado_en_el_marco_y_no_se_recalcula(self):
        game = preparar(95170)
        t = self._totem_con_coste(game, 1)
        a = anulador(game, P1, filtro="totem_coste_2_o_menos")
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(game.en_curso[-1].coste_b1, 1)
        t.coste_mod = 5                      # cambia después del Paso B
        self.assertEqual(game.en_curso[-1].coste_b1, 1)
        self.assertIn(Action.jugar(a.uid), game.acciones_legales(P1))

    def test_filtro_de_la_respuesta_para_anular(self):
        game = preparar(95065)
        x = talisman_a(game, P0)
        a = anulador(game, P1)
        game.habilidades[a.def_id]["resolucion_talisman"]["respuesta"][
            "filtro"] = "aliado"
        game.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(a.uid), game.acciones_legales(P1))

    def test_oponente_y_propio(self):
        game = preparar(95066)
        x = talisman_a(game, P0)
        propio = anulador(game, P0, PECADO, de="propio")
        rival = anulador(game, P1, de="rival")
        solo_propio = anulador(game, P1, VOCES, de="propio")
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.jugar(rival.uid)])
        self.assertNotIn(Action.jugar(solo_propio.uid),
                         game.acciones_legales(P1))
        no_responder(game)
        self.assertEqual(game.acciones_legales(P0),
                         [Action.no_responder(), Action.jugar(propio.uid)])

    def test_jugada_sin_pagar_su_coste(self):
        game = preparar(95067)
        for jug in (P0, P1):
            game.state.jugadores[jug].zona(Zone.CASTILLO).clear()
        al = poner(game, O.def_limpia(game, CardType.ALIADO), P0, Zone.CASTILLO)
        for _ in range(3):
            poner(game, definicion(CardType.ALIADO), P0, Zone.CASTILLO)
        a = anulador(game, P1, sin_pagar_coste=True)
        buscar_jugar(game, P0, al, sin_pagar_coste_impreso=True)
        self.assertIn(Action.jugar(a.uid), game.acciones_legales(P1))
        self.assertTrue(game.en_curso[-1].sin_pagar_coste)
        # control: una jugada que sí pagó su coste no es candidata
        game2 = preparar(95068)
        x = talisman_a(game2, P0)
        b = anulador(game2, P1, sin_pagar_coste=True)
        game2.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(b.uid), game2.acciones_legales(P1))

    def test_validacion_estatica_de_ranuras_y_verbo(self):
        game = preparar(95069)
        a = anulador(game, P1)
        decl = game.habilidades[a.def_id]["resolucion_talisman"]
        antes = foto(game)
        ok = game._validar_resolucion_talisman(
            a, P1, Zone.MANO, autorizado_por_efecto=False,
            exigir_candidatas=False)
        self.assertEqual(ok["objetivos_declaracion"][0]["clase"],
                         "jugada_en_curso")
        self.assertEqual(ok["objetivos_declaracion"][0]["zonas"], [])
        self.assertEqual(foto(game), antes)
        import copy
        original = copy.deepcopy(decl)

        def probar(mutar):
            decl.clear()
            decl.update(copy.deepcopy(original))
            mutar(decl)
            with self.assertRaises(GameError):
                game._validar_resolucion_talisman(
                    a, P1, Zone.MANO, autorizado_por_efecto=False,
                    exigir_candidatas=False)

        probar(lambda d: d.pop("respuesta"))
        probar(lambda d: d["respuesta"].update(categoria="cancelar"))
        probar(lambda d: d["objetivos_declaracion"][0].update(zonas=["en_juego"]))
        probar(lambda d: d["objetivos_declaracion"][0].update(n=2))
        probar(lambda d: d["objetivos_declaracion"][0].update(minimo=0))
        probar(lambda d: d["objetivos_declaracion"][0].update(de="otro"))
        probar(lambda d: d["objetivos_declaracion"][0].update(filtro="no_existe"))
        probar(lambda d: d["objetivos_declaracion"][0].update(sin_pagar_coste=1))
        probar(lambda d: d["objetivos_declaracion"][0].update(distinta_de=["x"]))
        probar(lambda d: d["programa"].__setitem__(
            0, {"v": "destruir", "params": {"carta": {"ref": "a"}}}))
        probar(lambda d: d["programa"].append(
            {"v": "anular", "params": {"carta": {"ref": "b"}}}))
        probar(lambda d: d["objetivos_declaracion"][0].update(
            clase="habilidad_en_curso"))
        # el verbo anular sin respuesta anular se rechaza
        decl.clear()
        decl.update({"objetivos_declaracion": [],
                     "programa": [{"v": "anular"}]})
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                a, P1, Zone.MANO, autorizado_por_efecto=False)

    def test_buscar_jugar_con_ranura_de_jugada_se_rechaza(self):
        game = preparar(95070)
        a = anulador(game, P0)
        a.zona = Zone.CASTILLO
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                a, P0, Zone.CASTILLO, autorizado_por_efecto=True)


class VerboDirecto(unittest.TestCase):
    def test_anular_por_uid_marca_y_la_carta_va_al_destino_del_verbo(self):
        from myl.engine.efectos import anular
        game = preparar(95075)
        x = talisman_a(game, P0)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(anular(game, P1, carta=x.uid, destino="destierro"),
                         [x.uid])
        self.assertTrue(game.en_curso[-1].anulada)
        # segunda anulación: no es legal y no marca nada más
        self.assertEqual(anular(game, P1, carta=x.uid), [])
        self.assertEqual(eventos(game, "anulacion_fallida")[0].datos["motivo"],
                         "ya_anulada")
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.DESTIERRO)
        self.assertEqual(len(cp042(game)), 1)

    def test_anular_sin_jugada_en_curso_no_hace_nada(self):
        from myl.engine.efectos import anular
        game = preparar(95076)
        self.assertEqual(anular(game, P1, carta=999999), [])
        self.assertEqual(anular(game, P1), [])
        self.assertEqual(cp042(game), [])
        with self.assertRaises(Exception):
            anular(game, P1, carta=True)
        with self.assertRaises(Exception):
            anular(game, P1, carta=1, destino="mano")


# ----------------------------------------------------------------------
# Activadas de respuesta (objetivo implícito: la jugada de la ventana)
# ----------------------------------------------------------------------
class ActivadaDeRespuesta(unittest.TestCase):
    def _escenario(self, seed):
        game = preparar(seed)
        fuente = G.fuente_en_juego(game, P1)
        game.habilidades[fuente.def_id] = {"activadas": [{
            "clave": "fixture:anula", "una_vez_por_turno": True,
            "respuesta": {"categoria": "anular"},
            "programa": [{"v": "anular"}],
        }]}
        return game, fuente

    def test_activada_anula_la_jugada_de_la_ventana(self):
        game, fuente = self._escenario(95080)
        x = talisman_a(game, P0)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1),
                         [Action.no_responder(), Action.habilidad(fuente.uid)])
        game.aplicar(Action.habilidad(fuente.uid))
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "jugada_anulada")), 1)
        self.assertEqual(len(cp042(game)), 1)
        self.assertEqual(game.en_curso, [])

    def test_activada_no_se_ofrece_si_la_jugada_es_inmune(self):
        game, fuente = self._escenario(95081)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["inmunidades"] = ["anular"]
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual(game.acciones_legales(P1), [Action.no_responder()])

    def test_activada_no_se_ofrece_fuera_del_paso_d(self):
        game, fuente = self._escenario(95082)
        self.assertNotIn(Action.habilidad(fuente.uid), game.acciones_legales())


# ----------------------------------------------------------------------
# Modos de ventana y pureza
# ----------------------------------------------------------------------
class ModosYPureza(unittest.TestCase):
    def test_modo_siempre_pregunta_a_ambos_aunque_uno_no_responda(self):
        game = preparar(95090, modo="siempre")
        x = talisman_a(game, P0)
        anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual((ventana(game).jugador, ventana(game).turno), (P1, 0))
        no_responder(game)
        self.assertEqual((ventana(game).jugador, ventana(game).turno), (P0, 1))
        self.assertEqual(game.acciones_legales(P0), [Action.no_responder()])
        self.assertEqual(game.acciones_legales(P1), [])
        no_responder(game)
        self.assertIsNone(ventana(game))
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_modo_por_defecto_salta_a_quien_no_tiene_respuesta(self):
        game = preparar(95091, modo="solo_si_hay_respuesta")
        x = talisman_a(game, P0)
        anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        self.assertEqual((ventana(game).jugador, ventana(game).turno), (P1, 0))
        no_responder(game)
        self.assertIsNone(ventana(game))           # P0 no tenía respuesta
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_modo_por_defecto_sin_respuestas_no_abre_ventana(self):
        game = preparar(95092, modo="solo_si_hay_respuesta")
        x = talisman_a(game, P0)
        game.aplicar(Action.jugar(x.uid))
        self.assertIsNone(ventana(game))
        self.assertIs(x.zona, Zone.CEMENTERIO)

    def test_pureza_de_las_consultas_en_cada_ventana(self):
        game = preparar(95093)
        x = talisman_a(game, P0)
        a = anulador(game, P1)
        anulador(game, P0, PECADO, de="cualquiera")
        game.aplicar(Action.jugar(x.uid))
        for _ in range(6):
            if ventana(game) is None:
                break
            marco = game.en_curso[-1]
            antes = foto(game)
            for j in (P0, P1):
                game.acciones_legales(j)
                game.respuestas_legales(j, marco)
                game.puede_anular_marco(marco)
                game._candidatas_jugada_en_curso(
                    j, {"de": "cualquiera", "filtro": None,
                        "sin_pagar_coste": False})
            game.quien_decide()
            self.assertEqual(foto(game), antes)
            if len(game.en_curso) == 1 and ventana(game).jugador == P1:
                game.aplicar(Action.jugar(a.uid))
            else:
                no_responder(game)

    def test_ambito_override_se_restaura(self):
        game = preparar(95094)
        x = talisman_a(game, P0)
        anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        marco = game.en_curso[-1]
        game.respuestas_legales(P1, marco)
        self.assertIsNone(game._marco_ambito)

    def test_pago_rechazado_no_cuenta_ni_mueve_oro(self):
        # caso 18
        game = preparar(95095)
        x = talisman_a(game, P0, pagar=False)
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(x.uid))
        self.assertEqual(foto(game), antes)
        self.assertEqual(game.state.jugadores[P0].jugadas_este_turno, 0)
        self.assertEqual(eventos(game, "jugada_declarada"), [])

    def test_anulador_sin_oro_no_se_ofrece(self):
        game = preparar(95096)
        x = talisman_a(game, P0)
        a = anulador(game, P1, pagar=False)
        game.aplicar(Action.jugar(x.uid))
        self.assertNotIn(Action.jugar(a.uid), game.acciones_legales(P1))

    def test_categoria_anular_habilitada_por_defecto(self):
        game = preparar(95097)
        # etapa 5: `anular`; etapa 6 añade `cancelar`; F3 etapa 8 añade
        # `prevenir`; F4 #251 añade `redirigir`.
        self.assertEqual(game.categorias_respuesta_aplicables,
                         frozenset({"anular", "cancelar", "prevenir",
                                    "redirigir"}))

    def test_jugandose_protege_a_la_carta_hasta_que_se_cierra(self):
        game = preparar(95098)
        x = talisman_a(game, P0)
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        self.assertTrue(x.jugandose)
        self.assertIs(x.zona, Zone.MANO)
        game.aplicar(Action.jugar(a.uid))
        pasar_ventanas(game)
        self.assertFalse(x.jugandose)
        self.assertFalse(a.jugandose)


# ----------------------------------------------------------------------
# Estructura de marcos
# ----------------------------------------------------------------------
class EstructuraDeMarcos(unittest.TestCase):
    def test_marco_de_la_respuesta_conoce_a_quien_responde(self):
        game = preparar(95100)
        x = talisman_a(game, P0)
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        marco_x = game.en_curso[-1]
        game.aplicar(Action.jugar(a.uid))
        marco_a = next(m for m in game.en_curso if m.uid == a.uid)
        self.assertIsInstance(marco_a, MarcoJugada)
        self.assertEqual(marco_a.responde_a, marco_x.id)
        self.assertIsNone(marco_x.responde_a)
        self.assertEqual(marco_a.inmunidades_fijadas, frozenset())
        self.assertTrue(marco_a.sin_pagar_coste is False)

    def test_marco_guarda_destino_si_anulado_y_anulada_por(self):
        game = preparar(95101)
        x = talisman_a(game, P0)
        game.habilidades[x.def_id]["resolucion_talisman"][
            "destino_si_anulado"] = "destierro"
        a = anulador(game, P1)
        game.aplicar(Action.jugar(x.uid))
        marco_x = game.en_curso[-1]
        self.assertEqual(marco_x.destino_si_anulado, "destierro")
        game.aplicar(Action.jugar(a.uid))
        while len(game.elecciones) and ventana(game) is not None \
                and not marco_x.anulada:
            no_responder(game)
        self.assertTrue(marco_x.anulada)
        self.assertEqual(marco_x.anulada_por,
                         {"fuente_uid": a.uid, "controlador": P1, "paso": "D"})
        pasar_ventanas(game)
        self.assertIs(x.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
