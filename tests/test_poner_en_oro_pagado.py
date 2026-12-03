"""Contrato de primera etapa para el movimiento genérico a Oro Pagado."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, aplicar_programa, poner_en_oro_pagado,
)


DB = CardDb.load()


def nueva(seed: int = 48001) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 17, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
        player.ha_perdido = False
        player.oro_puesto_este_turno = False
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    return game


def definicion(*, tipo: CardType | None = None, numero: str | None = None,
               sin_programa: bool = False, game: Game | None = None):
    if numero is not None:
        return next(d for d in DB.all()
                    if d.numero.lstrip("0") == numero.lstrip("0"))
    candidatas = [
        d for d in DB.all()
        if (tipo is None or d.tipo is tipo)
        and (not sin_programa or not (game and game.habilidades.get(d.id)))
    ]
    if not candidatas and game is not None and tipo is not None:
        # El catalogo puede quedarse sin cartas de ese tipo SIN entrada (cada
        # carta conectada reduce el pool). `definicion_libre` elige una
        # conectada inocua y la neutraliza en ESTA partida, que es justo lo que
        # necesita un fixture.
        from tests.plantilla_cartas import definicion_libre

        return definicion_libre(game, tipo)
    return candidatas[0]


def poner(game: Game, d, owner: int, zona: Zone, *, controller=None) -> CardInst:
    if controller is None and zona.en_juego:
        controller = owner
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=controller if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[owner].zona(zona).append(inst)
    return inst


def eventos(game: Game, tipo: str) -> list:
    return game.state.log.of_type(tipo)


def snapshot(game: Game):
    zonas = tuple(
        (p.indice, z.value,
         tuple((c.uid, id(c), c.owner, c.controller, c.zona.value,
                c.identidad_copia, c.jugandose)
               for c in p.zona(z)))
        for p in game.state.jugadores for z in Zone
    )
    log = tuple((e.tipo, e.jugador, repr(e.datos), e.destinatarios_privados)
                for e in game.state.log.events)
    elecciones = tuple((e.clave, tuple(e.candidatos), tuple(e.opciones),
                         tuple(e.eleccion_uids)) for e in game.elecciones)
    usos = tuple((p.oro_puesto_este_turno, p.ha_hecho_accion_en_vigilia)
                 for p in game.state.jugadores)
    contador_identidad = game.state._siguiente_identidad_copia
    return (zonas, log, repr(game.rng.getstate()), elecciones, usos,
            contador_identidad)


def agregar_etb(game: Game, inst: CardInst, pasos: list[dict]) -> None:
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture ETB poner en Oro Pagado",
        "programa": [{
            "evento": "etb", "clave": f"fixture:oro_pagado:{inst.uid}",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False,
        "completo_carta": False,
    }


def veto_entrada(game: Game, *, controlador: int, alcance: str = "ambos"):
    fuente = poner(game, definicion(tipo=CardType.ALIADO), controlador,
                   Zone.LINEA_DEFENSA)
    declaracion = _Declaracion(
        clave="fixture:no_poner_en_juego_por_efectos",
        texto="No se pueden poner cartas en juego por efectos.",
        objetivo="poner_en_juego_por_efectos",
        prohibe="poner_en_juego_por_efectos",
    )
    declaracion.alcance = alcance
    game.restricciones_declaradas[fuente.def_id] = [declaracion]
    return fuente


def eventos_vista(game: Game, vista, tipo: str) -> list[dict]:
    filas = game.eventos_publicos() if vista is None else game.eventos_para(vista)
    return [fila for fila in filas if fila.get("tipo") == tipo]


class PonerEnOroPagado(unittest.TestCase):
    def test_01_oro_explicito_desde_mano(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = poner_en_oro_pagado(
            game, 0, carta=oro.uid, desde="mano",
        )

        self.assertTrue(resultado["puesta"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual((oro.owner, oro.controller), (0, 0))
        self.assertIn(oro, game.state.jugadores[0].oro_pagado)

    def test_02_oro_desde_cementerio_dispara_entrada_una_vez(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO, sin_programa=True, game=game),
                    0, Zone.CEMENTERIO)
        agregar_etb(game, oro, [{"v": "robar", "params": {"n": 1}}])
        conservar = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        conservar_dos = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"carta": oro.uid, "desde": "cementerio"},
        }], 0)

        self.assertTrue(resultado["hechos"][0]["poner_en_oro_pagado"]["puesta"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual([e.datos.get("carta")
                          for e in eventos(game, "etb_dispara")], [oro.uid])
        self.assertEqual(len(eventos(game, "robar")), 1)
        # La habilidad ETB roba del Castillo: el Oro de tope puede salir por
        # ese efecto, pero no debe confundirse con una segunda entrada ETB.
        self.assertEqual(sum(c.zona is Zone.CASTILLO for c in (conservar, conservar_dos)), 1)

    def test_03_castillo_requiere_origen_declarado_y_corta_derrota(self):
        game = nueva()
        ultima = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        eventos_antes = len(game.state.log.events)

        resultado = poner_en_oro_pagado(game, 0, carta=ultima.uid)

        self.assertFalse(resultado["puesta"])
        self.assertEqual(game.state.ganador, None)
        self.assertIs(ultima.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.events), eventos_antes + 1)
        self.assertEqual(len(eventos(game, "juramento_fuera_de_zona")), 1)

        game = nueva(48003)
        ultima = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        agregar_etb(game, ultima, [{"v": "robar", "params": {"n": 1}}])
        programa = [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": ultima.uid, "desde": "castillo",
            }},
            {"v": "robar", "params": {"n": 1}},
        ]
        resultado = aplicar_programa(game, programa, 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(ultima.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "etb_dispara")), 0)
        self.assertEqual(len(eventos(game, "robar")), 0)
        self.assertEqual(resultado["errores"], {})
        self.assertTrue(resultado.get("abortar"))

    def test_04_carta_rival_va_al_oro_pagado_del_controlador(self):
        game = nueva()
        ajena = poner(game, definicion(tipo=CardType.TOTEM), 1,
                      Zone.CEMENTERIO)

        resultado = poner_en_oro_pagado(
            game, 0, carta=ajena.uid, desde="cementerio_rival",
        )

        self.assertTrue(resultado["puesta"])
        self.assertEqual((ajena.owner, ajena.controller), (1, 0))
        self.assertIn(ajena, game.state.jugadores[0].oro_pagado)
        self.assertNotIn(ajena, game.state.jugadores[1].oro_pagado)

    def test_05_destinatario_rival_es_explicito(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        poner_en_oro_pagado(
            game, 0, carta=oro.uid, desde="mano", destinatario="rival",
        )

        self.assertEqual((oro.owner, oro.controller), (0, 1))
        self.assertIn(oro, game.state.jugadores[1].oro_pagado)
        self.assertNotIn(oro, game.state.jugadores[0].oro_pagado)

    def test_06_carta_no_oro_no_se_convierte_ni_pierde_definicion(self):
        game = nueva()
        aliado = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.MANO)
        def_id = aliado.def_id
        def_type = game.db.get(def_id).tipo
        habilidad = game.db.get(def_id).habilidad

        resultado = poner_en_oro_pagado(
            game, 0, carta=aliado.uid, desde="mano",
        )

        self.assertTrue(resultado["puesta"])
        self.assertIs(aliado.zona, Zone.ORO_PAGADO)
        self.assertEqual(aliado.def_id, def_id)
        self.assertIs(game.db.get(aliado.def_id).tipo, def_type)
        self.assertEqual(game.db.get(aliado.def_id).habilidad, habilidad)
        self.assertEqual(eventos(game, "coste_pagado"), [])
        self.assertEqual(eventos(game, "carta_jugada"), [])

    def test_07_reserva_a_pagado_no_es_nueva_entrada(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.RESERVA_ORO)
        agregar_etb(game, oro, [{"v": "robar", "params": {"n": 1}}])
        resultado = poner_en_oro_pagado(
            game, 0, carta=oro.uid, desde="reserva_oro",
        )

        self.assertTrue(resultado["puesta"])
        self.assertFalse(resultado["entra_en_juego"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "robar"), [])

    def test_08_ya_en_coleccion_destino_es_noop_sin_duplicar_eventos(self):
        game = nueva()
        oro = poner(game, definicion(tipo=CardType.ORO), 0, Zone.ORO_PAGADO)
        antes = snapshot(game)

        resultado = poner_en_oro_pagado(
            game, 0, carta=oro.uid, desde="oro_pagado",
        )

        self.assertFalse(resultado["puesta"])
        self.assertEqual(resultado["estado"], "sin_efecto")
        self.assertEqual(snapshot(game), antes)

    def test_09_uid_inexistente_o_tipo_invalido_rechaza_sin_mutacion(self):
        game = nueva()
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)

        for uid in (999999, True, 1.5, "1"):
            with self.subTest(uid=uid):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, carta=uid, desde="mano",
                    )
                self.assertEqual(snapshot(game), antes)

    def test_10_no_permite_inferir_autorizacion_de_uid(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(game, 0, carta=carta.uid, desde="mano")

        self.assertEqual(snapshot(game), antes)

    def test_11_destinatario_invalido_rechaza_sin_mutacion(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)
        for destinatario in (2, True, 1.0, "nadie"):
            with self.subTest(destinatario=destinatario):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, carta=carta.uid, desde="mano",
                        destinatario=destinatario,
                    )
                self.assertEqual(snapshot(game), antes)

    def test_12_cantidades_estrictas(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)
        for cantidad in (-1, True, 1.5, "1"):
            with self.subTest(cantidad=cantidad):
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_oro_pagado(
                        game, 0, cantidad, desde="mano", carta=carta.uid,
                    )
                self.assertEqual(snapshot(game), antes)

    def test_13_cero_es_noop_sin_busqueda_evento_o_rng(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        antes = snapshot(game)

        resultado = poner_en_oro_pagado(
            game, 0, 0, desde="castillo", carta=carta.uid,
        )

        self.assertFalse(resultado["puesta"])
        self.assertEqual(snapshot(game), antes)

    def test_14_mas_de_una_carta_rechaza_antes_de_mover(self):
        game = nueva()
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(2)]
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, 2, desde="mano", carta=cartas[0].uid,
            )

        self.assertEqual(snapshot(game), antes)

    def test_15_ausencia_ambigua_no_elige_primera(self):
        game = nueva()
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
                  for _ in range(2)]
        antes = snapshot(game)

        with self.assertRaisesRegex(ErrorDeEfecto, "ambigua"):
            poner_en_oro_pagado(game, 0)

        self.assertEqual(snapshot(game), antes)
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_16_carta_siendo_jugada_bloquea_interaccion(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        carta.jugandose = True
        antes_movimientos = len(eventos(game, "mover"))

        resultado = poner_en_oro_pagado(
            game, 0, carta=carta.uid, desde="mano",
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertIs(carta.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "mover")), antes_movimientos)
        self.assertEqual(len(eventos(game, "poner_en_oro_pagado_bloqueado")), 1)

    def test_17_veto_de_entrada_por_efecto_bloquea_reglamentariamente(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.TOTEM), 0, Zone.CEMENTERIO)
        veto_entrada(game, controlador=1)

        resultado = poner_en_oro_pagado(
            game, 0, carta=carta.uid, desde="cementerio",
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertIs(carta.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(len(eventos(game, "poner_en_oro_pagado_bloqueado")), 1)

    def test_18_ultima_carta_castillo_corta_etb_y_programa_exterior(self):
        game = nueva()
        ultima = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        agregar_etb(game, ultima, [{"v": "robar", "params": {"n": 1}}])

        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": ultima.uid, "desde": "castillo",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(ultima.zona, Zone.ORO_PAGADO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "robar"), [])
        self.assertEqual(len(eventos(game, "fin")), 1)
        self.assertTrue(resultado.get("abortar"))

    def test_19_etb_con_eleccion_suspende_programa_exterior(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        for _ in range(3):  # ECL-017: el Robar exterior corre antes que el ETB
            poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        candidatos = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                            Zone.CEMENTERIO) for _ in range(2)]
        agregar_etb(game, entrada, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            },
        }])
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": entrada.uid, "desde": "castillo",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        # ECL-017 Q1 (duda 1): el ETB espera al cierre del efecto completo, así
        # que el Robar exterior ya corrió y la elección del ETB sigue pendiente.
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)

        game.aplicar(Action.elegir_cartas((candidatos[0].uid,)))

        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(candidatos[0].zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 2)

    def test_20_continuacion_anidada_espera_todos_los_pendientes(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        for _ in range(4):  # ECL-017: el Robar exterior corre antes que el ETB
            poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        cementerio = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                            Zone.CEMENTERIO) for _ in range(2)]
        destierro = [poner(game, definicion(tipo=CardType.ARMA), 0,
                           Zone.DESTIERRO) for _ in range(2)]
        agregar_etb(game, entrada, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            }},
            {"v": "buscar", "params": {
                "n": 1, "origen": "destierro_propio", "destino": "mano",
            }},
        ])

        aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": entrada.uid, "desde": "castillo",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)

        game.aplicar(Action.elegir_cartas((cementerio[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertIs(destierro[0].zona, Zone.DESTIERRO)
        self.assertIs(destierro[1].zona, Zone.DESTIERRO)

        game.aplicar(Action.elegir_cartas((destierro[1].uid,)))

        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(cementerio[0].zona, Zone.MANO)
        self.assertIs(destierro[1].zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)

    def test_21_error_en_etb_diferido_aborta_sin_revertir_entrada_ni_pasos_previos(self):
        game = nueva(48022)
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CEMENTERIO)
        agregar_etb(game, entrada, [{"v": "poner_en_oro_pagado", "params": {
            "n": -1, "desde": "mano_o_cementerio", "carta": entrada.uid,
        }}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": entrada.uid, "desde": "cementerio",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)

        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        # ECL-017 Q1: el paso exterior ya corrió cuando el ETB diferido falla.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertTrue(resultado.get("abortar"))
        self.assertTrue(resultado["errores"])
        self.assertEqual(len(eventos(game, "mover")), 1)

    def test_22_tablas_juramento_conserva_restriccion_al_entrar(self):
        game = nueva()
        tablas = poner(game, definicion(numero="116"), 0, Zone.MANO)

        resultado = poner_en_oro_pagado(
            game, 0, carta=tablas.uid,
        )

        self.assertTrue(resultado["puesta"])
        self.assertIs(tablas.zona, Zone.ORO_PAGADO)
        self.assertTrue(game.prohibe_reducir_costes(1)[0])
        self.assertEqual(len(eventos(game, "etb_dispara")), 0)

    def test_23_efecto_no_consume_cuota_ordinaria_de_oro(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        game.state.jugadores[0].oro_puesto_este_turno = False

        poner_en_oro_pagado(game, 0, carta=carta.uid, desde="mano")

        self.assertFalse(game.state.jugadores[0].oro_puesto_este_turno)

    def test_24_tablas_sigue_limitada_a_mano_o_cementerio(self):
        game = nueva()
        tablas = poner(game, definicion(numero="116"), 0, Zone.CASTILLO)
        antes = snapshot(game)

        resultado = poner_en_oro_pagado(game, 0, carta=tablas.uid)

        self.assertFalse(resultado["puesta"])
        self.assertEqual(resultado["estado"], "origen_no_autorizado")
        self.assertEqual(snapshot(game)[0], antes[0])
        self.assertEqual(len(eventos(game, "juramento_fuera_de_zona")), 1)

    def test_25_zonas_de_mesa_y_transferencia_entre_pagados_fuera_de_alcance(self):
        game = nueva()
        portador = poner(game, definicion(tipo=CardType.ALIADO), 0,
                         Zone.LINEA_DEFENSA)
        arma = poner(game, definicion(tipo=CardType.ARMA), 0, Zone.LINEA_APOYO)
        portador.armas.append(arma.uid)
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, carta=portador.uid, desde="linea_defensa",
            )
        self.assertEqual(snapshot(game), antes)

        carta_pagada = poner(game, definicion(tipo=CardType.ORO), 1,
                             Zone.ORO_PAGADO)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "queda fuera"):
            poner_en_oro_pagado(
                game, 0, carta=carta_pagada.uid,
                desde="oro_pagado_rival", destinatario=0,
            )
        self.assertEqual(snapshot(game), antes)

    def test_26_fuente_causal_distinta_del_objetivo_directo(self):
        game = nueva()
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = poner_en_oro_pagado(
            game, 0, carta=objetivo.uid, desde="mano", fuente=fuente,
        )

        self.assertTrue(resultado["puesta"])
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)
        self.assertEqual((objetivo.owner, objetivo.controller), (0, 0))
        self.assertEqual([e.datos.get("carta") for e in eventos(game, "mover")],
                         [objetivo.uid])

    def test_27_fuente_causal_distinta_en_aplicar_programa(self):
        game = nueva()
        fuente = poner(game, definicion(tipo=CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = aplicar_programa(game, [{
            "v": "poner_en_oro_pagado",
            "params": {"carta": objetivo.uid, "desde": "mano"},
        }], 0, fuente=fuente)

        self.assertEqual(resultado["errores"], {})
        self.assertTrue(resultado["hechos"][0]["poner_en_oro_pagado"]["puesta"])
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        self.assertIs(fuente.zona, Zone.LINEA_APOYO)

    def test_28_etb_registrado_mueve_objetivo_y_ejecuta_exterior_una_vez(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CEMENTERIO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        agregar_etb(game, entrada, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": objetivo.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ])

        resultado = poner_en_oro_pagado(
            game, 0, carta=entrada.uid, desde="cementerio",
        )

        self.assertTrue(resultado["puesta"])
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual([e.datos.get("carta") for e in eventos(game, "mover")],
                         [entrada.uid, objetivo.uid])
        self.assertEqual([e.datos.get("carta")
                          for e in eventos(game, "etb_dispara")],
                         [entrada.uid, objetivo.uid])

    def test_29_etb_del_objetivo_suspende_el_paso_exterior(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CEMENTERIO)
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        candidatos = [poner(game, definicion(tipo=CardType.TOTEM), 0,
                            Zone.CEMENTERIO) for _ in range(2)]
        agregar_etb(game, objetivo, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ])
        agregar_etb(game, entrada, [
            {"v": "poner_en_oro_pagado", "params": {
                "carta": objetivo.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
        ])

        poner_en_oro_pagado(game, 0, carta=entrada.uid, desde="cementerio")

        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertIs(objetivo.zona, Zone.ORO_PAGADO)
        # ECL-017 Q1: el Generar Oro exterior ya corrió; el ETB del objetivo
        # (su elección) espera al cierre del efecto de la entrada.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "mover")), 2)
        game.aplicar(Action.elegir_cartas((candidatos[0].uid,)))

        self.assertEqual(len(game.elecciones), 0)
        self.assertIs(candidatos[0].zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(len(eventos(game, "etb_dispara")), 2)
        self.assertEqual(len(eventos(game, "mover")), 3)

    def test_30_tablas_del_juramento_mantiene_objetivo_fuente_con_adaptador(self):
        game = nueva()
        tablas = poner(game, definicion(numero="116"), 0, Zone.MANO)
        oro_pagado = poner(game, definicion(tipo=CardType.ORO), 1,
                           Zone.ORO_PAGADO)
        for _ in range(8):
            poner(game, definicion(numero="007"), 1, Zone.CASTILLO)
        # El flujo conectado dispara la reacción en la segunda jugada sin
        # coste. El programa #116 expresa «este Oro» como objetivo explícito.
        game.state.turno_de = 1
        # F3 etapa 5: Azazel ya tiene su limite («uno por turno»); aqui solo
        # sirve de carta que se juega gratis dos veces, y #116 es «puedes».
        d133 = definicion(numero="133")
        game.habilidades[d133.id] = {**game.habilidades[d133.id],
                                     "limites": []}
        for _ in range(2):
            carta_jugada = poner(game, d133, 1, Zone.MANO)
            game._jugar_carta(1, carta_jugada.uid, None, sin_coste=True,
                              suspender_si_hay_eleccion=True)
        game.aplicar(Action.elegir_cartas(tuple(game.elecciones[0].candidatos)))

        self.assertIs(tablas.zona, Zone.ORO_PAGADO)
        self.assertEqual(tablas.owner, 0)
        self.assertEqual(tablas.controller, 0)
        self.assertIs(oro_pagado.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "oro_pagado_directo")), 1)

    def test_31_fuente_no_sustituye_objetivo_ausente_o_invalido(self):
        game = nueva()
        fuente = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "carta explícita"):
            poner_en_oro_pagado(
                game, 0, fuente=fuente,
            )
        self.assertEqual(snapshot(game), antes)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, carta=999999, desde="mano", fuente=fuente,
            )
        self.assertEqual(snapshot(game), antes)

    def test_32_fuente_igual_a_objetivo_sigue_sujeta_a_interaccion(self):
        game = nueva()
        objetivo = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        objetivo.jugandose = True

        resultado = poner_en_oro_pagado(
            game, 0, carta=objetivo, desde="mano", fuente=objetivo,
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertIs(objetivo.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "poner_en_oro_pagado_bloqueado")), 1)

    def test_33_bloqueo_mano_rival_solo_revela_al_tenedor_fisico(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 1, Zone.MANO)
        carta.jugandose = True

        resultado = poner_en_oro_pagado(
            game, 0, carta=carta.uid, desde="mano_rival",
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertEqual(eventos_vista(game, None, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(eventos_vista(game, 0, "poner_en_oro_pagado_bloqueado"), [])
        vista_tenedor = eventos_vista(game, 1, "poner_en_oro_pagado_bloqueado")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual((vista_tenedor[0]["carta"], vista_tenedor[0]["nombre"]),
                         (carta.uid, game.state.nombre_de(carta)))
        interno = eventos(game, "poner_en_oro_pagado_bloqueado")[0]
        self.assertEqual(interno.datos["carta"], carta.uid)

    def test_34_veto_de_entrada_mano_rival_solo_revela_al_tenedor(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.TOTEM), 1, Zone.MANO)
        veto_entrada(game, controlador=0)

        resultado = poner_en_oro_pagado(
            game, 0, carta=carta.uid, desde="mano_rival",
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertEqual(eventos_vista(game, None, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(eventos_vista(game, 0, "poner_en_oro_pagado_bloqueado"), [])
        vista_tenedor = eventos_vista(game, 1, "poner_en_oro_pagado_bloqueado")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)
        self.assertEqual(vista_tenedor[0]["nombre"], game.state.nombre_de(carta))
        self.assertIs(carta.zona, Zone.MANO)

    def test_35_diagnostico_historico_mano_rival_solo_revela_al_tenedor(self):
        game = nueva()
        carta = poner(game, definicion(numero="116"), 1, Zone.MANO)

        resultado = poner_en_oro_pagado(
            game, 0, carta=carta.uid, desde="mano_o_cementerio",
        )

        self.assertEqual(resultado["estado"], "origen_no_autorizado")
        self.assertEqual(eventos_vista(game, None, "juramento_fuera_de_zona"), [])
        self.assertEqual(eventos_vista(game, 0, "juramento_fuera_de_zona"), [])
        vista_tenedor = eventos_vista(game, 1, "juramento_fuera_de_zona")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual((vista_tenedor[0]["carta"], vista_tenedor[0]["nombre"]),
                         (carta.uid, game.state.nombre_de(carta)))
        self.assertEqual(eventos(game, "juramento_fuera_de_zona")[0].datos["carta"],
                         carta.uid)

    def test_36_mano_fisica_del_actor_gana_a_dueno_para_audiencia(self):
        game = nueva()
        d = definicion(tipo=CardType.ORO)
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=d.id, owner=1,
            controller=None, zona=Zone.MANO, texto_flags=d.texto_flags,
        )
        game.state.jugadores[0].mano.append(carta)
        carta.jugandose = True

        resultado = poner_en_oro_pagado(
            game, 1, carta=carta.uid, desde="mano_rival",
        )

        self.assertEqual(resultado["estado"], "bloqueada")
        vista_tenedor = eventos_vista(game, 0, "poner_en_oro_pagado_bloqueado")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)
        self.assertEqual(eventos_vista(game, 1, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(eventos_vista(game, None, "poner_en_oro_pagado_bloqueado"), [])

    def test_37_bloqueo_mano_propia_solo_revela_al_tenedor(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        carta.jugandose = True

        poner_en_oro_pagado(game, 0, carta=carta.uid, desde="mano")

        vista_tenedor = eventos_vista(game, 0, "poner_en_oro_pagado_bloqueado")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)
        self.assertEqual(eventos_vista(game, 1, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(eventos_vista(game, None, "poner_en_oro_pagado_bloqueado"), [])

    def test_38_bloqueo_castillo_rival_solo_revela_al_tenedor(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 1, Zone.CASTILLO)
        carta.jugandose = True

        poner_en_oro_pagado(game, 0, carta=carta.uid, desde="castillo_rival")

        self.assertEqual(eventos_vista(game, None, "poner_en_oro_pagado_bloqueado"), [])
        self.assertEqual(eventos_vista(game, 0, "poner_en_oro_pagado_bloqueado"), [])
        vista_tenedor = eventos_vista(game, 1, "poner_en_oro_pagado_bloqueado")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)
        self.assertEqual(vista_tenedor[0]["nombre"], game.state.nombre_de(carta))

    def test_39_bloqueos_en_zonas_publicas_conservan_identidad_visible(self):
        for zona, desde in ((Zone.CEMENTERIO, "cementerio_rival"),
                            (Zone.RESERVA_ORO, "reserva_oro_rival")):
            with self.subTest(zona=zona):
                game = nueva()
                tipo = CardType.ORO if zona is Zone.RESERVA_ORO else CardType.TOTEM
                carta = poner(game, definicion(tipo=tipo), 1, zona)
                carta.jugandose = True

                resultado = poner_en_oro_pagado(
                    game, 0, carta=carta.uid, desde=desde,
                )

                self.assertEqual(resultado["estado"], "bloqueada")
                for vista in (None, 0, 1):
                    filas = eventos_vista(game, vista,
                                          "poner_en_oro_pagado_bloqueado")
                    self.assertEqual(len(filas), 1)
                    self.assertEqual((filas[0]["carta"], filas[0]["nombre"]),
                                     (carta.uid, game.state.nombre_de(carta)))

    def test_40_referencia_falsa_misma_uid_rechazada_en_origen_historico(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        referencia = CardInst(
            uid=fisica.uid, def_id=fisica.def_id, owner=fisica.owner,
            controller=fisica.controller, zona=fisica.zona,
            texto_flags=fisica.texto_flags,
        )
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(game, 0, carta=referencia)

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_41_referencia_falsa_misma_uid_alias_historico_explicito(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        referencia = CardInst(
            uid=fisica.uid, def_id=fisica.def_id, owner=fisica.owner,
            controller=fisica.controller, zona=fisica.zona,
            texto_flags=fisica.texto_flags,
        )
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, carta=referencia, desde="mano_o_cementerio",
            )

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_42_referencia_falsa_misma_uid_origen_generico_sigue_rechazando(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        referencia = CardInst(
            uid=fisica.uid, def_id=fisica.def_id, owner=fisica.owner,
            controller=fisica.controller, zona=fisica.zona,
            texto_flags=fisica.texto_flags,
        )
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(
                game, 0, carta=referencia, desde="mano",
            )

        self.assertEqual(snapshot(game), antes)

    def test_43_referencia_falsa_aborta_programa_antes_de_generar_oro(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        referencia = CardInst(
            uid=fisica.uid, def_id=fisica.def_id, owner=fisica.owner,
            controller=fisica.controller, zona=fisica.zona,
            texto_flags=fisica.texto_flags,
        )
        antes = snapshot(game)

        resultado = aplicar_programa(game, [
            {"v": "poner_en_oro_pagado", "params": {"carta": referencia}},
            {"v": "generar_oro", "params": {"n": 1}},
        ], 0)

        self.assertTrue(resultado["errores"])
        self.assertTrue(resultado.get("abortar"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(snapshot(game), antes)
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_44_uid_duplicada_en_dos_colecciones_es_rechazo_tecnico(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        duplicada = CardInst(
            uid=fisica.uid, def_id=fisica.def_id, owner=0,
            controller=None, zona=Zone.CEMENTERIO,
            texto_flags=fisica.texto_flags,
        )
        game.state.jugadores[0].cementerio.append(duplicada)
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(game, 0, carta=fisica)

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_45_zona_declarada_incoherente_con_coleccion_es_rechazo_tecnico(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)
        fisica.zona = Zone.CEMENTERIO
        antes = snapshot(game)

        with self.assertRaises(ErrorDeEfecto):
            poner_en_oro_pagado(game, 0, carta=fisica)

        self.assertEqual(snapshot(game), antes)
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_46_referencia_correcta_en_origen_autorizado_sigue_moviendo(self):
        game = nueva()
        fisica = poner(game, definicion(tipo=CardType.ORO), 0, Zone.MANO)

        resultado = poner_en_oro_pagado(game, 0, carta=fisica)

        self.assertTrue(resultado["puesta"])
        self.assertIs(fisica.zona, Zone.ORO_PAGADO)
        self.assertEqual((fisica.owner, fisica.controller), (0, 0))
        self.assertEqual(eventos(game, "juramento_fuera_de_zona"), [])

    def test_47_referencia_correcta_castillo_histórico_es_sin_efecto(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 1, Zone.CASTILLO)
        antes_zona = snapshot(game)[0]

        resultado = poner_en_oro_pagado(game, 0, carta=carta)

        self.assertEqual(resultado["estado"], "origen_no_autorizado")
        self.assertEqual(snapshot(game)[0], antes_zona)
        self.assertEqual(len(eventos(game, "juramento_fuera_de_zona")), 1)
        self.assertEqual(eventos_vista(game, None, "juramento_fuera_de_zona"), [])
        self.assertEqual(eventos_vista(game, 0, "juramento_fuera_de_zona"), [])
        vista_tenedor = eventos_vista(game, 1, "juramento_fuera_de_zona")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)

    def test_48_mano_rival_histórica_sin_efecto_y_privacidad_conservada(self):
        game = nueva()
        carta = poner(game, definicion(numero="116"), 1, Zone.MANO)
        antes_zona = snapshot(game)[0]

        resultado = poner_en_oro_pagado(game, 0, carta=carta)

        self.assertEqual(resultado["estado"], "origen_no_autorizado")
        self.assertEqual(snapshot(game)[0], antes_zona)
        self.assertEqual(eventos_vista(game, None, "juramento_fuera_de_zona"), [])
        self.assertEqual(eventos_vista(game, 0, "juramento_fuera_de_zona"), [])
        vista_tenedor = eventos_vista(game, 1, "juramento_fuera_de_zona")
        self.assertEqual(len(vista_tenedor), 1)
        self.assertEqual(vista_tenedor[0]["carta"], carta.uid)



if __name__ == "__main__":
    unittest.main(verbosity=2)
