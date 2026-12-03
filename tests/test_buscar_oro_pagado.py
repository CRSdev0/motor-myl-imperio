"""Auditoría del destino Oro Pagado de Buscar (fixtures genéricos)."""
from __future__ import annotations

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import definicion_libre  # noqa: E402

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.log import EventLog  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from myl.engine.trazabilidad import agregar_simulaciones  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, ErrorDeEfecto, aplicar_programa, buscar_castillo,
)
from myl.engine import filtros as F  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 33101) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 11, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
        player.ha_perdido = False
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    return game


def definicion(*, tipo: CardType | None = None, numero: str | None = None):
    if numero is not None:
        return next(d for d in DB.all()
                    if d.numero.lstrip("0") == numero.lstrip("0"))
    # El fixture no debe arrastrar una carta conectada con ETB: usa la
    # seleccion por niveles de `definicion_libre` (inocua -> sin programa ->
    # cualquiera), que ya excluye las cartas con programa mientras existan.
    from plantilla_cartas import definicion_libre

    if tipo is not None:
        return definicion_libre(None, tipo)
    # Miguel (#001/#015/#028) tiene programa desde ECL-026 P3: no es fixture.
    return next(d for d in DB.all()
                if d.numero.lstrip("0") not in ("1", "15", "28"))


def definicion_sin_programa(game: Game, tipo: CardType):
    return definicion_libre(game, tipo)


def poner(game: Game, d, owner: int, zona: Zone) -> CardInst:
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=owner if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[owner].zona(zona).append(inst)
    return inst


def eventos(game: Game, tipo: str):
    return game.state.log.of_type(tipo)


def agregar_prohibicion_entrada(
    game: Game, *, controlador: int, prohibido: int,
    clave: str = "fixture:no_poner_en_juego_por_efectos",
) -> CardInst:
    fuente = poner(game, definicion(tipo=CardType.ALIADO), controlador,
                   Zone.LINEA_DEFENSA)
    declaracion = _Declaracion(
        clave=clave,
        texto="No puedes poner cartas en juego por efectos.",
        objetivo="poner_en_juego_por_efectos",
        prohibe="poner_en_juego_por_efectos",
    )
    declaracion.alcance = "oponente"
    game.restricciones_declaradas[fuente.def_id] = [declaracion]
    assert prohibido != controlador
    return fuente


