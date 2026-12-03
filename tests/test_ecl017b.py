"""Cobertura de ECL-017 (dudas 1 a 4 de F3_ecl017.md §6), reglas ya adoptadas.

Duda 1: el ETB de `poner_en_juego` / `poner_en_oro_pagado` nacido durante un
efecto espera al cierre del efecto completo.
Duda 2: salida y ETB nacidos en el mismo efecto forman un único bloque APNAP.
Duda 3: las disparadas nacidas del pago de Subir, Poner en Castillo y del coste
alternativo van al paso C (CP-058).
Duda 4: CP-057 también para descartes nacidos en un efecto.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from myl.engine import Action, CardType, Zone  # noqa: E402
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from tests import test_talismanes_objetivos as O  # noqa: E402
from tests.test_buscar_jugar_talismanes import agregar_etb, poner  # noqa: E402
from tests.test_ecl017 import (  # noqa: E402
    MODOS, cp058, indice, observadora, robar, robos, talisman,
)
from tests.test_paso_d_disparadas import (  # noqa: E402
    correr, eventos, no_responder, preparar,
)
from tests.test_salida_apnap import aliado_en_juego, salida  # noqa: E402
from tests.test_cancelar import XANADU  # noqa: E402

P0, P1 = 0, 1


PONER = {"v": "poner_en_juego", "params": {"n": 1, "desde": "mano"}}


def PONER_ORO(oro, **extra):
    return {"v": "poner_en_oro_pagado",
            "params": {"carta": oro.uid, "desde": "mano", **extra}}


def cp057(game):
    return [e for e in game.state.log.events
            if e.tipo == "criterio_provisional_aplicado"
            and "CP-057" in str(e.datos)]


def correr_con_ordenes(game, elegir=()):
    """Como `correr`, pero devuelve cuántas elecciones ORDEN se vieron y con
    cuántos candidatos cada una; las elecciones de cartas eligen ``elegir``."""
    ordenes = []
    guardia = 0
    while game.elecciones and guardia < 60:
        guardia += 1
        e = game.elecciones[0]
        if e.tipo is TipoEleccion.RESPUESTA:
            no_responder(game)
        elif e.tipo is TipoEleccion.ORDEN:
            if not e.eleccion_uids:
                ordenes.append(len(e.candidatos))
            game.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        elif e.tipo is TipoEleccion.CARTAS:
            game.aplicar(Action.elegir_cartas(tuple(elegir)))
        else:
            raise AssertionError(f"elección inesperada: {e.tipo}")
    return ordenes


def aliado_con_etb(game, dueno, pasos, zona=Zone.MANO):
    a = O.aliado(game, dueno, zona=zona)
    agregar_etb(game, a, pasos)
    return a


def oro_con_etb(game, dueno, pasos, zona=Zone.MANO):
    d = O.def_limpia(game, CardType.ORO)
    o = poner(game, d, dueno, zona)
    agregar_etb(game, o, pasos)
    return o


class Duda1EtbDeVerbosDePoner(unittest.TestCase):
    def test_poner_en_juego_etb_espera_al_cierre_del_efecto(self):
        # `poner_en_juego` aún no admite el contexto `carta_fuente` de un
        # Talismán: se prueba con el programa contenedor directo.
        from myl.engine.efectos import aplicar_programa
        g = preparar(99501, turno_de=P0)
        a = aliado_con_etb(g, P0, [robar(1)])
        aplicar_programa(g, [PONER, robar(3)], P0)
        correr_con_ordenes(g, [a.uid])
        self.assertEqual(robos(g), [(P0, 3), (P0, 1)])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_poner_en_oro_pagado_etb_espera_al_cierre_del_efecto(self):
        for modo in MODOS:
            g = preparar(99502, turno_de=P0, modo=modo)
            o = oro_con_etb(g, P0, [robar(1)])
            t = talisman(g, [
                {"v": "poner_en_oro_pagado",
                 "params": {"carta": o.uid, "desde": "mano"}},
                robar(3)])
            g.aplicar(Action.jugar(t.uid))
            correr(g)
            self.assertEqual(robos(g), [(P0, 3), (P0, 1)], modo)

    def test_sin_efecto_contenedor_el_etb_sigue_inmediato(self):
        from myl.engine.efectos import poner_en_juego
        g = preparar(99503, turno_de=P0)
        a = aliado_con_etb(g, P0, [robar(1)])
        poner_en_juego(g, P0, carta=a.uid, desde="mano")
        correr(g)
        self.assertEqual(robos(g), [(P0, 1)])


class Duda2BloqueUnicoSalidaYEtb(unittest.TestCase):
    def test_salida_y_etb_del_mismo_efecto_forman_un_bloque_apnap(self):
        for modo in MODOS:
            g = preparar(99504, turno_de=P0, modo=modo)
            # Salida de P0 (jugador activo) y ETB que controla P1: aunque el
            # ETB nazca después, APNAP exige primero al jugador activo.
            x = aliado_en_juego(g, P0, salida("fix:x", pasos=[robar(1)]))
            y = oro_con_etb(g, P0, [robar(2)])
            t = talisman(g, [
                {"v": "destruir", "params": {"carta": x.uid, "a": "propio"}},
                PONER_ORO(y, destinatario=1)])
            g.aplicar(Action.jugar(t.uid))
            correr_con_ordenes(g)
            self.assertEqual(robos(g), [(P0, 1), (P1, 2)], modo)

    def test_dos_del_mismo_jugador_piden_una_sola_orden(self):
        for modo in MODOS:
            g = preparar(99505, turno_de=P0, modo=modo)
            x = aliado_en_juego(g, P0, salida("fix:x", pasos=[robar(1)]))
            w = aliado_en_juego(g, P0, salida("fix:w", pasos=[robar(4)]))
            y = oro_con_etb(g, P0, [robar(2)])
            t = talisman(g, [
                {"v": "destruir", "params": {"carta": x.uid, "a": "propio"}},
                {"v": "destruir", "params": {"carta": w.uid, "a": "propio"}},
                PONER_ORO(y)])
            g.aplicar(Action.jugar(t.uid))
            ordenes = correr_con_ordenes(g)
            self.assertEqual(ordenes, [3], modo)
            self.assertEqual(len(robos(g)), 3, modo)


class Duda3PasoCDeSubirYPonerEnCastillo(unittest.TestCase):
    def _salida_oro(self, g, carta):
        from myl.engine.triggers import Disparador
        g.registro.registrar(carta.uid, Disparador(
            evento="salida", clave="fix:s", verbos=[],
            params={"programa": [{"v": "generar_oro", "params": {"n": 3}}]}))

    def _comprobar(self, g):
        ev = g.state.log.events
        self.assertLess(indice(g, "habilidad_activada"),
                        indice(g, "salida_dispara"))
        self.assertEqual([e.datos["cantidad"] for e in ev
                          if e.tipo == "oro_virtual_generado"], [3, 1])
        self.assertEqual(len(cp058(g)), 1)

    def test_subir_las_salidas_del_coste_van_al_paso_c(self):
        from tests import test_coste_subir as S
        g = S.nueva()
        fuente = S.en_zona(g, Zone.LINEA_DEFENSA)
        c = S.en_zona(g, Zone.LINEA_ATAQUE)
        self._salida_oro(g, c)
        S.set_activada(g, fuente, {"tipo": "accion", "accion": "subir",
                                   "n": 1, "oro": 0},
                       [{"v": "generar_oro", "params": {"n": 1}}])
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(c.uid,)))
        self._comprobar(g)

    def test_poner_en_castillo_las_salidas_del_coste_van_al_paso_c(self):
        from tests import test_coste_poner_en_castillo as PC
        g = PC.nueva()
        fuente = PC.carta(g, CardType.TOTEM, zona=Zone.LINEA_APOYO)
        objetivo = PC.carta(g)
        PC.carta(g, CardType.ORO, zona=Zone.RESERVA_ORO)
        self._salida_oro(g, objetivo)
        PC.set_activada(g, fuente, {
            "tipo": "accion", "accion": "poner_en_castillo", "n": 1,
            "oro": 1, "posicion": "tope", "filtro": CardType.ALIADO},
            programa=[{"v": "generar_oro", "params": {"n": 1}}])
        g.aplicar(Action.habilidad(fuente.uid, seleccion=(objetivo.uid,)))
        self._comprobar(g)


class Duda4Cp057EnDescartes(unittest.TestCase):
    def _escenario(self, seed, modo, con_observadora=True):
        g = preparar(seed, turno_de=P0, modo=modo)
        if con_observadora:
            observadora(g, P1, "fix:obs", [robar(7)])
        poner(g, O.def_limpia(g, CardType.ALIADO), P1, Zone.MANO)
        while len(g.state.jugadores[P1].mano) > 1:
            g.state.jugadores[P1].mano.pop()
        # Una salida (disparada) cuyo efecto hace descartar al oponente.
        x = aliado_en_juego(g, P0, salida("fix:x", pasos=[
            {"v": "descartar", "params": {"n": 1, "a": "oponente"}},
            robar(3)]))
        t = talisman(g, [{"v": "destruir",
                          "params": {"carta": x.uid, "a": "propio"}}])
        g.aplicar(Action.jugar(t.uid))
        correr_con_ordenes(g)
        return g

    def test_descarte_nacido_en_el_efecto_de_una_disparada_emite_cp057(self):
        for modo in MODOS:
            g = self._escenario(99506, modo)
            self.assertEqual([n for _j, n in robos(g)], [3, 7], modo)
            self.assertEqual(len(cp057(g)), 1, modo)

    def test_descarte_sin_observadoras_no_emite_cp057(self):
        g = self._escenario(99507, "siempre", con_observadora=False)
        self.assertFalse(cp057(g))

    def test_descarte_de_un_talisman_no_emite_cp057(self):
        g = preparar(99508, turno_de=P0)
        observadora(g, P1, "fix:obs", [robar(7)])
        poner(g, O.def_limpia(g, CardType.ALIADO), P1, Zone.MANO)
        while len(g.state.jugadores[P1].mano) > 1:
            g.state.jugadores[P1].mano.pop()
        t = talisman(g, [{"v": "descartar",
                          "params": {"n": 1, "a": "oponente"}}])
        g.aplicar(Action.jugar(t.uid))
        correr_con_ordenes(g)
        self.assertEqual([n for _j, n in robos(g)], [7])
        self.assertFalse(cp057(g))


class Duda5BloqueUnicoConDescartes(unittest.TestCase):
    """Los descartes nacidos en un efecto van en el mismo bloque APNAP que las
    salidas y los ETB nacidos en él (una sola ORDEN por jugador con >= 2)."""

    @staticmethod
    def _mano_de_uno(g, jugador):
        poner(g, O.def_limpia(g, CardType.ALIADO), jugador, Zone.MANO)
        while len(g.state.jugadores[jugador].mano) > 1:
            g.state.jugadores[jugador].mano.pop()

    def test_salida_y_descarte_del_mismo_jugador_piden_una_sola_orden(self):
        for modo in MODOS:
            g = preparar(99509, turno_de=P0, modo=modo)
            self._mano_de_uno(g, P1)
            observadora(g, P1, "fix:obs", [robar(7)])
            x = aliado_en_juego(g, P1, salida("fix:x", pasos=[robar(1)]))
            t = talisman(g, [
                {"v": "destruir", "params": {"carta": x.uid, "a": "rival"}},
                {"v": "descartar", "params": {"n": 1, "a": "oponente"}}])
            g.aplicar(Action.jugar(t.uid))
            ordenes = correr_con_ordenes(g)
            self.assertEqual(ordenes, [2], modo)
            self.assertEqual(sorted(n for _j, n in robos(g)), [1, 7], modo)

    def test_apnap_entre_descarte_y_salida_nacidos_en_el_mismo_efecto(self):
        for modo in MODOS:
            g = preparar(99510, turno_de=P0, modo=modo)
            self._mano_de_uno(g, P1)
            observadora(g, P1, "fix:obs", [robar(7)])
            x = aliado_en_juego(g, P0, salida("fix:x", pasos=[robar(1)]))
            # El descarte (rival) nace antes que la salida (jugador activo):
            # APNAP exige igualmente al jugador activo primero.
            t = talisman(g, [
                {"v": "descartar", "params": {"n": 1, "a": "oponente"}},
                {"v": "destruir", "params": {"carta": x.uid, "a": "propio"}}])
            g.aplicar(Action.jugar(t.uid))
            correr_con_ordenes(g)
            self.assertEqual(robos(g), [(P0, 1), (P1, 7)], modo)


class Duda6PonerEnJuegoUnitarioConCartaFuente(unittest.TestCase):
    """`poner_en_juego` unitario acepta el contexto `carta_fuente` que pasa un
    Talismán o una activada (la carta cuyo efecto pone en juego)."""

    def test_talisman_pone_en_juego_con_carta_unitaria(self):
        for modo in MODOS:
            g = preparar(99511, turno_de=P0, modo=modo)
            a = O.aliado(g, P0, zona=Zone.MANO)
            t = talisman(g, [{"v": "poner_en_juego",
                              "params": {"carta": a.uid, "desde": "mano"}}])
            g.aplicar(Action.jugar(t.uid))
            correr(g)
            self.assertIs(a.zona, Zone.LINEA_DEFENSA, modo)
            fallos = [e for e in g.state.log.events
                      if e.tipo == "talisman_resolucion_finalizada"
                      and e.datos.get("errores")]
            self.assertEqual(fallos, [], modo)

    def test_activada_pone_en_juego_con_carta_unitaria(self):
        for modo in MODOS:
            g = preparar(99512, turno_de=P0, modo=modo)
            a = O.aliado(g, P0, zona=Zone.MANO)
            f = poner(g, XANADU, P0, Zone.LINEA_APOYO)
            g.habilidades[XANADU.id] = {"activadas": [{
                "clave": "fix:pone", "una_vez_por_turno": True,
                "momentos": ["vigilia_propia"],
                "programa": [{"v": "poner_en_juego",
                              "params": {"carta": a.uid, "desde": "mano"}}],
            }]}
            g.aplicar(Action.habilidad(f.uid))
            correr(g)
            self.assertIs(a.zona, Zone.LINEA_DEFENSA, modo)

    def test_el_etb_de_la_carta_puesta_conserva_la_fuente_correcta(self):
        g = preparar(99513, turno_de=P0)
        a = aliado_con_etb(g, P0, [robar(5)])
        t = talisman(g, [{"v": "poner_en_juego",
                          "params": {"carta": a.uid, "desde": "mano"}}])
        g.aplicar(Action.jugar(t.uid))
        correr_con_ordenes(g)
        self.assertEqual(robos(g), [(P0, 5)])

    def test_carta_fuente_invalida_o_discordante_se_rechaza(self):
        from myl.engine.efectos import ErrorDeEfecto, poner_en_juego
        g = preparar(99514, turno_de=P0)
        a = O.aliado(g, P0, zona=Zone.MANO)
        b = O.aliado(g, P0, zona=Zone.MANO)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(g, P0, carta=a.uid, desde="mano", carta_fuente="x")
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(g, P0, carta=a.uid, desde="mano",
                           carta_fuente=b.uid, fuente=a)
        self.assertIs(a.zona, Zone.MANO)
        poner_en_juego(g, P0, carta=a.uid, desde="mano", carta_fuente=None)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
