"""F1 Etapa 0: defectos latentes B1-B4 del control de turno y la Mano.

B1  quien_decide() / Game.jugar() con una elección pendiente del rival.
B2  auto_avanzar() no avanza de TP con elecciones pendientes.
B3  una carta `jugandose=True` en la Mano no es candidata ni movible por
    descartar, barajar, desterrar, poner_en_juego ni por costes de Mano.
B4  acciones_legales()/puede_activar_habilidad son puras (sin log ni RNG).

Los fixtures son de motor: no tocan el catálogo ni `completo_carta`.
"""
from __future__ import annotations

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, barajar, desterrar, descartar, mirar, mostrar,
    poner_en_juego,
)
from myl.engine.elecciones import TipoEleccion  # noqa: E402
from myl.engine.state import ErrorDeInvariante  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, definicion, nueva, oros, poner,
)


class _Fin(Exception):
    """Corta Game.jugar() cuando el bot activo recibe el control."""


def preparar(seed: int):
    game = nueva(seed)
    game.state.activo = 0
    game.state.inactivo = 1
    game.state.turno_de = 0
    return game


def foto(game):
    st = game.state
    zonas = tuple(
        (j.indice, z, tuple(c.uid for c in j.zona(z)))
        for j in st.jugadores for z in Zone
    )
    return (
        zonas, len(st.log), tuple(game.elecciones), game.rng.getstate(),
        st.tp, tuple(
            (j.oro_virtual, tuple(c.uid for c in j.reserva_oro))
            for j in st.jugadores
        ),
    )


class B1_EleccionDelRival(unittest.TestCase):
    def _con_eleccion_rival(self, seed=78001):
        game = preparar(seed)
        for _ in range(3):
            poner(game, definicion(CardType.ALIADO), 1, Zone.MANO)
        descartar(game, 0, 1, a="rival")
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].jugador, 1)
        return game

    def test_quien_decide_es_el_duenio_de_la_eleccion(self):
        game = self._con_eleccion_rival()
        self.assertEqual(game.state.turno_de, 0)
        self.assertEqual(game.quien_decide(), 1)
        acciones = game.acciones_legales()
        self.assertTrue(acciones)
        self.assertTrue(all(a.tipo is ActionType.ELEGIR_CARTAS for a in acciones))

    def test_jugar_no_falla_cuando_la_eleccion_es_del_rival(self):
        game = self._con_eleccion_rival(78002)
        llamadas = []

        def bot0(st, acc):
            llamadas.append(0)
            raise _Fin

        def bot1(st, acc):
            llamadas.append(1)
            return acc[0]

        mano_rival = len(game.state.jugadores[1].mano)
        with self.assertRaises(_Fin):
            game.jugar(bot0, bot1)
        self.assertEqual(llamadas, [1, 0])
        self.assertEqual(len(game.state.jugadores[1].mano), mano_rival - 1)
        self.assertFalse(game.elecciones)


class B2_AutoAvanzarConEleccion(unittest.TestCase):
    def test_no_avanza_de_tp_con_eleccion_abierta_en_asignacion_dano(self):
        game = preparar(78010)
        for _ in range(3):
            poner(game, definicion(CardType.ALIADO), 1, Zone.MANO)
        descartar(game, 0, 1, a="rival")
        game.state.tp = TP.ASIGNACION_DANO
        pendiente = tuple(game.elecciones)
        game.auto_avanzar()
        self.assertIs(game.state.tp, TP.ASIGNACION_DANO)
        self.assertEqual(tuple(game.elecciones), pendiente)


