"""Continuaciones del despacho de disparadores de Descartar."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, Game, Zone
from myl.engine.efectos import descartar
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 7821) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 7, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for jugador in game.state.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
    game.state.log.clear()
    game.elecciones.clear()
    game.state.turno = max(2, game.state.turno)
    game.state.turno_de = game.state.activo
    game.state.inactivo = game.rival(game.state.activo)
    return game


def definicion(numero: int):
    return next(d for d in DB.all() if d.numero == str(numero).zfill(3))


def poner(game: Game, jugador: int, numero: int, zona: Zone,
          *, controlador: int | None = None) -> CardInst:
    d = definicion(numero)
    carta = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=(controlador if controlador is not None else jugador)
        if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    tenedor = carta.controller if carta.controller is not None else jugador
    game.state.jugadores[tenedor].zona(zona).append(carta)
    return carta


def observar(game: Game, carta: CardInst, clave: str, programa: list,
             **condiciones) -> None:
    params = {"programa": programa, **condiciones}
    game.registro.registrar(carta.uid, Disparador(
        evento="descarte", clave=clave, verbos=[],
        params=params,
    ))


def ordenar_bloque(game: Game, *claves: str) -> None:
    """ECL-015 Q1: dos disparadas del mismo jugador forman un bloque APNAP y se
    confirma su orden (la eleccion ORDEN), antes de declarar ninguna."""
    for clave in claves:
        e = game.elecciones[0]
        assert e.tipo.value == "orden", e.tipo
        etiquetas = {**e.candidatos_etiquetas, **e.orden_etiquetas}
        token = next(t for t, et in etiquetas.items() if clave in et)
        game.aplicar(Action.elegir_orden(token))


def eventos(game: Game, tipo: str) -> list:
    return game.state.log.of_type(tipo)


def terminar_reparto_todo_al_tope(game: Game, miradas: list[CardInst]) -> None:
    """Confirma cero al fondo y ordena las dos cartas restantes al tope."""
    pendiente = game.elecciones[0]
    assert pendiente.clave.startswith("mirar_reparto_fondo:")
    game.aplicar(Action.elegir_cartas(()))
    assert game.elecciones
    assert game.elecciones[0].clave.startswith("mirar_orden_tope:")
    for carta in miradas:
        game.aplicar(Action.elegir_orden(carta.uid))


class DespachoDescarteContinuationTests(unittest.TestCase):
    def test_mirar_repartir_y_ordenar_termina_antes_del_siguiente_disparador(self):
        game = nueva()
        miradas = [poner(game, 0, n, Zone.CASTILLO) for n in (53, 234)]
        sufijo = poner(game, 0, 56, Zone.CASTILLO)
        robada_esperada = miradas[1]
        mirador = poner(game, 0, 163, Zone.LINEA_DEFENSA)
        roba = poner(game, 0, 234, Zone.LINEA_DEFENSA)
        observar(game, mirador, "primero_mira", [{
            "v": "mirar", "params": {
                "n": 2, "de": "propio", "reparto_tope_fondo": True,
            },
        }])
        observar(game, roba, "despues_roba", [{
            "v": "robar", "params": {"n": 1},
        }])
        descarte = poner(game, 0, 56, Zone.MANO)
        robos_antes = len(eventos(game, "robar"))

        descartadas = descartar(game, 0, n=1)
        ordenar_bloque(game, "primero_mira", "despues_roba")

        self.assertEqual(descartadas, [descarte.uid])
        self.assertTrue(game.elecciones)
        self.assertTrue(game.elecciones[0].clave.startswith(
            "mirar_reparto_fondo:"))
        self.assertEqual(len(eventos(game, "robar")) - robos_antes, 0)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [*miradas, sufijo])

        terminar_reparto_todo_al_tope(game, list(reversed(miradas)))

        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "robar")) - robos_antes, 1)
        self.assertIs(game.state.jugadores[0].mano[-1], robada_esperada)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [miradas[0], sufijo])
        self.assertIs(robada_esperada.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "carta_descartada")), 1)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 2)

    def test_dos_disparadores_de_una_carta_y_eleccion_del_segundo(self):
        game = nueva(7822)
        miradas = [poner(game, 0, n, Zone.CASTILLO) for n in (53, 234)]
        sufijo = poner(game, 0, 56, Zone.CASTILLO)
        poner(game, 1, 277, Zone.CASTILLO)
        observador = poner(game, 0, 163, Zone.LINEA_DEFENSA)
        observar(game, observador, "misma_carta_mira_y_luego_roba", [{
            "op": "secuencia", "pasos": [
                {"v": "mirar", "params": {
                    "n": 2, "de": "propio", "reparto_tope_fondo": True,
                }},
                {"v": "robar", "params": {"n": 1}},
            ],
        }])
        observar(game, observador, "misma_carta_elige_y_roba", [{
            "op": "secuencia", "pasos": [
                {"v": "mirar", "params": {"n": 1, "de": "elegir"}},
                {"v": "robar", "params": {"n": 1}},
            ],
        }])
        descarte = poner(game, 0, 234, Zone.MANO)

        descartar(game, 0, n=1)
        ordenar_bloque(game, "misma_carta_mira_y_luego_roba",
                       "misma_carta_elige_y_roba")
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 1)
        self.assertEqual(len(eventos(game, "robar")), 0)

        terminar_reparto_todo_al_tope(game, list(reversed(miradas)))
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertTrue(game.elecciones[0].clave.startswith("mirar_castillo:"))
        self.assertEqual(len(eventos(game, "descarte_dispara")), 2)

        game.aplicar(Action.elegir_opcion("rival"))
        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "robar")), 2)
        self.assertEqual(len(eventos(game, "carta_descartada")), 1)
        self.assertEqual(len(eventos(game, "descarte_efecto")), 2)
        # El primer Robo es parte de la primera habilidad; el segundo solo se
        # resuelve después de que termina la elección de la segunda habilidad.
        self.assertIs(game.state.jugadores[0].mano[-2], miradas[1])
        self.assertIs(game.state.jugadores[0].mano[-1], miradas[0])
        self.assertEqual(list(game.state.jugadores[0].castillo), [sufijo])

    def test_cada_jugador_espera_el_despacho_antes_del_siguiente_y_del_programa(self):
        game = nueva(7823)
        miradas = [poner(game, 0, n, Zone.CASTILLO) for n in (53, 234)]
        sufijo = poner(game, 0, 56, Zone.CASTILLO)
        poner(game, 1, 277, Zone.CASTILLO)
        satanas = poner(game, 0, 9, Zone.MANO)
        alternativa_p0 = poner(game, 0, 27, Zone.MANO)
        manos_p1 = [poner(game, 1, 9, Zone.MANO),
                    poner(game, 1, 27, Zone.MANO)]
        observar(game, satanas, "satanas_desde_mano", [{
            "v": "mirar", "params": {
                "n": 2, "de": "propio", "reparto_tope_fondo": True,
            },
        }], desde_zonas=(Zone.MANO.value,), requiere_descartada=True)

        from myl.engine.efectos import aplicar_programa

        aplicar_programa(game, [
            {"v": "descartar", "params": {
                "n": 1, "a": "cada_jugador",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(game.elecciones[0].clave, "descartar:0")
        game.aplicar(Action.elegir_cartas([satanas.uid]))
        # ECL-017 Q1: la observadora nacida del primer descarte se declara al
        # terminar el efecto completo (ambos descartes y el robo), no al
        # terminar el descarte de cada jugador.
        self.assertEqual(game.elecciones[0].clave, "descartar:1")
        self.assertEqual(len(game.state.jugadores[1].mano), 2)
        self.assertIs(alternativa_p0.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "robar")), 0)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 0)

        game.aplicar(Action.elegir_cartas([manos_p1[0].uid]))
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertTrue(game.elecciones[0].clave.startswith(
            "mirar_reparto_fondo:0"))
        # (el robo ya se llevó una carta del tope: se ordenan las dos que se
        # ofrecen, sean cuales sean)
        game.aplicar(Action.elegir_cartas(()))
        while game.elecciones:
            e = game.elecciones[0]
            game.aplicar(Action.elegir_orden(
                next(u for u in e.candidatos if u not in e.eleccion_uids)))
        self.assertFalse(game.elecciones)
        self.assertIs(manos_p1[0].zona, Zone.CEMENTERIO)
        self.assertIs(manos_p1[1].zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "carta_descartada")), 2)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 1)

    def test_contexto_fija_observadores_y_controladores_en_orden_de_turno(self):
        game = nueva(7824)
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        obs_p0 = poner(game, 0, 163, Zone.LINEA_DEFENSA)
        obs_p1 = poner(game, 1, 234, Zone.LINEA_DEFENSA)
        castillo_p0 = poner(game, 0, 53, Zone.CASTILLO)
        poner(game, 0, 277, Zone.CASTILLO)
        castillo_p1 = poner(game, 1, 56, Zone.CASTILLO)
        poner(game, 1, 163, Zone.CASTILLO)
        observar(game, obs_p0, "p0_roba", [{
            "v": "robar", "params": {"n": 1},
        }])
        observar(game, obs_p1, "p1_roba", [{
            "v": "robar", "params": {"n": 1},
        }])
        descarte = poner(game, 0, 277, Zone.MANO)

        descartar(game, 0, 1)

        disparos = eventos(game, "descarte_dispara")
        self.assertEqual([e.datos["carta"] for e in disparos],
                         [obs_p1.uid, obs_p0.uid])
        self.assertEqual([e.jugador for e in disparos], [1, 0])
        self.assertEqual(len(eventos(game, "robar")), 2)
        self.assertIs(castillo_p1.zona, Zone.MANO)
        self.assertIs(castillo_p0.zona, Zone.MANO)
        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "carta_descartada")), 1)

    def test_reanudacion_no_agrega_observadores_que_entran_despues_del_evento(self):
        game = nueva(7826)
        game.state.turno_de = game.state.activo = 0
        game.state.inactivo = 1
        miradas = [poner(game, 0, n, Zone.CASTILLO) for n in (53, 234)]
        sufijo = poner(game, 0, 56, Zone.CASTILLO)
        robo_p1 = poner(game, 1, 277, Zone.CASTILLO)
        poner(game, 1, 163, Zone.CASTILLO)
        mirador = poner(game, 0, 234, Zone.LINEA_DEFENSA)
        observador_original = poner(game, 1, 163, Zone.LINEA_DEFENSA)
        observar(game, mirador, "primero_mira", [{
            "v": "mirar", "params": {
                "n": 2, "de": "propio", "reparto_tope_fondo": True,
            },
        }])
        observar(game, observador_original, "original_roba", [{
            "v": "robar", "params": {"n": 1},
        }])
        descarte = poner(game, 0, 277, Zone.MANO)

        descartar(game, 0, 1)
        self.assertTrue(game.elecciones)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 1)

        observador_nuevo = poner(game, 1, 163, Zone.LINEA_DEFENSA)
        observar(game, observador_nuevo, "agregado_durante_suspension", [{
            "v": "robar", "params": {"n": 1},
        }])
        terminar_reparto_todo_al_tope(game, list(reversed(miradas)))

        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "carta_descartada")), 1)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 2)
        self.assertEqual([e.datos["carta"] for e in eventos(
            game, "descarte_dispara")],
            [mirador.uid, observador_original.uid])
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(robo_p1.zona, Zone.MANO)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [miradas[1], miradas[0], sufijo])
        self.assertIs(descarte.zona, Zone.CEMENTERIO)

    def test_snapshot_reanuda_observador_descartado_con_zona_y_fuente_originales(self):
        game = nueva(7827)
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        miradas_p1 = [poner(game, 1, n, Zone.CASTILLO) for n in (53, 234)]
        sufijo_p1 = poner(game, 1, 56, Zone.CASTILLO)
        robada_p0 = poner(game, 0, 277, Zone.CASTILLO)
        poner(game, 0, 163, Zone.CASTILLO)
        mirador_p1 = poner(game, 1, 234, Zone.LINEA_DEFENSA)
        satanas = poner(game, 0, 9, Zone.MANO)
        fuente_aliado = poner(game, 1, 1, Zone.LINEA_DEFENSA)
        observar(game, mirador_p1, "p1_mira", [{
            "v": "mirar", "params": {
                "n": 2, "de": "propio", "reparto_tope_fondo": True,
            },
        }])
        observar(game, satanas, "satanas_descartado", [{
            "v": "robar", "params": {"n": 1},
        }], desde_zonas=(Zone.MANO.value,), requiere_descartada=True,
            requiere_fuente_tipo="Aliado")

        descartar(game, 0, 1, fuente=fuente_aliado)
        self.assertEqual(len(eventos(game, "descarte_dispara")), 1)
        self.assertEqual(len(eventos(game, "robar")), 0)
        self.assertIs(satanas.zona, Zone.CEMENTERIO)
        self.assertTrue(game.elecciones[0].clave.startswith(
            "mirar_reparto_fondo:"))

        terminar_reparto_todo_al_tope(game, list(reversed(miradas_p1)))

        disparos = eventos(game, "descarte_dispara")
        self.assertEqual([e.datos["carta"] for e in disparos],
                         [mirador_p1.uid, satanas.uid])
        self.assertEqual(disparos[1].datos["descarta"], 0)
        self.assertEqual(disparos[1].datos["cartas"], [satanas.uid])
        self.assertEqual(disparos[1].datos["origen"], "efecto")
        self.assertEqual(disparos[1].datos["fuente_uid"], fuente_aliado.uid)
        self.assertEqual(disparos[1].datos["fuente_tipo"], "Aliado")
        self.assertEqual(len(eventos(game, "carta_descartada")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(robada_p0.zona, Zone.MANO)
        self.assertEqual(list(game.state.jugadores[1].castillo),
                         [miradas_p1[1], miradas_p1[0], sufijo_p1])

    def test_derrota_detiene_los_disparadores_que_quedaban(self):
        game = nueva(7825)
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        agotada = poner(game, 0, 53, Zone.CASTILLO)
        ultima_p1 = poner(game, 1, 56, Zone.CASTILLO)
        primero = poner(game, 1, 163, Zone.LINEA_DEFENSA)
        segundo = poner(game, 0, 234, Zone.LINEA_DEFENSA)
        observar(game, primero, "p1_bota", [{
            "v": "botar", "params": {"n": 1, "a": "rival"},
        }])
        observar(game, segundo, "p0_roba", [{
            "v": "robar", "params": {"n": 1},
        }])
        descarte = poner(game, 0, 277, Zone.MANO)

        descartar(game, 0, 1)

        self.assertIs(descarte.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(agotada.zona, Zone.CEMENTERIO)
        self.assertIs(ultima_p1.zona, Zone.CASTILLO)
        self.assertEqual([e.datos["carta"] for e in eventos(game,
                                                            "descarte_dispara")],
                         [primero.uid])
        self.assertEqual(len(eventos(game, "robar")), 0)
        self.assertFalse(game.elecciones)


if __name__ == "__main__":
    unittest.main(verbosity=2)
