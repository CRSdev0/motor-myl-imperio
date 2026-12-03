"""Regresión de continuaciones al encadenar elecciones de Mirar."""

from __future__ import annotations

import os
import json
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, Game, Zone
from myl.engine.cards import CardInst
from myl.engine.efectos import aplicar_programa
from myl.engine.state import ErrorDeInvariante


DB = CardDb.load()


def nueva(seed: int = 9101) -> Game:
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


def poner(game: Game, player: int, number: int, zone: Zone) -> CardInst:
    definition = next(card for card in DB.all()
                     if card.numero == str(number).zfill(3))
    card = CardInst(
        uid=game.state.nuevo_uid(),
        def_id=definition.id,
        owner=player,
        controller=player if zone.en_juego else None,
        zona=zone,
        texto_flags=definition.texto_flags,
    )
    game.state.jugadores[player].zona(zone).append(card)
    return card


def robos(game: Game) -> list:
    return game.log.of_type("robar")


def elegir_fondo(game: Game, uids: list[int]) -> None:
    """Completa una elección «hasta todas» de cartas que van al fondo."""
    pend = game.elecciones[0]
    assert pend.clave.startswith("mirar_reparto_fondo:")
    if len(uids) == pend.n:
        game.aplicar(Action.elegir_cartas(uids))
    elif not uids:
        game.aplicar(Action.elegir_cartas(()))
    else:
        game.aplicar(Action.elegir_cartas(uids))
        assert game.elecciones[0] is pend
        assert not robos(game)
        game.aplicar(Action.elegir_cartas(uids))
    if game.elecciones:
        assert not robos(game)


def ordenar(game: Game, uids: list[int]) -> None:
    for uid in uids:
        game.aplicar(Action.elegir_orden(uid))
        if game.elecciones:
            assert not robos(game)


def completar_reparto(
    game: Game, miradas: list[CardInst], al_fondo: list[CardInst],
    *, orden_fondo: list[CardInst] | None = None,
    orden_tope: list[CardInst] | None = None,
) -> None:
    """Termina fondo y órdenes comprobando que el resto sigue suspendido."""
    elegir_fondo(game, [c.uid for c in al_fondo])
    if len(al_fondo) > 1:
        pend = game.elecciones[0]
        assert pend.clave.startswith("mirar_orden_fondo:")
        ordenar(game, [c.uid for c in (orden_fondo or list(reversed(al_fondo)))])
        if game.elecciones:
            assert not robos(game)
    al_tope = [c for c in miradas if c not in al_fondo]
    if len(al_tope) > 1:
        pend = game.elecciones[0]
        assert pend.clave.startswith(("mirar_orden_tope:", "mirar_orden_resto:"))
        ordenar(game, [c.uid for c in (orden_tope or list(reversed(al_tope)))])


def uids_en_zonas(game: Game) -> list[int]:
    return [c.uid for p in game.state.jugadores for z in Zone for c in p.zona(z)]


