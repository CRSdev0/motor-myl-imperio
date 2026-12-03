"""Primera etapa de Generar Oro: lotes independientes y validación estricta."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.efectos import generar_oro
from myl.engine.game import GameError
from myl.engine.costes import (
    Coste, CosteNoPagable, _preparar_pago_subir,
    puede_pagar_accion, pagar_accion,
)
from myl.engine.oro_virtual import RestriccionOroVirtual
from myl.engine.timing import TP
from myl.engine.timing import TP


DB = CardDb.load()


def nueva(seed: int = 9137) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 7, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    return game


class TestGenerarOro(unittest.TestCase):
    def test_consulta_y_pago_comparten_contexto_de_coste_impreso(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        coste = Coste(oro=1, n=0)

        before = self.foto_generacion(game)
        self.assertTrue(puede_pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )[0])
        self.assertFalse(puede_pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=2,
        )[0])
        self.assertTrue(puede_pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )[0])
        self.assertEqual(self.foto_generacion(game), before)

        pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )
        self.assertEqual(jugador.oro_virtual, 0)

    def test_contexto_de_coste_impreso_aplica_maximo_y_combinacion_and(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipos": ["Aliados", "Armas"],
                "coste_impreso_min": 2, "coste_impreso_max": 4,
            },
        )
        coste = Coste(oro=1, n=0)

        for tipo, impreso, esperado in (
            ("Aliados", 2, True), ("Armas", 4, True),
            ("Aliados", 1, False), ("Armas", 5, False),
            ("Tótems", 3, False),
        ):
            with self.subTest(tipo=tipo, impreso=impreso):
                self.assertEqual(
                    puede_pagar_accion(
                        game, 0, coste, filtro_oro=tipo,
                        coste_impreso=impreso,
                    )[0],
                    esperado,
                )

    def test_contexto_impreso_se_propaga_a_candidatas_y_plan_de_subir_mixto(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        definicion = DB.by_type(CardType.ORO)[0]
        oro = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.RESERVA_ORO,
            texto_flags=definicion.texto_flags,
        )
        jugador.reserva_oro.append(oro)
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        coste = Coste(
            oro=1, accion="subir", n=1,
            seleccion=(oro.uid,),
        )

        plan = _preparar_pago_subir(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )
        before = self.foto_generacion(game)
        self.assertTrue(puede_pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )[0])
        self.assertEqual(self.foto_generacion(game), before)
        with self.assertRaisesRegex(CosteNoPagable, "plan validado"):
            pagar_accion(
                game, 0, coste, filtro_oro="Aliados", coste_impreso=2,
                _plan_subir=plan,
            )
        self.assertEqual(self.foto_generacion(game), before)
        pago = pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
            _plan_subir=plan,
        )
        self.assertEqual(pago.cartas, [oro.uid])
        self.assertIs(oro.zona, Zone.MANO)
        self.assertEqual(jugador.oro_virtual, 0)

    def test_creditos_de_tipos_equivalentes_en_orden_inverso_no_son_ambiguos(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipos": ["Aliados", "Armas"],
            },
        )
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipos": ["Armas", "Aliados"],
            },
        )
        game.state.generar_oro_virtual(
            0, 1, restriccion=RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Aliados", "Armas"),
            ),
        )
        game.state.generar_oro_virtual(
            0, 1, restriccion=RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Armas", "Aliados"),
            ),
        )
        ids_antes = [c.identificador for c in jugador.creditos_oro_virtual]

        self.assertTrue(game.puede_pagar(0, 1, "Aliados"))
        self.assertTrue(game._pagar_coste(
            0, 1, -1, "pagar crédito equivalente", filtro_oro="Aliados",
        ))

        self.assertEqual(jugador.oro_virtual, 3)
        self.assertEqual(
            [c.identificador for c in jugador.creditos_oro_virtual],
            ids_antes[1:],
        )

    def test_etiqueta_diccionario_y_modelo_tipado_son_restricciones_equivalentes(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
            },
        )
        game.state.generar_oro_virtual(
            0, 1, restriccion=RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Aliados",),
            ),
        )

        self.assertTrue(game._pagar_coste(
            0, 1, -1, "pagar restricción equivalente",
            filtro_oro="Aliados",
        ))
        self.assertEqual(jugador.oro_virtual, 2)

    def test_creditos_distintos_siguen_pidiendo_eleccion_en_pago_sincronico(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        coste = Coste(oro=1, n=0)
        before = self.foto_generacion(game)

        self.assertTrue(puede_pagar_accion(
            game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
        )[0])
        with self.assertRaisesRegex(CosteNoPagable, "elegir entre créditos"):
            pagar_accion(
                game, 0, coste, filtro_oro="Aliados", coste_impreso=3,
            )
        self.assertEqual(self.foto_generacion(game), before)

    def test_creditos_de_tipos_distintos_conservan_restricciones_independientes(self):
        game = nueva()
        jugador = game.state.jugadores[0]

        game.state.generar_oro_virtual(0, 2, filtro="Aliados")
        game.state.generar_oro_virtual(0, 3, filtro="Tótems")

        self.assertEqual(jugador.oro_virtual, 5)
        self.assertEqual(jugador.oro_virtual_disponible("Aliados"), 2)
        self.assertEqual(jugador.oro_virtual_disponible("Tótems"), 3)

        self.assertNotEqual(
            jugador.creditos_oro_virtual[0].identificador,
            jugador.creditos_oro_virtual[1].identificador,
        )
        self.assertIsNone(jugador.oro_virtual_filtro)

    def test_restricciones_son_independientes_del_orden_y_el_oro_libre(self):
        for orden in (("Aliados", "Tótems"), ("Tótems", "Aliados")):
            game = nueva()
            jugador = game.state.jugadores[0]
            game.state.generar_oro_virtual(0, 1, filtro="libre")
            for tipo in orden:
                game.state.generar_oro_virtual(0, 2, filtro=tipo)
            game.state.generar_oro_virtual(0, 3)

            self.assertEqual(jugador.oro_virtual, 8)
            self.assertEqual(jugador.oro_virtual_disponible(), 4)
            self.assertEqual(jugador.oro_virtual_disponible("Aliados"), 6)
            self.assertEqual(jugador.oro_virtual_disponible("Tótems"), 6)

    def test_adaptador_historico_acepta_categorias_de_juego_registradas(self):
        for tipo in ("Aliados", "Armas", "Tótems", "Talismanes", "Oros"):
            with self.subTest(tipo=tipo):
                game = nueva()
                game.state.generar_oro_virtual(0, 1, filtro=tipo)
                jugador = game.state.jugadores[0]
                self.assertEqual(jugador.oro_virtual_disponible(tipo), 1)
                self.assertEqual(jugador.oro_virtual_disponible(), 0)

    def test_restriccion_compuesta_usa_tipo_y_coste_impreso_con_and(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        game.state.generar_oro_virtual(
            0, 2,
            restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3, "coste_impreso_max": 4,
            },
        )

        self.assertEqual(
            jugador.oro_virtual_disponible("Aliados", coste_impreso=2), 0,
        )
        self.assertEqual(
            jugador.oro_virtual_disponible("Aliados", coste_impreso=3), 2,
        )
        self.assertEqual(
            jugador.oro_virtual_disponible("Aliados", coste_impreso=4), 2,
        )
        self.assertEqual(
            jugador.oro_virtual_disponible("Aliados", coste_impreso=5), 0,
        )
        self.assertEqual(
            jugador.oro_virtual_disponible("Tótems", coste_impreso=3), 0,
        )
        self.assertEqual(jugador.oro_virtual_disponible(), 0)

    def test_oro_restringido_a_jugar_no_paga_una_habilidad_de_ese_tipo(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        antes = tuple(game.state.log.events)

        self.assertFalse(game.puede_pagar(0, 1))
        self.assertFalse(game._pagar_coste(0, 1, -1, "habilidad de Aliado"))
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(tuple(game.state.log.events), antes)

    def test_pago_parcial_de_lotes_distintos_pide_seleccion_sin_mutar(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        estado_creditos = tuple(
            (c.identificador, c.cantidad, c.restriccion, c.duracion,
             c.turno_generacion) for c in jugador.creditos_oro_virtual
        )
        eventos = tuple(game.state.log.events)
        rng = game.rng.getstate()
        rng_estado = game.state.rng.getstate()

        self.assertTrue(game.puede_pagar(0, 1, "Aliados", coste_impreso=3))
        ok, motivo = game.estado_pago_oro(
            0, 1, "Aliados", coste_impreso=3,
        )
        self.assertTrue(ok)
        self.assertIn("elegir entre créditos", motivo)
        with self.assertRaisesRegex(GameError, "elegir entre créditos"):
            game._pagar_coste(
                0, 1, -1, "jugar Aliado", filtro_oro="Aliados",
                coste_impreso=3,
            )

        self.assertEqual(
            tuple((c.identificador, c.cantidad, c.restriccion, c.duracion,
                   c.turno_generacion) for c in jugador.creditos_oro_virtual),
            estado_creditos,
        )
        self.assertEqual(tuple(game.state.log.events), eventos)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(game.state.rng.getstate(), rng_estado)

    def test_pago_de_lotes_compatibles_no_ambiguo_y_prioriza_virtual(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        # Aísla qué Oro físico se cobra: la partida puede traer Oros reales
        # en Reserva además del Oro artificial de prueba.
        jugador.reserva_oro.clear()
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        oro_fisico = game.state.oro_de_prueba(0)

        ok, motivo = game.estado_pago_oro(0, 2, "Aliados")
        self.assertTrue(ok, motivo)
        self.assertTrue(game._pagar_coste(
            0, 2, -1, "pago histórico", filtro_oro="Aliados",
        ))
        self.assertEqual(jugador.oro_virtual, 0)
        self.assertIs(oro_fisico.zona, Zone.ORO_PAGADO)

    def test_jugada_real_usa_coste_impreso_aunque_el_coste_efectivo_se_reduzca(self):
        game, carta, definicion = self.jugada_fixture()
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        self.assertEqual(definicion.coste_oro, 3)
        self.assertEqual(game.coste_efectivo(carta, jugador=0), 1)
        self.assertIn(Action.jugar(carta.uid), game.acciones_legales())

        game.aplicar(Action.jugar(carta.uid))

        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

    def test_pago_ambiguo_jugada_real_espera_eleccion_antes_de_declarar_o_cobrar(self):
        game, carta, _definicion = self.jugada_fixture()
        game.state.generar_oro_virtual(0, 1, filtro="Aliados")
        game.state.generar_oro_virtual(
            0, 1, restriccion={
                "accion": "jugar_carta", "tipo": "Aliados",
                "coste_impreso_min": 3,
            },
        )
        self.assertIn(Action.jugar(carta.uid), game.acciones_legales())
        antes = self.foto_generacion(game)
        rng_antes = game.rng.getstate()

        game.aplicar(Action.jugar(carta.uid))

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.elecciones[0].opciones), 2)
        self.assertIs(carta.zona, Zone.MANO)
        self.assertFalse(carta.jugandose)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.rng.getstate(), rng_antes)
        despues_pendiente = self.foto_generacion(game)
        self.assertEqual(despues_pendiente[0], antes[0])
        self.assertEqual(despues_pendiente[2:], antes[2:])

        game.aplicar(game.acciones_legales()[0])
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertFalse(game.elecciones)

    def test_activacion_no_compromete_uso_si_el_oro_requiere_eleccion_pendiente(self):
        game = nueva()
        game.state.turno_de = 0
        game.state.activo = 0
        game.state.inactivo = 1
        game.state.tp = TP.VIGILIA_LIBRE
        definicion = [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")][0]
        fuente = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.LINEA_DEFENSA,
            texto_flags=definicion.texto_flags,
        )
        carta_a_subir = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=0, zona=Zone.LINEA_ATAQUE,
            texto_flags=definicion.texto_flags,
        )
        jugador = game.state.jugadores[0]
        jugador.linea_defensa.append(fuente)
        jugador.linea_ataque.append(carta_a_subir)
        game.habilidades[fuente.def_id] = {
            "activadas": [{
                "clave": "fixture:oro_ambiguo",
                "una_vez_por_turno": True,
                "coste": {
                    "tipo": "accion", "accion": "subir", "n": 1, "oro": 1,
                },
                "programa": [],
            }],
        }
        game.state.generar_oro_virtual(0, 1)
        game.state.generar_oro_virtual(0, 1)
        # Simula créditos conservados con ventanas de expiración distintas:
        # el modelo no debe escogerlos por orden antes de que exista selector.
        jugador.creditos_oro_virtual[1].turno_generacion -= 1
        before = self.foto_generacion(game)

        puede, motivo = game.puede_activar_habilidad(
            fuente, "fixture:oro_ambiguo",
        )
        self.assertTrue(puede)
        self.assertEqual(motivo, "")
        self.assertEqual(self.foto_generacion(game), before)
        game.aplicar(Action.habilidad(
            fuente.uid, seleccion=(carta_a_subir.uid,),
        ))

        self.assertNotIn("fixture:oro_ambiguo", fuente.habilidades_usadas)
        self.assertIs(carta_a_subir.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(jugador.oro_virtual, 2)
        self.assertFalse(game.state.log.of_type("coste_pagado"))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.elecciones[0].opciones), 2)

        game.aplicar(game.acciones_legales()[0])
        self.assertIn("fixture:oro_ambiguo", fuente.habilidades_usadas)
        self.assertIs(carta_a_subir.zona, Zone.MANO)
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertFalse(game.elecciones)
        after = self.foto_generacion(game)
        self.assertEqual(len(after[0]), 1)
        self.assertNotEqual(after[2], before[2])
        self.assertEqual(after[3:], before[3:])

    def test_etiquetas_y_diccionarios_desconocidos_se_rechazan_completos(self):
        restricciones = (
            "Aliados (quizás)",
            {"accion": "jugar_carta", "tipo": "Aliados", "extra": True},
            {"accion": "jugar_carta", "tipo": "Aliados",
             "coste_impreso_min": 4, "coste_impreso_max": 2},
            {"accion": "pagar_habilidad", "tipo": "Aliados"},
            {"accion": "jugar_carta", "tipo": "Aliados",
             "coste_impreso_min": True},
            {"accion": "jugar_carta", "tipo": "Aliados",
             "coste_impreso_max": 2.0},
            {"accion": "jugar_carta", "tipos": ["Aliados", "Armas"],
             "tipo": "Tótems"},
            {"accion": "jugar_carta"},
        )
        for restriccion in restricciones:
            with self.subTest(restriccion=restriccion):
                game = nueva()
                jugador = game.state.jugadores[0]
                antes = self.foto_generacion(game)
                with self.assertRaises((TypeError, ValueError)):
                    generar_oro(game, 0, 1, filtro=restriccion)
                self.assertEqual(self.foto_generacion(game), antes)

    def test_modelo_tipado_no_permite_omitir_validacion_de_restriccion(self):
        with self.assertRaises(ValueError):
            RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Tipo inventado",),
            )
        with self.assertRaises(ValueError):
            RestriccionOroVirtual(
                accion="jugar_carta", tipos=("Aliados",),
                coste_impreso_min=True,
            )

    def test_duracion_no_soportada_se_rechaza_antes_de_mutar(self):
        game = nueva()
        antes = self.foto_generacion(game)
        for duracion in (
            None, "hasta_comienzo_proximo_turno", "otra_duracion",
        ):
            with self.subTest(duracion=duracion):
                with self.assertRaises(ValueError):
                    generar_oro(game, 0, 1, duracion=duracion)
                self.assertEqual(self.foto_generacion(game), antes)

    def test_jugador_y_cantidades_invalidos_no_consultan_prohibicion(self):
        game = nueva()
        antes = self.foto_generacion(game)

        def prohibicion_no_debe_consultarse(_jugador):
            raise AssertionError("la prohibición se consultó antes de validar")

        game.prohibe_generar_oro = prohibicion_no_debe_consultarse
        for jugador, cantidad in (
            (True, 1), (-1, 1), (2, 1), (1.0, 1),
            (0, -1), (0, True), (0, 1.5), (0, "1"),
        ):
            with self.subTest(jugador=jugador, cantidad=cantidad):
                with self.assertRaises((TypeError, ValueError)):
                    generar_oro(game, jugador, n=cantidad)
                self.assertEqual(self.foto_generacion(game), antes)

    def test_n_cero_es_no_op_bajo_prohibicion_y_valida_declaraciones(self):
        game = nueva()
        antes = self.foto_generacion(game)

        def prohibicion_no_debe_consultarse(_jugador):
            raise AssertionError("n=0 consultó la prohibición de generar Oro")

        game.prohibe_generar_oro = prohibicion_no_debe_consultarse
        self.assertEqual(generar_oro(game, 0, n=0), 0)
        self.assertEqual(self.foto_generacion(game), antes)
        with self.assertRaises(ValueError):
            generar_oro(game, 0, n=0, filtro="tipo desconocido")
        with self.assertRaises(ValueError):
            generar_oro(game, 0, n=0, duracion="desconocida")
        self.assertEqual(self.foto_generacion(game), antes)

    def test_bloqueo_positivo_valido_no_agrega_credito(self):
        game = nueva()
        game.prohibe_generar_oro = lambda _jugador: (True, "bloqueo de prueba")
        antes = self.foto_generacion(game)

        self.assertEqual(generar_oro(game, 0, 2, filtro="Armas"), 0)

        despues = self.foto_generacion(game)
        self.assertEqual(despues[0], antes[0])
        self.assertEqual(despues[2:], antes[2:])
        self.assertEqual(len(despues[1]), len(antes[1]) + 1)
        self.assertEqual(despues[1][-1][0], "generar_oro_prohibido")

    def test_generar_no_crea_cartas_y_expiran_solo_creditos_del_turno(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        cantidad_fisica = sum(
            len(p.zona(z)) for p in game.state.jugadores for z in Zone
        )
        game.state.generar_oro_virtual(0, 2)
        game.state.generar_oro_virtual(0, 1, filtro="Armas")
        ids = [c.identificador for c in jugador.creditos_oro_virtual]

        cantidad_fisica_despues = sum(
            len(p.zona(z)) for p in game.state.jugadores for z in Zone
        )
        self.assertEqual(cantidad_fisica_despues, cantidad_fisica)
        self.assertEqual(len(set(ids)), 2)
        game.state.limpiar_oro_virtual()
        self.assertEqual(jugador.oro_virtual, 0)
        expiracion, = [
            e for e in game.state.log.events if e.tipo == "oro_virtual_expira"
        ]
        self.assertEqual(expiracion.datos["perdidos"], 3)
        self.assertEqual(
            [lote["credito_id"] for lote in expiracion.datos["creditos"]], ids,
        )

    @staticmethod
    def jugada_fixture(seed: int = 9173):
        game = nueva(seed)
        game.state.turno_de = 0
        game.state.activo = 0
        game.state.inactivo = 1
        game.state.tp = TP.VIGILIA_LIBRE
        jugador = game.state.jugadores[0]
        jugador.reserva_oro.clear()
        definicion = next(
            d for d in [x for x in DB.by_type(CardType.ALIADO) if x.numero.lstrip("0") not in ("1", "15", "28")] if d.coste_oro == 3
        )
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id, owner=0,
            controller=None, zona=Zone.MANO,
            texto_flags=definicion.texto_flags,
        )
        carta.coste_mod = -2
        jugador.mano.append(carta)
        return game, carta, definicion

    def test_cantidad_booleana_se_rechaza_sin_mutar(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        for cantidad in (-1, True, 1.5, "1"):
            with self.subTest(cantidad=cantidad):
                antes = (jugador.oro_virtual, tuple(game.state.log.events),
                         game.rng.getstate(), game.state.rng.getstate())
                with self.assertRaises((TypeError, ValueError)):
                    game.state.generar_oro_virtual(0, cantidad)
                despues = (jugador.oro_virtual, tuple(game.state.log.events),
                           game.rng.getstate(), game.state.rng.getstate())
                self.assertEqual(despues, antes)

    def test_etiqueta_desconocida_se_rechaza_en_lugar_de_oro_libre(self):
        game = nueva()
        jugador = game.state.jugadores[0]
        antes = (jugador.oro_virtual, tuple(game.state.log.events))

        with self.assertRaises((TypeError, ValueError)):
            game.state.generar_oro_virtual(0, 1, filtro="Aliados (quizás)")

        self.assertEqual((jugador.oro_virtual, tuple(game.state.log.events)), antes)

    def test_n_cero_no_consulta_prohibicion_ni_registra_eventos(self):
        game = nueva()
        antes = (game.state.jugadores[0].oro_virtual,
                 tuple(game.state.log.events), game.rng.getstate(),
                 game.state.rng.getstate())

        def prohibicion_no_debe_consultarse(_jugador):
            raise AssertionError("n=0 consultó la prohibición de generar Oro")

        game.prohibe_generar_oro = prohibicion_no_debe_consultarse
        self.assertEqual(generar_oro(game, 0, n=0), 0)
        despues = (game.state.jugadores[0].oro_virtual,
                   tuple(game.state.log.events), game.rng.getstate(),
                   game.state.rng.getstate())
        self.assertEqual(despues, antes)

    @staticmethod
    def foto_generacion(game: Game):
        st = game.state
        lotes = tuple(
            (c.identificador, c.cantidad, c.restriccion, c.duracion,
             c.turno_generacion, c.jugador_generacion)
            for p in st.jugadores for c in p.creditos_oro_virtual
        )
        cartas = tuple(
            (p.indice, z.value, tuple(c.uid for c in p.zona(z)))
            for p in st.jugadores for z in Zone
        )
        eventos = tuple((e.tipo, e.jugador, dict(e.datos)) for e in st.log.events)
        return (lotes, eventos, cartas, game.rng.getstate(), st.rng.getstate())


if __name__ == "__main__":
    unittest.main()
