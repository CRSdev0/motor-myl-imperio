"""Auditoría del verbo ROBA: destinatarios, N dinámico y veto por efectos.

Este archivo prueba primitivas del motor sin añadir cartas a
``datos/programas_6b.json``. La restricción de Jinete de la Peste se declara en
el fixture como dato para aislar la nueva consulta del catálogo pendiente.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import _aplicar_paso, robar  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


DB = CardDb.load()


def por_numero(numero: str):
    return next(d for d in DB.all() if d.numero.lstrip("0") == numero.lstrip("0"))


def nueva(seed: int = 503) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 17, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        player.mano.clear()
        player.castillo.clear()
    game.state.ganador = None
    return game


def carta(game: Game, numero: str, jugador: int, zona: Zone) -> CardInst:
    definicion = por_numero(numero)
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def castillo(game: Game, jugador: int, cantidad: int = 5) -> list[CardInst]:
    """Prepara cartas distinguibles arriba del Castillo, sin robo de setup."""
    player = game.state.jugadores[jugador]
    player.castillo.clear()
    pool = [d for d in DB.all() if d.tipo is not CardType.TALISMAN]
    cartas = []
    for index in range(cantidad):
        definicion = pool[index % len(pool)]
        inst = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
            controller=None, zona=Zone.CASTILLO,
            texto_flags=definicion.texto_flags,
        )
        player.castillo.append(inst)
        cartas.append(inst)
    return cartas


def declarar_restriccion_jinete(game: Game) -> CardInst:
    """Instala #266 y una declaración equivalente a su condición impresa."""
    fuente = carta(game, "266", 0, Zone.LINEA_DEFENSA)
    declaracion = _Declaracion(
        clave="continua:jinete_no_poner_en_mano",
        texto="Si controlas cuatro Aliados Jinete, tu oponente no puede poner cartas en su mano por efectos.",
        condiciones=[{
            "tipo": "controlas_al_menos", "de": "aliado", "filtro": "jinete", "n": 4,
        }],
        objetivo="oponente", prohibe="poner_en_mano",
    )
    declaracion.alcance = "oponente"
    # #266 ya esta conectada en el catalogo con su propia restriccion: el
    # fixture la SUSTITUYE para que el test siga midiendo su declaracion
    # controlada (y su clave) en vez de depender del texto conectado.
    game.restricciones_declaradas[fuente.def_id] = [declaracion]
    return fuente


def agregar_jinetes(game: Game, cantidad: int) -> list[CardInst]:
    numeros = ("267", "268", "269")
    return [carta(game, numeros[i], 0, Zone.LINEA_DEFENSA)
            for i in range(cantidad)]


