"""Auditoria de derrota, continuaciones y validacion previa de Mostrar."""
from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, Game, Zone
from myl.engine.cards import CardInst
from myl.engine.efectos import EFECTOS, ErrorDeEfecto, aplicar_programa, mostrar
from myl.engine.continuas import _Declaracion
from myl.engine.trazabilidad import resumen_partida_desde_game


DB = CardDb.load()


def nueva(seed: int = 12001) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 13,
        nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
    game.elecciones.clear()
    game.state.log.clear()
    return game


def poner(game: Game, jugador: int, numero: int, zona: Zone) -> CardInst:
    defn = next(c for c in DB.all() if c.numero == str(numero).zfill(3))
    carta = CardInst(
        uid=game.state.nuevo_uid(), def_id=defn.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=defn.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(carta)
    return carta


def eventos(game: Game, tipo: str) -> list:
    return game.state.log.of_type(tipo)


def tick(game: Game, tipo: str) -> int:
    encontrados = eventos(game, tipo)
    if not encontrados:
        raise AssertionError(f"no se registro el evento {tipo!r}")
    return encontrados[-1].tick


def resolver_etb_trono_sin_fondo(
    game: Game, *, conservar_en_castillo: int | None = None,
) -> None:
    """Termina el ETB de Trono eligiendo sus destinos reales."""
    while game.elecciones:
        pend = game.elecciones[0]
        if pend.clave.startswith("mirar_destino:"):
            elegida = next((uid for uid in pend.candidatos
                            if uid != conservar_en_castillo), pend.candidatos[0])
            game.aplicar(Action.elegir_cartas([elegida]))
        elif pend.clave.startswith(("mirar_orden_tope:", "mirar_orden_resto:")):
            for uid in pend.candidatos:
                game.aplicar(Action.elegir_orden(uid))
        else:
            raise AssertionError(f"eleccion inesperada: {pend.clave}")


class MostrarAuditTests(unittest.TestCase):
    def test_revealing_unmatched_last_castle_card_does_not_lose(self):
        game = nueva()
        last = poner(game, 0, 56, Zone.CASTILLO)

        result = mostrar(game, 0, n=1, filtro="oro")

        self.assertIsNone(game.state.ganador)
        self.assertIs(last.zona, Zone.CASTILLO)
        self.assertEqual(result["movidas"], [])
        self.assertEqual([e.datos["uid"] for e in eventos(game, "mostrar_carta")],
                         [last.uid])
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def test_moving_last_castle_card_to_each_destination_loses_immediately(self):
        destinations = ("mano", "cementerio", "destierro", "oro_pagado")
        for index, destination in enumerate(destinations):
            with self.subTest(destination=destination):
                game = nueva(12010 + index)
                last = poner(game, 0, 227, Zone.CASTILLO)

                result = mostrar(game, 0, n=1, filtro="oro", destino=destination)

                self.assertEqual(game.state.ganador, 1)
                self.assertIs(last.zona, {
                    "mano": Zone.MANO,
                    "cementerio": Zone.CEMENTERIO,
                    "destierro": Zone.DESTIERRO,
                    "oro_pagado": Zone.ORO_PAGADO,
                }[destination])
                self.assertEqual(result["movidas"], [last.uid])
                self.assertEqual(eventos(game, "fin")[-1].datos["perdedor"], 0)
                self.assertEqual(eventos(game, "barajar_castillo"), [])
                self.assertEqual(eventos(game, "etb_dispara"), [])

    def test_last_card_entry_to_play_loses_before_etb_or_followup(self):
        game = nueva(12020)
        last = poner(game, 0, 25, Zone.CASTILLO)
        aplicar_programa(game, [
            {"op": "mostrar", "params": {
                "n": 1, "filtro": "oro", "destino": "oro_pagado",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(last.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])

    def test_etb_defeat_after_container_stops_remaining_etb(self):
        # CP-038: el lote entra, se baraja, se cierra Mostrar y termina el
        # programa exterior antes del ETB. La derrota la causa el ETB después.
        game = nueva(12025)
        trono = poner(game, 0, 25, Zone.CASTILLO)
        second_gold = poner(game, 0, 227, Zone.CASTILLO)
        last = poner(game, 0, 53, Zone.CASTILLO)
        exterior = []

        with patch.dict(EFECTOS, {"_fixture_exterior":
                                  lambda game, jugador, **kw: exterior.append(jugador) or {}}):
            aplicar_programa(game, [
                {"op": "mostrar", "params": {
                    "n": 2, "filtro": "oro", "destino": "oro_pagado",
                }},
                {"v": "_fixture_exterior"},
            ], 0)
            self.assertEqual(exterior, [0])
            resolver_etb_trono_sin_fondo(game)

        # El ETB de #025 mira la única carta restante y la pone en Mano: vacía
        # el Castillo y decide la partida después del contenedor.
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(trono.zona, Zone.ORO_PAGADO)
        self.assertIs(second_gold.zona, Zone.ORO_PAGADO)
        self.assertIs(last.zona, Zone.MANO)
        self.assertEqual(eventos(game, "mostrar_resuelto")[-1]
                         .datos["movidas"], [trono.uid, second_gold.uid])
        self.assertEqual(sum(e.datos.get("carta") == trono.uid
                             for e in eventos(game, "etb_dispara")), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertLess(tick(game, "barajar_castillo"), tick(game, "etb_dispara"))
        self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
        self.assertEqual(exterior, [0])

    def test_castle_inspection_exhaustion_does_not_empty_physical_castle(self):
        game = nueva(12030)
        cards = [poner(game, 0, n, Zone.CASTILLO) for n in (56, 53)]

        result = mostrar(game, 0, n=3, filtro="oro")

        self.assertIsNone(game.state.ganador)
        self.assertEqual(result["movidas"], [])
        self.assertEqual({c.uid for c in game.state.jugadores[0].castillo},
                         {c.uid for c in cards})
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in cards))
        self.assertEqual([e.datos["uid"] for e in eventos(game, "mostrar_carta")],
                         [c.uid for c in cards])

    def test_trono_etb_runs_after_show_shuffle_and_outer_program(self):
        # CP-038 (ECL-001): el ETB capturado se despacha tras el barajado, el
        # cierre de Mostrar y el resto del programa contenedor.
        game = nueva(12040)
        trono = poner(game, 0, 25, Zone.CASTILLO)
        looked = [poner(game, 0, n, Zone.CASTILLO) for n in (53, 234, 56)]
        suffix = poner(game, 0, 277, Zone.CASTILLO)
        hand_before = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"op": "mostrar", "params": {
                "n": 1, "filtro": "oro", "destino": "oro_pagado",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_destino:"))
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), hand_before + 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
        self.assertIs(trono.zona, Zone.ORO_PAGADO)

        resolver_etb_trono_sin_fondo(game)

        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        robos = eventos(game, "robar")
        self.assertEqual(len(robos), 1)
        self.assertEqual(robos[0].jugador, 0)
        self.assertEqual(len(game.state.jugadores[0].mano), hand_before + 2)
        self.assertLess(tick(game, "barajar_castillo"),
                        tick(game, "mostrar_resuelto"))
        self.assertLess(tick(game, "mostrar_resuelto"), robos[0].tick)
        self.assertLess(robos[0].tick, tick(game, "mirar_destinos_resueltos"))
        self.assertEqual(sum(1 for e in eventos(game, "etb_dispara")
                             if e.datos.get("carta") == trono.uid), 1)
        self.assertEqual(sum(1 for e in eventos(game, "mover")
                             if e.datos.get("carta") == trono.uid), 1)
        fisicas = [c for p in game.state.jugadores for z in Zone
                   for c in p.zona(z)]
        self.assertEqual(len(fisicas), len({c.uid for c in fisicas}))
        self.assertEqual({c.uid for c in fisicas},
                         {trono.uid, *(c.uid for c in looked), suffix.uid})

    def test_multiple_gold_etbs_after_batch_and_shuffle_once(self):
        # CP-038 + CP-020: ambos Oros entran como lote antes de cualquier ETB;
        # sus ETB se ordenan juntos tras el cierre del contenedor.
        game = nueva(12045)
        trono = poner(game, 0, 25, Zone.CASTILLO)
        diadema = poner(game, 0, 112, Zone.CASTILLO)
        looked = [diadema,
                  poner(game, 0, 53, Zone.CASTILLO),
                  poner(game, 0, 234, Zone.CASTILLO)]
        suffix = poner(game, 0, 277, Zone.CASTILLO)

        aplicar_programa(game, [
            {"op": "mostrar", "params": {
                "n": 2, "filtro": "oro", "destino": "oro_pagado",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(diadema.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        for token in list(game.elecciones[0].candidatos):
            game.aplicar(Action.elegir_orden(token))

        resolver_etb_trono_sin_fondo(game)

        self.assertFalse(game.elecciones)
        self.assertIs(trono.zona, Zone.ORO_PAGADO)
        self.assertIs(diadema.zona, Zone.ORO_PAGADO)
        self.assertEqual(sum(e.datos.get("carta") == trono.uid
                             for e in eventos(game, "etb_dispara")), 1)
        self.assertEqual(sum(e.datos.get("carta") == diadema.uid
                             for e in eventos(game, "etb_dispara")), 1)
        self.assertEqual(sum(e.datos.get("carta") == trono.uid
                             for e in eventos(game, "mover")), 1)
        self.assertEqual(sum(e.datos.get("carta") == diadema.uid
                             for e in eventos(game, "mover")), 1)
        self.assertEqual(len(eventos(game, "mostrar_carta")), 2)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
        robos = eventos(game, "robar")
        self.assertEqual(len(robos), 2)  # Programa exterior y ETB de Diadema.
        self.assertLess(tick(game, "mostrar_resuelto"), robos[0].tick)
        self.assertLess(robos[0].tick, tick(game, "etb_dispara"))
        self.assertLess(tick(game, "barajar_castillo"), robos[1].tick)
        self.assertIn(suffix, [c for c in game.state.jugadores[0].todas()])
        fisicas = [c for p in game.state.jugadores for z in Zone
                   for c in p.zona(z)]
        self.assertEqual(len(fisicas), len({c.uid for c in fisicas}))
        self.assertEqual({c.uid for c in fisicas},
                         {trono.uid, diadema.uid, *(c.uid for c in looked[1:]),
                          suffix.uid})

    def test_invalid_filter_and_attributes_fail_before_reveal(self):
        cases = (
            {"filtro": "filtro_inexistente"},
            {"filtro": {"o": ["filtro_inexistente", "oro"]}},
            {"filtro": "tipo_actual"},
            {"filtro": "oro", "requisitos": [
                {"filtro": "oro", "distinto": "fuerza"},
            ]},
            {"filtro": "oro", "destino": "zona_inexistente"},
        )
        for index, kwargs in enumerate(cases):
            with self.subTest(kwargs=kwargs):
                game = nueva(12050 + index)
                cards = [poner(game, 0, n, Zone.CASTILLO) for n in (227, 56)]
                rng_before = game.rng.getstate()
                log_before = game.state.log.to_json()

                with self.assertRaises(ErrorDeEfecto):
                    mostrar(game, 0, n=1, **kwargs)

                self.assertEqual({c.uid for c in game.state.jugadores[0].castillo},
                                 {c.uid for c in cards})
                self.assertEqual(game.state.log.to_json(), log_before)
                self.assertEqual(game.rng.getstate(), rng_before)
                self.assertEqual(game.elecciones, [])

    def test_bad_quantities_fail_before_mutation_and_zero_is_quiet(self):
        invalid = (-1, "1", 1.0, True)
        for index, amount in enumerate(invalid):
            with self.subTest(n=amount):
                game = nueva(12060 + index)
                cards = [poner(game, 0, n, Zone.CASTILLO) for n in (227, 56)]
                rng_before = game.rng.getstate()
                log_before = game.state.log.to_json()
                with self.assertRaises((ErrorDeEfecto, TypeError, ValueError)):
                    mostrar(game, 0, n=amount)
                self.assertEqual({c.uid for c in game.state.jugadores[0].castillo},
                                 {c.uid for c in cards})
                self.assertEqual(game.state.log.to_json(), log_before)
                self.assertEqual(game.rng.getstate(), rng_before)

        for index, amount in enumerate((-1, "2", True)):
            with self.subTest(requisito=amount):
                game = nueva(12070 + index)
                cards = [poner(game, 0, n, Zone.CASTILLO) for n in (227, 56)]
                with self.assertRaises((ErrorDeEfecto, TypeError, ValueError)):
                    mostrar(game, 0, requisitos=[{"filtro": "oro", "n": amount}])
                self.assertEqual(list(game.state.jugadores[0].castillo), cards)
                self.assertEqual(eventos(game, "mostrar_carta"), [])

        game = nueva(12080)
        only = poner(game, 0, 227, Zone.CASTILLO)
        result = mostrar(game, 0, n=0)
        self.assertEqual(result["reveladas"], [])
        self.assertEqual(result["movidas"], [])
        self.assertEqual(eventos(game, "mostrar_carta"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertIsNone(game.state.ganador)
        self.assertIs(only.zona, Zone.CASTILLO)

    def test_zero_with_explicit_shuffle_still_shuffles_once(self):
        game = nueva(12090)
        only = poner(game, 0, 227, Zone.CASTILLO)

        result = mostrar(game, 0, n=0, barajar_resto=True)

        self.assertEqual(result["reveladas"], [])
        self.assertEqual(result["movidas"], [])
        self.assertIs(only.zona, Zone.CASTILLO)
        self.assertIsNone(game.state.ganador)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def test_invalid_quantity_choice_is_rejected_before_opening_choice(self):
        for index, choice in enumerate((
            {"min": -1, "max": 2},
            {"min": "0", "max": 2},
            {"min": 2, "max": 1},
            {"min": 0, "max": True},
        )):
            with self.subTest(elegir_cantidad=choice):
                game = nueva(12100 + index)
                cards = [poner(game, 0, n, Zone.CASTILLO) for n in (227, 56)]
                log_before = game.state.log.to_json()
                rng_before = game.rng.getstate()

                with self.assertRaises(ErrorDeEfecto):
                    aplicar_programa(game, [{
                        "op": "mostrar",
                        "params": {
                            "n": 2, "filtro": "oro",
                            "elegir_cantidad": choice,
                        },
                    }], 0)

                self.assertEqual(game.elecciones, [])
                self.assertEqual(game.state.log.to_json(), log_before)
                self.assertEqual(game.rng.getstate(), rng_before)
                self.assertEqual({c.uid for c in game.state.jugadores[0].castillo},
                                 {c.uid for c in cards})

    def test_external_filter_exception_is_not_silently_swallowed(self):
        game = nueva(12110)
        card = poner(game, 0, 227, Zone.CASTILLO)

        def falla(_definicion, _contexto):
            raise ValueError("predicado de prueba")

        with self.assertRaisesRegex(RuntimeError, "predicado externo de Mostrar"):
            mostrar(game, 0, n=1, filtro=falla)

        self.assertIs(card.zona, Zone.CASTILLO)
        self.assertEqual(eventos(game, "mostrar_resuelto"), [])


class BR11Diagnostico(unittest.TestCase):
    """Caracterización técnica de BR-11, actualizada al cierre (2026-10-06).

    Q1/Q3 se rigen ahora por CP-038 (+CP-020/021), Q5 por CP-039 y Q6 por
    CP-040; las aserciones que antes observaban la ruta histórica por carta
    se reescribieron al contrato adoptado (ver br11_mostrar_oro_pagado.md).
    Los ETB/vetos declarativos aquí son fixtures sintéticos locales a Game.
    No se altera CardDb, completo_carta ni se conecta una carta real.
    """

    def etb_fixture(self, game, carta, pasos):
        game.habilidades[carta.def_id] = {
            "nombre": "Fixture técnico BR-11, no texto de carta",
            "programa": [{"evento": "etb", "clave": "fixture:br11",
                          "op": "secuencia", "pasos": pasos}],
        }

    def veto_fixture(self, game, fuente):
        veto = _Declaracion(
            clave="fixture:br11-veto", texto="Veto sintético de auditoría",
            objetivo="poner_en_juego_por_efectos",
            prohibe="poner_en_juego_por_efectos",
        )
        veto.alcance = "controlador"
        game.restricciones_declaradas[fuente.def_id] = [veto]

    def sin_cp_lote(self, game):
        self.assertFalse(any(e.datos.get("criterio") in ("CP-020", "CP-021")
                             for e in eventos(game, "criterio_provisional_aplicado")))

    def preparado(self, actor=0):
        game = nueva(12200 + actor)
        a = poner(game, actor, 227, Zone.CASTILLO)
        b = poner(game, actor, 227, Zone.CASTILLO)
        resto = poner(game, actor, 56, Zone.CASTILLO)
        return game, a, b, resto

    def test_br11_unitario_y_dos_sin_etb_p0_p1(self):
        for actor in (0, 1):
            for n in (1, 2):
                with self.subTest(actor=actor, n=n):
                    game, a, b, resto = self.preparado(actor)
                    resultado = mostrar(game, actor, n=n, filtro="oro",
                                        destino="oro_pagado")
                    esperadas = [a] if n == 1 else [a, b]
                    self.assertEqual(resultado["movidas"], [c.uid for c in esperadas])
                    self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in esperadas))
                    self.assertEqual(eventos(game, "etb_dispara"), [])
                    self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                    self.assertIsNone(game.state.ganador)
                    self.assertIs(resto.zona, Zone.CASTILLO)
                    self.assertLess(max(e.tick for e in eventos(game, "mostrar_carta")),
                                    min(e.tick for e in eventos(game, "mover")))
                    if n == 1:
                        self.sin_cp_lote(game)
                    else:
                        # CP-038/CP-020: dos entradas de la misma instrucción.
                        self.assertEqual(len(criterios(game, "CP-020")), 1)
                        self.assertEqual(criterios(game, "CP-021"), [])

    def test_br11_continua_nueva_ambos_ordenes_fisicos(self):
        # Q3 cerrada por CP-038 + CP-021: la continua de una integrante no
        # bloquea a su compañera en ningún orden físico; sí a lo posterior.
        for actor in (0, 1):
            for primero_veto in (True, False):
                with self.subTest(actor=actor, primero_veto=primero_veto):
                    game = nueva(12210 + actor)
                    numeros = (227, 113) if primero_veto else (113, 227)
                    cartas = [poner(game, actor, n, Zone.CASTILLO) for n in numeros]
                    for c in cartas:
                        game.habilidades.pop(c.def_id, None)
                    fuente = next(c for c in cartas if DB.get(c.def_id).numero == "227")
                    self.veto_fixture(game, fuente)
                    poner(game, actor, 56, Zone.CASTILLO)
                    resultado = mostrar(game, actor, n=2, filtro="oro",
                                        destino="oro_pagado")
                    self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
                    self.assertEqual(len(resultado["movidas"]), 2)
                    futura = poner(game, actor, 227, Zone.CASTILLO)
                    # Todo Oro restante también queda vetado.
                    nuevo = mostrar(game, actor, n=2, filtro="oro", destino="oro_pagado")
                    self.assertEqual(nuevo["movidas"], [])
                    self.assertIs(futura.zona, Zone.CASTILLO)
                    self.assertEqual(len(criterios(game, "CP-020")), 1)
                    self.assertEqual(len(criterios(game, "CP-021")), 1)

    def test_br11_bloqueo_previo_y_protegida(self):
        for protegido in (False, True):
            with self.subTest(protegido=protegido):
                game, a, b, _ = self.preparado()
                if protegido:
                    # BR11-09 corregido: la protegida es un Talismán que se está
                    # jugando (los Oros no se juegan, Glosario). CP-039: no se
                    # revela ni ocupa hueco; ambos Oros entran como lote.
                    talisman = poner(game, 0, 279, Zone.CASTILLO)
                    game.state.jugadores[0].castillo.remove(talisman)
                    game.state.jugadores[0].castillo.appendleft(talisman)
                    talisman.jugandose = True
                else:
                    fuente = poner(game, 0, 228, Zone.RESERVA_ORO)
                    self.veto_fixture(game, fuente)
                resultado = mostrar(game, 0, n=2, filtro="oro", destino="oro_pagado")
                esperado = Zone.ORO_PAGADO if protegido else Zone.CASTILLO
                self.assertIs(a.zona, esperado)
                self.assertIs(b.zona, esperado)
                self.assertEqual(resultado["movidas"], [a.uid, b.uid] if protegido else [])
                self.assertEqual(len(eventos(game, "poner_en_oro_pagado_bloqueado")),
                                 0 if protegido else 2)
                if protegido:
                    self.assertIs(talisman.zona, Zone.CASTILLO)
                    self.assertNotIn(talisman.uid, [e.datos["uid"] for e in eventos(game, "mostrar_carta")])
                    self.assertEqual(len(criterios(game, "CP-020")), 1)
                    self.assertEqual(len(criterios(game, "CP-039")), 1)
                else:
                    self.sin_cp_lote(game)

    def test_br11_castillo_rival_conserva_owner_y_controlador(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                tenedor = 1 - actor
                game, a, b, _ = self.preparado(tenedor)
                resultado = mostrar(game, actor, n=2, de="rival",
                                    filtro="oro", destino="oro_pagado")
                self.assertEqual(resultado["movidas"], [a.uid, b.uid])
                self.assertEqual(a.owner, tenedor)
                self.assertEqual(a.controller, tenedor)
                self.assertEqual(b.controller, tenedor)
                self.assertIn(a, game.state.jugadores[tenedor].oro_pagado)
                self.assertEqual(eventos(game, "mostrar_resuelto")[-1].jugador, actor)
                cp020 = criterios(game, "CP-020")
                self.assertEqual(len(cp020), 1)
                self.assertEqual(cp020[0].destinatarios_privados, (actor,))

    def test_br11_instrucciones_independientes_secuenciales(self):
        game, a, b, _ = self.preparado()
        self.veto_fixture(game, a)
        resultado = aplicar_programa(game, [
            {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
            {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
        ], 0)
        self.assertEqual(resultado["errores"], {})
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.CASTILLO)
        cierres = eventos(game, "mostrar_resuelto")
        self.assertEqual([e.datos["movidas"] for e in cierres], [[a.uid], []])
        self.assertEqual(len(eventos(game, "barajar_castillo")), 2)
        self.assertLess(cierres[0].tick, eventos(game, "poner_en_oro_pagado_bloqueado")[0].tick)
        self.sin_cp_lote(game)

    def test_br11_suspension_p0_p1_fuente_distinta_objetivo(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nueva(12230 + actor)
                fuente = poner(game, actor, 279, Zone.CEMENTERIO)
                a = poner(game, actor, 25, Zone.CASTILLO)
                b = poner(game, actor, 112, Zone.CASTILLO)
                for numero in (53, 234, 56, 277):
                    poner(game, actor, numero, Zone.CASTILLO)
                resultado = aplicar_programa(game, [
                    {"v": "mostrar", "params": {"n": 2, "filtro": "oro", "destino": "oro_pagado"}},
                    {"v": "robar", "params": {"n": 1}},
                ], actor, fuente_uid=fuente.uid)
                self.assertEqual(resultado["errores"], {})
                # CP-038: lote completo, barajado y exterior antes del orden de ETB.
                self.assertEqual(len(game.elecciones), 1)
                self.assertIs(a.zona, Zone.ORO_PAGADO)
                self.assertIs(b.zona, Zone.ORO_PAGADO)
                self.assertEqual(len(eventos(game, "mostrar_carta")), 2)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "robar")), 1)
                self.assertEqual(eventos(game, "etb_dispara"), [])
                for token in list(game.elecciones[0].candidatos):
                    game.aplicar(Action.elegir_orden(token))
                resolver_etb_trono_sin_fondo(game)
                self.assertIs(fuente.zona, Zone.CEMENTERIO)
                for c in (a, b):
                    self.assertEqual(sum(e.datos.get("carta") == c.uid
                                         for e in eventos(game, "etb_dispara")), 1)
                    self.assertEqual(sum(e.datos.get("carta") == c.uid
                                         for e in eventos(game, "mover")), 1)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
                self.assertEqual(len(eventos(game, "robar")), 2)
                self.assertEqual(len(criterios(game, "CP-020")), 1)
                self.assertEqual(len(criterios(game, "CP-038")), 1)

    def test_br11_objetivo_movido_antes_de_su_destino_no_se_recupera(self):
        # BR11-20 con CP-038: ninguna ruta ordinaria intercala efectos entre
        # destinos; el gancho técnico saca B a la Mano tras mover A.
        game = nueva(12240)
        a = poner(game, 0, 25, Zone.CASTILLO)
        b = poner(game, 0, 227, Zone.CASTILLO)
        for numero in (53, 234, 56):
            poner(game, 0, numero, Zone.CASTILLO)
        with tras_mover(game, a, lambda: game.state.mover(b, Zone.MANO, razon="fixture:br11_20")):
            mostrar(game, 0, n=2, filtro="oro", destino="oro_pagado")
        resolver_etb_trono_sin_fondo(game)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual([e.datos["uid"] for e in eventos(game, "mostrar_objetivo_ya_movido")], [b.uid])
        self.assertEqual(eventos(game, "mostrar_resuelto")[-1].datos["movidas"], [a.uid])
        self.assertEqual(criterios(game, "CP-040"), [])
        self.sin_cp_lote(game)

    def test_br11_aborto_y_error_etb_tras_contenedor(self):
        # CP-038: el contenedor (lote, barajado, exterior) ya terminó cuando el
        # ETB aborta o falla; el corte afecta solo al resto de ese ETB.
        for modo in ("aborto", "error"):
            with self.subTest(modo=modo):
                game = nueva(12220)
                a = poner(game, 0, 227, Zone.CASTILLO)
                b = poner(game, 0, 113, Zone.CASTILLO)
                game.habilidades.pop(b.def_id, None)
                poner(game, 0, 56, Zone.CASTILLO)
                self.etb_fixture(game, a, [{"v": "_fixture_br11_salida"},
                                           {"v": "_fixture_br11_tail"}])
                ejecutados = []

                def salida(game, jugador, **params):
                    ejecutados.append("etb")
                    if modo == "error":
                        raise ErrorDeEfecto("error sintético BR11")
                    return {"abortar": True}

                def exterior(game, jugador, **params):
                    ejecutados.append("exterior")
                    return {}

                with patch.dict(EFECTOS, {"_fixture_br11_salida": salida,
                                        "_fixture_br11_exterior": exterior,
                                        "_fixture_br11_tail":
                                            lambda game, jugador, **kw: ejecutados.append("tail") or {}}):
                    resultado = aplicar_programa(game, [
                        {"v": "mostrar", "params": {"n": 2, "filtro": "oro", "destino": "oro_pagado"}},
                        {"v": "_fixture_br11_exterior"},
                    ], 0)
                self.assertIs(a.zona, Zone.ORO_PAGADO)
                self.assertIs(b.zona, Zone.ORO_PAGADO)
                self.assertEqual(ejecutados, ["exterior", "etb"])
                self.assertEqual(bool(resultado["errores"]), modo == "error")
                self.assertTrue(resultado["abortar"])
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)

    def test_br11_etb_anidado_cierre_normal_aborto_error(self):
        for modo in ("normal", "aborto", "error"):
            with self.subTest(modo=modo):
                game = nueva(12280)
                a = poner(game, 0, 113, Zone.CASTILLO)
                b = poner(game, 0, 227, Zone.CASTILLO)
                poner(game, 0, 56, Zone.CASTILLO)
                candidatas = [poner(game, 0, n, Zone.CEMENTERIO) for n in (53, 234, 277)]
                ejecutados = []

                def salida(game, jugador, **params):
                    if modo == "error":
                        raise ErrorDeEfecto("error anidado sintético BR11")
                    return {"abortar": modo == "aborto"}

                def exterior(game, jugador, **params):
                    ejecutados.append(jugador)
                    return {}

                self.etb_fixture(game, a, [
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "_fixture_br11_salida"},
                ])
                with patch.dict(EFECTOS, {"_fixture_br11_salida": salida,
                                        "_fixture_br11_exterior": exterior}):
                    aplicar_programa(game, [
                        {"v": "mostrar", "params": {"n": 2, "filtro": "oro", "destino": "oro_pagado"}},
                        {"v": "_fixture_br11_exterior"},
                    ], 0)
                    # CP-038: lote, barajado y exterior preceden al ETB anidado.
                    self.assertEqual(len(game.elecciones), 1)
                    self.assertIs(b.zona, Zone.ORO_PAGADO)
                    self.assertEqual(ejecutados, [0])
                    self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                    game.aplicar(Action.elegir_cartas([candidatas[0].uid]))
                    self.assertEqual(len(game.elecciones), 1)
                    game.aplicar(Action.elegir_cartas([candidatas[1].uid]))
                self.assertFalse(game.elecciones)
                self.assertIs(a.zona, Zone.ORO_PAGADO)
                self.assertIs(b.zona, Zone.ORO_PAGADO)
                self.assertEqual(ejecutados, [0])
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "mostrar_resuelto")), 1)
                self.assertEqual(sum(e.datos.get("carta") == a.uid
                                     for e in eventos(game, "etb_dispara")), 1)
                self.assertEqual(len(criterios(game, "CP-020")), 1)

    def test_br11_etb_cambia_proteccion_de_b(self):
        # Con CP-038 el ETB de A ya no puede intercalarse antes del destino de
        # B: ambos entraron como lote. El ETB protege a B ya en Oro Pagado.
        game = nueva(12250)
        a = poner(game, 0, 113, Zone.CASTILLO)
        b = poner(game, 0, 227, Zone.CASTILLO)
        poner(game, 0, 56, Zone.CASTILLO)
        self.etb_fixture(game, a, [{"v": "_fixture_br11_proteger"}])
        zonas_al_proteger = []

        def proteger(game, jugador, **params):
            zonas_al_proteger.append(b.zona)
            b.jugandose = True
            return {}

        with patch.dict(EFECTOS, {"_fixture_br11_proteger": proteger}):
            resultado = mostrar(game, 0, n=2, filtro="oro", destino="oro_pagado")
        self.assertEqual(resultado["movidas"], [a.uid, b.uid])
        self.assertEqual(zonas_al_proteger, [Zone.ORO_PAGADO])
        self.assertEqual(eventos(game, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(len(criterios(game, "CP-020")), 1)
        b.jugandose = False

    def test_br11_salida_reentrada_misma_uid_copia_nueva_no_se_mueve(self):
        # BR11-21 cerrada por CP-040 (ECL-003): sustituye la observación
        # anterior (Mostrar movía la copia nueva por UID).
        game = nueva(12260)
        a = poner(game, 0, 113, Zone.CASTILLO)
        b = poner(game, 0, 227, Zone.CASTILLO)
        poner(game, 0, 56, Zone.CASTILLO)
        identidades = []

        def reentrar():
            game.state.mover(b, Zone.ORO_PAGADO, razon="fixture:entrada", controlador=0)
            identidades.append(game.state.identidad_copia(b))
            game.state.mover(b, Zone.CASTILLO, index="tope", razon="fixture:salida",
                             barajar_castillo=False)
            identidades.append(game.state.identidad_copia(b))

        with tras_mover(game, a, reentrar):
            resultado = mostrar(game, 0, n=2, filtro="oro", destino="oro_pagado")
        self.assertNotEqual(*identidades)
        self.assertEqual(resultado["movidas"], [a.uid])
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertEqual([e.datos["uid"] for e in eventos(game, "mostrar_objetivo_ya_movido")],
                         [b.uid])
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(criterios(game, "CP-040")), 1)
        self.sin_cp_lote(game)

    def test_br11_rechazo_previo_no_emite_ni_muta(self):
        game, _, _, _ = self.preparado()
        rng = game.rng.getstate()
        castillo = list(game.state.jugadores[0].castillo)
        log = list(game.state.log.events)
        with self.assertRaises(ErrorDeEfecto):
            mostrar(game, 0, n=True, destino="oro_pagado")
        self.assertEqual(list(game.state.jugadores[0].castillo), castillo)
        self.assertEqual(game.state.log.events, log)
        self.assertEqual(game.rng.getstate(), rng)

    def test_br11_texto_279_destinos_mixtos_ambos_ordenes(self):
        # API genérica para la cláusula real de #279; no conecta su carta.
        for oro_primero in (True, False):
            with self.subTest(oro_primero=oro_primero):
                game = nueva(12290)
                fuente = poner(game, 0, 279, Zone.CEMENTERIO)
                numeros = (25, 43) if oro_primero else (43, 25)
                cartas = [poner(game, 0, n, Zone.CASTILLO) for n in numeros]
                oro = next(c for c in cartas if DB.get(c.def_id).es_oro)
                arma = next(c for c in cartas if c is not oro)
                for numero in (53, 234, 56, 277):
                    poner(game, 0, numero, Zone.CASTILLO)
                aplicar_programa(game, [{"v": "mostrar", "params": {
                    "requisitos": [
                        {"filtro": "oro", "destino": "oro_pagado"},
                        {"filtro": {"tipo": ["Arma", "Tótem"]}, "destino": "mano"},
                    ], "motivo": "activar_tenshi_z",
                }}], 0, fuente_uid=fuente.uid)
                self.assertEqual(len(game.elecciones), 1)
                self.assertIs(oro.zona, Zone.ORO_PAGADO)
                self.assertIs(arma.zona, Zone.MANO)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "mostrar_carta")), 2)
                resolver_etb_trono_sin_fondo(game, conservar_en_castillo=arma.uid)
                self.assertIs(arma.zona, Zone.MANO)
                self.assertIs(fuente.zona, Zone.CEMENTERIO)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.sin_cp_lote(game)

    def test_br11_tenshi_jugada_cierra_antes_de_etb(self):
        from myl.engine.timing import TP
        for actor in (0, 1):
            for numeros in ((25, 43), (43, 25)):
                with self.subTest(actor=actor, orden=numeros):
                    game = nueva(12400 + actor)
                    game.state.tp = TP.VIGILIA_LIBRE
                    game.state.turno_de = game.state.activo = actor
                    fuente = poner(game, actor, 279, Zone.DESTIERRO)
                    game.state.oro_de_prueba(actor)
                    cartas = [poner(game, actor, n, Zone.CASTILLO) for n in numeros]
                    oro = next(c for c in cartas if DB.get(c.def_id).es_oro)
                    arma = next(c for c in cartas if c is not oro)
                    for n in (53, 234, 56, 277):
                        poner(game, actor, n, Zone.CASTILLO)
                    # Fixture declarativo local: no conecta #279 en el catálogo.
                    game.habilidades[fuente.def_id] = {
                        "nombre": "Fixture de cláusula Tenshi Z",
                        "resolucion_talisman": {
                            "objetivos_declaracion": [],
                            "programa": [{"v": "mostrar", "params": {
                                "requisitos": [
                                    {"filtro": "oro", "destino": "oro_pagado"},
                                    {"filtro": {"tipo": ["Arma", "Tótem"]}, "destino": "mano"},
                                ], "motivo": "activar_tenshi_z",
                            }}],
                        },
                    }
                    aplicar_programa(game, [{"v": "buscar", "params": {
                        "n": 1, "origen": "destierro_propio", "destino": "jugar",
                        "seleccion": [fuente.uid], "autorizar_jugar_desde_origen": True,
                    }}], actor)
                    self.assertEqual(len(game.elecciones), 1)
                    self.assertIs(arma.zona, Zone.MANO)
                    self.assertIs(fuente.zona, Zone.CEMENTERIO)
                    self.assertFalse(fuente.jugandose)
                    self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                    self.assertLess(tick(game, "barajar_castillo"), tick(game, "etb_dispara"))
                    self.assertLess(tick(game, "talisman_resolucion_finalizada"), tick(game, "etb_dispara"))
                    castillo_barajado = list(game.state.jugadores[actor].castillo)
                    resolver_etb_trono_sin_fondo(game)
                    self.assertEqual(list(game.state.jugadores[actor].castillo),
                                     castillo_barajado[2:] + [castillo_barajado[1]])
                    self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                    self.assertEqual(len(eventos(game, "talisman_resolucion_finalizada")), 1)
                    self.assertEqual(sum(e.datos.get("carta") == oro.uid for e in eventos(game, "etb_dispara")), 1)
                    self.sin_cp_lote(game)

    def perfil_tenshi(self):
        return {"v": "mostrar", "params": {"requisitos": [
            {"filtro": "oro", "destino": "oro_pagado"},
            {"filtro": {"tipo": ["Arma", "Tótem"]}, "destino": "mano"},
        ], "motivo": "fixture:clausula_tenshi"}}

    def preparado_tenshi(self, actor=0, oro=113, otro=43, primero_oro=True, de="propio"):
        game = nueva(12500 + actor)
        tenedor = actor if de == "propio" else 1 - actor
        numeros = (oro, otro) if primero_oro else (otro, oro)
        cartas = [poner(game, tenedor, n, Zone.CASTILLO) for n in numeros]
        a = next(c for c in cartas if DB.get(c.def_id).es_oro)
        b = next(c for c in cartas if c is not a)
        for n in (53, 234, 56, 277):
            poner(game, tenedor, n, Zone.CASTILLO)
        paso = self.perfil_tenshi()
        paso["params"]["de"] = de
        return game, a, b, paso

    def test_br11_tenshi_sin_etb_totem_rival_y_propiedad(self):
        for actor in (0, 1):
            for otro in (43, 44):
                for de in ("propio", "rival"):
                    for orden in (True, False):
                        with self.subTest(actor=actor, otro=otro, de=de, orden=orden):
                            g, a, b, paso = self.preparado_tenshi(actor, oro=227, otro=otro, primero_oro=orden, de=de)
                            r = aplicar_programa(g, [paso], actor)
                            tenedor = actor if de == "propio" else 1 - actor
                            self.assertEqual(r["errores"], {})
                            self.assertIs(a.zona, Zone.ORO_PAGADO)
                            self.assertIs(b.zona, Zone.MANO)
                            self.assertEqual((a.owner, a.controller, b.owner), (tenedor, tenedor, tenedor))
                            self.assertIn(b, g.state.jugadores[tenedor].mano)
                            self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                            self.assertFalse(g.elecciones)
                            self.sin_cp_lote(g)

    def test_br11_tenshi_bloqueo_previo_y_protegida_no_capturan(self):
        for protegida in (False, True):
            with self.subTest(protegida=protegida):
                g, a, b, paso = self.preparado_tenshi(oro=25 if not protegida else 227)
                if protegida:
                    # Q2-04 corregido: la protegida es un Talismán que se está
                    # jugando, no un Oro (Glosario: los Oros no se juegan).
                    talisman = poner(g, 0, 279, Zone.CASTILLO)
                    g.state.jugadores[0].castillo.remove(talisman)
                    g.state.jugadores[0].castillo.appendleft(talisman)
                    talisman.jugandose = True
                else:
                    self.veto_fixture(g, poner(g, 0, 228, Zone.RESERVA_ORO))
                with patch.object(g, "_preparar_etb_lote", wraps=g._preparar_etb_lote) as captura:
                    aplicar_programa(g, [paso], 0)
                self.assertIs(b.zona, Zone.MANO)
                self.assertFalse(g.elecciones)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.sin_cp_lote(g)
                if protegida:
                    # CP-039: la protegida no se revela ni llega a capturarse.
                    self.assertIs(a.zona, Zone.ORO_PAGADO)
                    self.assertEqual([c.args for c in captura.call_args_list], [((a,),)])
                    self.assertNotIn(talisman.uid, [e.datos["uid"] for e in eventos(g, "mostrar_carta")])
                    self.assertIs(talisman.zona, Zone.CASTILLO)
                else:
                    self.assertEqual(captura.call_count, 0)
                    self.assertIs(a.zona, Zone.CASTILLO)

    def test_br11_tenshi_ultima_carta_corta_capturas_y_exterior(self):
        for actor in (0, 1):
            for orden in (True, False):
                with self.subTest(actor=actor, orden=orden):
                    g, a, b, paso = self.preparado_tenshi(actor, oro=25, primero_oro=orden)
                    g.state.jugadores[actor].castillo.clear()
                    g.state.jugadores[actor].castillo.extend([a, b] if orden else [b, a])
                    with patch.object(g, "_preparar_etb_lote", wraps=g._preparar_etb_lote) as captura:
                        aplicar_programa(g, [paso, {"v": "generar_oro", "params": {"n": 1}}], actor)
                    self.assertEqual(captura.call_count, 1 if orden else 0)
                    self.assertEqual(g.state.ganador, 1 - actor)
                    self.assertEqual(eventos(g, "barajar_castillo"), [])
                    self.assertEqual(eventos(g, "etb_dispara"), [])
                    self.assertEqual(eventos(g, "generar_oro"), [])
                    self.assertFalse(g.elecciones)
                    self.assertIsNone(g._mostrar_diferido_actual)
                    self.sin_cp_lote(g)

    def test_br11_tenshi_aborto_error_derrota_etb_despues_del_contenedor(self):
        for modo in ("normal", "aborto", "error", "derrota"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi()
                orden = []
                def exterior(game, jugador, **params):
                    orden.append("contenedor")
                    return {}
                def etb(game, jugador, **params):
                    orden.append("etb")
                    self.assertIs(b.zona, Zone.MANO)
                    self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                    if modo == "error":
                        raise ErrorDeEfecto("fixture:etb_diferido_error")
                    if modo == "derrota":
                        for c in list(game.state.jugadores[jugador].castillo):
                            game.state.mover(c, Zone.CEMENTERIO, razon="fixture:derrota")
                    return {"abortar": modo == "aborto"}
                self.etb_fixture(g, a, [{"v": "_fixture_tenshi_etb"}, {"v": "_fixture_tenshi_tail"}])
                with patch.dict(EFECTOS, {
                    "_fixture_tenshi_exterior": exterior,
                    "_fixture_tenshi_etb": etb,
                    "_fixture_tenshi_tail": lambda game, jugador, **kw: orden.append("tail") or {},
                }):
                    r = aplicar_programa(g, [{"op": "secuencia", "pasos": [paso]}, {"v": "_fixture_tenshi_exterior"}], 0)
                self.assertEqual(orden, ["contenedor", "etb", "tail"] if modo == "normal" else ["contenedor", "etb"])
                self.assertEqual(bool(r["errores"]), modo == "error")
                self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(sum(e.datos.get("carta") == a.uid for e in eventos(g, "etb_dispara")), 1)
                if modo == "derrota":
                    self.assertEqual(g.state.ganador, 1)
                self.sin_cp_lote(g)

    def test_br11_tenshi_elecciones_antes_y_despues_de_captura(self):
        for antes in (False, True):
            with self.subTest(antes=antes):
                g, a, b, paso = self.preparado_tenshi(oro=25)
                observaciones = []
                def exterior(game, jugador, **kw):
                    observaciones.append(jugador)
                    self.assertEqual(eventos(game, "etb_dispara"), [])
                    return {}
                menu = {"op": "elegir_entre", "clave": "fixture:tenshi-menu", "opciones": [
                    {"clave": "continuar", "pasos": [paso] if antes else []},
                    {"clave": "otra", "pasos": []},
                ]}
                prog = [menu] if antes else [paso, menu]
                prog += [{"op": "elegir_entre", "clave": "fixture:segunda", "opciones": [
                    {"clave": "continuar", "pasos": []}, {"clave": "otra", "pasos": []}]},
                    {"v": "_fixture_tenshi_exterior"}]
                with patch.dict(EFECTOS, {"_fixture_tenshi_exterior": exterior}):
                    aplicar_programa(g, prog, 0)
                    self.assertEqual(g.elecciones[0].clave, "fixture:tenshi-menu")
                    g.aplicar(Action.elegir_opcion("continuar"))
                    self.assertEqual(g.elecciones[0].clave, "fixture:segunda")
                    self.assertIs(b.zona, Zone.MANO)
                    self.assertEqual(eventos(g, "etb_dispara"), [])
                    g.aplicar(Action.elegir_opcion("continuar"))
                    self.assertTrue(g.elecciones[0].clave.startswith("mirar_destino:"))
                    resolver_etb_trono_sin_fondo(g)
                self.assertEqual(observaciones, [0])
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(sum(e.datos.get("carta") == a.uid for e in eventos(g, "etb_dispara")), 1)
                self.assertIsNone(g._mostrar_diferido_actual)

    def test_br11_tenshi_captura_copia_controlador_antes_del_despacho(self):
        g, a, b, paso = self.preparado_tenshi()
        identidades = []
        ejecutados = []
        def cambiar(game, jugador, **kw):
            identidades.append(game.state.identidad_copia(a))
            game.state.mover(a, Zone.CEMENTERIO, razon="fixture:salida")
            game.state.mover(a, Zone.ORO_PAGADO, controlador=1, razon="fixture:reentrada")
            identidades.append(game.state.identidad_copia(a))
            return {}
        def etb(game, jugador, **kw):
            ejecutados.append((jugador, kw.get("identidad_copia_fuente")))
            return {}
        self.etb_fixture(g, a, [{"v": "_fixture_tenshi_snapshot"}])
        with patch.dict(EFECTOS, {"_fixture_tenshi_cambiar": cambiar, "_fixture_tenshi_snapshot": etb}):
            aplicar_programa(g, [paso, {"v": "_fixture_tenshi_cambiar"}], 0)
        self.assertNotEqual(*identidades)
        self.assertEqual(ejecutados, [(0, identidades[0])])
        self.assertEqual(a.controller, 1)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "etb_dispara")), 1)
        # CP-022 pertenece a la tarea capturada, no al lote ni al diferimiento.
        cp022 = [e for e in eventos(g, "criterio_provisional_aplicado") if e.datos.get("criterio") == "CP-022"]
        self.assertEqual(len(cp022), 1)
        self.assertEqual(cp022[0].destinatarios_privados, (0,))
        self.assertEqual(len([e for e in g.eventos_para(0) if e.get("criterio") == "CP-022"]), 1)
        self.assertEqual([e for e in g.eventos_para(1) if e.get("criterio") == "CP-022"], [])
        from myl.engine.log import EventLog
        recargado = EventLog.desde_json(g.state.log.to_json())
        persistido = next(e for e in recargado.of_type("criterio_provisional_aplicado")
                          if e.datos.get("criterio") == "CP-022")
        self.assertEqual(persistido.destinatarios_privados, cp022[0].destinatarios_privados)
        self.assertEqual(persistido.auditoria_interna, cp022[0].auditoria_interna)
        self.assertTrue(persistido.auditoria_interna["referencia_evento"])
        self.assertTrue(persistido.auditoria_interna["referencia_resolucion"])
        self.sin_cp_lote(g)

    def test_br11_tenshi_dos_aplicaciones_independientes(self):
        g, a, b, paso = self.preparado_tenshi()
        contextos = []
        def etb(game, jugador, **kw):
            contextos.append(game.state.log.contexto_resolucion_criterios_actual)
            return {}
        self.etb_fixture(g, a, [{"v": "_fixture_tenshi_contexto"}])
        with patch.dict(EFECTOS, {"_fixture_tenshi_contexto": etb}):
            aplicar_programa(g, [paso], 0)
            a2 = poner(g, 0, 113, Zone.CASTILLO)
            b2 = poner(g, 0, 43, Zone.CASTILLO)
            aplicar_programa(g, [paso], 0)
        self.assertEqual(len(contextos), 2)
        self.assertNotEqual(contextos[0].referencia, contextos[1].referencia)
        self.assertNotEqual(contextos[0].referencia_padre, contextos[1].referencia_padre)
        self.assertIs(a2.zona, Zone.ORO_PAGADO)
        self.assertIs(b2.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 2)
        self.assertEqual(len(eventos(g, "etb_dispara")), 2)
        self.assertIsNone(g._mostrar_diferido_actual)

    def test_br11_tenshi_corte_contenedor_no_despacha_capturas(self):
        for modo in ("aborto", "error"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi(oro=25)
                def cortar(game, jugador, **kw):
                    if modo == "error":
                        raise ErrorDeEfecto("fixture:corte_contenedor")
                    return {"abortar": True}
                menu = {"op": "elegir_entre", "clave": "fixture:corte", "opciones": [
                    {"clave": "cortar", "pasos": [{"v": "_fixture_tenshi_corte"}]},
                    {"clave": "otra", "pasos": []}]}
                with patch.dict(EFECTOS, {"_fixture_tenshi_corte": cortar}):
                    aplicar_programa(g, [paso, menu], 0)
                    g.aplicar(Action.elegir_opcion("cortar"))
                self.assertIs(b.zona, Zone.MANO)
                self.assertFalse(g.elecciones)
                self.assertEqual(eventos(g, "etb_dispara"), [])
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertIsNone(g._mostrar_diferido_actual)

    def test_br11_tenshi_etb_anidado_dos_elecciones_y_corte(self):
        for modo in ("normal", "aborto", "error"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi()
                candidatas = [poner(g, 0, n, Zone.CEMENTERIO) for n in (53, 234, 277)]
                etapas = []
                def final(game, jugador, **kw):
                    etapas.append("etb_final")
                    if modo == "error":
                        raise ErrorDeEfecto("fixture:etb_anidado_error")
                    return {"abortar": modo == "aborto"}
                self.etb_fixture(g, a, [
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "_fixture_tenshi_final"}, {"v": "_fixture_tenshi_tail"},
                ])
                with patch.dict(EFECTOS, {
                    "_fixture_tenshi_final": final,
                    "_fixture_tenshi_tail": lambda game, jugador, **kw: etapas.append("etb_tail") or {},
                    "_fixture_tenshi_exterior": lambda game, jugador, **kw: etapas.append("contenedor") or {},
                }):
                    aplicar_programa(g, [paso, {"v": "_fixture_tenshi_exterior"}], 0)
                    self.assertIs(b.zona, Zone.MANO)
                    self.assertEqual(etapas, ["contenedor"])
                    g.aplicar(Action.elegir_cartas([candidatas[0].uid]))
                    self.assertEqual(len(g.elecciones), 1)
                    g.aplicar(Action.elegir_cartas([candidatas[1].uid]))
                self.assertFalse(g.elecciones)
                self.assertEqual(etapas, ["contenedor", "etb_final", "etb_tail"] if modo == "normal" else ["contenedor", "etb_final"])
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)
                self.assertEqual(sum(e.datos.get("carta") == a.uid for e in eventos(g, "etb_dispara")), 1)

    def test_br11_tenshi_otro_mostrar_dentro_del_etb(self):
        g, a, b, paso = self.preparado_tenshi()
        segundo = poner(g, 0, 25, Zone.CASTILLO)
        arma = poner(g, 0, 43, Zone.CASTILLO)
        for n in (53, 234, 56, 277):
            poner(g, 0, n, Zone.CASTILLO)
        etapas = []
        self.etb_fixture(g, a, [paso, {"v": "_fixture_tenshi_interno"}])
        with patch.dict(EFECTOS, {
            "_fixture_tenshi_interno": lambda game, jugador, **kw: etapas.append("interno") or {},
            "_fixture_tenshi_exterior": lambda game, jugador, **kw: etapas.append("exterior") or {},
        }):
            aplicar_programa(g, [paso, {"v": "_fixture_tenshi_exterior"}], 0)
            self.assertEqual(etapas, ["exterior", "interno"])
            self.assertIs(arma.zona, Zone.MANO)
            self.assertIs(segundo.zona, Zone.ORO_PAGADO)
            self.assertTrue(g.elecciones)
            resolver_etb_trono_sin_fondo(g)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 2)
        self.assertEqual(len(eventos(g, "mostrar_resuelto")), 2)
        self.assertEqual(len(eventos(g, "etb_dispara")), 2)
        self.assertIsNone(g._mostrar_diferido_actual)
        self.sin_cp_lote(g)

    def test_br11_tenshi_jugada_directa_error_etb_no_repite_cierre(self):
        from myl.engine.timing import TP
        for modo in ("aborto", "error"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi()
                fuente = poner(g, 0, 279, Zone.DESTIERRO)
                g.state.oro_de_prueba(0)
                g.state.tp = TP.VIGILIA_LIBRE
                g.state.turno_de = g.state.activo = 0
                g.habilidades[fuente.def_id] = {"nombre": "Fixture local Tenshi",
                    "resolucion_talisman": {"objetivos_declaracion": [], "programa": [paso]}}
                def cortar(game, jugador, **kw):
                    self.assertIs(fuente.zona, Zone.CEMENTERIO)
                    if modo == "error":
                        raise ErrorDeEfecto("fixture:etb_post_cierre")
                    return {"abortar": True}
                self.etb_fixture(g, a, [{"v": "_fixture_tenshi_corte"}])
                with patch.dict(EFECTOS, {"_fixture_tenshi_corte": cortar}):
                    r = g._jugar_carta(0, fuente.uid, None, origen_autorizado=Zone.DESTIERRO,
                        autorizado_por_efecto=True)
                self.assertTrue(r["abortar"])
                self.assertEqual(bool(r.get("errores")), modo == "error")
                self.assertEqual(len(eventos(g, "talisman_resolucion_finalizada")), 1)
                self.assertEqual(len(eventos(g, "carta_jugada")), 1)
                self.assertIs(fuente.zona, Zone.CEMENTERIO)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)

    def test_br11_tenshi_interfaces_directas_respetan_contenedor(self):
        from myl.engine.efectos import aplicar, _aplicar_paso
        for interfaz in ("verbos", "secuencia", "mostrar"):
            with self.subTest(interfaz=interfaz):
                g, a, b, paso = self.preparado_tenshi()
                orden = []
                self.etb_fixture(g, a, [{"v": "_fixture_tenshi_etb"}])
                with patch.dict(EFECTOS, {
                    "_fixture_tenshi_etb": lambda game, jugador, **kw: orden.append("etb") or {},
                    "_fixture_tenshi_exterior": lambda game, jugador, **kw: orden.append("exterior") or {},
                }):
                    if interfaz == "verbos":
                        aplicar(g, ["mostrar", "_fixture_tenshi_exterior"], 0, **paso["params"])
                    elif interfaz == "secuencia":
                        _aplicar_paso(g, {"op": "secuencia", "pasos": [paso, {"v": "_fixture_tenshi_exterior"}]}, 0)
                    else:
                        mostrar(g, 0, **paso["params"])
                self.assertEqual(orden, ["etb"] if interfaz == "mostrar" else ["exterior", "etb"])
                self.assertIs(b.zona, Zone.MANO)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(g, "etb_dispara")), 1)

    def test_br11_tenshi_eleccion_etb_invalidada_no_repite_destinos(self):
        g, a, b, paso = self.preparado_tenshi(oro=25)
        aplicar_programa(g, [paso], 0)
        uid = g.elecciones[0].candidatos[0]
        objetivo = g.state.jugadores[0].find(uid)
        g.state.mover(objetivo, Zone.CEMENTERIO, razon="fixture:invalidar_mirada")
        g.aplicar(Action.elegir_cartas([uid]))
        resolver_etb_trono_sin_fondo(g)
        self.assertFalse(g.elecciones)
        self.assertIs(objetivo.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
        self.assertEqual(sum(e.datos.get("razon") == "fixture:clausula_tenshi"
                             and e.datos.get("a") == Zone.MANO.value for e in eventos(g, "mover")), 1)
        self.assertEqual(sum(e.datos.get("carta") == a.uid for e in eventos(g, "etb_dispara")), 1)
        self.sin_cp_lote(g)

    def test_br11_programas_independientes_sin_contaminar_contextos(self):
        game = nueva(12300)
        for numero in (113, 113, 56):
            poner(game, 0, numero, Zone.CASTILLO)
        contextos = []

        def observar(game, jugador, fase, **params):
            contexto = game.state.log.contexto_resolucion_criterios_actual
            contextos.append((fase, contexto))
            return {}

        oro = game.state.jugadores[0].castillo[0]
        self.etb_fixture(game, oro, [{"v": "_fixture_br11_contexto", "params": {"fase": "etb"}}])
        with patch.dict(EFECTOS, {"_fixture_br11_contexto": observar}):
            for _ in range(2):
                aplicar_programa(game, [
                    {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
                    {"v": "_fixture_br11_contexto", "params": {"fase": "exterior"}},
                ], 0)
        # CP-038: el ETB se despacha al cerrar el contenedor, tras el exterior.
        self.assertEqual([fase for fase, _ in contextos], ["exterior", "etb"] * 2)
        for i in (0, 2):
            externo, interno = contextos[i][1], contextos[i + 1][1]
            self.assertEqual(interno.referencia_padre, externo.referencia)
        self.assertNotEqual(contextos[1][1].referencia, contextos[3][1].referencia)
        self.assertIsNone(game.state.log.contexto_resolucion_criterios_actual)
        self.assertEqual(len(eventos(game, "mostrar_resuelto")), 2)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 2)
        self.sin_cp_lote(game)

    def test_br11_resumen_derrota_sin_aplicaciones_registradas(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nueva(12270 + actor)
                poner(game, actor, 227, Zone.CASTILLO)
                mostrar(game, actor, n=1, filtro="oro", destino="oro_pagado")
                resumen = resumen_partida_desde_game(game)
                self.assertEqual(resumen["resultado"], {
                    "finalizada": True, "ganador": 1 - actor, "perdedor": actor,
                })
                self.assertEqual(resumen["cantidad_aplicaciones"], 0)
                self.assertEqual(resumen["cobertura"]["sin_eventos_texto"],
                                 "sin aplicaciones interpretativas registradas")
                self.assertFalse(resumen["cobertura"]["ausencia_garantizada"])
                self.assertEqual(eventos(game, "barajar_castillo"), [])


class BR11Q2Correccion(unittest.TestCase):
    perfil_tenshi = BR11Diagnostico.perfil_tenshi
    preparado_tenshi = BR11Diagnostico.preparado_tenshi
    etb_fixture = BR11Diagnostico.etb_fixture
    veto_fixture = BR11Diagnostico.veto_fixture

    def cp037(self, g):
        return [e for e in eventos(g, "criterio_provisional_aplicado")
                if e.datos.get("criterio") == "CP-037"]

    def test_q2_representacion_oro_ambos_actores(self):
        for actor in (0, 1):
            for filtro in ("oro", {"tipo": "Oro"}):
                with self.subTest(actor=actor, filtro=filtro):
                    g, a, b, paso = self.preparado_tenshi(actor, oro=25)
                    paso["params"]["requisitos"][0]["filtro"] = filtro
                    r = aplicar_programa(g, [paso], actor)
                    self.assertEqual(r["errores"], {})
                    self.assertTrue(g.elecciones)
                    self.assertIs(b.zona, Zone.MANO)
                    self.assertEqual(len(eventos(g, "barajar_castillo")), 1)

    def test_q2_aplicacion_tiene_evento_unico(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g, a, b, paso = self.preparado_tenshi(actor, oro=25)
                aplicar_programa(g, [paso], actor)
                self.assertEqual(len(self.cp037(g)), 1)
                resolver_etb_trono_sin_fondo(g)
                self.assertEqual(len(self.cp037(g)), 1)

    def test_q2_equivalencias_y_ordenes(self):
        oros = ["oro", {"tipo": "Oro"}, {"tipo": ["Oro"]}, ("oro",),
                {"or": ["oro"]}, {"and": ["oro", {"tipo": "Oro"}]},
                {"not": {"not": "oro"}}, {"not": "no_oro"},
                "tipo_actual", {"tipo_param": True}]
        otros = [{"tipo": ["Arma", "Tótem"]}, {"tipo": ["Tótem", "Arma"]},
                 "arma_o_totem", ["arma", "totem"], ("totem", "arma"),
                 {"o": [{"tipo": "Arma"}, {"tipo": "Tótem"}]}]
        for actor in (0, 1):
            for oro_primero in (False, True):
                for otro in (43, 44):
                    for oro in oros:
                        for filtro_otro in otros:
                            for invertir in (False, True):
                                with self.subTest(actor=actor, orden=oro_primero, otro=otro,
                                                  oro=oro, filtro=filtro_otro, invertir=invertir):
                                    g, a, b, paso = self.preparado_tenshi(actor, oro=25, otro=otro, primero_oro=oro_primero)
                                    paso["params"]["tipo_actual"] = "Oro"
                                    req = paso["params"]["requisitos"]
                                    req[0]["filtro"] = oro
                                    req[1]["filtro"] = filtro_otro
                                    if invertir:
                                        req.reverse()
                                    r = aplicar_programa(g, [paso], actor)
                                    self.assertEqual(r["errores"], {})
                                    self.assertIs(a.zona, Zone.ORO_PAGADO)
                                    self.assertIs(b.zona, Zone.MANO)
                                    self.assertTrue(g.elecciones)
                                    self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                                    self.assertEqual(len(self.cp037(g)), 1)
                                    self.assertEqual(self.cp037(g)[0].auditoria_interna["jugador_aplicacion"], actor)

    def test_q2_restricciones_y_predicados_no_se_reducen(self):
        for extra in ("coste", "predicado", "distinto"):
            with self.subTest(extra=extra):
                g, a, b, paso = self.preparado_tenshi(oro=25)
                req = paso["params"]["requisitos"]
                if extra == "coste":
                    req[1]["filtro"] = {"and": [req[1]["filtro"], {"coste_min": 0}]}
                elif extra == "predicado":
                    req[0]["filtro"] = lambda d, ctx: d.es_oro
                else:
                    req[0]["distinto"] = "coste"
                r = aplicar_programa(g, [paso], 0)
                self.assertEqual(r["errores"], {})
                self.assertTrue(g.elecciones)
                # Fuera del perfil Q2 rige CP-038 (ECL-001), no CP-037.
                self.assertIs(b.zona, Zone.MANO)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(self.cp037(g), [])
                self.assertEqual(len(criterios(g, "CP-038")), 1)
        g, a, b, paso = self.preparado_tenshi(oro=25)
        llamadas = []
        def falla(d, ctx):
            llamadas.append(d.id)
            raise ValueError("fixture:predicado_sin_reintento")
        paso["params"]["requisitos"][0]["filtro"] = falla
        with self.assertRaisesRegex(RuntimeError, "predicado externo"):
            aplicar_programa(g, [paso], 0)
        self.assertEqual(llamadas, [a.def_id])
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertEqual(self.cp037(g), [])

    def test_q2_sin_aplicacion_en_bloqueos_o_sin_tareas(self):
        for modo in ("bloqueada", "sin_etb", "rechazo", "deteccion"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi(oro=227 if modo == "sin_etb" else 25)
                if modo == "bloqueada":
                    self.veto_fixture(g, poner(g, 0, 228, Zone.RESERVA_ORO))
                if modo == "rechazo":
                    paso["params"]["requisitos"][0]["n"] = True
                if modo == "deteccion":
                    from myl.engine.efectos import _perfil_mostrar_tenshi
                    req = [dict(r, n=1, distinto=None) for r in paso["params"]["requisitos"]]
                    antes = (g.state.log.to_json(), g.rng.getstate())
                    self.assertTrue(_perfil_mostrar_tenshi(req))
                    self.assertEqual((g.state.log.to_json(), g.rng.getstate()), antes)
                else:
                    aplicar_programa(g, [paso], 0)
                self.assertEqual(self.cp037(g), [])
                self.assertEqual(eventos(g, "etb_dispara"), [])
                self.assertFalse(g.elecciones)
                if modo == "bloqueada":
                    self.assertIs(a.zona, Zone.CASTILLO)
                    self.assertIs(b.zona, Zone.MANO)

    def test_q2_captura_pendiente_y_despacho_unico(self):
        g, a, b, paso = self.preparado_tenshi(oro=25)
        menu = {"op": "elegir_entre", "clave": "q2:espera", "opciones": [
            {"clave": "seguir", "pasos": []}, {"clave": "otra", "pasos": []}]}
        aplicar_programa(g, [paso, menu], 0)
        self.assertIs(b.zona, Zone.MANO)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
        self.assertEqual(self.cp037(g), [])
        contexto = g.elecciones[0].contexto_resolucion_criterios
        g.aplicar(Action.elegir_opcion("seguir"))
        self.assertEqual(len(self.cp037(g)), 1)
        ev = self.cp037(g)[0]
        self.assertEqual(ev.auditoria_interna["referencia_resolucion"], contexto.referencia)
        self.assertTrue(ev.auditoria_interna["referencia_accion_actual"])
        resolver_etb_trono_sin_fondo(g)
        self.assertEqual(len(self.cp037(g)), 1)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)
        self.assertEqual(sum(e.datos.get("carta") == a.uid for e in eventos(g, "etb_dispara")), 1)

    def test_q2_talisman_evento_tras_cierre_con_accion(self):
        from myl.engine.timing import TP
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g, a, b, paso = self.preparado_tenshi(actor, oro=25)
                fuente = poner(g, actor, 279, Zone.DESTIERRO)
                g.state.tp = TP.VIGILIA_LIBRE
                g.state.turno_de = g.state.activo = actor
                g.state.oro_de_prueba(actor)
                g.habilidades[fuente.def_id] = {"nombre": "Fixture Q2 local", "resolucion_talisman": {
                    "objetivos_declaracion": [], "programa": [paso]}}
                otro = poner(g, actor, 56, Zone.DESTIERRO)
                aplicar_programa(g, [{"v": "buscar", "params": {"n": 1,
                    "origen": "destierro_propio", "destino": "jugar",
                    "autorizar_jugar_desde_origen": True}}], actor)
                self.assertEqual(self.cp037(g), [])
                g.aplicar(Action.elegir_cartas([fuente.uid]))
                self.assertIs(fuente.zona, Zone.CEMENTERIO)
                self.assertIs(otro.zona, Zone.DESTIERRO)
                self.assertIs(b.zona, Zone.MANO)
                ev = self.cp037(g)[0]
                self.assertLess(tick(g, "talisman_resolucion_finalizada"), ev.tick)
                self.assertLess(tick(g, "barajar_castillo"), ev.tick)
                self.assertLess(ev.tick, tick(g, "etb_dispara"))
                audit = ev.auditoria_interna
                for ref in ("partida_id", "referencia_evento", "referencia_resolucion", "referencia_accion_actual"):
                    self.assertTrue(audit[ref])
                resolver_etb_trono_sin_fondo(g)
                self.assertEqual(len(self.cp037(g)), 1)
                self.assertEqual(len(eventos(g, "talisman_resolucion_finalizada")), 1)

    def test_q2_cortes_preservan_aplicacion_efectiva(self):
        for modo in ("aborto_contenedor", "error_contenedor", "ultima", "aborto_etb", "error_etb", "derrota_etb"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi()
                def cortar(game, jugador, **kw):
                    if modo.startswith("error"):
                        raise ErrorDeEfecto("fixture:corte_q2")
                    if modo == "derrota_etb":
                        for c in list(game.state.jugadores[jugador].castillo):
                            game.state.mover(c, Zone.CEMENTERIO, razon="fixture:derrota_q2")
                    return {"abortar": True}
                if modo.endswith("etb"):
                    self.etb_fixture(g, a, [{"v": "_q2_corte"}, {"v": "_q2_tail"}])
                else:
                    self.etb_fixture(g, a, [{"v": "generar_oro", "params": {"n": 1}}])
                prog = [paso]
                if modo.endswith("contenedor"):
                    prog.append({"v": "_q2_corte"})
                if modo == "ultima":
                    g.state.jugadores[0].castillo.clear()
                    g.state.jugadores[0].castillo.extend([a, b])
                tails = []
                with patch.dict(EFECTOS, {"_q2_corte": cortar,
                    "_q2_tail": lambda game, jugador, **kw: tails.append(jugador) or {}}):
                    aplicar_programa(g, prog, 0)
                self.assertEqual(len(self.cp037(g)), 1 if modo.endswith("etb") else 0)
                self.assertEqual(tails, [])
                if modo in ("ultima", "derrota_etb"):
                    self.assertEqual(g.state.ganador, 1)
                    self.assertFalse(g.elecciones)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 0 if modo == "ultima" else 1)

    def test_q2_independientes_y_anidadas(self):
        g, a, b, paso = self.preparado_tenshi()
        segundo = poner(g, 0, 25, Zone.CASTILLO)
        arma = poner(g, 0, 43, Zone.CASTILLO)
        for n in (53, 234, 56, 277):
            poner(g, 0, n, Zone.CASTILLO)
        self.etb_fixture(g, a, [paso])
        aplicar_programa(g, [paso], 0)
        self.assertIs(arma.zona, Zone.MANO)
        self.assertIs(segundo.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(self.cp037(g)), 2)
        refs = [ev.auditoria_interna["referencia_resolucion"] for ev in self.cp037(g)]
        self.assertNotEqual(*refs)
        resolver_etb_trono_sin_fondo(g)
        self.assertEqual(len(self.cp037(g)), 2)
        nuevo = poner(g, 0, 113, Zone.CASTILLO)
        poner(g, 0, 43, Zone.CASTILLO)
        for n in (53, 234, 56, 277):
            poner(g, 0, n, Zone.CASTILLO)
        self.etb_fixture(g, nuevo, [{"v": "generar_oro", "params": {"n": 1}}])
        aplicar_programa(g, [paso], 0)
        self.assertEqual(len(self.cp037(g)), 3)
        self.assertEqual(len({e.auditoria_interna["referencia_resolucion"] for e in self.cp037(g)}), 3)
        self.assertIsNone(g._mostrar_diferido_actual)

    def test_q2_error_anidado_reanudado_conserva_evento_unico(self):
        for modo in ("normal", "aborto", "error"):
            with self.subTest(modo=modo):
                g, a, b, paso = self.preparado_tenshi()
                candidatos = [poner(g, 0, n, Zone.CEMENTERIO) for n in (53, 234, 277)]
                def cortar(game, jugador, **kw):
                    if modo == "error":
                        raise ErrorDeEfecto("fixture:reanudar_q2_error")
                    return {"abortar": modo == "aborto"}
                self.etb_fixture(g, a, [
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "buscar", "params": {"n": 1, "origen": "cementerio_propio", "destino": "mano"}},
                    {"v": "_q2_corte_reanudado"},
                ])
                with patch.dict(EFECTOS, {"_q2_corte_reanudado": cortar}):
                    aplicar_programa(g, [paso], 0)
                    self.assertEqual(len(self.cp037(g)), 1)
                    ref = self.cp037(g)[0].auditoria_interna.copy()
                    g.aplicar(Action.elegir_cartas([candidatos[0].uid]))
                    self.assertEqual(len(self.cp037(g)), 1)
                    g.aplicar(Action.elegir_cartas([candidatos[1].uid]))
                self.assertEqual(len(self.cp037(g)), 1)
                self.assertEqual(self.cp037(g)[0].auditoria_interna, ref)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)
                self.assertIs(b.zona, Zone.MANO)
                self.assertFalse(g.elecciones)

    def test_q2_castillo_rival_atribuye_actor_no_controlador(self):
        from myl.engine.trazabilidad import agregar_simulaciones
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g, a, b, paso = self.preparado_tenshi(actor, oro=25, de="rival")
                aplicar_programa(g, [paso], actor)
                self.assertEqual(g.elecciones[0].jugador, 1 - actor)
                self.assertEqual((a.owner, a.controller), (1 - actor, 1 - actor))
                self.assertIs(b.zona, Zone.MANO)
                ev = self.cp037(g)[0]
                self.assertEqual(ev.auditoria_interna["jugador_aplicacion"], actor)
                resumen = resumen_partida_desde_game(g)
                agregado = agregar_simulaciones([resumen])
                fila = next(f for f in agregado["aplicacion_por_mazo_y_criterio"] if f["criterio"] == "CP-037")
                self.assertEqual(fila["huella_mazo"], resumen["mazos"][actor]["huella"])
                resolver_etb_trono_sin_fondo(g)
                self.assertEqual(len(self.cp037(g)), 1)

    def test_q2_varias_tareas_comparten_aplicacion(self):
        for actor in (0, 1):
            for inverso in (False, True):
                with self.subTest(actor=actor, inverso=inverso):
                    g, a, b, paso = self.preparado_tenshi(actor)
                    g.habilidades[a.def_id] = {"nombre": "Fixture Q2 dos ETB", "programa": [
                        {"evento": "etb", "clave": f"fixture:q2:{n}", "v": "generar_oro", "params": {"n": n}}
                        for n in (1, 2)]}
                    aplicar_programa(g, [paso], actor)
                    self.assertIs(b.zona, Zone.MANO)
                    self.assertEqual(self.cp037(g), [])
                    candidatos = list(g.elecciones[0].candidatos)
                    if inverso:
                        candidatos.reverse()
                    g.aplicar(Action.elegir_orden(candidatos[0]))
                    self.assertEqual(self.cp037(g), [])
                    g.aplicar(Action.elegir_orden(candidatos[1]))
                    self.assertEqual(len(self.cp037(g)), 1)
                    self.assertEqual(g.state.jugadores[actor].oro_virtual, 3)
                    self.assertFalse(g.elecciones)

    def test_q2_opcional_no_avisa_hasta_iniciar_tarea(self):
        for aceptar in (False, True):
            with self.subTest(aceptar=aceptar):
                g, a, b, paso = self.preparado_tenshi()
                self.etb_fixture(g, a, [{"v": "generar_oro", "params": {"n": 1}}])
                g.habilidades[a.def_id]["programa"][0]["opcional"] = True
                aplicar_programa(g, [paso], 0)
                self.assertIs(b.zona, Zone.MANO)
                self.assertEqual(self.cp037(g), [])
                pend = g.elecciones[0]
                self.assertIn("declarar_entrada", pend.clave)
                g.aplicar(Action.elegir_cartas(list(pend.candidatos) if aceptar else []))
                self.assertEqual(len(self.cp037(g)), 1 if aceptar else 0)
                self.assertFalse(g.elecciones)

    def test_q2_evento_interno_json_y_proyecciones(self):
        from myl.engine.log import EventLog
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g, a, b, paso = self.preparado_tenshi(actor, oro=25)
                aplicar_programa(g, [paso], actor)
                ev = self.cp037(g)[0]
                self.assertEqual(ev.datos["version_documental"], "2026-10-06")
                self.assertEqual(ev.datos["escenario"], "MOSTRAR-DESTINOS-MIXTOS-ETB-DIFERIDO")
                self.assertEqual(ev.destinatarios_privados, ())
                self.assertTrue(ev.datos["solo_auditoria"])
                publico_antes = __import__("json").loads(__import__("json").dumps(g.eventos_publicos()))
                views = __import__("json").loads(__import__("json").dumps([g.eventos_para(p) for p in (0, 1)]))
                # Eliminar solo el evento interno no cambia ninguna proyección,
                # incluyendo sus ticks ni su longitud/contadores observables.
                filas = __import__("json").loads(g.state.log.to_json())
                sin = EventLog.desde_json([f for f in filas if f.get("criterio") != "CP-037"])
                self.assertEqual(sin.eventos_visibles_para(), publico_antes)
                for p in (0, 1):
                    self.assertEqual(sin.eventos_visibles_para(p), views[p])
                    self.assertEqual([f["tick"] for f in views[p]], list(range(1, len(views[p]) + 1)))
                recargado = EventLog.desde_json(filas)
                persistido = next(e for e in recargado.events if e.datos.get("criterio") == "CP-037")
                self.assertEqual(persistido.auditoria_interna, ev.auditoria_interna)
                self.assertEqual(persistido.destinatarios_privados, ())
                self.assertEqual(recargado.eventos_visibles_para(), publico_antes)
                self.assertFalse(any(f.get("criterio") == "CP-037" for vista in views for f in vista))

    def test_q2_resumen_y_agregado_por_actor(self):
        from myl.engine.trazabilidad import agregar_simulaciones
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g, a, b, paso = self.preparado_tenshi(actor, oro=25)
                aplicar_programa(g, [paso], actor)
                resolver_etb_trono_sin_fondo(g)
                g.state.registrar_perdida(1 - actor, "fixture:resumen_q2")
                resumen = resumen_partida_desde_game(g)
                apps = [e for e in resumen["aplicaciones"] if e["criterio"] == "CP-037"]
                self.assertEqual(len(apps), 1)
                self.assertEqual(apps[0]["jugador_aplicacion"], actor)
                self.assertTrue(resumen["resultado"]["finalizada"])
                self.assertFalse(resumen["cobertura"]["ausencia_garantizada"])
                agregado = agregar_simulaciones([resumen])
                presencia = [f for f in agregado["presencia_por_mazo_y_criterio"] if f["criterio"] == "CP-037"]
                self.assertEqual({f["huella_mazo"] for f in presencia},
                                 {m["huella"] for m in resumen["mazos"]})
                self.assertEqual(sum(f["participaciones_con_presencia"] for f in presencia), 2)
                aplicacion = [f for f in agregado["aplicacion_por_mazo_y_criterio"] if f["criterio"] == "CP-037"]
                self.assertEqual(len(aplicacion), 1)
                self.assertEqual(aplicacion[0]["ocurrencias_aplicadas"], 1)
                self.assertEqual(aplicacion[0]["huella_mazo"], resumen["mazos"][actor]["huella"])
                glob = next(f for f in agregado["criterios_globales"] if f["criterio"] == "CP-037")
                self.assertEqual(glob["ocurrencias_globales"], 1)


def criterios(game: Game, criterio: str) -> list:
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def tras_mover(game: Game, disparo: CardInst, accion):
    """Fixture técnico: ejecuta ``accion`` justo después de mover ``disparo``.

    Ninguna ruta ordinaria del motor intercala efectos entre los destinos de
    Mostrar una vez diferidos los ETB (CP-038). Este gancho reproduce de forma
    determinista la ventana que las revalidaciones de CP-039/CP-040 protegen.
    """
    original = game.state.mover
    hecho = []

    def envoltura(inst, destino, **kw):
        resultado = original(inst, destino, **kw)
        if inst is disparo and not hecho:
            hecho.append(True)
            accion()
        return resultado

    return patch.object(game.state, "mover", envoltura)


class BR11Cierre(unittest.TestCase):
    """Cierre de BR-11: CP-038 (ECL-001), CP-039 (ECL-002) y CP-040 (ECL-003).

    Programas de ETB, vetos y ganchos de movimiento son fixtures sintéticos;
    no se atribuyen a textos impresos ni conectan cartas del catálogo.
    """

    etb_fixture = BR11Diagnostico.etb_fixture
    veto_fixture = BR11Diagnostico.veto_fixture
    perfil_tenshi = BR11Diagnostico.perfil_tenshi

    def assert_solo_auditoria(self, g, evento):
        self.assertEqual(evento.destinatarios_privados, ())
        self.assertTrue(evento.datos["solo_auditoria"])
        criterio = evento.datos["criterio"]
        for vista in (g.eventos_publicos(), g.eventos_para(0), g.eventos_para(1)):
            self.assertFalse(any(f.get("criterio") == criterio for f in vista))

    def reveladas(self, g):
        return [e.datos["uid"] for e in eventos(g, "mostrar_carta")]

    # ---- CP-039 / ECL-002: recorrido con cartas protegidas ---------------

    def test_cp039_protegida_en_tope_no_se_revela_ni_cuenta(self):
        for actor in (0, 1):
            for de in ("propio", "rival"):
                with self.subTest(actor=actor, de=de):
                    g = nueva(12700 + actor)
                    tenedor = actor if de == "propio" else 1 - actor
                    t = poner(g, tenedor, 56, Zone.CASTILLO)  # Talismán
                    t.jugandose = True
                    a = poner(g, tenedor, 227, Zone.CASTILLO)
                    b = poner(g, tenedor, 227, Zone.CASTILLO)
                    r = poner(g, tenedor, 53, Zone.CASTILLO)
                    with patch.object(g.state, "barajar_castillo",
                                      wraps=g.state.barajar_castillo) as mezcla:
                        res = mostrar(g, actor, n=2, filtro="oro",
                                      destino="oro_pagado", de=de)
                    self.assertEqual(res["reveladas"], [a.uid, b.uid])
                    self.assertEqual(self.reveladas(g), [a.uid, b.uid])
                    for vista in (g.eventos_publicos(), g.eventos_para(0), g.eventos_para(1)):
                        self.assertFalse(any(t.uid in (f.get("uid"), f.get("carta"))
                                             for f in vista))
                    self.assertIs(a.zona, Zone.ORO_PAGADO)
                    self.assertIs(b.zona, Zone.ORO_PAGADO)
                    self.assertEqual(list(g.state.jugadores[tenedor].castillo), [t, r])
                    self.assertTrue(t.jugandose)
                    self.assertIsNone(g.state.ganador)
                    self.assertEqual(mezcla.call_count, 1)
                    self.assertIs(mezcla.call_args.kwargs.get("solo_interactuables"), True)
                    cp = criterios(g, "CP-039")
                    self.assertEqual(len(cp), 1)
                    self.assert_solo_auditoria(g, cp[0])
                    self.assertEqual(cp[0].auditoria_interna["jugador_aplicacion"], actor)

    def test_cp039_filtro_que_la_protegida_cumpliria(self):
        g = nueva(12710)
        t = poner(g, 0, 279, Zone.CASTILLO)
        t.jugandose = True
        x = poner(g, 0, 53, Zone.CASTILLO)
        tal2 = poner(g, 0, 56, Zone.CASTILLO)
        res = mostrar(g, 0, n=1, filtro="talisman", destino="mano")
        self.assertEqual(res["reveladas"], [x.uid, tal2.uid])
        self.assertEqual(res["movidas"], [tal2.uid])
        self.assertIs(tal2.zona, Zone.MANO)
        self.assertIs(t.zona, Zone.CASTILLO)

    def test_cp039_n_fijo_resuelve_en_la_medida_de_lo_posible(self):
        g = nueva(12711)
        t = poner(g, 0, 279, Zone.CASTILLO)
        t.jugandose = True
        a = poner(g, 0, 53, Zone.CASTILLO)
        b = poner(g, 0, 234, Zone.CASTILLO)
        res = mostrar(g, 0, n=3, destino="mano")
        self.assertEqual(res["reveladas"], [a.uid, b.uid])
        self.assertEqual(res["movidas"], [a.uid, b.uid])
        self.assertEqual(list(g.state.jugadores[0].castillo), [t])
        self.assertIsNone(g.state.ganador)

    def test_cp039_regresion_error_de_invariante_al_seleccionar_protegida(self):
        for filtro in (None, "talisman"):
            with self.subTest(filtro=filtro):
                g = nueva(12712)
                t = poner(g, 0, 279, Zone.CASTILLO)
                t.jugandose = True
                x = poner(g, 0, 56, Zone.CASTILLO)
                res = mostrar(g, 0, n=1, filtro=filtro, destino="mano")
                self.assertEqual(res["movidas"], [x.uid])
                self.assertIs(t.zona, Zone.CASTILLO)

    def test_cp039_protegidas_interiores_conservan_hueco(self):
        g = nueva(12713)
        a = poner(g, 0, 53, Zone.CASTILLO)
        t1 = poner(g, 0, 56, Zone.CASTILLO)
        b = poner(g, 0, 227, Zone.CASTILLO)
        t2 = poner(g, 0, 277, Zone.CASTILLO)
        c = poner(g, 0, 227, Zone.CASTILLO)
        resto = [poner(g, 0, n, Zone.CASTILLO) for n in (234, 53, 234)]
        t1.jugandose = t2.jugandose = True
        barajadas = []
        clase_rng = type(g.rng)
        original = clase_rng.shuffle

        def espiar(rng, lista):
            barajadas.append(list(lista))
            return original(rng, lista)

        with patch.object(clase_rng, "shuffle", espiar):
            res = mostrar(g, 0, n=2, filtro="oro", destino="oro_pagado")
        self.assertEqual(res["reveladas"], [a.uid, b.uid, c.uid])
        self.assertEqual(len(barajadas), 1)
        self.assertNotIn(t1, barajadas[0])
        self.assertNotIn(t2, barajadas[0])
        castillo = list(g.state.jugadores[0].castillo)
        self.assertIs(castillo[1], t1)
        self.assertIs(castillo[2], t2)
        self.assertEqual({c.uid for c in castillo} - {t1.uid, t2.uid},
                         {a.uid, *(c.uid for c in resto)})
        self.assertEqual(len(criterios(g, "CP-039")), 1)

    def test_cp039_castillo_solo_protegida_sin_derrota(self):
        for filtro in ("oro", None):
            with self.subTest(filtro=filtro):
                g = nueva(12714)
                t = poner(g, 0, 279, Zone.CASTILLO)
                t.jugandose = True
                res = mostrar(g, 0, n=1, filtro=filtro, destino="mano")
                self.assertEqual(res["reveladas"], [])
                self.assertEqual(res["movidas"], [])
                self.assertIsNone(g.state.ganador)
                self.assertEqual(list(g.state.jugadores[0].castillo), [t])
                self.assertEqual(self.reveladas(g), [])

    def test_cp039_ultima_interactuable_no_adelanta_derrota(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g = nueva(12715 + actor)
                oro = poner(g, actor, 227, Zone.CASTILLO)
                t = poner(g, actor, 279, Zone.CASTILLO)
                t.jugandose = True
                mostrar(g, actor, n=1, filtro="oro", destino="oro_pagado")
                self.assertIs(oro.zona, Zone.ORO_PAGADO)
                self.assertIsNone(g.state.ganador)
                self.assertEqual(list(g.state.jugadores[actor].castillo), [t])

    def test_cp039_sin_protegidas_conserva_barajado_ordinario(self):
        g = nueva(12716)
        for n in (227, 53, 234):
            poner(g, 0, n, Zone.CASTILLO)
        with patch.object(g.state, "barajar_castillo",
                          wraps=g.state.barajar_castillo) as mezcla:
            mostrar(g, 0, n=1, filtro="oro", destino="oro_pagado")
        self.assertEqual(mezcla.call_count, 1)
        self.assertFalse(mezcla.call_args.kwargs.get("solo_interactuables", False))
        self.assertEqual(criterios(g, "CP-039"), [])

    def test_cp039_seleccionada_que_pasa_a_protegida_no_se_mueve_ni_sustituye(self):
        for destino in ("mano", "oro_pagado"):
            with self.subTest(destino=destino):
                g = nueva(12717)
                a = poner(g, 0, 53, Zone.CASTILLO)
                b = poner(g, 0, 227, Zone.CASTILLO)
                d = poner(g, 0, 227, Zone.CASTILLO)
                poner(g, 0, 56, Zone.CASTILLO)

                def proteger():
                    b.jugandose = True

                with tras_mover(g, a, proteger):
                    res = mostrar(g, 0, requisitos=[
                        {"filtro": "aliado", "destino": "mano"},
                        {"filtro": "oro", "destino": destino},
                    ])
                self.assertEqual(res["movidas"], [a.uid])
                self.assertIs(b.zona, Zone.CASTILLO)
                self.assertIs(d.zona, Zone.CASTILLO)
                self.assertEqual(self.reveladas(g), [a.uid, b.uid])
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(len(criterios(g, "CP-039")), 1)

    def test_cp039_jugada_desde_castillo_propio_sin_veto_preventivo(self):
        from myl.engine.timing import TP
        for actor in (0, 1):
            for objetivo in ("castillo", "castillo_propio"):
                with self.subTest(actor=actor, objetivo=objetivo):
                    g = nueva(12720 + actor)
                    g.state.tp = TP.VIGILIA_LIBRE
                    g.state.turno_de = g.state.activo = actor
                    fuente = poner(g, actor, 279, Zone.CASTILLO)
                    g.state.oro_de_prueba(actor)
                    oro = poner(g, actor, 25, Zone.CASTILLO)
                    arma = poner(g, actor, 43, Zone.CASTILLO)
                    for n in (53, 234, 56, 277):
                        poner(g, actor, n, Zone.CASTILLO)
                    paso = self.perfil_tenshi()
                    paso["params"]["objetivo"] = objetivo
                    g.habilidades[fuente.def_id] = {
                        "nombre": "Fixture local: cláusula Tenshi Z desde Castillo",
                        "resolucion_talisman": {"objetivos_declaracion": [],
                                                "programa": [paso]},
                    }
                    mezclas = []
                    original = g.state.barajar_castillo

                    def espiar(dueno, rng, razon="", **kw):
                        mezclas.append((razon, kw.get("solo_interactuables", False),
                                        fuente in g.state.jugadores[dueno].castillo))
                        return original(dueno, rng, razon, **kw)

                    with patch.object(g.state, "barajar_castillo", espiar):
                        r = aplicar_programa(g, [{"v": "buscar", "params": {
                            "n": 1, "origen": "castillo_propio", "destino": "jugar",
                            "seleccion": [fuente.uid],
                            "autorizar_jugar_desde_origen": True,
                        }}], actor)
                        self.assertEqual(r["errores"], {})
                        self.assertIs(fuente.zona, Zone.CEMENTERIO)
                        self.assertIs(oro.zona, Zone.ORO_PAGADO)
                        self.assertIs(arma.zona, Zone.MANO)
                        self.assertNotIn(fuente.uid, [
                            e.datos["uid"] for e in eventos(g, "mostrar_carta")
                            if e.datos.get("motivo") != "buscar_con_filtro"])
                        self.assertIn(("mostrar", True, True), mezclas)
                        self.assertTrue(g.elecciones[0].clave.startswith("mirar_destino:"))
                        resolver_etb_trono_sin_fondo(g)
                    self.assertEqual(len(criterios(g, "CP-039")), 1)
                    self.assertEqual(len(criterios(g, "CP-037")), 1)
                    self.assertEqual(len(eventos(g, "talisman_resolucion_finalizada")), 1)

    # ---- CP-040 / ECL-003: selección con copia nueva ---------------------

    def preparado_q6(self, actor, de, destino):
        g = nueva(12740 + actor)
        tenedor = actor if de == "propio" else 1 - actor
        a = poner(g, tenedor, 53, Zone.CASTILLO)
        b = poner(g, tenedor, 227, Zone.CASTILLO)
        d = poner(g, tenedor, 227, Zone.CASTILLO)
        poner(g, tenedor, 56, Zone.CASTILLO)
        paso = {"v": "mostrar", "params": {"de": de, "requisitos": [
            {"filtro": "aliado", "destino": "mano"},
            {"filtro": "oro", "destino": destino},
        ]}}
        return g, tenedor, a, b, d, paso

    def ejecutar_q6(self, g, actor, paso, a, accion):
        exterior = []
        with tras_mover(g, a, accion), patch.dict(EFECTOS, {
            "_fixture_q6_exterior":
                lambda game, jugador, **kw: exterior.append(jugador) or {},
        }):
            r = aplicar_programa(g, [paso, {"v": "_fixture_q6_exterior"}], actor)
        return r, exterior

    def test_cp040_copia_nueva_no_se_mueve_y_mostrar_continua(self):
        for actor in (0, 1):
            for de in ("propio", "rival"):
                for destino in ("mano", "oro_pagado"):
                    with self.subTest(actor=actor, de=de, destino=destino):
                        g, tenedor, a, b, d, paso = self.preparado_q6(actor, de, destino)
                        identidades = []

                        def reentrar():
                            identidades.append(g.state.identidad_copia(b))
                            g.state.mover(b, Zone.CEMENTERIO, razon="fixture:q6_salida")
                            g.state.mover(b, Zone.CASTILLO, index="tope",
                                          razon="fixture:q6_reentrada",
                                          barajar_castillo=False)
                            identidades.append(g.state.identidad_copia(b))

                        r, exterior = self.ejecutar_q6(g, actor, paso, a, reentrar)
                        self.assertEqual(r["errores"], {})
                        self.assertNotEqual(*identidades)
                        self.assertIs(a.zona, Zone.MANO)
                        self.assertIs(b.zona, Zone.CASTILLO)
                        self.assertIs(d.zona, Zone.CASTILLO)
                        self.assertEqual(self.reveladas(g), [a.uid, b.uid])
                        omitidos = eventos(g, "mostrar_objetivo_ya_movido")
                        self.assertEqual([e.datos["uid"] for e in omitidos], [b.uid])
                        self.assertEqual(eventos(g, "mostrar_resuelto")[-1].datos["movidas"], [a.uid])
                        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                        self.assertEqual(exterior, [actor])
                        self.assertFalse(r.get("abortar"))
                        cp = criterios(g, "CP-040")
                        self.assertEqual(len(cp), 1)
                        self.assert_solo_auditoria(g, cp[0])
                        self.assertEqual(cp[0].auditoria_interna["jugador_aplicacion"], actor)
                        self.assertFalse(any(e.datos.get("criterio") in ("CP-020", "CP-021")
                                             for e in eventos(g, "criterio_provisional_aplicado")))

    def test_cp040_ausente_y_copia_nueva_indistinguibles_en_publico(self):
        vistas = {}
        for modo in ("ausente", "copia_nueva"):
            g, tenedor, a, b, d, paso = self.preparado_q6(0, "propio", "mano")

            def mover_b():
                g.state.mover(b, Zone.MANO, razon="fixture:q6_salida")
                if modo == "copia_nueva":
                    g.state.mover(b, Zone.CASTILLO, index="fondo",
                                  razon="fixture:q6_reentrada", barajar_castillo=False)

            self.ejecutar_q6(g, 0, paso, a, mover_b)
            self.assertIs(b.zona, Zone.MANO if modo == "ausente" else Zone.CASTILLO)
            omitido, = eventos(g, "mostrar_objetivo_ya_movido")

            def proyeccion(vista):
                return [{k: v for k, v in f.items() if k != "tick"} for f in vista
                        if f.get("tipo") == "mostrar_objetivo_ya_movido"]

            vistas[modo] = (dict(omitido.datos), proyeccion(g.eventos_para(1)),
                            proyeccion(g.eventos_para(0)),
                            proyeccion(g.eventos_publicos()))
            self.assertEqual(len(criterios(g, "CP-040")), 0 if modo == "ausente" else 1)
        self.assertEqual(vistas["ausente"], vistas["copia_nueva"])

    def test_cp040_recolocacion_sin_salida_conserva_destino(self):
        g, tenedor, a, b, d, paso = self.preparado_q6(0, "propio", "oro_pagado")
        identidad = []

        def recolocar():
            castillo = g.state.jugadores[0].castillo
            identidad.append(g.state.identidad_copia(b))
            castillo.remove(b)
            castillo.append(b)
            identidad.append(g.state.identidad_copia(b))

        self.ejecutar_q6(g, 0, paso, a, recolocar)
        self.assertEqual(*identidad)
        self.assertIs(b.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(g, "mostrar_objetivo_ya_movido"), [])
        self.assertEqual(criterios(g, "CP-040"), [])

    def test_cp040_salida_que_vacia_castillo_derrota_sin_barajar(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g = nueva(12750 + actor)
                a = poner(g, actor, 53, Zone.CASTILLO)
                b = poner(g, actor, 227, Zone.CASTILLO)
                paso = {"v": "mostrar", "params": {"requisitos": [
                    {"filtro": "aliado", "destino": "mano"},
                    {"filtro": "oro", "destino": "oro_pagado"}]}}

                def sacar():
                    g.state.mover(b, Zone.MANO, razon="fixture:q6_derrota")

                r, exterior = self.ejecutar_q6(g, actor, paso, a, sacar)
                self.assertEqual(g.state.ganador, 1 - actor)
                self.assertIs(b.zona, Zone.MANO)
                self.assertEqual(eventos(g, "barajar_castillo"), [])
                self.assertEqual(exterior, [])

    def test_cp040_reanudacion_revalida_identidad_capturada(self):
        g = nueva(12760)
        b = poner(g, 0, 227, Zone.CASTILLO)
        poner(g, 0, 56, Zone.CASTILLO)
        seleccion = [{"uid": b.uid, "identidad": g.state.identidad_copia(b),
                      "propietario": 0, "destino": "mano"}]
        g.state.mover(b, Zone.CEMENTERIO, razon="fixture:q6_salida")
        g.state.mover(b, Zone.CASTILLO, index="tope", razon="fixture:q6_reentrada",
                      barajar_castillo=False)
        r = aplicar_programa(g, [{"op": "mostrar_reanudar", "params": {
            "jugador": 0, "propietario": 0, "seleccionadas": seleccion,
            "indice": 0, "reveladas": [b.uid], "movidas": [], "barajar": True,
            "motivo": "fixture:q6_reanudar",
        }}], 0)
        self.assertEqual(r["errores"], {})
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(g, "mostrar_objetivo_ya_movido")), 1)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
        self.assertEqual(len(criterios(g, "CP-040")), 1)

    # ---- CP-038 / ECL-001: lote y ETB tras el cierre del contenedor ------

    def test_cp038_dos_oros_lote_y_etb_tras_cierre(self):
        for actor in (0, 1):
            for de in ("propio", "rival"):
                with self.subTest(actor=actor, de=de):
                    g = nueva(12800 + actor)
                    tenedor = actor if de == "propio" else 1 - actor
                    a = poner(g, tenedor, 25, Zone.CASTILLO)
                    poner(g, tenedor, 53, Zone.CASTILLO)
                    b = poner(g, tenedor, 227, Zone.CASTILLO)
                    for n in (234, 56, 277, 53):
                        poner(g, tenedor, n, Zone.CASTILLO)
                    exterior = []

                    def ext(game, jugador, **kw):
                        exterior.append(jugador)
                        self.assertEqual(eventos(game, "etb_dispara"), [])
                        return {}

                    with patch.dict(EFECTOS, {"_fixture_q1_exterior": ext}):
                        r = aplicar_programa(g, [
                            {"v": "mostrar", "params": {"n": 2, "filtro": "oro",
                                                        "destino": "oro_pagado", "de": de}},
                            {"v": "_fixture_q1_exterior"},
                        ], actor)
                    self.assertEqual(r["errores"], {})
                    self.assertEqual(exterior, [actor])
                    self.assertIs(a.zona, Zone.ORO_PAGADO)
                    self.assertIs(b.zona, Zone.ORO_PAGADO)
                    self.assertEqual((a.controller, b.controller), (tenedor, tenedor))
                    pend = g.elecciones[0]
                    self.assertTrue(pend.clave.startswith("mirar_destino:"))
                    self.assertEqual(pend.jugador, tenedor)
                    self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                    self.assertLess(tick(g, "mostrar_resuelto"), tick(g, "etb_dispara"))
                    self.assertEqual(len(criterios(g, "CP-020")), 1)
                    self.assertEqual(criterios(g, "CP-020")[0].destinatarios_privados, (actor,))
                    self.assertEqual(criterios(g, "CP-021"), [])
                    self.assertEqual(criterios(g, "CP-037"), [])
                    cp = criterios(g, "CP-038")
                    self.assertEqual(len(cp), 1)
                    self.assert_solo_auditoria(g, cp[0])
                    self.assertEqual(cp[0].auditoria_interna["jugador_aplicacion"], actor)
                    resolver_etb_trono_sin_fondo(g)
                    self.assertFalse(g.elecciones)
                    self.assertEqual(len(criterios(g, "CP-038")), 1)
                    self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                    self.assertEqual(sum(e.datos.get("carta") == a.uid
                                         for e in eventos(g, "etb_dispara")), 1)

    def test_cp038_continua_nueva_de_integrante_no_bloquea_al_lote(self):
        for actor in (0, 1):
            for primero_veto in (True, False):
                with self.subTest(actor=actor, primero_veto=primero_veto):
                    g = nueva(12810 + actor)
                    numeros = (227, 113) if primero_veto else (113, 227)
                    cartas = [poner(g, actor, n, Zone.CASTILLO) for n in numeros]
                    for c in cartas:
                        g.habilidades.pop(c.def_id, None)
                    fuente = next(c for c in cartas if DB.get(c.def_id).numero == "227")
                    self.veto_fixture(g, fuente)
                    poner(g, actor, 56, Zone.CASTILLO)
                    res = mostrar(g, actor, n=2, filtro="oro", destino="oro_pagado")
                    self.assertEqual(res["movidas"], [c.uid for c in cartas])
                    self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
                    self.assertEqual(len(criterios(g, "CP-020")), 1)
                    self.assertEqual(len(criterios(g, "CP-021")), 1)
                    futura = poner(g, actor, 227, Zone.CASTILLO)
                    self.assertEqual(mostrar(g, actor, n=1, filtro="oro",
                                             destino="oro_pagado")["movidas"], [])
                    self.assertIs(futura.zona, Zone.CASTILLO)
                    self.assertEqual(len(criterios(g, "CP-020")), 1)
                    self.assertEqual(len(criterios(g, "CP-021")), 1)

    def test_cp038_un_oro_etb_tras_exterior_sin_cp020(self):
        g = nueva(12820)
        trono = poner(g, 0, 25, Zone.CASTILLO)
        for n in (53, 234, 56, 277):
            poner(g, 0, n, Zone.CASTILLO)
        orden = []
        with patch.dict(EFECTOS, {"_fixture_q1_exterior":
                                  lambda game, jugador, **kw: orden.append("exterior") or {}}):
            aplicar_programa(g, [
                {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
                {"v": "_fixture_q1_exterior"},
            ], 0)
        self.assertEqual(orden, ["exterior"])
        self.assertIs(trono.zona, Zone.ORO_PAGADO)
        self.assertTrue(g.elecciones[0].clave.startswith("mirar_destino:"))
        self.assertLess(tick(g, "barajar_castillo"), tick(g, "etb_dispara"))
        self.assertEqual(criterios(g, "CP-020"), [])
        self.assertEqual(len(criterios(g, "CP-038")), 1)

    def test_cp038_lote_que_vacia_castillo_derrota_sin_etb(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g = nueva(12830 + actor)
                a = poner(g, actor, 25, Zone.CASTILLO)
                b = poner(g, actor, 227, Zone.CASTILLO)
                exterior = []
                with patch.dict(EFECTOS, {"_fixture_q1_exterior":
                                          lambda game, jugador, **kw: exterior.append(jugador) or {}}):
                    aplicar_programa(g, [
                        {"v": "mostrar", "params": {"n": 2, "filtro": "oro", "destino": "oro_pagado"}},
                        {"v": "_fixture_q1_exterior"},
                    ], actor)
                self.assertEqual(g.state.ganador, 1 - actor)
                self.assertIs(a.zona, Zone.ORO_PAGADO)
                self.assertIs(b.zona, Zone.ORO_PAGADO)
                self.assertEqual(eventos(g, "etb_dispara"), [])
                self.assertEqual(eventos(g, "barajar_castillo"), [])
                self.assertEqual(exterior, [])
                self.assertEqual(len(criterios(g, "CP-020")), 1)
                self.assertEqual(criterios(g, "CP-038"), [])
                self.assertFalse(g.elecciones)

    def test_cp038_instrucciones_separadas_secuenciales_etb_al_final(self):
        g = nueva(12840)
        a = poner(g, 0, 227, Zone.CASTILLO)
        b = poner(g, 0, 113, Zone.CASTILLO)
        g.habilidades.pop(b.def_id, None)
        poner(g, 0, 56, Zone.CASTILLO)
        self.veto_fixture(g, a)
        self.etb_fixture(g, a, [{"v": "_fixture_q1_etb"}])
        orden = []
        with patch.dict(EFECTOS, {
            "_fixture_q1_etb": lambda game, jugador, **kw: orden.append("etb") or {},
            "_fixture_q1_exterior": lambda game, jugador, **kw: orden.append("exterior") or {},
        }):
            r = aplicar_programa(g, [
                {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
                {"v": "mostrar", "params": {"n": 1, "filtro": "oro", "destino": "oro_pagado"}},
                {"v": "_fixture_q1_exterior"},
            ], 0)
        self.assertEqual(r["errores"], {})
        self.assertEqual(orden, ["exterior", "etb"])
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(g, "poner_en_oro_pagado_bloqueado")), 1)
        self.assertEqual(len(eventos(g, "barajar_castillo")), 2)
        self.assertEqual(criterios(g, "CP-020"), [])
        self.assertEqual(criterios(g, "CP-021"), [])
        self.assertEqual(len(criterios(g, "CP-038")), 1)

    def test_cp038_dos_etb_un_orden_y_un_barajado(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                g = nueva(12850 + actor)
                g.state.turno_de = g.state.activo = actor
                trono = poner(g, actor, 25, Zone.CASTILLO)
                diadema = poner(g, actor, 112, Zone.CASTILLO)
                for n in (53, 234, 56, 277):
                    poner(g, actor, n, Zone.CASTILLO)
                exterior = []
                with patch.dict(EFECTOS, {"_fixture_q1_exterior":
                                          lambda game, jugador, **kw: exterior.append(jugador) or {}}):
                    aplicar_programa(g, [
                        {"v": "mostrar", "params": {"n": 2, "filtro": "oro", "destino": "oro_pagado"}},
                        {"v": "_fixture_q1_exterior"},
                    ], actor)
                self.assertEqual(exterior, [actor])
                self.assertIs(trono.zona, Zone.ORO_PAGADO)
                self.assertIs(diadema.zona, Zone.ORO_PAGADO)
                self.assertEqual(eventos(g, "etb_dispara"), [])
                self.assertEqual(criterios(g, "CP-038"), [])
                pend = g.elecciones[0]
                self.assertEqual(set(pend.candidatos), set(pend.candidatos))
                self.assertEqual(len(pend.candidatos), 2)
                for uid in list(pend.candidatos):
                    g.aplicar(Action.elegir_orden(uid))
                resolver_etb_trono_sin_fondo(g)
                self.assertFalse(g.elecciones)
                for c in (trono, diadema):
                    self.assertEqual(sum(e.datos.get("carta") == c.uid
                                         for e in eventos(g, "etb_dispara")), 1)
                self.assertEqual(len(eventos(g, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(g, "mostrar_resuelto")), 1)
                self.assertEqual(len(criterios(g, "CP-038")), 1)
                self.assertEqual(len(criterios(g, "CP-020")), 1)

    def test_cp038_sin_tareas_no_emite_y_perfil_tenshi_conserva_cp037(self):
        g = nueva(12860)
        for n in (227, 227, 56):
            poner(g, 0, n, Zone.CASTILLO)
        mostrar(g, 0, n=2, filtro="oro", destino="oro_pagado")
        self.assertEqual(criterios(g, "CP-038"), [])
        g, a, b, paso = BR11Diagnostico.preparado_tenshi(self, oro=25)
        aplicar_programa(g, [paso], 0)
        self.assertEqual(len(criterios(g, "CP-037")), 1)
        self.assertEqual(criterios(g, "CP-038"), [])


if __name__ == "__main__":
    unittest.main()