class B3_CartaJugandoseEnMano(unittest.TestCase):
    def _mano(self, seed, *, otras=2):
        game = preparar(seed)
        jug = poner(game, definicion(CardType.TALISMAN), 0, Zone.MANO)
        jug.jugandose = True
        resto = [poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
                 for _ in range(otras)]
        return game, jug, resto

    def assertIntacta(self, jug):
        self.assertIs(jug.zona, Zone.MANO)
        self.assertTrue(jug.jugandose)

    def _eleccion_sin(self, game, jug, resto):
        self.assertEqual(len(game.elecciones), 1)
        pend = game.elecciones[0]
        self.assertEqual(pend.tipo, TipoEleccion.CARTAS)
        self.assertNotIn(jug.uid, pend.candidatos)
        self.assertCountEqual(pend.candidatos, [c.uid for c in resto])

    def test_descartar_no_ofrece_ni_mueve(self):
        game, jug, resto = self._mano(78020)
        descartar(game, 0, 1)
        self._eleccion_sin(game, jug, resto)
        game.elecciones.clear()
        descartar(game, 0, 5)
        self.assertIntacta(jug)
        for c in resto:
            self.assertIs(c.zona, Zone.CEMENTERIO)

    def test_descartar_varias_directo_no_mueve_la_jugandose(self):
        game, jug, _ = self._mano(78021)
        try:
            game.descartar_varias(0, [jug])
        except (GameError, ErrorDeEfecto, ErrorDeInvariante, ValueError):
            pass
        self.assertIntacta(jug)

    def test_barajar_desde_mano_no_ofrece_ni_mueve(self):
        game, jug, resto = self._mano(78022)
        barajar(game, 0, 1, objetivo="mano")
        self._eleccion_sin(game, jug, resto)
        game.elecciones.clear()
        barajar(game, 0, 5, objetivo="mano", al_azar=True)
        self.assertIntacta(jug)
        self.assertEqual(game.state.jugadores[0].mano, [jug])

    def test_desterrar_desde_mano_no_ofrece_ni_mueve(self):
        game, jug, resto = self._mano(78023)
        desterrar(game, 0, 1, zonas=("mano",))
        self._eleccion_sin(game, jug, resto)
        game.elecciones.clear()
        desterrar(game, 0, 5, zonas=("mano",))
        self.assertIntacta(jug)
        for c in resto:
            self.assertIs(c.zona, Zone.DESTIERRO)

    def test_poner_en_juego_desde_mano_no_ofrece_ni_mueve(self):
        game = preparar(78024)
        jug = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
        jug.jugandose = True
        otras = [poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
                 for _ in range(2)]
        antes = foto(game)
        try:
            resultado = poner_en_juego(game, 0, carta=jug.uid, desde="mano")
        except (GameError, ErrorDeEfecto):
            resultado = {"movidas": []}
        self.assertFalse(resultado.get("movidas"))
        self.assertIntacta(jug)
        poner_en_juego(game, 0, n=1, desde="mano")
        self.assertTrue(game.elecciones)
        self.assertNotIn(jug.uid, game.elecciones[0].candidatos)
        self.assertCountEqual(game.elecciones[0].candidatos,
                              [c.uid for c in otras])
        game.elecciones.clear()
        poner_en_juego(game, 0, n=5, desde="mano")
        self.assertIntacta(jug)
        for c in otras:
            self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        del antes

    def test_costes_de_mano_excluyen_y_no_revelan(self):
        for accion in ("descartar", "barajar", "desterrar"):
            with self.subTest(accion=accion):
                game, jug, resto = self._mano(78025, otras=1)
                kwargs = {"zona": "mano"} if accion == "desterrar" else {}
                coste = Coste(accion=accion, n=2, **kwargs)
                pagable, _ = puede_pagar_accion(game, 0, coste)
                self.assertFalse(pagable)
                antes = foto(game)
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(game, 0, coste)
                self.assertIntacta(jug)
                self.assertIs(resto[0].zona, Zone.MANO)
                reveladas = [
                    e for e in game.state.log.events
                    if e.datos.get("uid") == jug.uid
                    or jug.uid in (e.datos.get("mostradas") or ())
                ]
                self.assertEqual(reveladas, [])
                # el rechazo previo al pago no debe tocar recursos ni zonas
                self.assertEqual(foto(game)[0], antes[0])
                self.assertEqual(foto(game)[3], antes[3])

    def test_coste_de_mano_con_suficientes_elegibles_ignora_la_jugandose(self):
        game, jug, resto = self._mano(78026, otras=2)
        coste = Coste(accion="descartar", n=2)
        pagable, _ = puede_pagar_accion(game, 0, coste)
        self.assertTrue(pagable)
        pagar_accion(game, 0, coste)
        self.assertIntacta(jug)
        for c in resto:
            self.assertIs(c.zona, Zone.CEMENTERIO)


