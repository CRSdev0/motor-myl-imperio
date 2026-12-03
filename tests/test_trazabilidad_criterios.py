"""Persistencia, privacidad y agregación de aplicaciones interpretativas."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.log import EventLog
from myl.engine.timing import TP
from myl.engine.trazabilidad import (
    agregar_simulaciones, resumen_partida_desde_game,
)


DB = CardDb.load()


def carta_numero(numero: str):
    return next(d for d in DB.all() if d.numero.zfill(3) == numero.zfill(3))


def nueva(seed: int = 9300, *, partida_id: str | None = None) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed + 2, partida_id=partida_id,
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for jugador in game.state.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
    game.elecciones.clear()
    game.state.activo = game.state.turno_de = 0
    game.state.inactivo = 1
    game.state.tp = TP.PONER_ORO
    game.log.clear()
    return game


def poner(game: Game, numero: str, jugador: int, zona: Zone) -> CardInst:
    definicion = carta_numero(numero)
    carta = CardInst(
        uid=game.state.nuevo_uid(), def_id=definicion.id, owner=jugador,
        controller=jugador if zona.en_juego else None,
        zona=zona, texto_flags=definicion.texto_flags,
    )
    game.state.jugadores[jugador].zona(zona).append(carta)
    return carta


def ordenar(game: Game, uids: list[int]) -> None:
    for uid in uids:
        game.aplicar(Action.elegir_orden(uid))


class TrazabilidadCriterios(unittest.TestCase):
    def test_contexto_persistente_privacidad_y_presentacion_sanitizada(self):
        game = nueva(partida_id="partida-traza-001")
        estado_rng = game.rng.getstate()
        game._criterio_accion_actual = "partida-traza-001:accion:17"
        game._criterio_jugador_accion_actual = 0
        evento = game.log.registrar_criterio_provisional_aplicado(
            "CP-015", "2026-10-05", "ORDEN-PRIVADO",
            destinatarios=(0,), jugador_aplicacion=0,
        )
        game._criterio_accion_actual = None
        game._criterio_jugador_accion_actual = None

        interno = evento.auditoria_interna
        self.assertEqual(interno["partida_id"], "partida-traza-001")
        self.assertEqual(interno["turno"], game.state.turno)
        self.assertEqual(interno["tp"], game.state.tp.name)
        self.assertEqual(interno["referencia_accion"],
                         "partida-traza-001:accion:17")
        self.assertEqual(interno["referencia_accion_actual"],
                         "partida-traza-001:accion:17")
        self.assertEqual(interno["referencia_accion_iniciadora"],
                         "partida-traza-001:accion:17")
        self.assertIsNone(interno["referencia_resolucion_padre"])
        self.assertTrue(interno["referencia_resolucion"])
        self.assertTrue(interno["referencia_evento"].endswith(
            f"evento:{evento.tick}"))
        self.assertEqual(game.rng.getstate(), estado_rng)
        resumen = resumen_partida_desde_game(game)
        self.assertEqual(
            resumen["aplicaciones"][0]["referencia_resolucion"],
            interno["referencia_resolucion"],
        )
        self.assertEqual(
            resumen["aplicaciones"][0]["referencia_accion_iniciadora"],
            "partida-traza-001:accion:17",
        )
        self.assertEqual(game.eventos_publicos(), [])
        self.assertEqual(game.eventos_para(1), [])
        self.assertEqual(len(game.eventos_para(0)), 1)
        self.assertEqual(game.log.situaciones_criterio_provisionales_para(0), [{
            "tipo": "situacion_criterio_provisional",
            "criterio": "CP-015",
            "version_documental": "2026-10-05",
            "mensaje": (
                "Situación CP-015: se aplicó un criterio "
                "interpretativo provisional"
            ),
        }])
        self.assertEqual(game.log.situaciones_criterio_provisionales_para(1), [])

        restaurado = EventLog.desde_json(game.log.to_json())
        recuperado = restaurado.of_type("criterio_provisional_aplicado")[0]
        self.assertEqual(recuperado.auditoria_interna, interno)
        self.assertEqual(recuperado.destinatarios_privados, (0,))
        self.assertEqual(restaurado.eventos_visibles_para(), [])
        self.assertEqual(len(restaurado.eventos_visibles_para(0)), 1)
        self.assertNotIn("referencia_evento", restaurado.eventos_visibles_para(0)[0])
        self.assertNotIn("referencia_resolucion",
                         restaurado.eventos_visibles_para(0)[0])
        self.assertNotIn("referencia_accion_iniciadora",
                         restaurado.eventos_visibles_para(0)[0])
        restaurado.registrar_criterio_provisional_aplicado(
            "CP-015", "2026-10-05", "RESOLUCION-POSTERIOR",
            destinatarios=(0,), jugador_aplicacion=0,
        )
        recuperadas = restaurado.of_type("criterio_provisional_aplicado")
        self.assertNotEqual(
            recuperadas[0].auditoria_interna["referencia_resolucion"],
            recuperadas[1].auditoria_interna["referencia_resolucion"],
        )

    def test_mirar_registra_cp010_y_cp011_solo_al_resolver(self):
        from myl.engine.efectos import mirar

        # CP-010: T protegida al tope y dos cartas interactuables debajo.
        game = nueva(9310, partida_id="mirar-cp010")
        protegida = poner(game, "053", 0, Zone.CASTILLO)
        protegida.jugandose = True
        a = poner(game, "234", 0, Zone.CASTILLO)
        b = poner(game, "056", 0, Zone.CASTILLO)
        mirar(game, 0, n=2)
        self.assertFalse(game.log.of_type("criterio_provisional_aplicado"))
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        ordenar(game, [b.uid, a.uid])
        cp010 = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual([e.datos["criterio"] for e in cp010], ["CP-010"])
        self.assertEqual(cp010[0].datos["escenario"],
                         "MIRAR-REORDENA-CARTAS-BAJO-PROTEGIDA-DE-TOPE")
        self.assertEqual(cp010[0].destinatarios_privados, ())
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [protegida, b, a])
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_publicos()))
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(0)))
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(1)))
        self.assertEqual(cp010[0].auditoria_interna["jugador_aplicacion"], 0)

        # CP-011: T protegida dentro del tramo de las cartas miradas.
        game = nueva(9311, partida_id="mirar-cp011")
        a = poner(game, "053", 0, Zone.CASTILLO)
        protegida = poner(game, "234", 0, Zone.CASTILLO)
        protegida.jugandose = True
        b = poner(game, "056", 0, Zone.CASTILLO)
        mirar(game, 0, n=2, reparto_tope_fondo=True)
        self.assertFalse(game.log.of_type("criterio_provisional_aplicado"))
        game.aplicar(Action.elegir_cartas([]))
        self.assertEqual(game.elecciones[0].candidatos, (a.uid, b.uid))
        ordenar(game, [b.uid, a.uid])
        cp011 = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual([e.datos["criterio"] for e in cp011], ["CP-011"])
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [b, protegida, a])
        self.assertEqual(len(cp011), 1)

    def test_mirar_aplicaciones_independientes_y_cp012_solo_auditoria(self):
        from myl.engine.efectos import mirar

        game = nueva(9312, partida_id="mirar-dos-aplicaciones")
        t = poner(game, "053", 0, Zone.CASTILLO)
        t.jugandose = True
        a = poner(game, "234", 0, Zone.CASTILLO)
        b = poner(game, "056", 0, Zone.CASTILLO)
        mirar(game, 0, n=2)
        ordenar(game, [b.uid, a.uid])
        mirar(game, 0, n=2)
        ordenar(game, [a.uid, b.uid])
        eventos = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual(len(eventos), 2)
        self.assertEqual(len({e.auditoria_interna["referencia_resolucion"]
                              for e in eventos}), 2)
        self.assertEqual(len({e.auditoria_interna["referencia_evento"]
                              for e in eventos}), 2)

        # CP-012 es la decisión de proyecto elegida por el usuario para
        # barajar solo cartas interactuables en los huecos disponibles.
        game = nueva(9313, partida_id="mirar-cp012")
        a = poner(game, "053", 0, Zone.CASTILLO)
        b = poner(game, "234", 0, Zone.CASTILLO)
        protegida = poner(game, "056", 0, Zone.CASTILLO)
        protegida.jugandose = True
        c = poner(game, "277", 0, Zone.CASTILLO)
        mirar(game, 0, n=1, destinos=["fondo"], barajar_resto=True)
        eventos_cp012 = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual([e.datos["criterio"] for e in eventos_cp012], ["CP-012"])
        self.assertTrue(eventos_cp012[0].datos["solo_auditoria"])
        self.assertEqual(eventos_cp012[0].destinatarios_privados, ())
        self.assertEqual(list(game.state.jugadores[0].castillo)[1], protegida)
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_publicos()))
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(0)))
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(1)))
        self.assertTrue(game.log.of_type("barajar_castillo"))

        # Un barajado sin protegidas no aplica esta interpretación concreta.
        game = nueva(9314, partida_id="mirar-cp012-control")
        poner(game, "053", 0, Zone.CASTILLO)
        poner(game, "234", 0, Zone.CASTILLO)
        poner(game, "056", 0, Zone.CASTILLO)
        mirar(game, 0, n=1, destinos=["fondo"], barajar_resto=True)
        self.assertFalse(game.log.of_type("criterio_provisional_aplicado"))

    def test_trono_avisa_solo_cuando_el_bono_afecta_el_dano(self):
        from myl.engine import filtros

        game = nueva(9320, partida_id="trono-d7-2")
        trono = poner(game, "026", 1, Zone.RESERVA_ORO)
        candidatos = [
            d for d in DB.by_type(CardType.ALIADO)
            if d.fuerza is not None and d.raza_slug != "noraza"
        ]
        raza = candidatos[0].raza_slug
        filtro = filtros.de_raza(raza)
        ctx = filtros.Contexto(nombre_referencia="")
        aliado = next(d for d in candidatos if filtro(d, ctx))
        defensoras = [
            self._poner_definicion(game, aliado, 1, Zone.LINEA_DEFENSA)
            for _ in range(3)
        ]
        atacante_def = next(
            d for d in DB.by_type(CardType.ALIADO)
            if d.fuerza is not None and d.fuerza > 0
        )
        atacante = self._poner_definicion(
            game, atacante_def, 0, Zone.LINEA_ATAQUE,
        )
        objetivo = defensoras[0]
        game.atacantes = [atacante.uid]
        game.bloqueos = {objetivo.uid: atacante.uid}
        log_antes = len(game.log)
        rng_antes = game.rng.getstate()
        fuerza = game.fuerza_efectiva(objetivo)
        self.assertEqual(len(game.log), log_antes)
        self.assertEqual(fuerza, DB.get(objetivo.def_id).fuerza + 1)
        game._asignar_dano()
        eventos = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].datos["criterio"], "D14-D7.2")
        self.assertEqual(eventos[0].datos["escenario"],
                         "TRONO-BONO-FUERZA-GENERAL-EN-DEFENSOR")
        self.assertEqual(eventos[0].destinatarios_privados, (0, 1))
        self.assertEqual(eventos[0].auditoria_interna["jugador_aplicacion"], 1)
        self.assertEqual(game.rng.getstate(), rng_antes)
        self.assertFalse(any(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_publicos()))
        self.assertEqual(sum(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(0)), 1)
        self.assertEqual(sum(e["tipo"] == "criterio_provisional_aplicado"
                             for e in game.eventos_para(1)), 1)

        # Consulta/combate comparable sin el Trono: no se etiqueta.
        game = nueva(9321, partida_id="sin-trono")
        defensa = self._poner_definicion(game, aliado, 1, Zone.LINEA_DEFENSA)
        atacante = self._poner_definicion(
            game, atacante_def, 0, Zone.LINEA_ATAQUE,
        )
        game.atacantes = [atacante.uid]
        game.bloqueos = {defensa.uid: atacante.uid}
        game._asignar_dano()
        self.assertFalse(game.log.of_type("criterio_provisional_aplicado"))

    @staticmethod
    def _poner_definicion(game, definicion, jugador, zona):
        carta = CardInst(
            uid=game.state.nuevo_uid(), def_id=definicion.id,
            owner=jugador, controller=jugador, zona=zona,
            texto_flags=definicion.texto_flags,
        )
        game.state.jugadores[jugador].zona(zona).append(carta)
        return carta

    def test_resumen_vacio_y_agregado_separan_partidas_de_ocurrencias(self):
        deck_a = construir_mazo(DB, seed=9330, nombre="A")
        deck_b = construir_mazo(DB, seed=9331, nombre="B", raza="sombra",
                                racial=True)

        def partida(seed: int, ganador: int, aplicaciones: list[tuple[str, str]]):
            game = Game([deck_a, deck_b], DB, seed=seed,
                        partida_id=f"sim-{seed}")
            for criterio, version in aplicaciones:
                game.log.registrar_criterio_provisional_aplicado(
                    criterio, version, "PRUEBA-RESOLUCION",
                    destinatarios=(0,), jugador_aplicacion=0,
                )
            game.state.registrar_perdida(1 - ganador, "prueba_resumen")
            return game.exportar_trazabilidad_criterios()

        game_sin_eventos = Game([deck_a, deck_b], DB, seed=9332,
                                partida_id="sin-eventos")
        vacio = resumen_partida_desde_game(game_sin_eventos)
        self.assertEqual(vacio["cantidad_aplicaciones"], 0)
        self.assertEqual(
            vacio["cobertura"]["sin_eventos_texto"],
            "sin aplicaciones interpretativas registradas",
        )
        self.assertFalse(vacio["cobertura"]["ausencia_garantizada"])
        agregado_vacio = agregar_simulaciones([vacio])
        self.assertEqual(
            agregado_vacio["cobertura"]["sin_eventos_texto"],
            "sin aplicaciones interpretativas registradas",
        )
        self.assertFalse(agregado_vacio["cobertura"]["ausencia_garantizada"])

        victoria = partida(9333, 0, [
            ("CP-015", "v1"), ("CP-015", "v1"), ("CP-015", "v2"),
        ])
        derrota = partida(9334, 1, [("CP-015", "v1")])
        criterios = {(f["criterio"], f["version_documental"]): f
                     for f in victoria["criterios"]}
        self.assertEqual(criterios[("CP-015", "v1")]["ocurrencias"], 2)
        self.assertEqual(criterios[("CP-015", "v2")]["ocurrencias"], 1)

        agregado = agregar_simulaciones([victoria, derrota])
        fila_a = next(f for f in agregado["mazos"]
                      if f["huella_mazo"] == victoria["mazos"][0]["huella"])
        self.assertEqual(fila_a["partidas_jugadas"], 2)
        self.assertEqual(fila_a["victorias"], 1)
        self.assertEqual(fila_a["derrotas"], 1)
        fila_v1 = next(f for f in agregado["aplicacion_por_mazo_y_criterio"]
                       if f["huella_mazo"] == fila_a["huella_mazo"]
                       and f["version_documental"] == "v1")
        self.assertEqual(fila_v1["partidas_con_aplicaciones"], 2)
        self.assertEqual(fila_v1["victorias_del_aplicador"], 1)
        self.assertEqual(fila_v1["derrotas_del_aplicador"], 1)
        self.assertEqual(fila_v1["ocurrencias_aplicadas"], 3)
        self.assertEqual(len(fila_v1["referencias"]), 2)
        self.assertEqual(agregado["partidas_unicas"], 2)
        self.assertFalse(agregado["cobertura"]["ausencia_garantizada"])
        self.assertIn("no demuestra causalidad", agregado["nota"])

        # Un espejo cuenta como una partida jugada para la huella, con un
        # resultado por cada asiento, y el criterio solo para quien lo aplicó.
        espejo = {
            **victoria,
            "partida_id": "sim-espejo",
            "mazos": [dict(mazo) for mazo in victoria["mazos"]],
        }
        espejo["mazos"][1]["huella"] = espejo["mazos"][0]["huella"]
        agregado_espejo = agregar_simulaciones([espejo])
        fila_espejo = agregado_espejo["mazos"][0]
        self.assertEqual(fila_espejo["partidas_jugadas"], 1)
        self.assertEqual(fila_espejo["apariciones"], 2)
        self.assertEqual(fila_espejo["victorias"], 1)
        self.assertEqual(fila_espejo["derrotas"], 1)
        apps_espejo = agregado_espejo["aplicacion_por_mazo_y_criterio"][0]
        self.assertEqual(apps_espejo["partidas_con_aplicaciones"], 1)
        self.assertEqual(apps_espejo["victorias_del_aplicador"], 1)
        self.assertEqual(apps_espejo["derrotas_del_aplicador"], 0)

    def test_agregado_separa_presencia_en_partida_de_aplicacion_por_jugador(self):
        deck_a = construir_mazo(DB, seed=9340, nombre="Presencia A")
        deck_b = construir_mazo(DB, seed=9341, nombre="Presencia B",
                                raza="sombra", racial=True)
        huella_a = resumen_partida_desde_game(
            Game([deck_a, deck_b], DB, seed=9342, partida_id="hash-a")
        )["mazos"][0]["huella"]
        huella_b = resumen_partida_desde_game(
            Game([deck_a, deck_b], DB, seed=9343, partida_id="hash-b")
        )["mazos"][1]["huella"]

        def reporte(partida_id, mazos, ganador, apps):
            game = Game([deck_a, deck_b], DB, seed=9344,
                        partida_id=partida_id)
            for criterio, version, aplicador in apps:
                game.log.registrar_criterio_provisional_aplicado(
                    criterio, version, "TRAZABILIDAD-PRESENCIA",
                    destinatarios=(aplicador,),
                    jugador_aplicacion=aplicador,
                )
            game.state.registrar_perdida(1 - ganador, "fixture_presencia")
            resultado = resumen_partida_desde_game(game)
            resultado["mazos"] = [
                {"jugador": jugador, "huella": huella, "cartas_principales": 50}
                for jugador, huella in mazos
            ]
            return resultado

        # P0 gana y P1 aplica; el criterio estuvo presente en la partida de
        # ambos mazos, pero solo es una aplicación atribuible a P1.
        gana_a_aplica_b = reporte(
            "presencia-gana-a", [(0, huella_a), (1, huella_b)], 0,
            [("CP-012", "v1", 1)],
        )
        # P0 pierde y aplica dos veces; P1 aplica una vez en la misma partida.
        pierde_a_ambos = reporte(
            "presencia-pierde-a", [(0, huella_a), (1, huella_b)], 1,
            [("CP-012", "v1", 0), ("CP-012", "v1", 0),
             ("CP-012", "v1", 1), ("CP-012", "v2", 0)],
        )
        # Espejo: una sola partida global, dos participaciones para la misma
        # huella y una aplicación por jugador.
        espejo = reporte(
            "presencia-espejo", [(0, huella_a), (1, huella_a)], 0,
            [("CP-012", "v1", 0), ("CP-012", "v1", 1)],
        )
        sin_eventos = reporte(
            "presencia-vacio", [(0, huella_a), (1, huella_b)], 0, [],
        )
        agregado = agregar_simulaciones(
            [gana_a_aplica_b, pierde_a_ambos, espejo, sin_eventos]
        )

        global_v1 = next(f for f in agregado["criterios_globales"]
                         if f["criterio"] == "CP-012"
                         and f["version_documental"] == "v1")
        self.assertEqual(global_v1["partidas_con_presencia"], 3)
        self.assertEqual(global_v1["ocurrencias_globales"], 6)
        global_v2 = next(f for f in agregado["criterios_globales"]
                         if f["criterio"] == "CP-012"
                         and f["version_documental"] == "v2")
        self.assertEqual(global_v2["ocurrencias_globales"], 1)

        presencia_a = next(f for f in agregado["presencia_por_mazo_y_criterio"]
                           if f["huella_mazo"] == huella_a
                           and f["criterio"] == "CP-012"
                           and f["version_documental"] == "v1")
        self.assertEqual(presencia_a["partidas_con_presencia"], 3)
        self.assertEqual(presencia_a["participaciones_con_presencia"], 4)
        self.assertEqual(presencia_a["victorias_con_presencia"], 2)
        self.assertEqual(presencia_a["derrotas_con_presencia"], 2)
        self.assertEqual(presencia_a["ocurrencias_en_partidas"], 6)
        self.assertEqual(len(presencia_a["referencias"]), 3)
        self.assertEqual(
            presencia_a["referencias"][0]["eventos"][0]["jugador_aplicacion"],
            1,
        )

        # La primera victoria P0 está asociada a presencia CP-012 aunque P1 lo
        # aplicó; la tabla de aplicación no atribuye ese uso al mazo A.
        presencia_b = next(f for f in agregado["presencia_por_mazo_y_criterio"]
                           if f["huella_mazo"] == huella_b
                           and f["criterio"] == "CP-012"
                           and f["version_documental"] == "v1")
        self.assertEqual(presencia_b["victorias_con_presencia"], 1)
        self.assertEqual(presencia_b["derrotas_con_presencia"], 1)
        self.assertEqual(presencia_b["ocurrencias_en_partidas"], 4)

        aplicaciones_a = next(f for f in agregado["aplicacion_por_mazo_y_criterio"]
                              if f["huella_mazo"] == huella_a
                              and f["criterio"] == "CP-012"
                              and f["version_documental"] == "v1")
        self.assertEqual(aplicaciones_a["partidas_con_aplicaciones"], 2)
        self.assertEqual(aplicaciones_a["participaciones_aplicadoras"], 3)
        self.assertEqual(aplicaciones_a["victorias_del_aplicador"], 1)
        self.assertEqual(aplicaciones_a["derrotas_del_aplicador"], 2)
        self.assertEqual(aplicaciones_a["ocurrencias_aplicadas"], 4)
        self.assertEqual(len(aplicaciones_a["referencias"]), 2)

        aplicaciones_b = next(f for f in agregado["aplicacion_por_mazo_y_criterio"]
                              if f["huella_mazo"] == huella_b
                              and f["criterio"] == "CP-012"
                              and f["version_documental"] == "v1")
        self.assertEqual(aplicaciones_b["partidas_con_aplicaciones"], 2)
        self.assertEqual(aplicaciones_b["victorias_del_aplicador"], 1)
        self.assertEqual(aplicaciones_b["derrotas_del_aplicador"], 1)
        self.assertEqual(aplicaciones_b["ocurrencias_aplicadas"], 2)
        self.assertEqual(agregado["partidas_unicas"], 4)
        self.assertEqual(
            sum(f["ocurrencias_globales"] for f in agregado["criterios_globales"]),
            7,
        )
        self.assertEqual(
            sum(f["ocurrencias_en_partidas"]
                for f in agregado["presencia_por_mazo_y_criterio"]),
            12,
        )
        self.assertEqual(
            sum(f["ocurrencias_aplicadas"]
                for f in agregado["aplicacion_por_mazo_y_criterio"]),
            7,
        )

    def test_una_operacion_mirar_asigna_una_resolucion_a_todos_sus_avisos(self):
        from myl.engine.efectos import mirar

        game = nueva(9350, partida_id="mirar-resolucion-unica")
        protegida = poner(game, "053", 0, Zone.CASTILLO)
        protegida.jugandose = True
        carta = poner(game, "234", 0, Zone.CASTILLO)
        game._criterio_secuencia_accion += 1
        game._criterio_accion_actual = (
            f"{game.partida_id}:accion:{game._criterio_secuencia_accion}"
        )
        accion_inicio = game._criterio_accion_actual
        resultado = mirar(
            game, 0, n=1, destinos=["fondo"], barajar_resto=True,
        )
        self.assertFalse(resultado.get("orden_pendiente"))
        eventos = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual({e.datos["criterio"] for e in eventos},
                         {"CP-010", "CP-012"})
        self.assertEqual(len({e.auditoria_interna["referencia_resolucion"]
                              for e in eventos}), 1)
        self.assertEqual(len({e.auditoria_interna["referencia_evento"]
                              for e in eventos}), 2)
        self.assertEqual(
            {e.auditoria_interna["referencia_accion_iniciadora"]
             for e in eventos},
            {accion_inicio},
        )
        self.assertEqual(
            list(game.state.jugadores[0].castillo)[-1], carta,
        )

    def test_mirar_suspendido_reanuda_la_resolucion_original(self):
        from myl.engine.efectos import mirar

        game = nueva(9351, partida_id="mirar-resolucion-suspendida")
        a = poner(game, "053", 0, Zone.CASTILLO)
        protegida = poner(game, "234", 0, Zone.CASTILLO)
        protegida.jugandose = True
        b = poner(game, "056", 0, Zone.CASTILLO)
        game._criterio_secuencia_accion += 1
        game._criterio_accion_actual = (
            f"{game.partida_id}:accion:{game._criterio_secuencia_accion}"
        )
        accion_inicio = game._criterio_accion_actual
        mirar(game, 0, n=2)
        pendiente = game.elecciones[0]
        contexto_inicial = pendiente.contexto_resolucion_criterios
        self.assertTrue(contexto_inicial.referencia)
        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))
        evento = game.log.of_type("criterio_provisional_aplicado")[0]
        auditoria = evento.auditoria_interna
        self.assertEqual(auditoria["referencia_resolucion"],
                         contexto_inicial.referencia)
        self.assertEqual(auditoria["referencia_accion_iniciadora"], accion_inicio)
        self.assertNotEqual(auditoria["referencia_accion_actual"], accion_inicio)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [b, protegida, a])

    def test_emision_directa_poner_en_juego_comparte_resolucion_criterios_lote(self):
        """La API directa de Poner debe dar ámbito común al lote completo."""
        from myl.engine.efectos import poner_en_juego
        from myl.engine import CardType

        from tests.test_poner_en_juego_disparadores import (
            definicion_sin_programa, poner as poner_tipo,
        )

        game = nueva(9353, partida_id="poner-juego-directo-una-resolucion")
        aliado = poner_tipo(
            game, definicion_sin_programa(game, CardType.ALIADO),
            0, Zone.MANO,
        )
        totem = poner_tipo(
            game, definicion_sin_programa(
                game, CardType.TOTEM, excluir=(aliado.def_id,),
            ),
            0, Zone.MANO,
        )
        veto = type("RestriccionFixture", (), {
            "clave": "fixture:traza:continua",
            "texto": "prohibe futuras entradas",
            "objetivo": "poner_en_juego_por_efectos",
            "prohibe": "poner_en_juego_por_efectos",
            "alcance": "ambos",
            "condiciones": (),
        })()
        game.restricciones_declaradas[aliado.def_id] = [veto]

        resultado = poner_en_juego(
            game, 0, n=2, desde=Zone.MANO, alcance="propio",
            seleccion=(aliado.uid, totem.uid),
        )

        self.assertEqual(resultado["estado"], "puesta")
        eventos = game.log.of_type("criterio_provisional_aplicado")
        self.assertEqual({e.datos["criterio"] for e in eventos},
                         {"CP-020", "CP-021"})
        self.assertEqual(
            len({e.auditoria_interna["referencia_resolucion"]
                 for e in eventos}),
            1,
        )
        self.assertEqual(
            len({e.auditoria_interna["referencia_evento"]
                 for e in eventos}),
            2,
        )

    def test_resoluciones_anidadas_independientes_y_persistentes(self):
        log = EventLog(partida_id="resoluciones-anidadas")
        with log.nueva_resolucion_criterios() as externa:
            e1 = log.registrar_criterio_provisional_aplicado(
                "CP-010", "v1", "PADRE-A",
                destinatarios=(), solo_auditoria=True,
            )
            with log.nueva_resolucion_criterios() as anidada:
                e2 = log.registrar_criterio_provisional_aplicado(
                    "CP-012", "v1", "HIJA",
                    destinatarios=(), solo_auditoria=True,
                )
            e3 = log.registrar_criterio_provisional_aplicado(
                "CP-011", "v1", "PADRE-B",
                destinatarios=(), solo_auditoria=True,
            )
        with log.nueva_resolucion_criterios():
            e4 = log.registrar_criterio_provisional_aplicado(
                "CP-010", "v1", "INDEPENDIENTE",
                destinatarios=(), solo_auditoria=True,
            )
        a1, a2, a3, a4 = [e.auditoria_interna for e in (e1, e2, e3, e4)]
        self.assertEqual(a1["referencia_resolucion"], externa.referencia)
        self.assertEqual(a1["referencia_resolucion"],
                         a3["referencia_resolucion"])
        self.assertEqual(a2["referencia_resolucion"], anidada.referencia)
        self.assertNotEqual(a1["referencia_resolucion"],
                            a2["referencia_resolucion"])
        self.assertEqual(a2["referencia_resolucion_padre"], externa.referencia)
        self.assertIsNone(a1["referencia_resolucion_padre"])
        self.assertNotEqual(a4["referencia_resolucion"],
                            a1["referencia_resolucion"])
        recuperado = EventLog.desde_json(log.to_json())
        internas = recuperado.of_type("criterio_provisional_aplicado")
        self.assertEqual(
            [e.auditoria_interna["referencia_resolucion"] for e in internas],
            [a1["referencia_resolucion"], a2["referencia_resolucion"],
             a3["referencia_resolucion"], a4["referencia_resolucion"]],
        )
        for original, restaurada in zip(
            (e1, e2, e3, e4), internas,
        ):
            for clave in (
                "referencia_evento", "referencia_resolucion",
                "referencia_resolucion_padre", "referencia_accion",
                "referencia_accion_iniciadora", "referencia_accion_actual",
            ):
                self.assertEqual(
                    original.auditoria_interna.get(clave),
                    restaurada.auditoria_interna.get(clave),
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