class MirarContinuationTests(unittest.TestCase):
    def test_reparto_sin_fondo_intercala_tope_entre_proteccion_interior(self):
        game = nueva(9089)
        a, talisman, b, c = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        talisman.fuerza_mod = 3
        talisman.habilidades_usadas["fixture"] = (game.state.turno, "castillo")
        identidad_talisman = game.state.identidad_copia(talisman)
        estado_talisman = (
            talisman.owner, talisman.controller, talisman.zona,
            talisman.jugandose, talisman.fuerza_mod,
            dict(talisman.habilidades_usadas),
        )
        castillo = game.state.jugadores[0].castillo
        rng_antes = (
            game.rng.getstate(), game.rng.draws,
            game.state.rng.getstate(), game.state.rng.draws,
        )
        movimientos_antes = len(game.log.of_type("mover"))

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 2, "de": "propio", "reparto_tope_fondo": True,
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        self.assertEqual(
            [e.datos["uid"] for e in game.log.of_type("mirar_carta")],
            [a.uid, b.uid],
        )
        self.assertNotIn(talisman.uid, game.elecciones[0].candidatos)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

        # Confirmar cero al fondo abre el orden del tope, pero aún no ejecuta
        # el programa exterior.
        game.aplicar(Action.elegir_cartas(()))
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden_tope:"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_orden(b.uid))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(list(castillo), [b, talisman, a, c])
        self.assertIs(game.state.jugadores[0].castillo, castillo)
        self.assertEqual(game.state.identidad_copia(talisman), identidad_talisman)
        self.assertEqual((
            talisman.owner, talisman.controller, talisman.zona,
            talisman.jugandose, talisman.fuerza_mod,
            dict(talisman.habilidades_usadas),
        ), estado_talisman)
        self.assertEqual(len(game.log.of_type("mover")), movimientos_antes)
        self.assertEqual(game.log.of_type("barajar_castillo"), [])
        self.assertEqual((
            game.rng.getstate(), game.rng.draws,
            game.state.rng.getstate(), game.state.rng.draws,
        ), rng_antes)
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(game.log.of_type("oro_virtual_generado")), 1)

    def test_mirar_omite_talisman_protegido_y_ordena_bajo_el_prefijo(self):
        from myl.engine.efectos import mirar

        game = nueva(9090)
        talisman, a, b, suffix = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        talisman.fuerza_mod = 2
        talisman.habilidades_usadas["fixture"] = (game.state.turno, "castillo")
        identidad = game.state.identidad_copia(talisman)
        estado_talisman = (
            talisman.owner, talisman.controller, talisman.zona,
            talisman.fuerza_mod, dict(talisman.habilidades_usadas),
        )
        rng_antes = (game.rng.getstate(), game.rng.draws, game.state.rng.draws)

        resultado = mirar(game, 0, n=2, de="propio")

        self.assertEqual(resultado["cantidad"], 2)
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.candidatos, (a.uid, b.uid))
        self.assertEqual(
            [e.datos["uid"] for e in game.log.of_type("mirar_carta")],
            [a.uid, b.uid],
        )
        self.assertNotIn(talisman.uid, pendiente.candidatos)
        self.assertNotIn(
            talisman.uid,
            [e.datos["uid"] for e in game.log.of_type("mirar_carta")],
        )

        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [talisman, b, a, suffix])
        self.assertTrue(talisman.jugandose)
        self.assertEqual(game.state.identidad_copia(talisman), identidad)
        self.assertEqual((
            talisman.owner, talisman.controller, talisman.zona,
            talisman.fuerza_mod, dict(talisman.habilidades_usadas),
        ), estado_talisman)
        self.assertEqual((game.rng.getstate(), game.rng.draws,
                          game.state.rng.draws), rng_antes)
        self.assertEqual(game.log.of_type("mover"), [])
        self.assertEqual(game.log.of_type("barajar_castillo"), [])

    def test_reparto_mirado_con_prefijo_protegido_conserva_sus_tres_destinos(self):
        escenarios = (
            # B y A al tope disponible.
            ((), [], (1, 0), [0, 1]),
            # A al tope y B al fondo.
            ((1,), (1,), (0,), (0,)),
            # A y B al fondo, en orden confirmado A, B.
            ((0, 1), (0, 1), (), ()),
        )
        for indice, (indices_fondo, orden_fondo, orden_tope, _) in enumerate(
            escenarios
        ):
            with self.subTest(indices_fondo=indices_fondo):
                game = nueva(9091 + indice)
                talisman, a, b, suffix = [
                    poner(game, 0, number, Zone.CASTILLO)
                    for number in (53, 234, 56, 277)
                ]
                talisman.jugandose = True
                aplicar_programa(game, [{"v": "mirar", "params": {
                    "n": 2, "de": "propio", "reparto_tope_fondo": True,
                }}], 0)
                self.assertEqual(game.elecciones[0].candidatos,
                                 (a.uid, b.uid))

                al_fondo = tuple((a, b)[i] for i in indices_fondo)
                completar_reparto(
                    game, [a, b], list(al_fondo),
                    orden_fondo=[(a, b)[i] for i in orden_fondo],
                    orden_tope=[(a, b)[i] for i in orden_tope],
                )

                if indices_fondo == (0, 1):
                    esperado_castillo = [talisman, suffix, a, b]
                elif indices_fondo == (1,):
                    esperado_castillo = [talisman, a, suffix, b]
                else:
                    esperado_castillo = [talisman, b, a, suffix]
                self.assertEqual(list(game.state.jugadores[0].castillo),
                                 esperado_castillo)
                self.assertTrue(talisman.jugandose)
                self.assertEqual(game.log.of_type("mover"), [])
                self.assertEqual(game.log.of_type("barajar_castillo"), [])
                self.assertNotIn(talisman.uid, [
                    uid for event in game.log.of_type("mirar_carta")
                    for uid in [event.datos["uid"]]
                ])

    def test_castillo_con_solo_cartas_protegidas_no_mira_ni_declara_derrota(self):
        from myl.engine.efectos import mirar

        game = nueva(9095)
        protegidas = [poner(game, 0, number, Zone.CASTILLO)
                      for number in (53, 234)]
        for card in protegidas:
            card.jugandose = True
        rng = game.rng.getstate()
        eventos = len(game.state.log.events)

        resultado = mirar(game, 0, n=2, de="propio")

        self.assertEqual(resultado["cantidad"], 0)
        self.assertFalse(game.elecciones)
        self.assertFalse(game.state.jugadores[0].ha_perdido)
        self.assertIsNone(game.state.ganador)
        self.assertEqual(game.log.of_type("mirar_carta"), [])
        self.assertEqual(list(game.state.jugadores[0].castillo), protegidas)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(len(game.state.log.events), eventos + 1)

    def test_menos_de_n_cartas_interactuables_mira_solo_las_disponibles(self):
        from myl.engine.efectos import mirar

        game = nueva(9096)
        talisman, disponible, protegida, suffix = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        protegida.jugandose = True
        suffix.jugandose = True

        resultado = mirar(game, 0, n=5, de="propio")

        self.assertEqual(resultado["cantidad"], 1)
        self.assertEqual(game.log.of_type("mirar_carta")[0].datos["uid"],
                         disponible.uid)
        self.assertEqual(game.elecciones, [])
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [talisman, disponible, protegida, suffix])

    def test_varias_protegidas_consecutivas_se_omiten_sin_moverse(self):
        from myl.engine.efectos import mirar

        game = nueva(9098)
        talisman1, talisman2, a, b, suffix = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277, 163)
        ]
        for card in (talisman1, talisman2):
            card.jugandose = True

        mirar(game, 0, n=2, de="propio")
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [talisman1, talisman2, b, a, suffix])
        self.assertTrue(talisman1.jugandose)
        self.assertTrue(talisman2.jugandose)

    def test_mirar_castillo_rival_omite_talisman_protegido(self):
        from myl.engine.efectos import mirar

        game = nueva(9099)
        talisman, a, b, suffix = [
            poner(game, 1, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True

        mirar(game, 0, n=2, de="rival")

        self.assertEqual(game.elecciones[0].jugador, 0)
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))
        self.assertEqual(list(game.state.jugadores[1].castillo),
                         [talisman, b, a, suffix])
        self.assertTrue(talisman.jugandose)
        self.assertEqual(game.log.of_type("mirar_carta")[0].jugador, 0)

    def test_reparto_castillo_rival_preserva_hueco_y_privacidad(self):
        game = nueva(9109)
        a, talisman, b, c = [
            poner(game, 1, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        identidad_talisman = game.state.identidad_copia(talisman)
        castillo = game.state.jugadores[1].castillo
        rng_antes = (game.rng.getstate(), game.rng.draws,
                     game.state.rng.getstate(), game.state.rng.draws)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 2, "de": "rival", "reparto_tope_fondo": True,
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.elecciones[0].jugador, 0)
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        self.assertEqual(
            [e.datos["uid"] for e in game.log.of_type("mirar_carta")],
            [a.uid, b.uid],
        )
        game.aplicar(Action.elegir_cartas(()))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))

        self.assertEqual(list(castillo), [b, talisman, a, c])
        self.assertIs(game.state.jugadores[1].castillo, castillo)
        self.assertEqual(game.state.identidad_copia(talisman), identidad_talisman)
        self.assertTrue(talisman.jugandose)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(game.log.of_type("oro_virtual_generado")), 1)
        self.assertEqual((game.rng.getstate(), game.rng.draws,
                          game.state.rng.getstate(), game.state.rng.draws),
                         rng_antes)
        self.assertEqual(game.log.of_type("mover"), [])
        self.assertEqual(game.log.of_type("barajar_castillo"), [])

        rival = json.dumps(game.eventos_para(1), ensure_ascii=False)
        publico = json.dumps(game.eventos_publicos(), ensure_ascii=False)
        for carta in (a, talisman, b):
            self.assertNotIn(str(carta.uid), rival)
            self.assertNotIn(str(carta.uid), publico)
            nombre = DB.get(carta.def_id).nombre
            self.assertNotIn(nombre, rival)
            self.assertNotIn(nombre, publico)
        self.assertIn("mirar_carta", json.dumps(
            game.eventos_para(0), ensure_ascii=False,
        ))

    def test_mirar_y_repartir_alrededor_de_proteccion_interior(self):
        # El orden puro y el reparto ocupan las posiciones capturadas de las
        # cartas miradas; las no miradas permanecen en su secuencia relativa.
        from myl.engine.efectos import mirar

        game_orden = nueva(9100)
        a, talisman, b, c = [
            poner(game_orden, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        mirar(game_orden, 0, n=2, de="propio")
        self.assertEqual(game_orden.elecciones[0].candidatos, (a.uid, b.uid))
        game_orden.aplicar(Action.elegir_orden(b.uid))
        game_orden.aplicar(Action.elegir_orden(a.uid))
        self.assertEqual(list(game_orden.state.jugadores[0].castillo),
                         [b, talisman, a, c])
        self.assertTrue(talisman.jugandose)

        game_reparto = nueva(9101)
        a, talisman, b, c = [
            poner(game_reparto, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        aplicar_programa(game_reparto, [{"v": "mirar", "params": {
            "n": 2, "de": "propio", "reparto_tope_fondo": True,
        }}], 0)
        self.assertEqual(game_reparto.elecciones[0].candidatos,
                         (a.uid, b.uid))
        game_reparto.aplicar(Action.elegir_cartas((a.uid,)))
        game_reparto.aplicar(Action.elegir_cartas((a.uid,)))
        self.assertFalse(game_reparto.elecciones)
        self.assertEqual(list(game_reparto.state.jugadores[0].castillo),
                         [b, talisman, c, a])
        self.assertTrue(talisman.jugandose)

    def test_barajar_resto_mezcla_interactuables_en_sus_huecos(self):
        from unittest.mock import patch

        from myl.engine.efectos import aplicar_programa
        from myl.engine.rng import Rng

        game = nueva(9103)
        a, talisman, b, c = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        referencia_deque = game.state.jugadores[0].castillo
        identidad_talisman = game.state.identidad_copia(talisman)
        mezcla_recibida = []
        mezcla_real = Rng.shuffle

        def registrar_mezcla(rng, cartas):
            mezcla_recibida.append(tuple(cartas))
            mezcla_real(rng, cartas)

        aplicar_programa(game, [{"v": "mirar", "params": {
            "n": 2, "de": "propio", "destinos": ["mano"],
            "barajar_resto": True,
        }}], 0)
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))

        with patch.object(Rng, "shuffle", registrar_mezcla):
            game.aplicar(Action.elegir_cartas((b.uid,)))

        castillo = game.state.jugadores[0].castillo
        self.assertIs(castillo, referencia_deque)
        self.assertEqual(game.state.jugadores[0].mano, [b])
        self.assertEqual(list(castillo)[1], talisman)
        self.assertEqual(mezcla_recibida, [(a, c)])
        self.assertEqual(list(castillo)[1], talisman)
        self.assertCountEqual((castillo[0], castillo[2]), (a, c))
        self.assertTrue(talisman.jugandose)
        self.assertEqual(game.state.identidad_copia(talisman), identidad_talisman)
        self.assertEqual(len(game.log.of_type("barajar_castillo")), 1)

    def test_destinos_reales_mantienen_el_prefijo_protegido(self):
        game = nueva(9102)
        talisman, a, b, suffix = [
            poner(game, 0, number, Zone.CASTILLO)
            for number in (53, 234, 56, 277)
        ]
        talisman.jugandose = True
        aplicar_programa(game, [{"v": "mirar", "params": {
            "n": 2, "de": "propio", "destinos": ["mano", "cementerio"],
        }}], 0)
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))

        game.aplicar(Action.elegir_cartas((a.uid,)))
        if game.elecciones:
            self.assertTrue(game.elecciones[0].clave.startswith("mirar_destino:"))
            game.aplicar(Action.elegir_cartas((b.uid,)))

        self.assertEqual(list(game.state.jugadores[0].castillo), [talisman, suffix])
        self.assertEqual(game.state.jugadores[0].mano, [a])
        self.assertEqual(game.state.jugadores[0].cementerio, [b])
        self.assertTrue(talisman.jugandose)
        self.assertEqual(len(game.log.of_type("mover")), 2)
        self.assertEqual(game.log.of_type("barajar_castillo"), [])

    def test_candidata_que_adquiere_jugandose_aborta_orden_exterior(self):
        game = nueva(9097)
        a, b, suffix = [poner(game, 0, number, Zone.CASTILLO)
                        for number in (53, 234, 56)]
        aplicar_programa(game, [
            {"v": "mirar", "params": {"n": 2, "de": "propio"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        b.jugandose = True

        game.aplicar(Action.elegir_orden(a.uid))
        game.aplicar(Action.elegir_orden(b.uid))

        self.assertEqual(list(game.state.jugadores[0].castillo), [a, b, suffix])
        self.assertEqual(robos(game), [])
        self.assertEqual(game.elecciones, [])

    def test_old_order_rejects_same_uid_after_leave_and_reentry(self):
        game = nueva(9102)
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234)]
        suffix = poner(game, 0, 56, Zone.CASTILLO)
        identity_before = game.state.identidad_copia(looked[0])

        aplicar_programa(game, [
            {"v": "mirar", "params": {"n": 2, "de": "propio"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden:"))

        # La UID y el prefijo vuelven a coincidir, pero la transición crea una
        # copia distinta que la autorización pendiente no debe aceptar.
        game.state.mover(looked[0], Zone.MANO, razon="prueba_reentrada")
        game.state.mover(
            looked[0], Zone.CASTILLO, index="tope", razon="prueba_reentrada",
        )
        self.assertNotEqual(game.state.identidad_copia(looked[0]), identity_before)
        self.assertEqual(list(game.state.jugadores[0].castillo), [*looked, suffix])

        ordenar(game, [looked[1].uid, looked[0].uid])

        self.assertEqual(robos(game), [], "la continuación exterior debe abortarse")
        self.assertEqual(
            [c.uid for c in game.state.jugadores[0].castillo],
            [looked[0].uid, looked[1].uid, suffix.uid],
            "la elección antigua no debe reordenar una copia reingresada",
        )
        self.assertEqual(game.elecciones, [])

    def test_old_order_does_not_overwrite_intervening_castle_order(self):
        game = nueva(9103)
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234)]
        suffix = poner(game, 0, 56, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "mirar", "params": {"n": 2, "de": "propio"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        castillo = game.state.jugadores[0].castillo
        castillo[0], castillo[1] = castillo[1], castillo[0]
        disposicion_actual = [c.uid for c in castillo]

        ordenar(game, [looked[0].uid, looked[1].uid])

        self.assertEqual(
            [c.uid for c in game.state.jugadores[0].castillo], disposicion_actual,
            "una continuación obsoleta no debe sobrescribir un orden posterior",
        )
        self.assertEqual(robos(game), [], "la continuación exterior debe abortarse")
        self.assertEqual(game.elecciones, [])

    def test_stale_copy_is_rejected_after_nested_repartition_choice(self):
        game = nueva(9105)
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234, 56)]
        suffix = poner(game, 0, 277, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 3, "de": "propio", "reparto_tope_fondo": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        elegir_fondo(game, [looked[0].uid])
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden_tope:"))

        # Conserva el prefijo de UID/posición para atacar también los planes
        # anidados; la identidad de la copia mirada sí cambia.
        identity_before = game.state.identidad_copia(looked[2])
        game.state.mover(looked[2], Zone.MANO, razon="prueba_reentrada_anidada")
        game.state.mover(
            looked[2], Zone.CASTILLO, index=2, razon="prueba_reentrada_anidada",
        )
        self.assertNotEqual(game.state.identidad_copia(looked[2]), identity_before)

        ordenar(game, [looked[1].uid, looked[2].uid])

        self.assertEqual(
            [c.uid for c in game.state.jugadores[0].castillo],
            [c.uid for c in (*looked, suffix)],
        )
        self.assertEqual(robos(game), [])
        self.assertEqual(game.elecciones, [])

    def test_protected_move_in_multi_destination_plan_rejects_before_any_move(self):
        game = nueva(9106)
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234)]
        suffix = poner(game, 0, 56, Zone.CASTILLO)
        mano_antes = list(game.state.jugadores[0].mano)
        cementerio_antes = list(game.state.jugadores[0].cementerio)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 2, "de": "propio", "destinos": ["mano", "cementerio"],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_destino:"))
        looked[1].jugandose = True

        error = None
        try:
            game.aplicar(Action.elegir_cartas([looked[0].uid]))
        except ErrorDeInvariante as exc:
            error = exc

        self.assertIsNone(error, "la protección debe rechazarse antes del lote")
        self.assertEqual(list(game.state.jugadores[0].castillo), [*looked, suffix])
        self.assertEqual(game.state.jugadores[0].mano, mano_antes)
        self.assertEqual(game.state.jugadores[0].cementerio, cementerio_antes)
        self.assertEqual(game.log.of_type("mover"), [])
        self.assertEqual(robos(game), [])
        self.assertEqual(game.elecciones, [])

    def test_single_card_castle_repartition_is_not_a_transient_defeat(self):
        game = nueva(9104)
        card = poner(game, 0, 53, Zone.CASTILLO)
        identidad = game.state.identidad_copia(card)
        card.fuerza_mod = 2
        card.coste_mod = -1
        card.habilidades_usadas["prueba"] = (game.state.turno, card.zona.value)
        estado_instancia = (
            card.owner, card.controller, card.fuerza_mod, card.coste_mod,
            dict(card.habilidades_usadas),
        )
        rng_antes = (game.rng.draws, game.state.rng.draws)
        movimientos_antes = len(game.log.of_type("mover"))

        aplicar_programa(game, [{"v": "mirar", "params": {
            "n": 1, "de": "propio", "reparto_tope_fondo": True,
        }}], 0)
        game.aplicar(Action.elegir_cartas(()))

        self.assertIsNone(game.state.ganador)
        self.assertEqual(list(game.state.jugadores[0].castillo), [card])
        self.assertEqual(game.state.identidad_copia(card), identidad)
        self.assertEqual((
            card.owner, card.controller, card.fuerza_mod, card.coste_mod,
            dict(card.habilidades_usadas),
        ), estado_instancia)
        self.assertEqual((game.rng.draws, game.state.rng.draws), rng_antes)
        self.assertEqual(len(game.log.of_type("mover")), movimientos_antes)
        self.assertEqual(game.log.of_type("barajar_castillo"), [])
        self.assertEqual(game.elecciones, [])

    def test_own_castle_choice_repartition_then_draws_once(self):
        game = nueva()
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234, 56)]
        unseen = poner(game, 0, 277, Zone.CASTILLO)
        poner(game, 1, 53, Zone.CASTILLO)
        hand_before = len(game.state.jugadores[0].mano)
        all_uids = sorted(uids_en_zonas(game))

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 3, "de": "elegir", "reparto_tope_fondo": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertTrue(game.elecciones[0].clave.startswith("mirar_castillo:"))
        game.aplicar(Action.elegir_opcion("propio"))
        self.assertEqual(len(game.state.jugadores[0].mano), hand_before)
        self.assertEqual(robos(game), [])
        self.assertEqual(len(game.elecciones), 1)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_reparto_fondo:"))
        self.assertTrue(all(card.zona is Zone.CASTILLO for card in looked))

        # Una selección parcial no completa el fondo. Al confirmar el conjunto,
        # se abre el orden del tope y el efecto posterior sigue suspendido.
        elegir_fondo(game, [looked[1].uid])
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden_tope:"))
        self.assertEqual(len(game.state.jugadores[0].mano), hand_before)
        self.assertEqual(robos(game), [])
        self.assertEqual([c.zona for c in looked], [Zone.CASTILLO] * 3)

        ordenar(game, [looked[2].uid, looked[0].uid])
        mano = game.state.jugadores[0].mano
        self.assertEqual(len(mano), hand_before + 1)
        self.assertIs(mano[-1], looked[2])
        self.assertEqual(len(robos(game)), 1)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [looked[0], unseen, looked[1]])
        self.assertTrue(all(c.owner == 0 for c in mano))
        self.assertEqual(sorted(uids_en_zonas(game)), all_uids)
        self.assertEqual(len(uids_en_zonas(game)), len(set(uids_en_zonas(game))))
        self.assertEqual(len(game.log.of_type("mirar_resuelto")), 1)
        self.assertEqual(len(game.log.of_type("mirar_carta")), 3)
        self.assertEqual(len(game.log.of_type("mirar_destinos_resueltos")), 1)
        self.assertEqual(len(game.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.log.of_type("mover")), 0)

        # Las identidades, selección y orden de Mirar permanecen privados.
        privado = json.dumps(game.eventos_para(0), ensure_ascii=False)
        rival = json.dumps(game.eventos_para(1), ensure_ascii=False)
        publico = json.dumps(game.eventos_publicos(), ensure_ascii=False)
        self.assertIn("mirar_carta", privado)
        self.assertIn("mirar_orden", privado)
        for card in looked:
            name = DB.get(card.def_id).nombre
            self.assertIn(name, privado)
            self.assertNotIn(name, rival)
            self.assertNotIn(name, publico)
            self.assertNotIn(str(card.uid), publico)

    def test_repartition_with_zero_and_all_cards_at_bottom_preserves_order(self):
        for bottom_count in (0, 3):
            with self.subTest(bottom_count=bottom_count):
                game = nueva(9110 + bottom_count)
                looked = [poner(game, 0, number, Zone.CASTILLO)
                          for number in (53, 234, 56)]
                unseen = poner(game, 0, 277, Zone.CASTILLO)
                draw = poner(game, 0, 163, Zone.CASTILLO)
                original = sorted(uids_en_zonas(game))
                aplicar_programa(game, [
                    {"v": "mirar", "params": {
                        "n": 3, "de": "propio", "reparto_tope_fondo": True,
                    }},
                    {"v": "robar", "params": {"n": 1}},
                ], 0)

                self.assertEqual(robos(game), [])
                al_fondo = looked if bottom_count == 3 else []
                completar_reparto(game, looked, al_fondo)
                self.assertEqual(len(robos(game)), 1)
                self.assertIs(game.state.jugadores[0].mano[-1],
                              unseen if bottom_count == 3 else looked[-1])
                esperado = ([draw, *reversed(looked)] if bottom_count == 3
                            else [looked[1], looked[0], unseen, draw])
                # El robo consume el primer elemento que quedó al tope.
                self.assertEqual(list(game.state.jugadores[0].castillo), esperado)
                self.assertEqual(sorted(uids_en_zonas(game)), original)
                self.assertEqual(len(uids_en_zonas(game)), len(set(uids_en_zonas(game))))

    def test_rival_castle_is_reordered_but_rob_still_uses_controllers_castle(self):
        game = nueva(9120)
        own_top = poner(game, 0, 163, Zone.CASTILLO)
        own_next = poner(game, 0, 277, Zone.CASTILLO)
        rival_looked = [poner(game, 1, number, Zone.CASTILLO)
                        for number in (53, 234, 56)]
        rival_unseen = poner(game, 1, 75, Zone.CASTILLO)
        own_hand_before = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 3, "de": "elegir", "reparto_tope_fondo": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        game.aplicar(Action.elegir_opcion("rival"))
        self.assertEqual(robos(game), [])
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_reparto_fondo:"))

        completar_reparto(game, rival_looked, rival_looked)
        self.assertEqual(len(robos(game)), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), own_hand_before + 1)
        self.assertIs(game.state.jugadores[0].mano[-1], own_top)
        self.assertEqual(list(game.state.jugadores[0].castillo), [own_next])
        self.assertEqual(list(game.state.jugadores[1].castillo),
                         [rival_unseen, *reversed(rival_looked)])
        self.assertTrue(all(c.owner == 1 and c.zona is Zone.CASTILLO
                            for c in rival_looked))

    def test_castle_choice_then_order_then_followup(self):
        game = nueva(9130)
        looked = [poner(game, 1, number, Zone.CASTILLO)
                  for number in (53, 234, 56)]
        own_draw = poner(game, 0, 163, Zone.CASTILLO)
        poner(game, 1, 277, Zone.CASTILLO)
        hand_before = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"v": "mirar", "params": {"n": 3, "de": "elegir"}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        game.aplicar(Action.elegir_opcion("rival"))
        self.assertEqual(robos(game), [])
        self.assertEqual(len(game.state.jugadores[0].mano), hand_before)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden:"))

        ordenar(game, [looked[2].uid, looked[0].uid, looked[1].uid])
        self.assertEqual(len(robos(game)), 1)
        self.assertIs(game.state.jugadores[0].mano[-1], own_draw)
        self.assertEqual(list(game.state.jugadores[1].castillo)[:3],
                         [looked[2], looked[0], looked[1]])

    def test_destination_plan_finishes_before_followup_and_keeps_unseen_suffix(self):
        game = nueva(9140)
        looked = [poner(game, 0, number, Zone.CASTILLO)
                  for number in (53, 234, 56)]
        unseen = poner(game, 0, 277, Zone.CASTILLO)
        own_hand_before = len(game.state.jugadores[0].mano)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 3, "de": "elegir", "destinos": ["mano"],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        game.aplicar(Action.elegir_opcion("propio"))
        self.assertEqual(robos(game), [])
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_destino:"))
        destino = looked[1]
        game.aplicar(Action.elegir_cartas([destino.uid]))
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_orden_resto:"))
        self.assertEqual(robos(game), [])
        self.assertEqual(len(game.state.jugadores[0].mano), own_hand_before)
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in looked))

        ordenar(game, [looked[2].uid, looked[0].uid])
        self.assertEqual(len(robos(game)), 1)
        self.assertEqual(game.state.jugadores[0].mano[-2:], [destino, looked[2]])
        self.assertEqual(list(game.state.jugadores[0].castillo), [looked[0], unseen])
        self.assertEqual(destino.zona, Zone.MANO)
        self.assertEqual(len(game.log.of_type("mirar_resuelto")), 1)
        self.assertEqual(len(game.log.of_type("mirar_destinos_resueltos")), 1)
        self.assertEqual(len(game.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.log.of_type("mover")), 1)

    def test_nested_choice_keeps_original_controller_and_step_parameters(self):
        game = nueva(9150)
        looked = [poner(game, 1, number, Zone.CASTILLO)
                  for number in (53, 234, 56)]
        own_suffix = poner(game, 1, 277, Zone.CASTILLO)
        poner(game, 0, 163, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 3, "de": "elegir", "reparto_tope_fondo": True,
            }},
            {"v": "robar", "params": {"n": 2}},
        ], 1)
        self.assertEqual(game.state.activo, 0)  # el controlador no es el jugador de turno
        game.aplicar(Action.elegir_opcion("propio"))
        reparto = game.elecciones[0]
        self.assertEqual(reparto.jugador, 1)
        self.assertEqual(reparto.jugador_programa, 1)
        self.assertEqual(len(reparto.programa_restante), 1)
        paso_exterior = reparto.programa_restante[0]
        self.assertEqual(
            {k: v for k, v in paso_exterior.items()
             if k != "_jugador_continuacion"},
            {"v": "robar", "params": {"n": 2}},
        )
        self.assertEqual(paso_exterior["_jugador_continuacion"], 1)
        self.assertEqual(robos(game), [])

        completar_reparto(game, looked, [])
        self.assertEqual(len(robos(game)), 1)
        self.assertEqual(game.state.jugadores[1].mano[-2:], [looked[2], looked[1]])
        self.assertEqual(list(game.state.jugadores[1].castillo), [looked[0], own_suffix])
        self.assertTrue(all(c.owner == 1 for c in game.state.jugadores[1].mano))

    def test_aborted_mirar_drops_followup(self):
        game = nueva(9160)
        poner(game, 1, 53, Zone.CASTILLO)
        poner(game, 0, 234, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "mirar", "params": {"n": 1, "de": "elegir"}},
            {"v": "robar", "params": {"n": 1}},
        ], 1)
        # La restricción aparece después de abrir la elección, antes de resolverla.
        poner(game, 0, 262, Zone.RESERVA_ORO)
        game.aplicar(Action.elegir_opcion("rival"))

        self.assertEqual(robos(game), [])
        self.assertEqual(game.elecciones, [])
        self.assertTrue(game.log.of_type("mirar_bloqueado"))
        self.assertEqual(len(game.state.jugadores[1].mano), 0)

    def test_defeat_during_resumed_mirar_drops_followup(self):
        game = nueva(9170)
        ultima = poner(game, 0, 53, Zone.CASTILLO)
        poner(game, 1, 234, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "mirar", "params": {
                "n": 1, "de": "elegir", "destinos": ["mano"],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        game.aplicar(Action.elegir_opcion("propio"))

        self.assertEqual(game.state.ganador, 1)
        self.assertEqual(list(game.state.jugadores[0].castillo), [])
        self.assertEqual(game.state.jugadores[0].mano, [ultima])
        self.assertEqual(robos(game), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