class B4_PurezaDeAccionesLegales(unittest.TestCase):
    def _fuente(self, game):
        return poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)

    def test_declaraciones_no_soportadas_no_escriben_log(self):
        game = preparar(78030)
        fuente = self._fuente(game)
        game.habilidades[fuente.def_id] = {"activadas": [
            {"clave": "fx:cond", "condiciones": [{"tipo": "inexistente"}],
             "programa": [{"v": "robar", "params": {"n": 1}}]},
            {"clave": "fx:cond2", "condiciones": "no es lista",
             "programa": [{"v": "robar", "params": {"n": 1}}]},
            {"clave": "fx:coste", "coste": {"tipo": "raro"},
             "programa": [{"v": "robar", "params": {"n": 1}}]},
        ]}
        antes = foto(game)
        acciones = game.acciones_legales()
        self.assertEqual(foto(game), antes)
        self.assertFalse([a for a in acciones
                          if a.tipo is ActionType.ACTIVAR_HABILIDAD])
        puede, _ = game.puede_activar_habilidad(fuente, "fx:cond")
        self.assertFalse(puede)
        self.assertEqual(foto(game), antes)
        self.assertEqual(
            game.state.log.of_type("habilidad_activacion_no_soportada"), [])

    def test_consulta_no_limpia_el_uso_de_un_turno_anterior(self):
        game = preparar(78031)
        fuente = self._fuente(game)
        game.habilidades[fuente.def_id] = {"activadas": [
            {"clave": "fx:uso", "una_vez_por_turno": True,
             "programa": [{"v": "robar", "params": {"n": 1}}]},
        ]}
        game.state.turno = 5
        fuente.habilidades_usadas["fx:uso"] = (3, fuente.zona)
        antes = dict(fuente.habilidades_usadas)
        acciones = game.acciones_legales()
        self.assertEqual(fuente.habilidades_usadas, antes)
        self.assertTrue([a for a in acciones
                         if a.tipo is ActionType.ACTIVAR_HABILIDAD])

    def test_activar_con_declaracion_invalida_deja_constancia(self):
        game = preparar(78032)
        fuente = self._fuente(game)
        game.habilidades[fuente.def_id] = {"activadas": [
            {"clave": "fx:cond", "condiciones": [{"tipo": "inexistente"}],
             "programa": [{"v": "robar", "params": {"n": 1}}]},
        ]}
        with self.assertRaises(GameError):
            game.aplicar(Action.habilidad(fuente.uid))
        self.assertTrue(
            game.state.log.of_type("habilidad_activacion_no_soportada"))

    def test_partidas_sembradas_acciones_legales_puras(self):
        from myl.bot.deckbuilder import construir_mazo
        from myl.engine import Game

        for seed in (11, 12, 13):
            game = Game(
                [construir_mazo(DB, seed=seed, nombre="A"),
                 construir_mazo(DB, seed=seed + 1, nombre="B")],
                DB, seed=seed * 7, nombres=("A", "B"),
            )
            azar = random.Random(seed)
            for _ in range(400):
                if game.state.ganador is not None:
                    break
                if game.pendientes_mul:
                    j = game.pendientes_mul[0]
                else:
                    game.auto_avanzar()
                    if game.state.ganador is not None:
                        break
                    j = game.quien_decide()
                antes = foto(game)
                acciones = game.acciones_legales(j)
                self.assertEqual(foto(game), antes,
                                 f"acciones_legales no es pura (seed {seed})")
                game.aplicar(azar.choice(acciones))


class Mirar_MostrarOmitenCartaJugandose(unittest.TestCase):
    """Extensión técnica de CP-010 (F1 etapa 2): Mirar y Mostrar sobre la Mano
    omiten las cartas `jugandose=True`, como ya hace Mirar con el Castillo."""

    def _mano_rival(self, seed):
        game = preparar(seed)
        visible = poner(game, definicion(CardType.ALIADO), 1, Zone.MANO)
        jugandose = poner(game, definicion(CardType.TALISMAN), 1, Zone.MANO)
        jugandose.jugandose = True
        return game, visible, jugandose

    def test_mirar_mano_rival_omite_la_carta_jugandose(self):
        game, visible, jugandose = self._mano_rival(79601)
        r = mirar(game, 0, zona="mano", de="rival", todas=True)
        self.assertEqual(r["cantidad"], 1)
        miradas = [e.datos["uid"] for e in game.state.log.events
                   if e.tipo == "mirar_carta"]
        self.assertEqual(miradas, [visible.uid])

    def test_mostrar_mano_rival_completa_omite_la_carta_jugandose(self):
        game, visible, jugandose = self._mano_rival(79602)
        mostrar(game, 0, objetivo="mano_rival", todas=True, motivo="fixture")
        mostradas = {e.datos["uid"] for e in game.state.log.of_type(
            "mostrar_carta")}
        self.assertEqual(mostradas, {visible.uid})

    def test_mostrar_seleccion_de_la_carta_jugandose_se_rechaza(self):
        game, visible, jugandose = self._mano_rival(79603)
        with self.assertRaises(ErrorDeEfecto):
            mostrar(game, 0, objetivo="mano_rival", seleccion=[jugandose.uid],
                    motivo="fixture")
        self.assertEqual(game.state.log.of_type("mostrar_carta"), [])
        mostrar(game, 0, objetivo="mano_rival", seleccion=[visible.uid],
                motivo="fixture")
        self.assertEqual({e.datos["uid"] for e in game.state.log.of_type(
            "mostrar_carta")}, {visible.uid})


if __name__ == "__main__":
    unittest.main()