class AuditoriaRobar(unittest.TestCase):
    def test_rival_roba_del_castillo_propio_del_destinatario(self):
        game = nueva()
        p0_top = castillo(game, 0, 4)
        p1_top = castillo(game, 1, 4)
        antes_mano_p0 = len(game.state.jugadores[0].mano)
        antes_mano_p1 = len(game.state.jugadores[1].mano)

        uids = robar(game, 0, 2, a="rival")

        self.assertEqual(uids, [c.uid for c in p1_top[:2]])
        self.assertEqual(len(game.state.jugadores[0].mano), antes_mano_p0)
        self.assertEqual(len(game.state.jugadores[1].mano), antes_mano_p1 + 2)
        self.assertEqual([c.uid for c in game.state.jugadores[0].castillo],
                         [c.uid for c in p0_top])
        self.assertEqual([c.owner for c in game.state.jugadores[1].mano], [1, 1])
        self.assertEqual([c.zona for c in p1_top[:2]], [Zone.MANO, Zone.MANO])

    def test_cada_jugador_roba_de_su_castillo_en_orden_del_turno(self):
        game = nueva()
        p0_top = castillo(game, 0, 3)
        p1_top = castillo(game, 1, 3)
        game.state.turno_de = 1

        uids = robar(game, 0, 1, a="cada_jugador")

        self.assertEqual(uids, [p1_top[0].uid, p0_top[0].uid])
        self.assertEqual(game.state.jugadores[0].mano[0].owner, 0)
        self.assertEqual(game.state.jugadores[1].mano[0].owner, 1)

    def test_coste_objetivo_se_calcula_al_resolver(self):
        game = nueva()
        top = castillo(game, 0, 5)
        objetivo_def = next(d for d in DB.all()
                            if d.tipo is CardType.ALIADO and d.coste_oro == 3)
        objetivo = carta(game, objetivo_def.numero, 1, Zone.LINEA_DEFENSA)

        resultado = _aplicar_paso(
            game, {"v": "robar", "n": {"tipo": "coste_objetivo"}},
            0, objetivo_uid=objetivo.uid,
        )

        self.assertEqual(len(game.state.jugadores[0].mano), 3)
        self.assertEqual([c.uid for c in game.state.jugadores[0].mano],
                         [c.uid for c in top[:3]])
        self.assertFalse(resultado.get("errores"))
        self.assertTrue(any(e.tipo == "robar_calculo"
                            and e.datos.get("resultado") == 3
                            for e in game.state.log))

    def test_conteo_dinamico_aliados_bloqueados_por_fuente(self):
        game = nueva()
        top = castillo(game, 0, 4)
        elias = carta(game, "086", 0, Zone.LINEA_DEFENSA)
        atacante_1 = carta(game, "266", 1, Zone.LINEA_ATAQUE)
        game.bloqueos[elias.uid] = atacante_1.uid

        resultado = _aplicar_paso(game, {
            "v": "robar",
            "n": {"tipo": "conteo", "filtro": "aliado",
                  "zona": "aliados_bloqueados", "por": "fuente"},
        }, 0, carta_fuente=elias.uid)

        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual([c.uid for c in game.state.jugadores[0].mano],
                         [c.uid for c in top[:1]])
        self.assertFalse(resultado.get("errores"))

    def test_diferencia_de_oro_es_formula_dinamica_soportada(self):
        game = nueva()
        top = castillo(game, 0, 4)
        oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        for _ in range(2):
            carta(game, oro.numero, 0, Zone.RESERVA_ORO)
        carta(game, oro.numero, 1, Zone.RESERVA_ORO)

        _aplicar_paso(game, {
            "v": "robar", "n": {"tipo": "diferencia_de_oro"},
        }, 0)

        self.assertEqual([c.uid for c in game.state.jugadores[0].mano],
                         [c.uid for c in top[:1]])

    def test_formula_cero_o_desconocida_no_mueve_cartas_y_deja_log(self):
        game = nueva()
        top = castillo(game, 0, 3)
        oro = next(d for d in DB.all() if d.tipo is CardType.ORO)
        carta(game, oro.numero, 1, Zone.RESERVA_ORO)
        _aplicar_paso(game, {"v": "robar", "n": {
            "tipo": "diferencia_de_oro",
        }}, 0)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(len(game.state.jugadores[0].castillo), 3)
        self.assertTrue(any(e.tipo == "robar_cantidad_cero" for e in game.state.log))

        # No interpretar una expresión desconocida como uno por defecto.
        _aplicar_paso(game, {"v": "robar", "n": {"tipo": "formula_inventada"}}, 0)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(len(game.state.jugadores[0].castillo), 3)
        self.assertTrue(any(e.tipo == "robar_cantidad_no_resuelta"
                            and e.datos.get("calculo") == "formula_inventada"
                            for e in game.state.log))
        self.assertEqual(top[0].zona, Zone.CASTILLO)

    def test_jinete_cuatro_bloquea_robo_del_oponente_y_registra_evento(self):
        game = nueva()
        declarar_restriccion_jinete(game)
        agregar_jinetes(game, 3)
        p1_top = castillo(game, 1, 4)
        antes_mano = len(game.state.jugadores[1].mano)

        robadas = robar(game, 0, 2, a="rival")

        self.assertEqual(robadas, [])
        self.assertEqual(len(game.state.jugadores[1].mano), antes_mano)
        self.assertEqual([c.uid for c in game.state.jugadores[1].castillo],
                         [c.uid for c in p1_top])
        bloqueos = game.state.log.of_type("robo_bloqueado")
        self.assertEqual(len(bloqueos), 1)
        self.assertEqual(bloqueos[0].jugador, 1)
        self.assertEqual(bloqueos[0].datos["clave"], "continua:jinete_no_poner_en_mano")

    def test_jinete_no_bloquea_a_su_controlador(self):
        game = nueva()
        declarar_restriccion_jinete(game)
        agregar_jinetes(game, 3)
        top = castillo(game, 0, 3)

        robadas = robar(game, 0, 2, a="controlador")

        self.assertEqual(robadas, [c.uid for c in top[:2]])
        self.assertFalse(game.state.log.of_type("robo_bloqueado"))

    def test_robo_obligatorio_de_fase_final_no_consulta_el_veto(self):
        game = nueva()
        declarar_restriccion_jinete(game)
        agregar_jinetes(game, 3)
        top = castillo(game, 1, 3)
        game.state.turno_de = 1
        game.state.turno = 2
        game.state.tp = TP.ROBAR_Y_LIMITE
        game.primer_turno = False

        game._resolver_no_decision(TP.ROBAR_Y_LIMITE)

        self.assertEqual(game.state.jugadores[1].mano[0].uid, top[0].uid)
        self.assertEqual(len(game.state.jugadores[1].castillo), 2)
        self.assertFalse(game.state.log.of_type("robo_bloqueado"))
        self.assertEqual(game.state.tp, TP.DESCARTE_POR_LIMITE)

    def test_tres_jinetes_no_activan_la_prohibicion_condicional(self):
        game = nueva()
        declarar_restriccion_jinete(game)
        agregar_jinetes(game, 2)  # más #266, el total es tres.
        top = castillo(game, 1, 3)

        robadas = robar(game, 0, 2, a="rival")

        self.assertEqual(robadas, [c.uid for c in top[:2]])
        self.assertFalse(game.state.log.of_type("robo_bloqueado"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
