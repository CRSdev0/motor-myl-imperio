"""Etapa 4: disparadores de entrada, orden simultáneo y fuente capturada."""
from __future__ import annotations

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import definicion_libre  # noqa: E402

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    EFECTOS, aplicar_programa, poner_en_juego, poner_en_oro_pagado,
)
from myl.engine.triggers import Disparador  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 84001) -> Game:
    game = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 19, nombres=("A", "B"),
    )
    while game.pendientes_mul:
        game.aplicar(game.acciones_legales()[0])
    for player in game.state.jugadores:
        for zone in Zone:
            player.zona(zone).clear()
        player.ha_perdido = False
        player.oro_puesto_este_turno = False
        player.ha_hecho_accion_en_vigilia = False
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    game.state.turno_de = 0
    game.state.activo = 0
    game.state.inactivo = 1
    return game


def definicion(tipo: CardType, *, excluir=()):
    excluidas = set(excluir)
    # Miguel (#001/#015/#028) tiene programa desde ECL-026 P3: no es fixture.
    return next(d for d in DB.all() if d.tipo is tipo and d.id not in excluidas
                and d.numero.lstrip("0") not in ("1", "15", "28"))


def definicion_sin_programa(game: Game, tipo: CardType, *, excluir=()):
    """Elige una fixture que no tenga disparadores de catálogo conectados."""
    # Si el pool sin entrada se agota, `definicion_libre` acepta una
    # conectada "inocua": `poner`/`colocar` NO registran sus habilidades.
    return definicion_libre(game, tipo, excluir=excluir)


def poner(game: Game, d, owner: int, zona: Zone, *, tenedor=None,
          controller=None) -> CardInst:
    if tenedor is None:
        tenedor = owner
    if controller is None and zona.en_juego:
        controller = tenedor
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=controller if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[tenedor].zona(zona).append(inst)
    return inst


def declarar(game: Game, inst: CardInst, programa: list[dict], *, cargar=True):
    game.habilidades[inst.def_id] = {
        "nombre": f"Fixture etapa 4 {inst.uid}", "programa": programa,
        "completo": False, "completo_carta": False,
    }
    if cargar:
        game.registrar_habilidades_de(inst)


def etb(inst: CardInst, *pasos: dict, clave=None):
    return {"evento": "etb", "clave": clave or f"etb:{inst.uid}",
            "op": "secuencia", "pasos": list(pasos)}


def observa(*pasos: dict, clave: str, frecuencia="por_carta",
            tipos=None):
    decl = {
        "evento": "entrada", "clave": clave,
        "frecuencia_entrada": frecuencia,
        "op": "secuencia", "pasos": list(pasos),
        # ECL-011 P2: estos fixtures prueban la FRECUENCIA de captura, no el
        # limite; sin este marcador el defecto de DAR 7.5 los limitaria a uno.
        "una_vez_por_turno": False,
    }
    if tipos is not None:
        decl["tipos_entrada"] = tipos
    return decl


def aplicar_entrada(game: Game, cartas: list[CardInst], *, jugador=0,
                    destinatario=None, alcance="propio"):
    return poner_en_juego(
        game, jugador, n=len(cartas), desde="mano",
        alcance=alcance,
        seleccion=tuple(c.uid for c in cartas),
        destinatario=destinatario,
    )


def token_para(pendiente, texto: str) -> int:
    etiquetas = {**pendiente.candidatos_etiquetas,
                 **pendiente.orden_etiquetas}
    return next(uid for uid, etiqueta in etiquetas.items()
                if texto in etiqueta)


def preparar_orden(game: Game):
    """Devuelve la única decisión del bloque obligatorio: ordenar tareas."""
    pendiente = game.elecciones[0] if game.elecciones else None
    if pendiente is not None and pendiente.tipo.value != "orden":
        raise AssertionError(
            f"se esperaba ordenar todas las tareas, llegó {pendiente.tipo.value}"
        )
    return pendiente


def ordenar(game: Game, *fragmentos: str):
    """Confirma las elecciones ORDEN por etiqueta, usando acciones normales."""
    preparar_orden(game)
    for fragmento in fragmentos:
        self = game
        pendiente = self.elecciones[0]
        uid = token_para(pendiente, fragmento)
        self.aplicar(Action.elegir_orden(uid))


def completar_orden_actual(game: Game):
    """Ordena todas las tareas del bloque actual, sin pasar al rival."""
    if not game.elecciones:
        return
    jugador = game.elecciones[0].jugador
    while game.elecciones and game.elecciones[0].jugador == jugador:
        pendiente = game.elecciones[0]
        if pendiente.tipo.value != "orden":
            return
        disponibles = [uid for uid in pendiente.candidatos
                       if uid not in pendiente.eleccion_uids]
        if not disponibles:
            raise AssertionError("no quedan UID nuevas en la elección de orden")
        game.aplicar(Action.elegir_orden(disponibles[0]))


def eventos(game: Game, tipo: str):
    return game.state.log.of_type(tipo)