def agregar_etb_fixture(game: Game, inst: CardInst, pasos: list[dict]) -> None:
    """Declara un ETB sintético en runtime; no toca el catálogo."""
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture de auditoría",
        "programa": [{
            "evento": "etb", "clave": "fixture:etb_buscar_oro_pagado",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False,
        "completo_carta": False,
    }


class BuscarOroPagado(unittest.TestCase):
    def test_castillo_propio_pone_en_oro_pagado_por_programa(self):
        game = nueva()
        oro = poner(game, definicion_sin_programa(game, CardType.ORO),
                    0, Zone.CASTILLO)
        poner(game, definicion(tipo=CardType.TALISMAN), 0, Zone.CASTILLO)

        resultado = aplicar_programa(game, [{
            "v": "buscar",
            "params": {
                "n": 1, "origen": "castillo_propio",
                "destino": "oro_pagado", "seleccion": [oro.uid],
            },
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(oro.controller, 0)
        self.assertEqual(len(eventos(game, "etb_dispara")), 0)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertFalse(any(
            e.datos.get("criterio") == "CP-020"
            for e in eventos(game, "criterio_provisional_aplicado")
        ))

    def test_cementerio_y_destierro_aceptan_carta_no_oro(self):
        for zona, origen in (
            (Zone.CEMENTERIO, "cementerio_propio"),
            (Zone.DESTIERRO, "destierro_propio"),
        ):
            with self.subTest(origen=origen):
                game = nueva(33110 + len(origen))
                carta = poner(game, definicion(tipo=CardType.ALIADO), 0, zona)

                resultado = buscar_castillo(
                    game, 0, 1, destino="oro_pagado", origen=origen,
                    seleccion=(carta.uid,),
                )

                self.assertEqual(resultado["movidas"], [carta.uid])
                self.assertIs(carta.zona, Zone.ORO_PAGADO)
                self.assertIs(carta.controller, 0)
                self.assertEqual(len(eventos(game, "etb_dispara")), 0)

    def test_castillo_rival_va_al_controlador_por_defecto_sin_cambiar_dueno(self):
        game = nueva()
        encontrada = poner(game, definicion(tipo=CardType.TALISMAN), 1,
                           Zone.CASTILLO)

        resultado = buscar_castillo(
            game, 0, 1, origen="castillo_rival", destino="oro_pagado",
            seleccion=(encontrada.uid,),
        )

        self.assertEqual(resultado["movidas"], [encontrada.uid])
        self.assertIs(encontrada.zona, Zone.ORO_PAGADO)
        self.assertEqual(encontrada.owner, 1)
        self.assertEqual(encontrada.controller, 0)
        self.assertIn(encontrada, game.state.jugadores[0].oro_pagado)
        self.assertNotIn(encontrada, game.state.jugadores[1].oro_pagado)

    def test_destinatario_rival_es_explicito_y_no_inferido_del_origen(self):
        game = nueva()
        encontrada = poner(game, definicion(tipo=CardType.ORO), 1,
                           Zone.CEMENTERIO)

        buscar_castillo(
            game, 0, 1, origen="cementerio_rival", destino="oro_pagado",
            destinatario="rival", seleccion=(encontrada.uid,),
        )

        self.assertEqual(encontrada.owner, 1)
        self.assertEqual(encontrada.controller, 1)
        self.assertIn(encontrada, game.state.jugadores[1].oro_pagado)

    def test_cero_y_configuracion_invalida_no_inspeccionan_ni_mueven(self):
        game = nueva()
        carta = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        antes = (tuple(c.uid for c in game.state.jugadores[0].castillo),
                 len(game.state.log), repr(game.rng.getstate()),
                 len(game.elecciones))

        resultado = buscar_castillo(
            game, 0, 0, destino="oro_pagado", origen="castillo_propio",
        )

        self.assertEqual(resultado["estado"], "no_iniciada")
        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(game, 0, -1, destino="oro_pagado")
        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(game, 0, 1, destino="destino_invalido")
        with self.assertRaises(ErrorDeEfecto):
            buscar_castillo(
                game, 0, 1, destino="oro_pagado", destinatario="desconocido",
            )
        self.assertEqual(
            (tuple(c.uid for c in game.state.jugadores[0].castillo),
             len(game.state.log), repr(game.rng.getstate()),
             len(game.elecciones)), antes,
        )
        self.assertIs(carta.zona, Zone.CASTILLO)

    def test_hasta_cero_cierra_sin_entradas_y_sin_recursion_de_lote(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CEMENTERIO)

        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio",
            destino="oro_pagado", hasta=True, seleccion=(),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertEqual(resultado["estado"], "realizada_sin_movimientos")
        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "criterio_provisional_aplicado"), [])

    def test_eleccion_interactiva_revalida_prohibicion_de_entrada(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ALIADO), 0,
                          Zone.CASTILLO)
        otra = poner(game, definicion(tipo=CardType.TOTEM), 0,
                     Zone.CASTILLO)
        resultado = buscar_castillo(
            game, 0, 1, origen="castillo_propio", destino="oro_pagado",
        )
        self.assertEqual(resultado["estado"], "pendiente_de_seleccion")
        agregar_prohibicion_entrada(game, controlador=1, prohibido=0)

        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(candidata.zona, Zone.CASTILLO)
        self.assertIs(otra.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "busqueda_bloqueada")), 1)
        self.assertNotIn("carta", eventos(game, "busqueda_bloqueada")[-1].datos)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "etb_dispara")), 0)
        self.assertFalse(any(
            e.datos.get("criterio") == "CP-020"
            for e in eventos(game, "criterio_provisional_aplicado")
        ))

    def test_lote_bloqueado_previo_no_emite_cp020(self):
        game = nueva()
        oro_a_def = definicion_sin_programa(game, CardType.ORO)
        oro_b_def = definicion_libre(
            game, CardType.ORO, excluir=[oro_a_def.id])
        oro_a = poner(game, oro_a_def, 0, Zone.CASTILLO)
        oro_b = poner(game, oro_b_def, 0, Zone.CASTILLO)
        agregar_prohibicion_entrada(game, controlador=1, prohibido=0)

        resultado = buscar_castillo(
            game, 0, 2, origen="castillo_propio",
            destino="oro_pagado", seleccion=(oro_a.uid, oro_b.uid),
        )

        self.assertEqual(resultado["movidas"], [])
        self.assertIs(oro_a.zona, Zone.CASTILLO)
        self.assertIs(oro_b.zona, Zone.CASTILLO)
        self.assertFalse(any(
            e.datos.get("criterio") == "CP-020"
            for e in eventos(game, "criterio_provisional_aplicado")
        ))

    def test_entrada_bloqueada_no_habilita_luego(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ALIADO), 0,
                          Zone.CEMENTERIO)
        agregar_prohibicion_entrada(game, controlador=1, prohibido=0)

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"],
            "verbos_2": ["robar"],
            "n": 1,
            "origen": "cementerio_propio",
            "destino": "oro_pagado",
            "seleccion": [candidata.uid],
        }], 0)

        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(resultado["errores"], {})

    def test_ultima_carta_castillo_derrota_sin_etb_barajado_ni_pasos_exteriores(self):
        game = nueva()
        ultima = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        agregar_etb_fixture(game, ultima, [{
            "v": "robar", "params": {"n": 1},
        }])

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio",
                "destino": "oro_pagado", "seleccion": [ultima.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(ultima.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "fin")), 1)
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertEqual(len(game.state.jugadores[0].mano), 0)
        self.assertEqual(resultado["errores"], {})

    def test_etb_de_oro_pagado_abre_eleccion_tras_cerrar_buscar_y_exterior(self):
        """CP-038 extendido a Buscar (decisión del usuario 2026-10-06)."""
        game = nueva()
        encontrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                           Zone.CASTILLO)
        segunda_busqueda = poner(game, definicion(tipo=CardType.TOTEM), 0,
                                 Zone.CASTILLO)
        conservar = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CASTILLO)
        resto = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        elegible_etb = poner(game, definicion(tipo=CardType.TOTEM), 0,
                             Zone.CEMENTERIO)
        agregar_etb_fixture(game, encontrada, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            },
        }])

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "castillo_propio",
                "destino": "oro_pagado",
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(game.elecciones), 1)

        game.aplicar(Action.elegir_cartas((encontrada.uid, segunda_busqueda.uid)))

        self.assertIs(encontrada.zona, Zone.ORO_PAGADO)
        # CP-020: la búsqueda movió el lote antes de capturar el ETB de A.
        self.assertIs(segunda_busqueda.zona, Zone.ORO_PAGADO)
        # Buscar ya cerró (barajado incluido) y su programa exterior ya robó
        # cuando se abre la elección del ETB.
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(elegible_etb.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(
            {c.uid for c in game.state.jugadores[0].mano}
            | {c.uid for c in game.state.jugadores[0].castillo},
            {conservar.uid, resto.uid},
        )

        game.aplicar(Action.elegir_cartas((elegible_etb.uid,)))

        self.assertIs(elegible_etb.zona, Zone.MANO)
        self.assertIs(segunda_busqueda.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 2)  # + ETB
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.elecciones), 0)

    def test_lote_buscar_oro_pagado_mueve_todo_y_cierra_antes_del_primer_etb(self):
        """CP-020/CP-038: al abrirse el ETB de A, B ya entró y Buscar ya cerró."""
        game = nueva()
        oro_a = definicion_sin_programa(game, CardType.ORO)
        oro_b = definicion_libre(
            game, CardType.ORO, excluir=[oro_a.id])
        a = poner(game, oro_a, 0, Zone.CASTILLO)
        b = poner(game, oro_b, 0, Zone.CASTILLO)
        poner(game, oro_b, 0, Zone.CASTILLO)
        poner(game, oro_b, 0, Zone.CASTILLO)
        elegible_etb = poner(game, definicion(tipo=CardType.TOTEM), 0,
                             Zone.CEMENTERIO)
        agregar_etb_fixture(game, a, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            },
        }])

        rng_antes = game.rng.getstate()
        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "castillo_propio",
                "destino": "oro_pagado", "seleccion": [a.uid, b.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.ORO_PAGADO)
        self.assertIs(elegible_etb.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertNotEqual(game.rng.getstate(), rng_antes)
        avisos_antes_reanudar = [
            e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-020"
        ]
        self.assertEqual(len(avisos_antes_reanudar), 1)
        self.assertEqual(avisos_antes_reanudar[0].destinatarios_privados, (0,))
        self.assertFalse(any(
            e.get("tipo") == "criterio_provisional_aplicado"
            for e in game.eventos_publicos()
        ))
        self.assertFalse(any(
            e.get("tipo") == "criterio_provisional_aplicado"
            for e in game.eventos_para(1)
        ))

        game.aplicar(Action.elegir_cartas((elegible_etb.uid,)))

        self.assertIs(elegible_etb.zona, Zone.MANO)
        self.assertIs(a.zona, Zone.ORO_PAGADO)
        self.assertIs(b.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.elecciones), 0)
        self.assertEqual(len([
            e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-020"
        ]), 1)

    def test_br10_derrota_cp020_por_jugador_y_orden(self):
        """Una derrota por vaciar Castillo no borra CP-020 ya aplicado."""
        marcador_etb = "_test_br10_etb_no_debe_ejecutarse"
        marcador_exterior = "_test_br10_exterior_no_debe_ejecutarse"
        etb_ejecutados = []
        exteriores = []

        def registrar_etb(game, jugador, **params):
            etb_ejecutados.append((jugador, params))
            return {}

        def registrar_exterior(game, jugador, **params):
            exteriores.append((jugador, params))
            return {}

        EFECTOS[marcador_etb] = registrar_etb
        EFECTOS[marcador_exterior] = registrar_exterior
        try:
            for actor in (0, 1):
                for orden_inverso in (False, True):
                    with self.subTest(actor=actor, orden_inverso=orden_inverso):
                        game = nueva(33320 + actor * 2 + orden_inverso)
                        game.state.activo = actor
                        game.state.turno_de = actor
                        game.state.inactivo = 1 - actor
                        game.state.tp = TP.VIGILIA_LIBRE
                        game.state.turno = max(2, game.state.turno)

                        oro_a_def = definicion_sin_programa(game, CardType.ORO)
                        oro_b_def = definicion_libre(
                            game, CardType.ORO, excluir=[oro_a_def.id])
                        oro_a = poner(game, oro_a_def, actor, Zone.CASTILLO)
                        oro_b = poner(game, oro_b_def, actor, Zone.CASTILLO)
                        agregar_etb_fixture(game, oro_a, [{
                            "v": marcador_etb,
                        }])

                        fuente = poner(
                            game, definicion_sin_programa(game, CardType.TOTEM),
                            actor, Zone.LINEA_APOYO,
                        )
                        seleccion = [oro_a.uid, oro_b.uid]
                        if orden_inverso:
                            seleccion.reverse()
                        game.habilidades[fuente.def_id] = {
                            "activadas": [{
                                "clave": "fixture:br10_buscar_lote",
                                "coste": {"tipo": "oro", "n": 0},
                                "programa": [
                                    {"v": "buscar", "params": {
                                        "n": 2,
                                        "origen": "castillo_propio",
                                        "destino": "oro_pagado",
                                        "seleccion": seleccion,
                                    }},
                                    {"v": marcador_exterior},
                                ],
                            }],
                        }

                        consultas_veto = []
                        comprobar_veto = (
                            game.prohibicion_poner_en_juego_por_efectos
                        )

                        def observar_veto(destinatario):
                            consultas_veto.append(game.state.ganador)
                            return comprobar_veto(destinatario)

                        with patch.object(
                            game, "prohibicion_poner_en_juego_por_efectos",
                            side_effect=observar_veto,
                        ), patch.object(
                            game, "_registrar_y_disparar_etb_lote",
                            wraps=game._registrar_y_disparar_etb_lote,
                        ) as despachar_etb:
                            game.aplicar(Action.habilidad(fuente.uid))

                        self.assertEqual(game.state.ganador, 1 - actor)
                        self.assertIs(oro_a.zona, Zone.ORO_PAGADO)
                        self.assertIs(oro_b.zona, Zone.ORO_PAGADO)
                        self.assertEqual(etb_ejecutados, [])
                        self.assertEqual(exteriores, [])
                        self.assertEqual(eventos(game, "etb_dispara"), [])
                        self.assertEqual(game.elecciones, [])
                        self.assertEqual(eventos(game, "barajar_castillo"), [])
                        self.assertEqual(len(eventos(game, "fin")), 1)
                        self.assertEqual(consultas_veto, [None])
                        despachar_etb.assert_not_called()

                        avisos = [
                            e for e in eventos(
                                game, "criterio_provisional_aplicado",
                            ) if e.datos.get("criterio") == "CP-020"
                        ]
                        # RED antes del arreglo: el lote mueve ambas cartas y
                        # termina la partida, pero la guarda del ganador omite
                        # este aviso.
                        self.assertEqual(len(avisos), 1)
                        aviso = avisos[0]
                        self.assertEqual(
                            aviso.datos.get("version_documental"), "2026-10-05",
                        )
                        self.assertEqual(
                            aviso.datos.get("escenario"),
                            "BUSCAR-ORO-PAGADO-LOTE-ANTES-DE-ETB",
                        )
                        self.assertEqual(aviso.destinatarios_privados, (actor,))

                        interno = aviso.auditoria_interna
                        self.assertEqual(interno.get("partida_id"), game.partida_id)
                        self.assertTrue(interno.get("referencia_evento"))
                        self.assertTrue(interno.get("referencia_resolucion"))
                        self.assertTrue(interno.get("referencia_accion"))
                        self.assertTrue(
                            interno.get("referencia_accion_iniciadora")
                        )
                        self.assertTrue(interno.get("referencia_accion_actual"))
                        self.assertEqual(interno.get("jugador_aplicacion"), actor)
                        self.assertEqual(
                            sum(e.datos.get("criterio") == "CP-021"
                                for e in eventos(
                                    game, "criterio_provisional_aplicado",
                                )),
                            0,
                        )

                        def avisos_de(vista):
                            return [
                                e for e in vista
                                if e.get("tipo") ==
                                "criterio_provisional_aplicado"
                                and e.get("criterio") == "CP-020"
                            ]

                        self.assertEqual(
                            len(avisos_de(game.eventos_para(actor))), 1,
                        )
                        self.assertEqual(
                            len(avisos_de(game.eventos_para(1 - actor))), 0,
                        )
                        self.assertEqual(
                            len(avisos_de(game.eventos_publicos())), 0,
                        )

                        recuperado = EventLog.desde_json(game.state.log.to_json())
                        avisos_json = [
                            e for e in recuperado.of_type(
                                "criterio_provisional_aplicado",
                            ) if e.datos.get("criterio") == "CP-020"
                        ]
                        self.assertEqual(len(avisos_json), 1)
                        self.assertEqual(
                            avisos_json[0].auditoria_interna[
                                "referencia_evento"
                            ],
                            interno["referencia_evento"],
                        )
                        self.assertEqual(
                            avisos_json[0].auditoria_interna[
                                "referencia_resolucion"
                            ],
                            interno["referencia_resolucion"],
                        )

                        resumen = game.exportar_trazabilidad_criterios()
                        self.assertEqual(resumen["resultado"], {
                            "finalizada": True,
                            "ganador": 1 - actor,
                            "perdedor": actor,
                        })
                        fila_criterio = next(
                            fila for fila in resumen["criterios"]
                            if (fila["criterio"], fila["version_documental"])
                            == ("CP-020", "2026-10-05")
                        )
                        self.assertEqual(fila_criterio["ocurrencias"], 1)
                        self.assertEqual(
                            fila_criterio["jugadores_aplicacion"], [actor],
                        )

                        agregado = agregar_simulaciones([resumen])
                        global_cp = next(
                            fila for fila in agregado["criterios_globales"]
                            if fila["criterio"] == "CP-020"
                        )
                        self.assertEqual(global_cp["partidas_con_presencia"], 1)
                        self.assertEqual(global_cp["ocurrencias_globales"], 1)
                        presencias = [
                            fila for fila in agregado[
                                "presencia_por_mazo_y_criterio"
                            ] if fila["criterio"] == "CP-020"
                        ]
                        self.assertEqual(len(presencias), 2)
                        self.assertEqual(
                            sorted((fila["victorias_con_presencia"],
                                    fila["derrotas_con_presencia"])
                                   for fila in presencias),
                            [(0, 1), (1, 0)],
                        )
                        aplicaciones = [
                            fila for fila in agregado[
                                "aplicacion_por_mazo_y_criterio"
                            ] if fila["criterio"] == "CP-020"
                        ]
                        self.assertEqual(len(aplicaciones), 1)
                        self.assertEqual(
                            aplicaciones[0]["partidas_con_aplicaciones"], 1,
                        )
                        self.assertEqual(
                            aplicaciones[0]["derrotas_del_aplicador"], 1,
                        )
        finally:
            EFECTOS.pop(marcador_etb, None)
            EFECTOS.pop(marcador_exterior, None)

    def test_luego_no_espera_al_etb_diferido_de_buscar_oro_pagado(self):
        game = nueva()
        encontrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                           Zone.CASTILLO)
        conservar = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CASTILLO)
        resto = poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        elegible_etb = poner(game, definicion(tipo=CardType.TOTEM), 0,
                             Zone.CEMENTERIO)
        agregar_etb_fixture(game, encontrada, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            },
        }])
        mano_antes = len(game.state.jugadores[0].mano)

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"],
            "verbos_2": ["robar"],
            "n": 1,
            "origen": "castillo_propio",
            "destino": "oro_pagado",
            "seleccion": [encontrada.uid],
        }], 0)

        # CP-038 extendido a Buscar (decisión del usuario 2026-10-06): el ETB
        # no forma parte de la resolución de Buscar; «Luego» ya puede robar y
        # el ETB abre su elección al cerrar el contenedor.
        self.assertEqual(resultado["hechos"][0]["luego"]["cumplimiento"],
                         "completa")
        self.assertIs(encontrada.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(eventos(game, "luego_primera_completa")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 1)
        self.assertIs(elegible_etb.zona, Zone.CEMENTERIO)

        game.aplicar(Action.elegir_cartas((elegible_etb.uid,)))

        self.assertIs(elegible_etb.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano_antes + 2)
        self.assertIn(resto, list(game.state.jugadores[0].castillo)
                      + list(game.state.jugadores[0].mano))

    def test_etb_diferido_que_derrota_tras_cierre_de_buscar_y_exterior(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CASTILLO)
        segunda = poner(game, definicion(tipo=CardType.TOTEM), 0,
                        Zone.CASTILLO)
        ultima_castillo = poner(game, definicion(tipo=CardType.ORO), 0,
                                Zone.CASTILLO)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        agregar_etb_fixture(game, entrada, [{
            "v": "botar", "params": {"n": 2, "de": "controlador"},
        }])

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "castillo_propio",
                "destino": "oro_pagado",
                "seleccion": [entrada.uid, segunda.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        # CP-038 extendido a Buscar: Buscar (barajado incluido) y el exterior
        # ya resolvieron; el ETB botar 2 vacía el Castillo y deriva en derrota.
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertIs(segunda.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(game.state.jugadores[0].castillo), 0)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "fin")), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(resultado["errores"], {})

    def test_etb_abortado_tras_el_cierre_no_revierte_buscar_ni_exterior(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CASTILLO)
        segunda = poner(game, definicion(tipo=CardType.TOTEM), 0,
                        Zone.CASTILLO)
        conservar = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CASTILLO)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)
        agregar_etb_fixture(game, entrada, [{
            "v": "mirar", "params": {
                "n": 1, "zona": "castillo", "de": "rival",
            },
        }])
        bloqueador = poner(game, definicion(tipo=CardType.ALIADO), 1,
                           Zone.LINEA_DEFENSA)
        veto = _Declaracion(
            clave="fixture:prohibe_mirar_castillo_rival",
            texto="No puedes mirar el Castillo del controlador.",
            objetivo="mano_castillo_del_controlador", prohibe="mirar",
        )
        veto.alcance = "oponente"
        game.restricciones_declaradas[bloqueador.def_id] = [veto]

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "castillo_propio",
                "destino": "oro_pagado",
                "seleccion": [entrada.uid, segunda.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertIs(segunda.zona, Zone.ORO_PAGADO)
        # El exterior ya robó; el ETB abortado llega después del cierre.
        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        self.assertEqual(resultado["errores"], {})

    def test_etb_con_eleccion_que_aborta_llega_con_buscar_ya_cerrado(self):
        game = nueva()
        entrada = poner(game, definicion(tipo=CardType.ALIADO), 0,
                        Zone.CASTILLO)
        segunda = poner(game, definicion(tipo=CardType.TOTEM), 0,
                        Zone.CASTILLO)
        candidata_etb = poner(game, definicion(tipo=CardType.ORO), 0,
                              Zone.CEMENTERIO)
        agregar_etb_fixture(game, entrada, [{
            "op": "luego",
            "verbos_1": ["buscar"],
            "verbos_2": ["mirar"],
            "n": 1,
            "origen": "cementerio_propio",
            "de": "rival",
            "zona": "castillo",
        }])
        bloqueador = poner(game, definicion(tipo=CardType.ALIADO), 1,
                           Zone.LINEA_DEFENSA)
        veto = _Declaracion(
            clave="fixture:prohibe_mirar_castillo_rival",
            texto="No puedes mirar el Castillo del controlador.",
            objetivo="mano_castillo_del_controlador", prohibe="mirar",
        )
        veto.alcance = "oponente"
        game.restricciones_declaradas[bloqueador.def_id] = [veto]
        for _ in range(2):
            poner(game, definicion(tipo=CardType.ORO), 0, Zone.CASTILLO)

        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 2, "origen": "castillo_propio",
                "destino": "oro_pagado",
                "seleccion": [entrada.uid, segunda.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(entrada.zona, Zone.ORO_PAGADO)
        self.assertIs(segunda.zona, Zone.ORO_PAGADO)
        # Buscar ya cerró y el exterior ya resolvió al abrirse la elección.
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)

        game.aplicar(Action.elegir_cartas((candidata_etb.uid,)))

        self.assertIs(segunda.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "robar")), 1)
        self.assertEqual(len(game.elecciones), 0)
        self.assertEqual(game.state.ganador, None)
        cierre = eventos(game, "buscar_resuelto")[0]
        self.assertEqual(cierre.datos.get("estado"),
                         "realizada_con_movimientos")

    def test_oro_pagado_notifica_una_entrada_por_cada_movimiento_real(self):
        game = nueva()
        cartas = [poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.CEMENTERIO) for _ in range(2)]
        llamada = []
        original = game._preparar_etb_lote

        def espiar(instancias, *args, **kwargs):
            llamada.append(tuple(inst.uid for inst in instancias))
            return original(instancias, *args, **kwargs)

        game._preparar_etb_lote = espiar
        buscar_castillo(
            game, 0, 2, origen="cementerio_propio", destino="oro_pagado",
            seleccion=[c.uid for c in cartas],
        )

        self.assertEqual(llamada, [tuple(c.uid for c in cartas)])

    def test_lote_y_continua_nueva_no_bloquea_a_su_companera_en_ningun_orden(self):
        for actor in (0, 1):
            for orden in ((0, 1), (1, 0)):
                with self.subTest(actor=actor, orden=orden):
                    game = nueva(33160 + actor * 10 + orden[0])
                    a = poner(game, definicion(tipo=CardType.ORO), actor,
                              Zone.CEMENTERIO)
                    b = poner(game, definicion(tipo=CardType.ORO), actor,
                              Zone.CEMENTERIO)
                    restriccion = _Declaracion(
                        clave="fixture:nueva_continua_prohibe_entrada",
                        texto="No puedes poner cartas en juego por efectos.",
                        objetivo="poner_en_juego_por_efectos",
                        prohibe="poner_en_juego_por_efectos",
                    )
                    restriccion.alcance = "controlador"
                    game.restricciones_declaradas[a.def_id] = [restriccion]
                    seleccion = (a, b) if orden == (0, 1) else (b, a)

                    resultado = buscar_castillo(
                        game, actor, 2, origen="cementerio_propio",
                        destino="oro_pagado",
                        seleccion=tuple(c.uid for c in seleccion),
                    )

                    self.assertEqual(
                        resultado["movidas"], [c.uid for c in seleccion],
                    )
                    self.assertIs(a.zona, Zone.ORO_PAGADO)
                    self.assertIs(b.zona, Zone.ORO_PAGADO)
                    self.assertEqual(
                        len(eventos(game, "busqueda_bloqueada")), 0,
                    )
                    criterios = eventos(
                        game, "criterio_provisional_aplicado",
                    )
                    self.assertEqual(
                        [e.datos.get("criterio") for e in criterios],
                        ["CP-020", "CP-021"],
                    )
                    self.assertTrue(all(
                        e.destinatarios_privados == (actor,)
                        for e in criterios
                    ))
                    self.assertEqual(len([
                        e for e in game.eventos_para(actor)
                        if e["tipo"] == "criterio_provisional_aplicado"
                    ]), 2)
                    self.assertFalse(any(
                        e["tipo"] == "criterio_provisional_aplicado"
                        for e in game.eventos_para(1 - actor)
                    ))
                    self.assertFalse(any(
                        e["tipo"] == "criterio_provisional_aplicado"
                        for e in game.eventos_publicos()
                    ))

    def test_busquedas_separadas_siguen_siendosecuenciales_frente_a_la_continua(self):
        game = nueva()
        primera = poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.CEMENTERIO)
        segunda = poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.CEMENTERIO)
        restriccion = _Declaracion(
            clave="fixture:nueva_continua_prohibe_entrada",
            texto="No puedes poner cartas en juego por efectos.",
            objetivo="poner_en_juego_por_efectos",
            prohibe="poner_en_juego_por_efectos",
        )
        restriccion.alcance = "controlador"
        game.restricciones_declaradas[primera.def_id] = [restriccion]

        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio",
                "destino": "oro_pagado", "seleccion": [primera.uid],
            }},
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio",
                "destino": "oro_pagado", "seleccion": [segunda.uid],
            }},
        ], 0)

        self.assertIs(primera.zona, Zone.ORO_PAGADO)
        self.assertIs(segunda.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "busqueda_bloqueada")), 1)
        # Sin CP-020/021 (secuencial); un CP-038 interno solo puede aparecer
        # si el ETB capturado de la primera tiene tareas.
        self.assertEqual(
            [e for e in eventos(game, "criterio_provisional_aplicado")
             if e.datos.get("criterio") in ("CP-020", "CP-021")], [],
        )

    def test_coste_adicional_se_paga_antes_del_movimiento_y_una_vez(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CEMENTERIO)
        segunda = poner(game, definicion(tipo=CardType.TOTEM), 0,
                        Zone.CEMENTERIO)
        reserva = poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.RESERVA_ORO)
        fuente = poner(game, definicion(tipo=CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        coste = _Declaracion(
            clave="fixture:buscar_oro_pagado_cuesta_oro",
            texto="Para Buscar paga un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio_propio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        coste.alcance = "ambos"
        game.continuas_declaradas[fuente.def_id] = [coste]

        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio",
            destino="oro_pagado", fuente=fuente,
        )

        self.assertEqual(resultado["estado"], "pendiente_de_pago")
        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertIs(reserva.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(game, "buscar_resuelto"), [])
        self.assertEqual(eventos(game, "mover"), [])
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_pagado")), 0)

        game.aplicar(Action.elegir_opcion("pagar"))

        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertIs(segunda.zona, Zone.CEMENTERIO)
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_pagado")), 1)

        game.aplicar(Action.elegir_cartas((candidata.uid,)))

        self.assertIs(candidata.zona, Zone.ORO_PAGADO)
        self.assertIs(reserva.zona, Zone.ORO_PAGADO)
        self.assertEqual(len(eventos(game, "buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        evento_pago = eventos(game, "buscar_coste_adicional_pagado")[0]
        movimiento_candidata = next(
            e for e in eventos(game, "mover")
            if e.datos.get("carta") == candidata.uid
        )
        self.assertLess(evento_pago.tick, movimiento_candidata.tick)

    def test_rechazar_coste_no_inspecciona_origen_ni_mueve(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CEMENTERIO)
        poner(game, definicion(tipo=CardType.ORO), 0, Zone.RESERVA_ORO)
        fuente = poner(game, definicion(tipo=CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        coste = _Declaracion(
            clave="fixture:buscar_cuesta",
            texto="Para Buscar paga un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio_propio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        coste.alcance = "ambos"
        game.continuas_declaradas[fuente.def_id] = [coste]

        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio",
            destino="oro_pagado", fuente=fuente,
        )
        self.assertEqual(resultado["estado"], "pendiente_de_pago")
        game.aplicar(Action.elegir_opcion("no_pagar"))

        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(game, "buscar_resuelto"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertEqual(len(game.elecciones), 0)

    def test_coste_impagable_no_inicia_busqueda(self):
        game = nueva()
        candidata = poner(game, definicion(tipo=CardType.ORO), 0,
                          Zone.CEMENTERIO)
        fuente = poner(game, definicion(tipo=CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        coste = _Declaracion(
            clave="fixture:buscar_impagable",
            texto="Para Buscar paga dos Oros.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio_propio"],
                "coste": {"tipo": "oro", "n": 2},
            }],
        )
        coste.alcance = "ambos"
        game.continuas_declaradas[fuente.def_id] = [coste]

        resultado = buscar_castillo(
            game, 0, 1, origen="cementerio_propio",
            destino="oro_pagado", fuente=fuente,
        )

        self.assertEqual(resultado["estado"], "no_realizada")
        self.assertIs(candidata.zona, Zone.CEMENTERIO)
        self.assertEqual(game.elecciones, [])
        self.assertEqual(eventos(game, "buscar_resuelto"), [])
        self.assertEqual(eventos(game, "mover"), [])
        self.assertEqual(eventos(game, "buscar_coste_adicional_pagado"), [])

    def test_n_cero_no_cobra_coste_adicional(self):
        game = nueva()
        fuente = poner(game, definicion(tipo=CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        coste = _Declaracion(
            clave="fixture:buscar_cuesta",
            texto="Para Buscar paga un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["castillo_propio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        coste.alcance = "ambos"
        game.continuas_declaradas[fuente.def_id] = [coste]
        antes = (len(game.state.log), repr(game.rng.getstate()),
                 tuple(c.uid for c in game.state.jugadores[0].oro_pagado))

        resultado = buscar_castillo(game, 0, 0, destino="oro_pagado")

        self.assertEqual(resultado["estado"], "no_iniciada")
        self.assertEqual((len(game.state.log), repr(game.rng.getstate()),
                          tuple(c.uid for c in game.state.jugadores[0].oro_pagado)),
                         antes)

    def test_origen_alternativo_cobra_solo_coste_de_origen_elegido(self):
        game = nueva()
        castillo = poner(game, definicion(tipo=CardType.ORO), 0,
                         Zone.CASTILLO)
        cementerio = poner(game, definicion(tipo=CardType.TOTEM), 0,
                           Zone.CEMENTERIO)
        reserva = poner(game, definicion(tipo=CardType.ORO), 0,
                        Zone.RESERVA_ORO)
        fuente = poner(game, definicion(tipo=CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        coste = _Declaracion(
            clave="fixture:costo_cementerio",
            texto="Buscar en Cementerio cuesta un Oro.",
            costes_adicionales=[{
                "accion": "buscar", "pagador": "controlador",
                "origenes": ["cementerio_propio"],
                "coste": {"tipo": "oro", "n": 1},
            }],
        )
        coste.alcance = "ambos"
        game.continuas_declaradas[fuente.def_id] = [coste]

        buscar_castillo(
            game, 0, 1, origenes=("castillo_propio", "cementerio_propio"),
            destino="oro_pagado",
        )
        game.aplicar(Action.elegir_opcion("castillo_propio"))
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas((castillo.uid,)))

        self.assertIs(castillo.zona, Zone.ORO_PAGADO)
        self.assertIs(cementerio.zona, Zone.CEMENTERIO)
        self.assertIs(reserva.zona, Zone.RESERVA_ORO)
        self.assertEqual(eventos(game, "buscar_coste_adicional_pagado"), [])


def _etb_abre_eleccion(game: Game, inst: CardInst, jugador: int) -> CardInst:
    """ETB sintético que abre una elección (Buscar en el Cementerio propio)."""
    agregar_etb_fixture(game, inst, [{
        "v": "buscar", "params": {
            "n": 1, "origen": "cementerio_propio", "destino": "mano",
        },
    }])
    return poner(game, definicion(tipo=CardType.TOTEM), jugador,
                 Zone.CEMENTERIO)


def _criterios(game: Game, criterio: str):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


class BuscarEtbTrasCierre(unittest.TestCase):
    """Extensión a Buscar de CP-038 (ETB tras cierre) y CP-039 (huecos).

    Decisión del usuario 2026-10-06: Buscar se alinea con Mostrar.
    """

    def test_etb_encuentra_castillo_barajado_y_buscar_cerrado_p0_p1(self):
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = nueva(33120 + jugador)
                a = poner(game, definicion(tipo=CardType.ALIADO), jugador,
                          Zone.CASTILLO)
                b = poner(game, definicion(tipo=CardType.TOTEM), jugador,
                          Zone.CASTILLO)
                for _ in range(3):
                    poner(game, definicion_sin_programa(game, CardType.ORO),
                          jugador, Zone.CASTILLO)
                elegible = _etb_abre_eleccion(game, a, jugador)

                resultado = aplicar_programa(game, [
                    {"v": "buscar", "params": {
                        "n": 2, "origen": "castillo_propio",
                        "destino": "oro_pagado",
                        "seleccion": [a.uid, b.uid],
                    }},
                    {"v": "robar", "params": {"n": 1}},
                ], jugador)

                self.assertEqual(resultado["errores"], {})
                self.assertEqual(len(game.elecciones), 1)
                self.assertIs(a.zona, Zone.ORO_PAGADO)
                self.assertIs(b.zona, Zone.ORO_PAGADO)
                # Al abrirse la elección del ETB, Buscar ya cerró.
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
                self.assertEqual(len(_criterios(game, "CP-038")), 1)
                # Como en Mostrar (CP-038), el ETB espera al cierre del
                # contenedor: el programa exterior ya resolvió su Robar.
                self.assertEqual(len(eventos(game, "robar")), 1)
                game.aplicar(Action.elegir_cartas((elegible.uid,)))
                self.assertIs(elegible.zona, Zone.MANO)
                self.assertEqual(len(eventos(game, "robar")), 1)
                self.assertEqual(len(_criterios(game, "CP-038")), 1)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)

    def test_un_oro_con_etb_tambien_se_difiere_sin_cp020(self):
        game = nueva(33122)
        a = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        poner(game, definicion_sin_programa(game, CardType.ORO), 0, Zone.CASTILLO)
        elegible = _etb_abre_eleccion(game, a, 0)

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origen": "castillo_propio", "destino": "oro_pagado",
            "seleccion": [a.uid],
        }}], 0)

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
        self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
        self.assertEqual(_criterios(game, "CP-020"), [])
        self.assertEqual(len(_criterios(game, "CP-038")), 1)
        game.aplicar(Action.elegir_cartas((elegible.uid,)))
        self.assertIs(elegible.zona, Zone.MANO)

    def test_cp038_buscar_es_solo_auditoria_y_sin_tareas_no_emite(self):
        game = nueva(33123)
        a = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        elegible = _etb_abre_eleccion(game, a, 0)
        sin_etb = poner(game, definicion_sin_programa(game, CardType.ORO),
                        0, Zone.CASTILLO)
        poner(game, definicion_sin_programa(game, CardType.ORO), 0, Zone.CASTILLO)

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origen": "castillo_propio", "destino": "oro_pagado",
            "seleccion": [sin_etb.uid],
        }}], 0)
        self.assertEqual(_criterios(game, "CP-038"), [])

        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origen": "castillo_propio", "destino": "oro_pagado",
            "seleccion": [a.uid],
        }}], 0)
        avisos = _criterios(game, "CP-038")
        self.assertEqual(len(avisos), 1)
        for jugador in (0, 1):
            self.assertFalse(any(
                e.get("tipo") == "criterio_provisional_aplicado"
                for e in game.eventos_para(jugador)
            ))
        self.assertFalse(any(
            e.get("tipo") == "criterio_provisional_aplicado"
            for e in game.eventos_publicos()
        ))
        game.aplicar(Action.elegir_cartas((elegible.uid,)))
        self.assertEqual(len(_criterios(game, "CP-038")), 1)

    def test_lote_de_dos_con_continua_etb_despues_del_cierre(self):
        for orden in ((0, 1), (1, 0)):
            with self.subTest(orden=orden):
                game = nueva(33124)
                d0 = definicion_sin_programa(game, CardType.ORO)
                d1 = definicion_libre(
                    game, CardType.ORO, excluir=[d0.id])
                cartas = [poner(game, d0, 0, Zone.CASTILLO),
                          poner(game, d1, 0, Zone.CASTILLO)]
                for _ in range(3):
                    poner(game, d0, 0, Zone.CASTILLO)
                restriccion = _Declaracion(
                    clave="fixture:nueva_continua_prohibe_entrada",
                    texto="No puedes poner cartas en juego por efectos.",
                    objetivo="poner_en_juego_por_efectos",
                    prohibe="poner_en_juego_por_efectos",
                )
                restriccion.alcance = "controlador"
                game.restricciones_declaradas[
                    cartas[orden[0]].def_id] = [restriccion]
                elegible = _etb_abre_eleccion(game, cartas[orden[1]], 0)

                aplicar_programa(game, [{"v": "buscar", "params": {
                    "n": 2, "origen": "castillo_propio",
                    "destino": "oro_pagado",
                    "seleccion": [c.uid for c in cartas],
                }}], 0)

                self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in cartas))
                self.assertEqual(len(_criterios(game, "CP-020")), 1)
                self.assertEqual(len(_criterios(game, "CP-021")), 1)
                self.assertEqual(len(eventos(game, "barajar_castillo")), 1)
                self.assertEqual(len(eventos(game, "buscar_resuelto")), 1)
                self.assertEqual(len(game.elecciones), 1)
                game.aplicar(Action.elegir_cartas((elegible.uid,)))
                self.assertIs(elegible.zona, Zone.MANO)

    def test_derrota_del_lote_sin_etb_ni_barajado_ni_aviso_cp038(self):
        game = nueva(33125)
        ultima = poner(game, definicion(tipo=CardType.ALIADO), 0,
                       Zone.CASTILLO)
        _etb_abre_eleccion(game, ultima, 0)
        aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio",
                "destino": "oro_pagado", "seleccion": [ultima.uid],
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertEqual(list(game.elecciones), [])
        self.assertEqual(eventos(game, "etb_dispara"), [])
        self.assertEqual(eventos(game, "barajar_castillo"), [])
        self.assertEqual(_criterios(game, "CP-038"), [])

    def test_buscar_a_mano_no_emite_cp038(self):
        game = nueva(33126)
        a = poner(game, definicion(tipo=CardType.ALIADO), 0, Zone.CASTILLO)
        poner(game, definicion_sin_programa(game, CardType.ORO), 0, Zone.CASTILLO)
        aplicar_programa(game, [{"v": "buscar", "params": {
            "n": 1, "origen": "castillo_propio", "destino": "mano",
            "seleccion": [a.uid],
        }}], 0)
        self.assertEqual(_criterios(game, "CP-038"), [])
        self.assertEqual(_criterios(game, "CP-039"), [])

    def test_sin_protegidas_el_barajado_es_el_ordinario(self):
        game = nueva(33132)
        a = poner(game, definicion_sin_programa(game, CardType.ORO), 0, Zone.CASTILLO)
        poner(game, definicion_sin_programa(game, CardType.ORO), 0, Zone.CASTILLO)
        with patch.object(game.state, "barajar_castillo",
                          wraps=game.state.barajar_castillo) as mezcla:
            aplicar_programa(game, [{"v": "buscar", "params": {
                "n": 1, "origen": "castillo_propio",
                "destino": "oro_pagado", "seleccion": [a.uid],
            }}], 0)
        mezcla.assert_called_once()
        self.assertNotIn("solo_interactuables", mezcla.call_args.kwargs)
        self.assertEqual(_criterios(game, "CP-039"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