class PonerEnJuegoDisparadores(unittest.TestCase):
    def test_01_entrada_unitaria_captura_etb_y_observador(self):
        game = nueva()
        d_observador = definicion(CardType.TOTEM)
        d_entrada = definicion(CardType.ALIADO, excluir=(d_observador.id,))
        observador = poner(game, d_observador, 0, Zone.LINEA_APOYO)
        entrante = poner(game, d_entrada, 0, Zone.MANO)
        declarar(game, observador, [observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="observa:aliado", tipos="Aliado",
        )])
        declarar(game, entrante, [etb(
            entrante, {"v": "generar_oro", "params": {"n": 3}},
        )])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrante.uid, "desde": "mano",
        }}], 0)

        self.assertIs(entrante.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].tipo.value, "orden")
        self.assertEqual(set(game.elecciones[0].candidatos),
                         set(game.elecciones[0].orden_etiquetas))
        # Ambas tareas sin opcionalidad declarada son obligatorias. Solo se
        # decide su orden y ninguna se resuelve antes de completarlo.
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        labels = tuple(game.elecciones[0].orden_etiquetas.values())
        ordenar(game, labels[0], labels[1])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(len(eventos(game, "entrada_dispara")), 1)

    def test_02_lote_captura_etb_y_observadores_antes_de_resolver(self):
        game = nueva()
        dt = definicion(CardType.TOTEM)
        da = definicion_sin_programa(game, CardType.ALIADO)
        a = poner(game, da, 0, Zone.MANO)
        b = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(da.id,)), 1, Zone.MANO)
        obs0 = poner(game, dt, 0, Zone.LINEA_APOYO)
        obs1 = poner(game, definicion(CardType.TOTEM, excluir=(dt.id,)), 1,
                     Zone.LINEA_APOYO)
        declarar(game, a, [etb(a, {"v": "generar_oro", "params": {"n": 1}})])
        declarar(game, b, [etb(b, {"v": "generar_oro", "params": {"n": 2}})])
        declarar(game, obs0, [observa(
            {"v": "generar_oro", "params": {"n": 4}},
            clave="obs0", tipos="Aliado",
        )])
        declarar(game, obs1, [observa(
            {"v": "generar_oro", "params": {"n": 8}},
            clave="obs1", tipos="Aliado",
        )])
        resultado = aplicar_entrada(game, [a, b], destinatario=0,
                                    alcance="ambos")
        self.assertEqual(resultado["movidas"], [a.uid, b.uid])
        self.assertIs(a.controller, 0)
        self.assertIs(b.controller, 0)
        self.assertFalse(eventos(game, "etb_dispara"))
        self.assertFalse(eventos(game, "entrada_dispara"))
        # Activo (P0) elige su bloque; el bloque de P1 no se pregunta aún.
        self.assertEqual(game.elecciones[0].jugador, 0)
        self.assertEqual(game.elecciones[0].n, 4)
        completar_orden_actual(game)
        # La elección anterior desaparece; P1 decide solo después del bloque P0.
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.elecciones[0].n, 2)
        completar_orden_actual(game)
        self.assertEqual(len(eventos(game, "etb_dispara")), 2)
        self.assertEqual(len(eventos(game, "entrada_dispara")), 4)
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 11)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 16)

    def test_03_bloques_usan_turno_de_en_ambas_orientaciones(self):
        for activo in (0, 1):
            with self.subTest(activo=activo):
                game = nueva(seed=84010 + activo)
                game.state.turno_de = activo
                d = definicion(CardType.TOTEM)
                a = poner(game, d, 0, Zone.LINEA_APOYO)
                b = poner(game, definicion(CardType.TOTEM, excluir=(d.id,)), 1,
                          Zone.LINEA_APOYO)
                carta = poner(game, definicion_sin_programa(
                    game, CardType.ALIADO), activo, Zone.MANO)
                declarar(game, a, [observa(
                    {"v": "generar_oro", "params": {"n": 1}},
                    clave="de_p0", tipos="Aliado",
                )])
                declarar(game, b, [observa(
                    {"v": "generar_oro", "params": {"n": 2}},
                    clave="de_p1", tipos="Aliado",
                )])
                aplicar_entrada(game, [carta], jugador=activo)
                completar_orden_actual(game)
                if game.elecciones:
                    completar_orden_actual(game)
                logs = eventos(game, "entrada_dispara")
                self.assertEqual([e.jugador for e in logs], [activo, 1 - activo])
                self.assertEqual(game.state.jugadores[0].oro_virtual
                                 + game.state.jugadores[1].oro_virtual, 3)

    def test_04_controlador_efecto_destinatario_y_duenos_independientes(self):
        game = nueva()
        game.state.turno_de = 1
        obs = poner(game, definicion(CardType.TOTEM), owner=1,
                    tenedor=0, zona=Zone.LINEA_APOYO, controller=0)
        carta = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 1, Zone.MANO)
        declarar(game, obs, [observa(
            {"v": "generar_oro", "params": {"n": 4}},
            clave="obs_controlador_p0", tipos="Aliado",
        )])
        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": carta.uid, "desde": "mano_rival", "destinatario": 1,
        }}], 0)
        completar_orden_actual(game)
        self.assertIs(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(carta.owner, 1)
        self.assertEqual(carta.controller, 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        self.assertEqual(eventos(game, "entrada_dispara")[0].jugador, 0)

    def test_05_orden_elegido_no_hereda_seleccion_y_dos_claves_de_una_fuente(self):
        game = nueva()
        observer = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        da = definicion_sin_programa(game, CardType.ALIADO,
                                     excluir=(observer.def_id,))
        a, b = poner(game, da, 0, Zone.MANO), poner(
            game, definicion_sin_programa(game, CardType.ALIADO,
                                          excluir=(observer.def_id, da.id)),
            0, Zone.MANO,
        )
        declarar(game, observer, [
            observa({"v": "generar_oro", "params": {"n": 1}},
                    clave="primera_clave", tipos="Aliado"),
            observa({"v": "generar_oro", "params": {"n": 2}},
                    clave="segunda_clave", tipos="Aliado"),
        ])
        aplicar_entrada(game, [a, b])
        self.assertFalse(eventos(game, "entrada_dispara"))
        preparar_orden(game)
        self.assertEqual(game.elecciones[0].n, 4)
        reverse = tuple(reversed(game.elecciones[0].candidatos))
        etiquetas = game.elecciones[0].orden_etiquetas
        esperado = []
        for token in reverse:
            etiqueta = etiquetas[token]
            uid_entrada = next(c.uid for c in (a, b)
                               if f"entrada {c.uid}" in etiqueta)
            clave = next(k for k in ("primera_clave", "segunda_clave")
                         if k in etiqueta)
            esperado.append((clave, uid_entrada))
        for token in reverse:
            game.aplicar(Action.elegir_orden(token))
        self.assertEqual(len(eventos(game, "entrada_dispara")), 4)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 6)
        efectos = eventos(game, "entrada_efecto")
        self.assertEqual(len(efectos), 4)
        self.assertEqual(
            [(e.datos["clave"], e.datos["evento_entrada"]["uids"][0])
             for e in efectos], esperado,
        )

    def test_06_frecuencia_por_carta_y_por_lote_solo_con_declaracion_explicita(self):
        for frecuencia, esperado in (("por_carta", 2), ("por_lote", 1)):
            with self.subTest(frecuencia=frecuencia):
                game = nueva(seed=84020 + esperado)
                observer = poner(game, definicion(CardType.TOTEM), 0,
                                 Zone.LINEA_APOYO)
                da = definicion_sin_programa(game, CardType.ALIADO)
                a, b = poner(game, da, 0, Zone.MANO), poner(
                    game, definicion_sin_programa(game, CardType.ALIADO,
                                                  excluir=(da.id,)),
                    0, Zone.MANO,
                )
                declarar(game, observer, [observa(
                    {"v": "generar_oro", "params": {"n": 3}},
                    clave=f"freq:{frecuencia}", frecuencia=frecuencia,
                    tipos="Aliado",
                )])
                aplicar_entrada(game, [a, b])
                if frecuencia == "por_carta":
                    self.assertFalse(eventos(game, "entrada_dispara"))
                completar_orden_actual(game)
                self.assertEqual(len(eventos(game, "entrada_dispara")), esperado)
                if frecuencia == "por_carta":
                    self.assertEqual(game.state.jugadores[0].oro_virtual, 6)
                else:
                    # Un disparador por lote sigue exigiendo que el jugador
                    # declare si lo usa, aunque haya una sola tarea.
                    self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
                self.assertEqual(game.state.jugadores[0].oro_virtual, 3 * esperado)

    def test_07_eleccion_anidada_suspende_bloque_rival_y_programa_exterior(self):
        game = nueva()
        observer0 = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        observer1 = poner(game, definicion(CardType.TOTEM, excluir=(observer0.def_id,)),
                          1, Zone.LINEA_APOYO)
        observer1b = poner(
            game, definicion(CardType.TOTEM,
                             excluir=(observer0.def_id, observer1.def_id)),
            1, Zone.LINEA_APOYO,
        )
        entrant = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                        0, Zone.MANO)
        declarar(game, observer0, [observa(
            {"op": "elegir_entre", "clave": "decidir",
             "opciones": [{"clave": "si", "pasos": [
                 {"v": "generar_oro", "params": {"n": 1}},
             ]}, {"clave": "no", "pasos": []}]},
            clave="obs_activo_opcional", tipos="Aliado",
        )])
        declarar(game, observer1, [observa(
            {"v": "generar_oro", "params": {"n": 8}},
            clave="obs_rival", tipos="Aliado",
        )])
        declarar(game, observer1b, [observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="obs_rival_dos", tipos="Aliado",
        )])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": entrant.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 16}},
        ], 0)
        completar_orden_actual(game)
        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        self.assertEqual(game.elecciones[0].jugador, 0)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 16)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        game.aplicar(Action.elegir_opcion("si"))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 17)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.elecciones[0].n, 2)
        completar_orden_actual(game)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 10)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 17)
        self.assertFalse(game.elecciones)

    def test_08_fuente_capturada_resuelve_tras_salir_y_cambiar_control(self):
        game = nueva()
        mover_key = "_test_p4_mover_fuente"
        previo = EFECTOS.get(mover_key)
        def mover_fuente(g, _j, *, objetivo_uid, destino, **_kw):
            inst = g._buscar_instancia(objetivo_uid)
            g.state.mover(
                inst, Zone(destino), razon="fixture_p4",
                controlador=(1 if destino == Zone.LINEA_ATAQUE.value else None),
            )
            return {"movidas": [objetivo_uid]}
        EFECTOS[mover_key] = mover_fuente
        try:
            game = nueva()
            mover = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
            observer = poner(game, definicion(CardType.TOTEM, excluir=(mover.def_id,)),
                             0, Zone.LINEA_APOYO)
            entrant = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                            0, Zone.MANO)
            declarar(game, mover, [observa(
                {"v": mover_key, "params": {
                    "objetivo_uid": observer.uid,
                    "destino": Zone.CEMENTERIO.value,
                }}, clave="mueve_fuente", tipos="Aliado",
            )])
            declarar(game, observer, [observa(
                {"v": "generar_oro", "params": {"n": 5}},
                clave="capturado_sale", tipos="Aliado",
            )])
            aplicar_entrada(game, [entrant])
            self.assertTrue(game.elecciones)
            preparar_orden(game)
            labels = game.elecciones[0].orden_etiquetas
            tok_mover = token_para(game.elecciones[0], f"UID {mover.uid}")
            tok_obs = token_para(game.elecciones[0], f"UID {observer.uid}")
            ordenar(game, labels[tok_mover], labels[tok_obs])
            self.assertIs(observer.zona, Zone.CEMENTERIO)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 5)

            # La copia original también conserva su controlador capturado aunque
            # cambie de control antes de terminar el despacho.
            game = nueva(seed=84028)
            mover = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
            observer = poner(game, definicion(CardType.TOTEM, excluir=(mover.def_id,)),
                             0, Zone.LINEA_APOYO)
            entrant = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
            declarar(game, mover, [observa(
                {"v": mover_key, "params": {
                    "objetivo_uid": observer.uid,
                    "destino": Zone.LINEA_ATAQUE.value,
                }}, clave="cambia_control", tipos="Aliado",
            )])
            declarar(game, observer, [observa(
                {"v": "generar_oro", "params": {"n": 7}},
                clave="control_capturado", tipos="Aliado",
            )])
            aplicar_entrada(game, [entrant])
            preparar_orden(game)
            tok_mover = token_para(game.elecciones[0], f"UID {mover.uid}")
            tok_obs = token_para(game.elecciones[0], f"UID {observer.uid}")
            ordenar(game, game.elecciones[0].orden_etiquetas[tok_mover],
                    game.elecciones[0].orden_etiquetas[tok_obs])
            self.assertEqual(observer.controller, 1)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        finally:
            if previo is None:
                EFECTOS.pop(mover_key, None)
            else:
                EFECTOS[mover_key] = previo

    def test_09_frecuencia_invalida_se_rechaza_al_cargar_declaracion(self):
        game = nueva()
        observer = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        game.habilidades[observer.def_id] = {
            "programa": [observa({"v": "generar_oro"}, clave="sin_freq",
                                 frecuencia="ambiguo")],
        }
        from myl.engine.game import GameError
        with self.assertRaises(GameError):
            game.registrar_habilidades_de(observer)
        self.assertFalse(game.registro.de(observer.uid))

    def test_10_condicion_explicita_de_presencia_no_cancela_partes_independientes(self):
        game = nueva()
        mover_key = "_test_p4_sacar_fuente"
        previo = EFECTOS.get(mover_key)
        def sacar_fuente(g, _j, *, objetivo_uid, **_kw):
            fuente = g._buscar_instancia(objetivo_uid)
            g.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_p4")
            return {"hecho": True}
        EFECTOS[mover_key] = sacar_fuente
        try:
            source0 = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
            source1 = poner(game, definicion(CardType.TOTEM, excluir=(source0.def_id,)),
                            0, Zone.LINEA_APOYO)
            entrant = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
            declarar(game, source0, [observa(
                {"v": mover_key, "params": {"objetivo_uid": source1.uid}},
                clave="sale_primero", tipos="Aliado",
            )])
            declarar(game, source1, [observa(
                {"op": "secuencia", "pasos": [
                    {"op": "si", "condicion": {"t": "fuente_en_juego"},
                     "entonces": [{"v": "generar_oro", "params": {"n": 100}}]},
                    {"v": "generar_oro", "params": {"n": 3}},
                ]}, clave="requiere_presencia", tipos="Aliado",
            )])
            aplicar_entrada(game, [entrant])
            preparar_orden(game)
            tok0 = token_para(game.elecciones[0], f"UID {source0.uid}")
            tok1 = token_para(game.elecciones[0], f"UID {source1.uid}")
            ordenar(game, game.elecciones[0].orden_etiquetas[tok0],
                    game.elecciones[0].orden_etiquetas[tok1])
            self.assertIs(source1.zona, Zone.CEMENTERIO)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        finally:
            if previo is None:
                EFECTOS.pop(mover_key, None)
            else:
                EFECTOS[mover_key] = previo

    def test_11_fuerza_usa_valor_actual_o_ultimo_de_copia_original(self):
        for caso, esperado, reingresa in (("actual", 6, False),
                                          ("ultima", 6, False),
                                          ("copia_nueva", 6, True)):
            with self.subTest(caso=caso):
                game = nueva(seed=84040 + len(caso))
                fuente = poner(game, definicion(CardType.ALIADO), 0,
                               Zone.LINEA_DEFENSA)
                observer = fuente
                otra = poner(game, definicion(CardType.TOTEM, excluir=(observer.def_id,)),
                             0, Zone.LINEA_APOYO)
                entrant = poner(game, definicion_sin_programa(
                    game, CardType.ALIADO, excluir=(fuente.def_id,)),
                                 0, Zone.MANO)
                declarar(game, observer, [observa(
                    {"v": "robar", "params": {"n": {"tipo": "fuerza_fuente"}}},
                    clave=f"fuerza:{caso}", tipos="Aliado",
                )])
                declarar(game, otra, [observa(
                    {"v": "generar_oro", "params": {"n": 1}},
                    clave="otra_para_orden", tipos="Aliado",
                )])
                fuerza_base = game.fuerza_efectiva(fuente)
                fuente.fuerza_mod += esperado - fuerza_base
                aplicar_entrada(game, [entrant])
                # Si el observer pide orden, deja capturar la fuente antes de
                # cambiarla, y solo entonces resuelve su habilidad.
                self.assertTrue(game.elecciones)
                preparar_orden(game)
                if reingresa:
                    identidad = game.state.identidad_copia(fuente)
                    game.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_sale")
                    game.state.mover(fuente, Zone.LINEA_DEFENSA,
                                     razon="fixture_reingresa")
                    self.assertNotEqual(fuente.identidad_copia, identidad)
                    fuente.fuerza_mod = 100
                elif caso == "ultima":
                    game.state.mover(fuente, Zone.CEMENTERIO,
                                     razon="fixture_sale")
                tok_fuerza = token_para(game.elecciones[0], f"fuerza:{caso}")
                tok_otra = token_para(game.elecciones[0], "otra_para_orden")
                ordenar(game, game.elecciones[0].orden_etiquetas[tok_fuerza],
                        game.elecciones[0].orden_etiquetas[tok_otra])
                self.assertEqual(len(eventos(game, "robar")), 1)
                # El cálculo queda registrado en el evento aunque el Castillo
                # tenga menos cartas que la Fuerza y robe en la medida posible.
                calculos = [e for e in game.state.log.events
                            if e.tipo == "robar_calculo"
                            and e.datos.get("calculo") == "fuerza_fuente"]
                self.assertEqual(calculos[0].datos["resultado"], esperado)

    def test_12_reentrada_externa_y_registro_manual_se_conservan(self):
        game = nueva()
        mover_key = "_test_p4_reingresar_observador"
        previo = EFECTOS.get(mover_key)
        def reingresar(g, _j, *, objetivo_uid, **_kw):
            inst = g._buscar_instancia(objetivo_uid)
            g.state.mover(inst, Zone.CEMENTERIO, razon="fixture_sale")
            g.state.mover(inst, Zone.LINEA_APOYO, razon="fixture_reingresa",
                          controlador=1)
            g.registrar_habilidades_de(inst)
            g._registrar_y_disparar_etb(inst)
            return {"hecho": True}
        EFECTOS[mover_key] = reingresar
        try:
            source = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
            observer = poner(game, definicion(CardType.TOTEM, excluir=(source.def_id,)),
                             0, Zone.LINEA_APOYO)
            entrant = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                            0, Zone.MANO)
            declarar(game, source, [observa(
                {"v": mover_key, "params": {"objetivo_uid": observer.uid}},
                clave="reingresa_primero", tipos="Aliado",
            )])
            declarar(game, observer, [
                etb(observer, {"v": "generar_oro", "params": {"n": 3}}),
                observa({"v": "generar_oro", "params": {"n": 2}},
                        clave="observa_entrada_reingreso", tipos="Aliado"),
            ])
            game.registro.registrar(observer.uid, Disparador(
                "entrada", "manual_persistente", ["generar_oro"],
                {"n": 2, "frecuencia_entrada": "por_carta",
                 "tipos_entrada": ("Aliado",)},
            ))
            aplicar_entrada(game, [entrant])
            self.assertEqual(game.elecciones[0].n, 3)
            copia_original = observer.identidad_copia
            preparar_orden(game)
            tok0 = token_para(game.elecciones[0], f"UID {source.uid}")
            ordenar(game, game.elecciones[0].orden_etiquetas[tok0])
            while game.elecciones:
                completar_orden_actual(game)
                if (game.elecciones
                        and not game.elecciones[0].candidatos_etiquetas
                        and game.elecciones[0].tipo.value != "orden"):
                    break
            self.assertIs(observer.zona, Zone.LINEA_APOYO)
            self.assertEqual(observer.controller, 1)
            self.assertNotEqual(observer.identidad_copia, copia_original)
            self.assertEqual(len([d for d in game.registro.de(observer.uid)
                                  if d.clave == "manual_persistente"]), 1)
            self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
            self.assertEqual(game.state.jugadores[1].oro_virtual, 3)
            self.assertEqual(len(eventos(game, "etb_dispara")), 1)
            self.assertEqual(len(eventos(game, "entrada_efecto")), 3)
        finally:
            if previo is None:
                EFECTOS.pop(mover_key, None)
            else:
                EFECTOS[mover_key] = previo

    def test_13_prohibicion_antes_del_evento_suprime_observador(self):
        game = nueva()
        observer = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(observer.def_id,)),
            0, Zone.MANO)
        declarar(game, observer, [observa(
            {"v": "generar_oro", "params": {"n": 5}},
            clave="suprimido", tipos="Aliado",
        )])
        from myl.engine.continuas import _Declaracion
        veto = poner(game, definicion(CardType.TOTEM, excluir=(observer.def_id,)),
                     1, Zone.LINEA_APOYO)
        game.restricciones_declaradas[veto.def_id] = [_Declaracion(
            clave="fixture_silencio_disparo", texto="no dispara",
            condiciones=[], efectos=[], objetivo="aliado", prohibe="disparar",
        )]
        aplicar_entrada(game, [entrante])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(len(eventos(game, "entrada_dispara")), 1)
        self.assertTrue(eventos(game, "entrada_dispara")[0].datos["suprimida"])

    def test_14_cambio_de_supresion_despues_de_capturar_no_cancela_tarea(self):
        game = nueva()
        observer = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        otro = poner(game, definicion(CardType.ALIADO, excluir=(observer.def_id,)),
                     0, Zone.LINEA_DEFENSA)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(observer.def_id, otro.def_id)),
            0, Zone.MANO)
        declarar(game, observer, [observa(
            {"v": "generar_oro", "params": {"n": 4}},
            clave="capturado_previo", tipos="Aliado",
        )])
        declarar(game, otro, [observa(
            {"v": "generar_oro", "params": {"n": 1}},
            clave="ordenador", tipos="Aliado",
        )])
        aplicar_entrada(game, [entrante])
        from myl.engine.continuas import _Declaracion
        game.restricciones_declaradas[otro.def_id] = [_Declaracion(
            clave="silencio_tardio", texto="silencia",
            condiciones=[], efectos=[], objetivo="aliado", prohibe="disparar",
        )]
        preparar_orden(game)
        tok = token_para(game.elecciones[0], "capturado_previo")
        other = token_para(game.elecciones[0], "ordenador")
        ordenar(game, game.elecciones[0].orden_etiquetas[tok],
                game.elecciones[0].orden_etiquetas[other])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)

    def test_15_eleccion_privada_interna_mantiene_aislamiento(self):
        game = nueva()
        observer = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                         0, Zone.MANO)
        ocultas = [poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
                   for _ in range(3)]
        declarar(game, observer, [observa(
            {"v": "buscar", "params": {"n": 1, "desde": "castillo",
                                           "destino": "mano",
                                           "filtro": "aliado"}},
            clave="buscar_privado", tipos="Aliado",
        )])
        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrante.uid, "desde": "mano",
        }}], 0)
        self.assertTrue(game.elecciones)
        serial_antes = repr(game.eventos_publicos())
        serial_rival_antes = repr(game.eventos_para(1))
        for carta in ocultas:
            # Se compara con limite de digitos: un uid corto ("103") aparece
            # como substring de un def_id ("21031") sin ser una fuga.
            patron = r"(?<!\d)%d(?!\d)" % carta.uid
            self.assertIsNone(re.search(patron, serial_antes))
            self.assertIsNone(re.search(patron, serial_rival_antes))
        token = game.elecciones[0].candidatos[0]
        # Solo la habilidad tiene que completar su selección; las UID elegibles
        # no aparecen en los eventos públicos ni en la vista del rival.
        game.aplicar(Action.elegir_cartas((token,)))
        serial_publico = repr(game.eventos_publicos())
        serial_rival = repr(game.eventos_para(1))
        for carta in ocultas:
            patron = r"(?<!\d)%d(?!\d)" % carta.uid
            if carta.uid == token:
                # Buscar revela la carta que el jugador selecciono; las demas
                # cartas ocultas deben seguir ausentes de ambas vistas.
                self.assertIsNotNone(re.search(patron, serial_publico))
                continue
            self.assertIsNone(re.search(patron, serial_publico))
            self.assertIsNone(re.search(patron, serial_rival))

    def test_16_poner_en_oro_pagado_reutiliza_despacho_de_entrada(self):
        game = nueva()
        observer = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        oro = poner(game, definicion_sin_programa(game, CardType.ORO),
                    0, Zone.MANO)
        declarar(game, observer, [observa(
            {"v": "generar_oro", "params": {"n": 3}},
            clave="oro_pagado_observado", tipos="Oro",
        )])
        resultado = poner_en_oro_pagado(
            game, 0, carta=oro.uid, desde="mano",
        )
        completar_orden_actual(game)
        self.assertTrue(resultado["puesta"])
        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(eventos(game, "entrada_dispara")), 1)

    def test_17_entrada_anidada_reanuda_tareas_y_exterior_una_vez(self):
        game = nueva()
        obs = poner(game, definicion(CardType.TOTEM), 0, Zone.LINEA_APOYO)
        first = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                      0, Zone.MANO)
        second = poner(game, definicion_sin_programa(game, CardType.TOTEM),
                       0, Zone.CEMENTERIO)
        declarar(game, obs, [observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="solo_aliado", tipos="Aliado",
        )])
        declarar(game, first, [etb(first, {
            "v": "poner_en_juego", "params": {
                "carta": second.uid, "desde": "cementerio",
            },
        })])
        exterior = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": first.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 11}},
        ], 0)
        self.assertIs(first.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(game.elecciones)
        completar_orden_actual(game)
        self.assertIs(second.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 13)
        self.assertFalse(game.elecciones)
        self.assertFalse(exterior.get("errores"))

    def test_18_sin_coste_jugada_barajado_azar_y_compatibilidad_de_lotes(self):
        game = nueva()
        before_rng = game.rng.getstate()
        entrant = poner(game, definicion(CardType.ALIADO), 0, Zone.MANO)
        aplicar_entrada(game, [entrant])
        self.assertEqual(game.rng.getstate(), before_rng)
        self.assertFalse(eventos(game, "carta_jugada"))
        self.assertFalse(eventos(game, "oro_pagado"))
        self.assertFalse(eventos(game, "barajar_castillo"))

    def test_19_bloques_solo_activo_solo_oponente_y_ambos(self):
        for presentes, esperado in (("activo", [0]), ("oponente", [1]),
                                    ("ambos", [0, 1])):
            with self.subTest(presentes=presentes):
                game = nueva(seed=84190 + len(presentes))
                fuentes = []
                if presentes in ("activo", "ambos"):
                    fuentes.append(poner(
                        game, definicion(CardType.TOTEM), 0,
                        Zone.LINEA_APOYO,
                    ))
                if presentes in ("oponente", "ambos"):
                    fuentes.append(poner(
                        game, definicion(CardType.TOTEM,
                                         excluir=tuple(f.def_id for f in fuentes)),
                        1, Zone.LINEA_APOYO,
                    ))
                for fuente in fuentes:
                    declarar(game, fuente, [observa(
                        {"v": "generar_oro", "params": {"n": 1}},
                        clave=f"control:{fuente.controller}", tipos="Aliado",
                    )])
                aliado = poner(game, definicion_sin_programa(
                    game, CardType.ALIADO), 0, Zone.MANO)
                aplicar_programa(game, [{"v": "poner_en_juego", "params": {
                    "carta": aliado.uid, "desde": "mano",
                }}], 0)
                while game.elecciones:
                    completar_orden_actual(game)
                self.assertEqual([e.jugador for e in eventos(
                    game, "entrada_dispara")], esperado)
                self.assertEqual(sum(p.oro_virtual for p in game.state.jugadores),
                                 len(esperado))

    def test_20_requisitos_expresos_de_control_e_interaccion_de_fuente(self):
        cambio_key = "_test_p4_cambiar_control_sin_cambiar_copia"
        interact_key = "_test_p4_proteger_fuente_capturada"
        previos = {k: EFECTOS.get(k) for k in (cambio_key, interact_key)}

        def cambiar_control(g, _j, *, fuente_uid, **_kw):
            fuente = g._buscar_instancia(fuente_uid)
            fuente.controller = 1
            return {"hecho": True}

        def proteger(g, _j, *, fuente_uid, **_kw):
            fuente = g._buscar_instancia(fuente_uid)
            fuente.jugandose = True
            return {"hecho": True}

        EFECTOS[cambio_key] = cambiar_control
        EFECTOS[interact_key] = proteger
        try:
            for clave, mutador in (("fuente_controlada", cambio_key),
                                   ("fuente_interactuable", interact_key)):
                with self.subTest(condicion=clave):
                    game = nueva(seed=84200 + len(clave))
                    primero = poner(game, definicion(CardType.TOTEM), 0,
                                    Zone.LINEA_APOYO)
                    segundo = poner(
                        game, definicion(CardType.TOTEM,
                                         excluir=(primero.def_id,)), 0,
                        Zone.LINEA_APOYO,
                    )
                    entrante = poner(game, definicion_sin_programa(
                        game, CardType.ALIADO), 0, Zone.MANO)
                    declarar(game, primero, [observa(
                        {"v": mutador, "params": {"fuente_uid": segundo.uid}},
                        clave=f"muta:{clave}", tipos="Aliado",
                    )])
                    declarar(game, segundo, [observa(
                        {"op": "secuencia", "pasos": [
                            {"op": "si", "condicion": {"t": clave},
                             "entonces": [{"v": "generar_oro",
                                           "params": {"n": 100}}]},
                            {"v": "generar_oro", "params": {"n": 3}},
                        ]}, clave=f"condicion:{clave}", tipos="Aliado",
                    )])
                    identidad_capturada = game.state.identidad_copia(segundo)
                    aplicar_entrada(game, [entrante])
                    preparar_orden(game)
                    tok_muta = token_para(game.elecciones[0], f"muta:{clave}")
                    tok_cond = token_para(game.elecciones[0], f"condicion:{clave}")
                    ordenar(game, game.elecciones[0].orden_etiquetas[tok_muta],
                            game.elecciones[0].orden_etiquetas[tok_cond])
                    self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
                    self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
                    if clave == "fuente_controlada":
                        self.assertEqual(segundo.controller, 1)
                        self.assertIs(segundo.zona, Zone.LINEA_APOYO)
                    else:
                        self.assertTrue(segundo.jugandose)
                        self.assertEqual(segundo.identidad_copia,
                                         identidad_capturada)
        finally:
            for clave, previo in previos.items():
                if previo is None:
                    EFECTOS.pop(clave, None)
                else:
                    EFECTOS[clave] = previo

    def test_21_accion_capturada_no_redirige_fuente_reingresada_por_uid_o_ref(self):
        sacar_key = "_test_p4_sacar_y_reingresar_fuente"
        previo = EFECTOS.get(sacar_key)

        def sacar_reingresar(g, _j, *, objetivo_uid, **_kw):
            fuente = g._buscar_instancia(objetivo_uid)
            g.state.mover(fuente, Zone.CEMENTERIO, razon="p4_sale")
            g.state.mover(fuente, Zone.LINEA_DEFENSA, razon="p4_reingresa")
            g.state.mover(fuente, Zone.CEMENTERIO, razon="p4_sale_de_nuevo")
            return {"hecho": True}

        EFECTOS[sacar_key] = sacar_reingresar
        try:
            for forma in ("uid", "referencia"):
                with self.subTest(forma=forma):
                    game = nueva(seed=84210 + len(forma))
                    mover = poner(game, definicion(CardType.TOTEM), 0,
                                  Zone.LINEA_APOYO)
                    fuente = poner(
                        game, definicion(CardType.ALIADO,
                                         excluir=(mover.def_id,)), 0,
                        Zone.LINEA_DEFENSA,
                    )
                    entrante = poner(game, definicion_sin_programa(
                        game, CardType.ALIADO,
                        excluir=(mover.def_id, fuente.def_id)),
                        0, Zone.MANO)
                    objetivo = fuente.uid if forma == "uid" else fuente
                    declarar(game, mover, [observa(
                        {"v": sacar_key,
                         "params": {"objetivo_uid": fuente.uid}},
                        clave="cambia_copia", tipos="Aliado",
                    )])
                    declarar(game, fuente, [observa(
                        {"op": "secuencia", "pasos": [
                            {"v": "poner_en_juego", "params": {
                                "carta": objetivo, "desde": "cementerio",
                            }},
                            {"v": "generar_oro", "params": {"n": 100}},
                        ]}, clave="no_afectar_copia_nueva", tipos="Aliado",
                    )])
                    exterior = aplicar_programa(game, [
                        {"v": "poner_en_juego", "params": {
                            "carta": entrante.uid, "desde": "mano",
                        }},
                        {"v": "generar_oro", "params": {"n": 50}},
                    ], 0)
                    identidad = fuente.identidad_copia
                    preparar_orden(game)
                    original = game.elecciones[0]
                    tok = token_para(original, "cambia_copia")
                    game.aplicar(Action.elegir_orden(tok))
                    completar_orden_actual(game)
                    self.assertIs(fuente.zona, Zone.CEMENTERIO)
                    self.assertNotEqual(fuente.identidad_copia, identidad)
                    self.assertEqual(game.state.jugadores[0].oro_virtual, 50)  # ECL-017 Q1: el exterior corre antes que los ETB
                    efectos = eventos(game, "entrada_efecto")
                    tarea = next(e for e in efectos
                                 if e.datos.get("clave") == "no_afectar_copia_nueva")
                    self.assertTrue(tarea.datos.get("errores"))
                    self.assertFalse(game.elecciones)
                    self.assertFalse([e for e in game.state.log.events
                                      if e.tipo == "mover"
                                      and e.datos.get("carta") == fuente.uid
                                      and e.datos.get("razon") == "poner_en_juego_por_efecto"])
        finally:
            if previo is None:
                EFECTOS.pop(sacar_key, None)
            else:
                EFECTOS[sacar_key] = previo

    def test_22_error_aborto_y_derrota_cortan_cada_bloque(self):
        aborto_key = "_test_p4_abortar_bloque"
        derrota_key = "_test_p4_derrotar_bloque"
        previos = {k: EFECTOS.get(k) for k in (aborto_key, derrota_key)}
        EFECTOS[aborto_key] = lambda _g, _j, **_kw: {"abortar": True}

        def derrotar(g, jugador, **_kw):
            g.state.ganador = g.state.rival(jugador)
            return {"hecho": True}

        EFECTOS[derrota_key] = derrotar
        try:
            for bloque, tipo in (("activo", "error"), ("activo", "aborto"),
                                 ("activo", "derrota"), ("oponente", "error"),
                                 ("oponente", "aborto"), ("oponente", "derrota")):
                with self.subTest(bloque=bloque, tipo=tipo):
                    game = nueva(seed=84230 + len(bloque) + len(tipo))
                    good_controller = 1 if bloque == "activo" else 0
                    bad_controller = 0 if bloque == "activo" else 1
                    bueno = poner(game, definicion(CardType.TOTEM),
                                  good_controller, Zone.LINEA_APOYO)
                    malo = poner(game, definicion(
                        CardType.TOTEM, excluir=(bueno.def_id,)),
                        bad_controller, Zone.LINEA_APOYO)
                    entrante = poner(game, definicion_sin_programa(
                        game, CardType.ALIADO), 0, Zone.MANO)
                    declarar(game, bueno, [observa(
                        {"v": "generar_oro", "params": {"n": 8}},
                        clave="bloque_bueno", tipos="Aliado",
                    )])
                    paso_malo = (
                        {"v": "generar_oro", "params": {"n": -1}}
                        if tipo == "error" else
                        {"v": aborto_key if tipo == "aborto" else derrota_key}
                    )
                    declarar(game, malo, [observa(
                        paso_malo, clave="bloque_cortado", tipos="Aliado",
                    )])
                    aplicar_programa(game, [
                        {"v": "poner_en_juego", "params": {
                            "carta": entrante.uid, "desde": "mano",
                        }},
                        {"v": "generar_oro", "params": {"n": 16}},
                    ], 0)
                    completar_orden_actual(game)
                    if game.elecciones:
                        completar_orden_actual(game)
                    oro_bueno = game.state.jugadores[good_controller].oro_virtual
                    self.assertEqual(oro_bueno, 0 if bloque == "activo" else 24)  # ECL-017 Q1: el exterior corre antes que los ETB
                    self.assertEqual(game.state.jugadores[bad_controller].oro_virtual, 16 if bloque == "activo" else 0)  # ECL-017 Q1: el exterior corre antes que los ETB
                    self.assertEqual(game.state.ganador is not None,
                                     tipo == "derrota")
                    self.assertFalse(game.elecciones)
        finally:
            for clave, previo in previos.items():
                if previo is None:
                    EFECTOS.pop(clave, None)
                else:
                    EFECTOS[clave] = previo

    def test_23_elegir_mano_privada_no_publica_candidatas_en_el_log(self):
        game = nueva()
        observer = poner(game, definicion(CardType.TOTEM), 0,
                         Zone.LINEA_APOYO)
        entrant = poner(game, definicion_sin_programa(
            game, CardType.TOTEM, excluir=(observer.def_id,)),
            0, Zone.MANO)
        candidata_a = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        candidata_b = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(candidata_a.def_id,)),
            0, Zone.MANO)
        declarar(game, observer, [observa(
            {"v": "poner_en_juego", "params": {
                "n": 1, "desde": "mano",
            }}, clave="elige_mano", tipos="Tótem",
        )])
        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrant.uid, "desde": "mano",
        }}], 0)
        completar_orden_actual(game)
        pendiente = game.elecciones[0]
        self.assertTrue(pendiente.privada)
        self.assertEqual(set(pendiente.candidatos),
                         {candidata_a.uid, candidata_b.uid})
        publico = repr(game.eventos_publicos())
        rival = repr(game.eventos_para(1))
        for uid in (candidata_a.uid, candidata_b.uid):
            self.assertNotIn(str(uid), publico)
            self.assertNotIn(str(uid), rival)
        self.assertEqual(set(game.elecciones_para(0)[0].candidatos),
                         {candidata_a.uid, candidata_b.uid})

    def test_24_ordena_todas_las_tareas_activas_antes_del_bloque_rival(self):
        game = nueva()
        fuentes = [poner(game, definicion(CardType.TOTEM), 0,
                         Zone.LINEA_APOYO)]
        for indice in range(2):
            fuentes.append(poner(
                game, definicion(CardType.TOTEM,
                                 excluir=tuple(f.def_id for f in fuentes)),
                0, Zone.LINEA_APOYO,
            ))
        rival = poner(game, definicion(CardType.TOTEM,
                                       excluir=tuple(f.def_id for f in fuentes)),
                      1, Zone.LINEA_APOYO)
        carta = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                      0, Zone.MANO)
        for i, fuente in enumerate(fuentes):
            declarar(game, fuente, [observa(
                {"v": "generar_oro", "params": {"n": i + 1}},
                clave=f"activo_{i + 1}", tipos="Aliado",
            )])
        declarar(game, rival, [
            observa({"v": "generar_oro", "params": {"n": 8}},
                    clave="rival_1", tipos="Aliado"),
            observa({"v": "generar_oro", "params": {"n": 16}},
                    clave="rival_2", tipos="Aliado"),
        ])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": carta.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 32}},
        ], 0)

        orden = game.elecciones[0]
        self.assertEqual(orden.jugador, 0)
        self.assertEqual(orden.tipo.value, "orden")
        self.assertEqual(len(orden.candidatos), 3)
        self.assertEqual(set(orden.candidatos), set(orden.orden_etiquetas))
        self.assertFalse(eventos(game, "entrada_dispara"))
        # No existe una fase para omitir tareas obligatorias.
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(()))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((999999,)))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((orden.candidatos[0],)))
        self.assertIs(game.elecciones[0], orden)
        self.assertFalse(eventos(game, "entrada_efecto"))
        # Orden directo elegido de forma distinta a captura, con las tres
        # tareas activas incluidas.
        ordenadas = tuple(token_para(orden, nombre)
                          for nombre in ("activo_3", "activo_1", "activo_2"))
        for token in ordenadas:
            game.aplicar(Action.elegir_orden(token))
        # Solo entonces comienza el bloque rival; sus dos tareas obligatorias
        # y el programa exterior siguen esperando.
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.elecciones[0].tipo.value, "orden")
        self.assertEqual(len(game.elecciones[0].candidatos), 2)
        ejecutadas_p0 = [e.datos["clave"] for e in eventos(game, "entrada_efecto")]
        self.assertEqual(ejecutadas_p0, ["activo_3", "activo_1", "activo_2"])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 38)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        rival_orden = game.elecciones[0]
        tokens_rivales = {
            nombre: token_para(rival_orden, nombre)
            for nombre in ("rival_2", "rival_1")
        }
        game.aplicar(Action.elegir_orden(tokens_rivales["rival_2"]))
        game.aplicar(Action.elegir_orden(tokens_rivales["rival_1"]))
        claves = [e.datos["clave"] for e in eventos(game, "entrada_efecto")]
        self.assertEqual(claves, [
            "activo_3", "activo_1", "activo_2", "rival_2", "rival_1",
        ])
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 38)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 24)

    def test_25_no_se_pueden_omitir_bloques_obligatorios_y_el_exterior_espera(self):
        game = nueva()
        fuentes = []
        for jugador in (0, 0, 1, 1):
            fuente = poner(
                game,
                definicion(CardType.TOTEM,
                           excluir=tuple(f.def_id for f in fuentes)),
                jugador, Zone.LINEA_APOYO,
            )
            fuentes.append(fuente)
        carta = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                      0, Zone.MANO)
        for i, fuente in enumerate(fuentes):
            declarar(game, fuente, [observa(
                {"v": "generar_oro", "params": {"n": i + 1}},
                clave=f"bloque_{i}", tipos="Aliado",
            )])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": carta.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 20}},
        ], 0)
        activo = game.elecciones[0]
        self.assertEqual(activo.jugador, 0)
        self.assertEqual(activo.tipo.value, "orden")
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(()))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((activo.candidatos[0],)))
        self.assertIs(game.elecciones[0], activo)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 20)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(eventos(game, "entrada_efecto"), [])
        orden_activo = {
            nombre: token_para(activo, nombre)
            for nombre in ("bloque_1", "bloque_0")
        }
        game.aplicar(Action.elegir_orden(orden_activo["bloque_1"]))
        game.aplicar(Action.elegir_orden(orden_activo["bloque_0"]))
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.elecciones[0].tipo.value, "orden")
        self.assertEqual(game.state.jugadores[0].oro_virtual, 23)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "entrada_efecto")],
            ["bloque_1", "bloque_0"],
        )
        orden_rival = {
            nombre: token_para(game.elecciones[0], nombre)
            for nombre in ("bloque_3", "bloque_2")
        }
        game.aplicar(Action.elegir_orden(orden_rival["bloque_3"]))
        game.aplicar(Action.elegir_orden(orden_rival["bloque_2"]))
        self.assertFalse(game.elecciones)
        self.assertEqual([e.datos["clave"] for e in eventos(
            game, "entrada_efecto")], [
                "bloque_1", "bloque_0", "bloque_3", "bloque_2",
            ])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 23)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 7)

    def test_26_resto_del_etb_termina_antes_del_siguiente_disparador(self):
        game = nueva()
        a = poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO)
        b = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(a.def_id,)), 0, Zone.MANO)
        objetivos = [poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.MANO) for _ in range(2)]
        declarar(game, a, [etb(
            a,
            {"v": "poner_en_oro_pagado", "params": {
                "n": 1, "desde": "mano", "filtro": "Tótem",
            }},
            {"v": "generar_oro", "params": {"n": 4}},
        )])
        declarar(game, b, [etb(
            b, {"v": "generar_oro", "params": {"n": 8}},
        )])

        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 2, "desde": "mano", "seleccion": (a.uid, b.uid),
            }},
            {"v": "generar_oro", "params": {"n": 16}},
        ], 0)
        orden = game.elecciones[0]
        token_a = token_para(orden, f"UID {a.uid}")
        token_b = token_para(orden, f"UID {b.uid}")
        game.aplicar(Action.elegir_orden(token_a))
        game.aplicar(Action.elegir_orden(token_b))

        self.assertEqual(game.elecciones[0].clave,
                         "poner_en_oro_pagado:0:seleccion")
        self.assertEqual(game.state.jugadores[0].oro_virtual, 16)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual([e.datos["cantidad"] for e in eventos(
            game, "oro_virtual_generado")], [16])
        game.aplicar(Action.elegir_cartas((objetivos[0].uid,)))

        cantidades = [e.datos["cantidad"] for e in eventos(
            game, "oro_virtual_generado")]
        self.assertEqual(cantidades, [16, 4, 8])
        self.assertFalse(game.elecciones)
        self.assertIs(objetivos[0].zona, Zone.ORO_PAGADO)
        self.assertIs(objetivos[1].zona, Zone.MANO)

    def test_27_tareas_obligatorias_no_se_pueden_omitir(self):
        for activo in (0, 1):
            for omision in ((), ("obligatorio_a",)):
                with self.subTest(activo=activo, omision=omision):
                    game = nueva(84270 + activo * 10 + len(omision))
                    game.state.turno_de = activo
                    game.state.activo = activo
                    game.state.inactivo = 1 - activo
                    da = definicion_sin_programa(game, CardType.ALIADO)
                    db = definicion_sin_programa(
                        game, CardType.ALIADO, excluir=(da.id,),
                    )
                    a = poner(game, da, activo, Zone.MANO)
                    b = poner(game, db, activo, Zone.MANO)
                    declarar(game, a, [etb(
                        a, {"v": "generar_oro", "params": {"n": 1}},
                        clave="obligatorio_a",
                    )])
                    declarar(game, b, [etb(
                        b, {"v": "generar_oro", "params": {"n": 2}},
                        clave="obligatorio_b",
                    )])

                    aplicar_programa(game, [
                        {"v": "poner_en_juego", "params": {
                            "n": 2, "desde": "mano",
                            "seleccion": (a.uid, b.uid),
                        }},
                        {"v": "generar_oro", "params": {"n": 8}},
                    ], activo)

                    pendiente = game.elecciones[0]
                    if pendiente.tipo.value == "cartas":
                        tokens_vistos = {
                            nombre: token_para(pendiente, nombre)
                            for nombre in ("obligatorio_a", "obligatorio_b")
                        }
                        propuesta_vieja = (() if not omision else
                                           (tokens_vistos[omision[0]],))
                        game.aplicar(Action.elegir_cartas(propuesta_vieja))
                        if propuesta_vieja and game.elecciones:
                            game.aplicar(Action.elegir_cartas(propuesta_vieja))
                        # Reproducción previa: el selector permite omitir
                        # tareas aún no declaradas opcionales y solo suma
                        # 8 (vacía) o 9 (A sola), no los 11 obligatorios.
                        self.assertEqual(
                            game.state.jugadores[activo].oro_virtual, 11,
                        )
                        continue

                    self.assertEqual(pendiente.tipo.value, "orden")
                    tokens = {
                        nombre: token_para(pendiente, nombre)
                        for nombre in ("obligatorio_a", "obligatorio_b")
                    }
                    propuesta = (() if not omision else
                                 (tokens[omision[0]],))
                    # Una elección de subconjunto permitiría omitir un ETB
                    # obligatorio: rechazar esa acción sin avanzar el evento.
                    with self.assertRaises(GameError):
                        game.aplicar(Action.elegir_cartas(propuesta))
                    self.assertIs(game.elecciones[0], pendiente)
                    self.assertEqual(game.state.jugadores[activo].oro_virtual, 8)  # ECL-017 Q1: el exterior corre antes que los ETB
                    self.assertEqual(eventos(game, "etb_efecto"), [])

                    for nombre in ("obligatorio_b", "obligatorio_a"):
                        game.aplicar(Action.elegir_orden(tokens[nombre]))
                    self.assertFalse(game.elecciones)
                    self.assertEqual(
                        game.state.jugadores[activo].oro_virtual, 11,
                    )
                    self.assertEqual(
                        [e.datos["clave"] for e in eventos(game, "etb_efecto")],
                        ["obligatorio_b", "obligatorio_a"],
                    )
                    self.assertEqual(
                        [e.datos["cantidad"] for e in eventos(
                            game, "oro_virtual_generado",
                        )],
                        [8, 2, 1],  # ECL-017 Q1: el exterior va primero
                    )

    def test_28_bloque_de_tres_exige_orden_completo_y_rechaza_tokens_invalidos(self):
        game = nueva(84299)
        cartas = []
        for indice in range(3):
            exclusiones = tuple(c.def_id for c in cartas)
            carta = poner(
                game,
                definicion_sin_programa(
                    game, CardType.ALIADO, excluir=exclusiones,
                ),
                0, Zone.MANO,
            )
            cartas.append(carta)
            declarar(game, carta, [etb(
                carta, {"v": "generar_oro", "params": {"n": indice + 1}},
                clave=f"obligatoria_{indice + 1}",
            )])

        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "n": 3, "desde": "mano",
                "seleccion": tuple(c.uid for c in cartas),
            }},
            {"v": "generar_oro", "params": {"n": 10}},
        ], 0)
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.tipo.value, "orden")
        tokens = {
            f"obligatoria_{i + 1}": token_para(
                pendiente, f"obligatoria_{i + 1}",
            )
            for i in range(3)
        }

        primero = tokens["obligatoria_2"]
        game.aplicar(Action.elegir_orden(primero))
        self.assertIs(game.elecciones[0], pendiente)
        self.assertEqual(tuple(pendiente.eleccion_uids), (primero,))
        self.assertEqual(eventos(game, "etb_efecto"), [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 10)  # ECL-017 Q1: el exterior corre antes que los ETB
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_orden(primero))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_orden(999999))
        self.assertIs(game.elecciones[0], pendiente)
        self.assertEqual(tuple(pendiente.eleccion_uids), (primero,))

        for clave in ("obligatoria_3", "obligatoria_1"):
            game.aplicar(Action.elegir_orden(tokens[clave]))
        self.assertFalse(game.elecciones)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "etb_efecto")],
            ["obligatoria_2", "obligatoria_3", "obligatoria_1"],
        )
        self.assertEqual(game.state.jugadores[0].oro_virtual, 16)

    def test_29_opcionalidad_mal_tipada_se_rechaza_sin_mutar(self):
        game = nueva(84300)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        declaracion = etb(
            fuente, {"v": "generar_oro", "params": {"n": 1}},
        )
        declaracion["opcional"] = "si"
        game.habilidades[fuente.def_id] = {
            "nombre": "Fixture de opcionalidad mal tipada",
            "programa": [declaracion], "completo": False,
            "completo_carta": False,
        }
        identidad = fuente.identidad_copia
        siguiente = game.state._siguiente_identidad_copia
        log = tuple(game.state.log.events)
        registro = tuple(game.registro.de(fuente.uid))

        with self.assertRaisesRegex(GameError, "opcional.*booleano"):
            game.registrar_habilidades_de(fuente)

        self.assertIsNone(identidad)
        self.assertIsNone(fuente.identidad_copia)
        self.assertEqual(game.state._siguiente_identidad_copia, siguiente)
        self.assertEqual(tuple(game.state.log.events), log)
        self.assertEqual(tuple(game.registro.de(fuente.uid)), registro)

    def test_30_opcional_unica_exige_decision_y_puede_aceptarse(self):
        game = nueva(84301)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 3}},
            clave="opcional_unica", tipos="Aliado",
        )
        declaracion["opcional"] = True
        declarar(game, fuente, [declaracion])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrante.uid, "desde": "mano",
        }}], 0)

        self.assertEqual(len(game.elecciones), 1)
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.tipo.value, "cartas")
        self.assertEqual(pendiente.jugador, 0)
        self.assertEqual(len(pendiente.candidatos), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertFalse(eventos(game, "entrada_efecto"))

        game.aplicar(Action.elegir_cartas(pendiente.candidatos))

        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(eventos(game, "entrada_efecto")), 1)

    def test_31_opcional_unica_puede_omitirse_sin_iniciar_tarea(self):
        game = nueva(84302)
        observer = poner(game, definicion(CardType.TOTEM), 0,
                         Zone.LINEA_APOYO)
        entrant = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 7}},
            clave="opcional_omitida", tipos="Aliado",
        )
        declaracion["opcional"] = True
        declarar(game, observer, [declaracion])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrant.uid, "desde": "mano",
        }}], 0)
        pendiente = game.elecciones[0]
        candidatos = tuple(pendiente.candidatos)
        self.assertEqual(len(candidatos), 1)
        game.aplicar(Action.elegir_cartas(()))

        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertFalse(eventos(game, "entrada_efecto"))
        self.assertNotIn("opcional_omitida", observer.habilidades_usadas)

        # Omitir termina esta oportunidad, pero otra entrada es un evento nuevo.
        siguiente = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": siguiente.uid, "desde": "mano",
        }}], 0)
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas(game.elecciones[0].candidatos))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertEqual(len(eventos(game, "entrada_efecto")), 1)

    def test_32_declaracion_mixta_exige_obligatoria_y_ordena_aceptadas(self):
        game = nueva(84303)
        obligatorio = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        opcional = poner(game, definicion(
            CardType.TOTEM, excluir=(obligatorio.def_id,)), 0,
            Zone.LINEA_APOYO)
        entrant = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declarar(game, obligatorio, [observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="obligatoria", tipos="Aliado",
        )])
        declaracion_opcional = observa(
            {"v": "generar_oro", "params": {"n": 3}},
            clave="opcional", tipos="Aliado",
        )
        declaracion_opcional["opcional"] = True
        declarar(game, opcional, [declaracion_opcional])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrant.uid, "desde": "mano",
        }}], 0)
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.minimo, 1)
        self.assertEqual(pendiente.maximo, 2)
        tokens = {texto: token_para(pendiente, texto)
                  for texto in ("obligatoria", "opcional")}
        antes_log = tuple(game.state.log.events)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((tokens["opcional"],)))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas(()))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((999999,)))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((
                tokens["obligatoria"], tokens["obligatoria"],
            )))
        self.assertIs(game.elecciones[0], pendiente)
        self.assertEqual(tuple(pendiente.eleccion_uids), ())
        self.assertEqual(tuple(game.state.log.events), antes_log)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)

        # Acepta ambas tareas; su orden sigue siendo una decisión separada.
        game.aplicar(Action.elegir_cartas(
            (tokens["obligatoria"], tokens["opcional"]),
        ))
        orden = game.elecciones[0]
        self.assertEqual(orden.tipo.value, "orden")
        self.assertEqual(set(orden.candidatos), set(tokens.values()))
        orden_opcional = tokens["opcional"]
        orden_obligatoria = tokens["obligatoria"]
        game.aplicar(Action.elegir_orden(orden_opcional))
        game.aplicar(Action.elegir_orden(orden_obligatoria))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 5)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "entrada_efecto")],
            ["opcional", "obligatoria"],
        )

    def test_33_dos_costes_declarables_comparten_recurso_y_segundo_se_descarta(self):
        game = nueva(84304)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        fuentes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.CEMENTERIO),
            poner(game, definicion_sin_programa(
                game, CardType.TOTEM), 0, Zone.CEMENTERIO),
        ]
        claves = ("coste_primero", "coste_segundo")
        for fuente, clave, cantidad_oro in zip(fuentes, claves, (2, 5)):
            declaracion = etb(
                fuente,
                {"op": "pagar_coste_disparador"},
                {"v": "generar_oro", "params": {"n": cantidad_oro}},
                clave=clave,
            )
            declaracion["coste"] = {
                "tipo": "accion", "accion": "descartar", "n": 1,
            }
            declaracion["una_vez_por_turno"] = True
            declarar(game, fuente, [declaracion])

        poner_en_juego(
            game, 0, n=2, desde="cementerio",
            seleccion=tuple(f.uid for f in fuentes),
        )
        self.assertEqual(len(game.elecciones), 1)
        orden = game.elecciones[0]
        self.assertEqual(orden.tipo.value, "orden")
        tokens = {clave: token_para(orden, clave) for clave in claves}
        game.aplicar(Action.elegir_orden(tokens[claves[0]]))
        game.aplicar(Action.elegir_orden(tokens[claves[1]]))

        self.assertFalse(game.elecciones)
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertIn(claves[0], fuentes[0].habilidades_usadas)
        self.assertNotIn(claves[1], fuentes[1].habilidades_usadas)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "etb_efecto")],
            [claves[0]],
        )

    def test_34_modo_se_decide_antes_del_coste_y_pago_suspendido_reanuda_una_vez(self):
        game = nueva(84305)
        recurso_a = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recurso_b = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(recurso_a.def_id,)),
            0, Zone.MANO)
        fuente = poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.CEMENTERIO)
        declaracion = etb(
            fuente,
            {"op": "elegir_entre", "clave": "modo_paladin", "opciones": [
                {"clave": "generar", "pasos": [
                    {"op": "pagar_coste_disparador"},
                    {"v": "generar_oro", "params": {"n": 4}},
                ]},
                {"clave": "buscar", "pasos": [
                    {"op": "pagar_coste_disparador"},
                    {"v": "generar_oro", "params": {"n": 1}},
                ]},
            ]}, clave="paladin_modo",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declaracion["una_vez_por_turno"] = True
        declarar(game, fuente, [declaracion])

        poner_en_juego(game, 0, carta=fuente.uid, desde="cementerio")
        self.assertEqual(len(game.elecciones), 1)
        modo = game.elecciones[0]
        self.assertEqual(modo.tipo.value, "opcion")
        self.assertIn("paladin_modo", fuente.habilidades_usadas)
        self.assertEqual(len(game.state.jugadores[0].mano), 2)
        game.aplicar(Action.elegir_opcion("generar"))

        self.assertEqual(len(game.elecciones), 1)
        pago = game.elecciones[0]
        self.assertEqual(pago.tipo.value, "cartas")
        self.assertTrue(pago.privada)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        elegido = pago.candidatos[0]
        game.aplicar(Action.elegir_cartas((elegido,)))

        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(len(eventos(game, "etb_efecto")), 1)
        self.assertIn("paladin_modo", fuente.habilidades_usadas)

    def test_35_tarea_impagable_al_declarar_no_se_añade_tras_un_robo(self):
        game = nueva(84306)
        robadora = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.CEMENTERIO)
        paladin = poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.CEMENTERIO)
        carta_mazo = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.CASTILLO)
        declaracion_robar = etb(
            robadora, {"v": "robar", "params": {"n": 1}},
            clave="robar_primero",
        )
        declarar(game, robadora, [declaracion_robar])
        declaracion_coste = etb(
            paladin,
            {"op": "pagar_coste_disparador"},
            {"v": "generar_oro", "params": {"n": 9}},
            clave="no_declarable_inicialmente",
        )
        declaracion_coste["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, paladin, [declaracion_coste])

        poner_en_juego(
            game, 0, n=2, desde="cementerio",
            seleccion=(robadora.uid, paladin.uid),
        )

        self.assertIs(carta_mazo.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].mano), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertNotIn("no_declarable_inicialmente",
                         paladin.habilidades_usadas)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "etb_efecto")],
            ["robar_primero"],
        )
        self.assertFalse(game.elecciones)

    def test_36_fallo_posterior_conserva_pago_y_corta_el_exterior(self):
        game = nueva(84307)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        fuente = poner(game, definicion_sin_programa(
            game, CardType.TOTEM), 0, Zone.CEMENTERIO)
        declaracion = etb(
            fuente,
            {"op": "pagar_coste_disparador"},
            {"v": "generar_oro", "params": {"n": -1}},
            clave="pago_antes_de_fallo",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declaracion["una_vez_por_turno"] = True
        declarar(game, fuente, [declaracion])

        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": fuente.uid, "desde": "cementerio",
            }},
            {"v": "generar_oro", "params": {"n": 16}},
        ], 0)

        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertIn("pago_antes_de_fallo", fuente.habilidades_usadas)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 16)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertTrue(resultado.get("errores"))
        self.assertFalse(game.elecciones)
        self.assertEqual(len(eventos(game, "coste_accion")), 1)
        # Solo el Oro del programa exterior (ya ejecutado); el ETB no genera.
        self.assertEqual([e.datos["cantidad"] for e in eventos(
            game, "oro_virtual_generado")], [16])

    def test_37_mixto_puede_omitir_todas_las_opcionales_y_resolver_obligatoria(self):
        game = nueva(84308)
        obligatorio = poner(game, definicion(CardType.TOTEM), 0,
                            Zone.LINEA_APOYO)
        opcional = poner(game, definicion(
            CardType.TOTEM, excluir=(obligatorio.def_id,)), 0,
            Zone.LINEA_APOYO)
        entrant = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        declarar(game, obligatorio, [observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="obligatoria_sola", tipos="Aliado",
        )])
        opt = observa(
            {"v": "generar_oro", "params": {"n": 5}},
            clave="opcional_omitida_mixta", tipos="Aliado",
        )
        opt["opcional"] = True
        declarar(game, opcional, [opt])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrant.uid, "desde": "mano",
        }}], 0)
        pendiente = game.elecciones[0]
        token = token_para(pendiente, "obligatoria_sola")
        game.aplicar(Action.elegir_cartas((token,)))
        self.assertIs(game.elecciones[0], pendiente)
        game.aplicar(Action.elegir_cartas((token,)))

        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "entrada_efecto")],
            ["obligatoria_sola"],
        )

    def test_38_disparador_sin_marcador_recibe_el_defecto_75_y_p1_puede_ser_activo(self):
        game = nueva(84309)
        game.state.turno_de = game.state.activo = 1
        game.state.inactivo = 0
        observer = poner(game, definicion(CardType.TOTEM), 1,
                         Zone.LINEA_APOYO)
        declarar(game, observer, [observa(
            {"v": "generar_oro", "params": {"n": 1}},
            clave="sin_limite", tipos="Aliado",
        )])
        # ECL-011 P2: sin marcador rige el defecto; `observa` fija False.
        game.registro.de(observer.uid)[0].params.pop("una_vez_por_turno")

        entradas = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  1, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 1, Zone.MANO),
        ]
        for entrante in entradas:
            aplicar_programa(game, [{"v": "poner_en_juego", "params": {
                "carta": entrante.uid, "desde": "mano",
            }}], 1)

        self.assertEqual(game.state.jugadores[1].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "entrada_efecto")), 1)
        self.assertIn("sin_limite", observer.habilidades_usadas)

    def test_39_dos_costes_compartidos_con_dos_recursos_resuelven_ambos(self):
        game = nueva(84310)
        recursos = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO),
        ]
        fuentes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.CEMENTERIO),
            poner(game, definicion_sin_programa(
                game, CardType.TOTEM), 0, Zone.CEMENTERIO),
        ]
        claves = ("coste_legal_1", "coste_legal_2")
        for fuente, clave, cantidad_oro in zip(fuentes, claves, (2, 5)):
            declaracion = etb(
                fuente,
                {"op": "pagar_coste_disparador"},
                {"v": "generar_oro", "params": {"n": cantidad_oro}},
                clave=clave,
            )
            declaracion["coste"] = {
                "tipo": "accion", "accion": "descartar", "n": 1,
            }
            declaracion["una_vez_por_turno"] = True
            declarar(game, fuente, [declaracion])

        poner_en_juego(
            game, 0, n=2, desde="cementerio",
            seleccion=tuple(f.uid for f in fuentes),
        )
        orden = game.elecciones[0]
        tokens = {clave: token_para(orden, clave) for clave in claves}
        game.aplicar(Action.elegir_orden(tokens[claves[1]]))
        game.aplicar(Action.elegir_orden(tokens[claves[0]]))
        # La primera tarea debe pedir UID explícita entre las dos cartas; al
        # reanudarse, la segunda usa la única carta restante sin ambigüedad.
        self.assertEqual(game.elecciones[0].tipo.value, "cartas")
        game.aplicar(Action.elegir_cartas(
            (game.elecciones[0].candidatos[0],),
        ))

        self.assertFalse(game.elecciones)
        self.assertTrue(all(r.zona is Zone.CEMENTERIO for r in recursos))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 7)
        self.assertTrue(all(clave in fuente.habilidades_usadas
                            for clave, fuente in zip(claves, fuentes)))
        self.assertEqual(len(eventos(game, "coste_accion")), 2)

    def test_40_observador_una_vez_por_turno_se_compromete_al_iniciar(self):
        game = nueva(84311)
        observer = poner(game, definicion(CardType.TOTEM), 0,
                         Zone.LINEA_APOYO)
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 4}},
            clave="observador_una_vez", tipos="Aliado",
        )
        declaracion["una_vez_por_turno"] = True
        declarar(game, observer, [declaracion])
        entrantes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO),
        ]

        for entrante in entrantes:
            aplicar_programa(game, [{"v": "poner_en_juego", "params": {
                "carta": entrante.uid, "desde": "mano",
            }}], 0)

        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(eventos(game, "entrada_efecto")), 1)
        self.assertIn("observador_una_vez", observer.habilidades_usadas)

    def test_41_consulta_de_coste_declarado_es_pura(self):
        game = nueva(84312)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        for _ in range(2):
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO)
        identidad = game.state.identidad_copia(fuente)
        tarea = {
            "instancia": fuente,
            "uid": fuente.uid,
            "identidad": identidad,
            "controlador": 0,
            "disparador": Disparador(
                "etb", "coste_consultado", [], params={
                    "coste": {
                        "tipo": "accion", "accion": "descartar", "n": 1,
                    },
                    "una_vez_por_turno": True,
                },
            ),
        }
        zonas = tuple(
            (jugador, zona, tuple(jugador.zona(zona)))
            for jugador in game.state.jugadores for zona in Zone
        )
        log = tuple(game.state.log.events)
        rng = game.rng.getstate()
        elecciones = tuple(game.elecciones)
        contador = game.state._siguiente_identidad_copia
        identidades = tuple(
            (c.uid, c.identidad_copia)
            for jugador in game.state.jugadores for c in jugador.todas()
        )

        legal, motivo = game._tarea_disparador_legal(tarea)

        self.assertTrue(legal, motivo)
        self.assertEqual(tuple(
            (jugador, zona, tuple(jugador.zona(zona)))
            for jugador in game.state.jugadores for zona in Zone
        ), zonas)
        self.assertEqual(tuple(game.state.log.events), log)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(tuple(game.elecciones), elecciones)
        self.assertEqual(game.state._siguiente_identidad_copia, contador)
        self.assertEqual(tuple(
            (c.uid, c.identidad_copia)
            for jugador in game.state.jugadores for c in jugador.todas()
        ), identidades)

    def test_42_coste_no_soportado_se_rechaza_antes_de_identidad_o_registro(self):
        game = nueva(84313)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        declaracion = etb(
            fuente, {"v": "generar_oro", "params": {"n": 3}},
            clave="coste_no_soportado",
        )
        # Oleada 1 (D.COSTEDECL) habilita Destruir como coste de disparador y
        # Padre de la Patria, Subir; Buscar no es un coste declarable.
        declaracion["coste"] = {
            "tipo": "accion", "accion": "buscar", "n": 1,
        }
        registro = tuple(game.registro.de(fuente.uid))
        log = tuple(game.state.log.events)
        siguiente = game.state._siguiente_identidad_copia

        with self.assertRaisesRegex(GameError, "coste de disparador provisional"):
            declarar(game, fuente, [declaracion])

        self.assertIsNone(fuente.identidad_copia)
        self.assertEqual(game.state._siguiente_identidad_copia, siguiente)
        self.assertEqual(tuple(game.state.log.events), log)
        self.assertEqual(tuple(game.registro.de(fuente.uid)), registro)

    def test_43_orden_solo_incluye_obligatorias_y_opcionales_aceptadas(self):
        game = nueva(84314)
        obligatoria_a = poner(game, definicion(CardType.TOTEM), 0,
                              Zone.LINEA_APOYO)
        obligatoria_b = poner(game, definicion(
            CardType.TOTEM, excluir=(obligatoria_a.def_id,)), 0,
            Zone.LINEA_APOYO)
        opcional = poner(game, definicion(
            CardType.TOTEM,
            excluir=(obligatoria_a.def_id, obligatoria_b.def_id),
        ), 0, Zone.LINEA_APOYO)
        entrant = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        for fuente, clave, cantidad, es_opcional in (
            (obligatoria_a, "obligatoria_a", 1, False),
            (obligatoria_b, "obligatoria_b", 2, False),
            (opcional, "opcional_omitida", 8, True),
        ):
            tarea = observa(
                {"v": "generar_oro", "params": {"n": cantidad}},
                clave=clave, tipos="Aliado",
            )
            if es_opcional:
                tarea["opcional"] = True
            declarar(game, fuente, [tarea])

        aplicar_programa(game, [{"v": "poner_en_juego", "params": {
            "carta": entrant.uid, "desde": "mano",
        }}], 0)
        declaracion = game.elecciones[0]
        elegidas = (
            token_para(declaracion, "obligatoria_a"),
            token_para(declaracion, "obligatoria_b"),
        )
        game.aplicar(Action.elegir_cartas(elegidas))
        self.assertIs(game.elecciones[0], declaracion)
        game.aplicar(Action.elegir_cartas(elegidas))

        orden = game.elecciones[0]
        self.assertEqual(
            set(orden.candidatos), set(elegidas),
            "ORDEN debe limitarse al subconjunto declarado; no reintroducir "
            "la opcional omitida",
        )
        game.aplicar(Action.elegir_orden(elegidas[0]))
        game.aplicar(Action.elegir_orden(elegidas[1]))

        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(
            [e.datos["clave"] for e in eventos(game, "entrada_efecto")],
            ["obligatoria_a", "obligatoria_b"],
        )

    def test_44_coste_declarado_sin_paso_impide_el_beneficio(self):
        game = nueva(84315)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.CEMENTERIO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(entrante.def_id,)),
            0, Zone.MANO)
        declaracion = etb(
            entrante, {"v": "generar_oro", "params": {"n": 4}},
            clave="coste_omitido",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, entrante, [declaracion])

        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": entrante.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 16}},
        ], 0)

        self.assertEqual(
            game.state.jugadores[0].oro_virtual, 16,  # ECL-017 Q1: el exterior corre antes que los ETB
            "el ETB no debe entregar el beneficio si omitió pagar (el 16 es el exterior)",
        )
        self.assertIs(recurso.zona, Zone.MANO)
        efectos = eventos(game, "etb_efecto")
        self.assertEqual(len(efectos), 1)
        self.assertTrue(efectos[0].datos.get("errores"))
        self.assertIs(fuente.zona, Zone.CEMENTERIO)
        self.assertTrue(resultado.get("abortar") or resultado.get("errores"))

    def test_45_dos_pasos_de_pago_no_cobran_el_coste_dos_veces(self):
        game = nueva(84316)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.CEMENTERIO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recursos = [
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO, excluir=(entrante.def_id,)),
                0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO,
                excluir=(entrante.def_id,)), 0, Zone.MANO),
        ]
        declaracion = etb(
            entrante,
            {"op": "pagar_coste_disparador"},
            {"op": "pagar_coste_disparador"},
            {"v": "generar_oro", "params": {"n": 4}},
            clave="coste_duplicado",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, entrante, [declaracion])

        aplicar_programa(game, [
            {"v": "poner_en_juego", "params": {
                "carta": entrante.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 16}},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].tipo.value, "cartas")
        uid_elegida = game.elecciones[0].candidatos[0]
        game.aplicar(Action.elegir_cartas((uid_elegida,)))

        self.assertEqual(
            sum(recurso.zona is Zone.CEMENTERIO for recurso in recursos), 1,
            "un único coste declarado solo debe cobrarse una vez",
        )
        self.assertEqual(game.state.jugadores[0].oro_virtual, 16)  # ECL-017 Q1: el exterior corre antes que los ETB
        self.assertEqual(len(eventos(game, "coste_accion")), 1)
        efecto = eventos(game, "etb_efecto")[-1]
        # La elección reanuda una continuación; el intento duplicado termina
        # ese recorrido sin otro débito ni beneficio.
        self.assertFalse(efecto.datos.get("errores"))
        # Solo el Oro del exterior; el ETB duplicado no genera beneficio.
        self.assertEqual(len(eventos(game, "oro_virtual_generado")), 1)
        self.assertIs(fuente.zona, Zone.CEMENTERIO)

    def test_46_limite_capturado_no_se_libera_si_la_fuente_sale_en_primera_tarea(self):
        for activo in (0, 1):
            with self.subTest(activo=activo):
                game = nueva(84317 + activo)
                rival = 1 - activo
                game.state.turno_de = game.state.activo = activo
                game.state.inactivo = rival
                observador = poner(game, definicion(CardType.TOTEM), activo,
                                   Zone.LINEA_APOYO)
                declaracion = observa(
                    {"v": "generar_oro", "params": {"n": 2}},
                    {"v": "subir", "params": {"uids": [observador.uid]}},
                    clave="observador_capturado_una_vez", tipos="Aliado",
                )
                declaracion["una_vez_por_turno"] = True
                declarar(game, observador, [declaracion])
                entrantes = [
                    poner(game, definicion_sin_programa(
                        game, CardType.ALIADO), activo, Zone.MANO),
                    poner(game, definicion_sin_programa(
                        game, CardType.ALIADO), activo, Zone.MANO),
                ]

                poner_en_juego(
                    game, activo, n=2, desde="mano", alcance="propio",
                    seleccion=tuple(c.uid for c in entrantes),
                )
                pendiente = preparar_orden(game)
                self.assertEqual(pendiente.n, 2)
                for token in pendiente.candidatos:
                    game.aplicar(Action.elegir_orden(token))

                self.assertIs(observador.zona, Zone.MANO)
                self.assertEqual(
                    game.state.jugadores[activo].oro_virtual, 2,
                    "la cuota pertenece a la copia capturada aunque ya haya salido",
                )
                efectos = [
                    evento for evento in eventos(game, "entrada_efecto")
                    if evento.datos.get("clave") ==
                    "observador_capturado_una_vez"
                ]
                self.assertEqual(len(efectos), 1)

    def test_47_ramas_de_modo_alternativo_pagan_solo_la_rama_elegida(self):
        game = nueva(84319)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.CEMENTERIO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recurso = poner(game, definicion_sin_programa(
            game, CardType.ALIADO, excluir=(entrante.def_id,)),
            0, Zone.MANO)
        declaracion = etb(
            entrante,
            {"op": "elegir_entre", "clave": "modo_coste", "opciones": [
                {"clave": "cuatro", "pasos": [
                    {"op": "pagar_coste_disparador"},
                    {"v": "generar_oro", "params": {"n": 4}},
                ]},
                {"clave": "siete", "pasos": [
                    {"op": "pagar_coste_disparador"},
                    {"v": "generar_oro", "params": {"n": 7}},
                ]},
            ]},
            clave="modo_con_coste_en_ramas",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, entrante, [declaracion])

        poner_en_juego(game, 0, carta=entrante.uid, desde="mano")

        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        self.assertIs(recurso.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        game.aplicar(Action.elegir_opcion("cuatro"))

        self.assertFalse(game.elecciones)
        self.assertIs(recurso.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(eventos(game, "coste_accion")), 1)
        self.assertEqual(len(eventos(game, "etb_efecto")), 1)
        self.assertIs(fuente.zona, Zone.CEMENTERIO)

    def test_49_pagos_anidados_tienen_contextos_independientes(self):
        game = nueva(84321)
        fuente_exterior = poner(game, definicion(CardType.TOTEM), 0,
                                Zone.CEMENTERIO)
        entrante_interior = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recursos = [
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO,
                excluir=(entrante_interior.def_id,)), 0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO,
                excluir=(entrante_interior.def_id,)), 0, Zone.MANO),
        ]
        interior = etb(
            entrante_interior,
            {"op": "pagar_coste_disparador"},
            {"v": "generar_oro", "params": {"n": 2}},
            clave="pago_interior",
        )
        interior["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, entrante_interior, [interior])
        exterior = etb(
            fuente_exterior,
            {"op": "pagar_coste_disparador"},
            {"v": "poner_en_juego", "params": {
                "carta": entrante_interior.uid, "desde": "mano",
            }},
            {"v": "generar_oro", "params": {"n": 1}},
            clave="pago_exterior",
        )
        exterior["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1,
        }
        declarar(game, fuente_exterior, [exterior])

        poner_en_juego(game, 0, carta=fuente_exterior.uid,
                       desde="cementerio")
        self.assertEqual(game.elecciones[0].tipo.value, "cartas")
        uid_exterior = next(
            uid for uid in game.elecciones[0].candidatos
            if uid in {c.uid for c in recursos}
        )
        game.aplicar(Action.elegir_cartas((uid_exterior,)))

        self.assertFalse(game.elecciones)
        self.assertIs(entrante_interior.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in recursos))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(len(eventos(game, "coste_accion")), 2)
        self.assertEqual(
            {e.datos.get("clave") for e in eventos(game, "etb_efecto")},
            {"pago_exterior", "pago_interior"},
        )

    def test_50_dos_tareas_capturadas_de_la_misma_copia_respetan_una_cuota(self):
        game = nueva(84322)
        observador = poner(game, definicion(CardType.TOTEM), 0,
                           Zone.LINEA_APOYO)
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="dos_tareas_una_copia", tipos="Aliado",
        )
        declaracion["una_vez_por_turno"] = True
        declarar(game, observador, [declaracion])
        entrantes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO),
        ]

        aplicar_entrada(game, entrantes)
        pendiente = preparar_orden(game)
        for token in pendiente.candidatos:
            game.aplicar(Action.elegir_orden(token))

        self.assertIs(observador.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        efectos = [e for e in eventos(game, "entrada_efecto")
                   if e.datos.get("clave") == "dos_tareas_una_copia"]
        self.assertEqual(len(efectos), 1)

    def test_51_copia_nueva_obtiene_cuota_propia_tras_salida_y_reentrada(self):
        game = nueva(84323)
        observador = poner(game, definicion(CardType.TOTEM), 0,
                           Zone.LINEA_APOYO)
        identidad_original = game.state.identidad_copia(observador)
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 2}},
            {"v": "subir", "params": {"uids": [observador.uid]}},
            clave="copia_con_cuota", tipos="Aliado",
        )
        declaracion["una_vez_por_turno"] = True
        declarar(game, observador, [declaracion])
        primera_oleada = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO),
        ]

        aplicar_entrada(game, primera_oleada)
        pendiente = preparar_orden(game)
        for token in pendiente.candidatos:
            game.aplicar(Action.elegir_orden(token))
        self.assertIs(observador.zona, Zone.MANO)
        self.assertNotEqual(observador.identidad_copia, identidad_original)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertEqual(len([e for e in eventos(game, "entrada_efecto")
                              if e.datos.get("clave") == "copia_con_cuota"]), 1)

        # Un evento nuevo de una copia reingresada tiene cuota propia. La nueva
        # tarea genera Oro y su paso legítimo de Subir deja la copia en Mano.
        poner_en_juego(game, 0, carta=observador.uid, desde="mano")
        tercera = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        aplicar_entrada(game, [tercera])

        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len([e for e in eventos(game, "entrada_efecto")
                              if e.datos.get("clave") == "copia_con_cuota"]), 2)
        self.assertIs(observador.zona, Zone.MANO)

    def test_52_fuente_sale_durante_eleccion_y_no_libera_tarea_capturada(self):
        game = nueva(84324)
        observador = poner(game, definicion(CardType.TOTEM), 0,
                           Zone.LINEA_APOYO)
        declaracion = observa(
            {"op": "elegir_entre", "clave": "modo_fuente_salida",
             "opciones": [
                 {"clave": "dos", "pasos": [
                     {"v": "generar_oro", "params": {"n": 2}},
                 ]},
                 {"clave": "cinco", "pasos": [
                     {"v": "generar_oro", "params": {"n": 5}},
                 ]},
             ]},
            clave="cuota_suspendida", tipos="Aliado",
        )
        declaracion["una_vez_por_turno"] = True
        declarar(game, observador, [declaracion])
        entrantes = [
            poner(game, definicion_sin_programa(game, CardType.ALIADO),
                  0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO), 0, Zone.MANO),
        ]
        aplicar_entrada(game, entrantes)
        orden = preparar_orden(game)
        for token in orden.candidatos:
            game.aplicar(Action.elegir_orden(token))

        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        game.state.mover(observador, Zone.MANO, razon="fixture_salida_pendiente")
        game.aplicar(Action.elegir_opcion("dos"))

        self.assertFalse(game.elecciones)
        self.assertIs(observador.zona, Zone.MANO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        efectos = [e for e in eventos(game, "entrada_efecto")
                   if e.datos.get("clave") == "cuota_suspendida"]
        self.assertEqual(len(efectos), 1)

    def test_53_claves_distintas_de_una_copia_conservan_cuotas_independientes(self):
        game = nueva(84325)
        observador = poner(game, definicion(CardType.TOTEM), 0,
                           Zone.LINEA_APOYO)
        primera = observa(
            {"v": "generar_oro", "params": {"n": 1}},
            clave="cuota_clave_a", tipos="Aliado",
        )
        segunda = observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave="cuota_clave_b", tipos="Aliado",
        )
        primera["una_vez_por_turno"] = True
        segunda["una_vez_por_turno"] = True
        declarar(game, observador, [primera, segunda])
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)

        aplicar_entrada(game, [entrante])
        pendiente = preparar_orden(game)
        for token in pendiente.candidatos:
            game.aplicar(Action.elegir_orden(token))

        self.assertEqual(game.state.jugadores[0].oro_virtual, 3)
        self.assertEqual(
            {e.datos.get("clave") for e in eventos(game, "entrada_efecto")},
            {"cuota_clave_a", "cuota_clave_b"},
        )
        self.assertIn("cuota_clave_a", observador.habilidades_usadas)
        self.assertIn("cuota_clave_b", observador.habilidades_usadas)

    def test_54_reingreso_antes_de_la_segunda_tarea_no_libera_copia_capturada(self):
        game = nueva(84326)
        observador = poner(game, definicion(CardType.TOTEM), 0,
                           Zone.LINEA_APOYO)
        identidad_original = game.state.identidad_copia(observador)
        clave = "cuota_antes_reingreso"
        declaracion = observa(
            {"v": "generar_oro", "params": {"n": 2}},
            clave=clave, tipos="Aliado",
        )
        declaracion["una_vez_por_turno"] = True
        declarar(game, observador, [declaracion])

        d_entrante_a = definicion_sin_programa(game, CardType.ALIADO)
        d_entrante_b = definicion_sin_programa(
            game, CardType.ALIADO, excluir=(d_entrante_a.id,),
        )
        entrantes = [
            poner(game, d_entrante_a, 0, Zone.MANO),
            poner(game, d_entrante_b, 0, Zone.MANO),
        ]
        declarar(game, entrantes[0], [etb(
            entrantes[0],
            {"v": "subir", "params": {"uids": [observador.uid]}},
            {"v": "poner_en_juego", "params": {
                "carta": observador.uid, "desde": "mano",
            }},
            clave="reingresar_antes_de_la_tarea_capturada",
        )])

        aplicar_entrada(game, entrantes)
        pendiente = preparar_orden(game)
        token_reingreso = next(
            token for token, etiqueta in pendiente.orden_etiquetas.items()
            if "reingresar_antes_de_la_tarea_capturada" in etiqueta
        )
        tokens_capturados = [
            token for token, etiqueta in pendiente.orden_etiquetas.items()
            if clave in etiqueta
        ]
        self.assertEqual(len(tokens_capturados), 2)
        # La fuente del evento sale y reingresa como copia nueva antes de
        # iniciar cualquiera de las dos tareas antiguas ya capturadas.
        for token in (token_reingreso, *tokens_capturados):
            game.aplicar(Action.elegir_orden(token))
        self.assertNotEqual(observador.identidad_copia, identidad_original)

        efectos = [e for e in eventos(game, "entrada_efecto")
                   if e.datos.get("clave") == clave]
        self.assertEqual(len(efectos), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        self.assertIs(observador.zona, Zone.LINEA_APOYO)
        self.assertNotIn(clave, observador.habilidades_usadas)

    def test_48_creditos_y_seleccion_de_cartas_reanudan_un_pago(self):
        game = nueva(84320)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.CEMENTERIO)
        entrante = poner(game, definicion_sin_programa(
            game, CardType.ALIADO), 0, Zone.MANO)
        recursos = [
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO, excluir=(entrante.def_id,)),
                0, Zone.MANO),
            poner(game, definicion_sin_programa(
                game, CardType.ALIADO, excluir=(entrante.def_id,)),
                0, Zone.MANO),
        ]
        game.state.generar_oro_virtual(0, 1)
        game.state.generar_oro_virtual(
            0, 1, duracion="comienzo_proximo_turno",
        )
        ids_creditos = tuple(
            c.identificador for c in game.state.jugadores[0].creditos_oro_virtual
        )
        declaracion = etb(
            entrante,
            {"op": "pagar_coste_disparador"},
            {"v": "generar_oro", "params": {"n": 3}},
            clave="coste_credito_y_carta",
        )
        declaracion["coste"] = {
            "tipo": "accion", "accion": "descartar", "n": 1, "oro": 1,
        }
        declarar(game, entrante, [declaracion])

        poner_en_juego(game, 0, carta=entrante.uid, desde="mano")
        self.assertEqual(game.elecciones[0].tipo.value, "opcion")
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        asignacion = game.elecciones[0].opciones[0]
        game.aplicar(Action.elegir_opcion(asignacion))

        self.assertEqual(game.elecciones[0].tipo.value, "cartas")
        self.assertTrue(all(c.zona is Zone.MANO for c in recursos))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        elegida = game.elecciones[0].candidatos[0]
        game.aplicar(Action.elegir_cartas((elegida,)))

        self.assertFalse(game.elecciones)
        self.assertEqual(sum(c.zona is Zone.CEMENTERIO for c in recursos), 1)
        remanentes = game.state.jugadores[0].creditos_oro_virtual
        self.assertEqual(sum(c.identificador in ids_creditos for c in remanentes), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 4)
        self.assertEqual(len(eventos(game, "coste_accion")), 1)
        self.assertEqual(len(eventos(game, "etb_efecto")), 1)
        self.assertIs(fuente.zona, Zone.CEMENTERIO)


if __name__ == "__main__":
    unittest.main()
