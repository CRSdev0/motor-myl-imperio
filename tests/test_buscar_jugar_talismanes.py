"""Auditoría de Buscar/Jugar Talismán con programas sintéticos.

Las declaraciones de este archivo son fixtures de motor: no conectan cartas ni
alteran la completitud del catálogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import EFECTOS, aplicar_programa  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 77901) -> Game:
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
    game.elecciones.clear()
    game.state.log.clear()
    game.state.ganador = None
    game.state.tp = __import__("myl.engine.timing", fromlist=["TP"]).TP.VIGILIA_LIBRE
    game.state.turno_de = 0
    return game


def definicion(tipo: CardType, coste_min: int | None = None):
    return next(
        d for d in DB.all()
        if d.tipo is tipo
        and (coste_min is None or (d.coste_oro or 0) >= coste_min)
    )


def poner(game: Game, d, owner: int, zona: Zone) -> CardInst:
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=owner if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[owner].zona(zona).append(inst)
    return inst


def oros(game: Game, jugador: int, cantidad: int) -> list[CardInst]:
    return [poner(game, definicion(CardType.ORO), jugador, Zone.RESERVA_ORO)
            for _ in range(cantidad)]


def declarar_resolucion(
    game: Game, talisman: CardInst, pasos: list[dict], *,
    objetivos_declaracion: list | None = None,
    destino_final: str | None = None,
) -> None:
    resolucion = {
        "objetivos_declaracion": [] if objetivos_declaracion is None
        else objetivos_declaracion,
        "programa": pasos,
    }
    if destino_final is not None:
        resolucion["destino_final"] = destino_final
    game.habilidades[talisman.def_id] = {
        "nombre": "Fixture sintético de resolución de Talismán",
        "resolucion_talisman": resolucion,
        "completo": False,
        "completo_carta": False,
    }


def agregar_etb(game: Game, inst: CardInst, pasos: list[dict]) -> None:
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture sintético para ETB anidado",
        "programa": [{
            "evento": "etb", "clave": "fixture:etb_anidado_talisman",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False, "completo_carta": False,
    }


def buscar_jugar(
    game: Game, jugador: int, carta: CardInst, *,
    origen: str = "castillo_propio", jugador_juega: int | None = None,
    sin_pagar_coste_impreso: bool = False, resto: list[dict] | None = None,
    fuente: CardInst | None = None,
):
    pasos = [{"v": "buscar", "params": {
        "n": 1, "origen": origen, "destino": "jugar",
        "seleccion": [carta.uid], "jugador_juega": (
            jugador if jugador_juega is None else jugador_juega
        ), "autorizar_jugar_desde_origen": True,
        "sin_pagar_coste_impreso": sin_pagar_coste_impreso,
    }}]
    pasos.extend(resto or [])
    return aplicar_programa(game, pasos, jugador, **({"fuente": fuente} if fuente else {}))


def _mover_fuente_a_destierro(game, jugador: int, fuente: CardInst, **_):
    game.state.mover(
        fuente, Zone.DESTIERRO, razon="fixture_talisman_mueve_fuente",
        autorizar_siendo_jugada=True,
    )
    return {"movidas": [fuente.uid]}


def _abortar_resolucion(game, jugador: int, **_):
    return {"abortar": True, "motivo": "aborto sintético de prueba"}


def _vaciar_castillo_y_derrotar(game, jugador: int, **_):
    ultima = game.state.jugadores[jugador].castillo[-1]
    game.state.mover(ultima, Zone.CEMENTERIO,
                     razon="fixture_talisman_derrota_durante_efecto")
    return {"movidas": [ultima.uid]}


def fuente_buscar(game: Game) -> CardInst:
    d = definicion(CardType.TOTEM)
    inst = poner(game, d, 0, Zone.ORO_PAGADO)
    decl = _Declaracion(
        clave="fixture:buscar_cuesta_oro", texto="Para Buscar, paga un Oro",
        condiciones=[], objetivo="", prohibe="",
    )
    decl.alcance = "controlador"
    decl.costes_adicionales = [{
        "accion": "buscar", "pagador": "controlador",
        "origenes": ["castillo_propio"],
        "coste": {"tipo": "oro", "n": 1},
    }]
    game.restricciones_declaradas.setdefault(inst.def_id, []).append(decl)
    return inst


class BuscarJugarTalismanes(unittest.TestCase):
    def test_talisman_mira_baraja_solo_interactuables_en_huecos_protegidos(self):
        from myl.engine.rng import Rng
        from unittest.mock import patch

        game = nueva(77904)
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        a = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        b = poner(game, definicion(CardType.TOTEM), 0, Zone.CASTILLO)
        c = poner(game, definicion(CardType.ARMA), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            # ECL-027 P2: con destino Mano no quedaria «resto» y no se
            # barajaria; la carta mirada va al fondo (sigue en el Castillo).
            "v": "mirar", "params": {
                "n": 1, "de": "propio", "destinos": ["fondo"],
                "barajar_resto": True,
            },
        }])
        oros(game, 0, int(DB.get(talisman.def_id).coste_oro or 0))
        recibidas = []
        barajar_real = Rng.shuffle

        def registrar(rng, cartas):
            recibidas.append(tuple(cartas))
            barajar_real(rng, cartas)

        with patch.object(Rng, "shuffle", registrar):
            buscar_jugar(game, 0, talisman)

        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[0].mano, [])
        self.assertCountEqual(recibidas[0], (a, b, c))
        self.assertNotIn(talisman, recibidas[0])
        self.assertEqual(
            [event.datos.get("razon")
             for event in game.log.of_type("barajar_castillo")],
            ["mirar_barajar_resto", "buscar"],
        )
        self.assertEqual(
            [event.datos["uid"] for event in game.log.of_type("mirar_carta")],
            [a.uid],
        )

    def test_talisman_de_castillo_mira_su_castillo_sin_incluirse_y_cierra_una_vez(self):
        game = nueva(77902)
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        a = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        b = poner(game, definicion(CardType.TOTEM), 0, Zone.CASTILLO)
        suffix = poner(game, definicion(CardType.ARMA), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "mirar", "params": {"n": 2, "de": "propio"},
        }])
        precio = int(DB.get(talisman.def_id).coste_oro or 0)
        oros(game, 0, precio)

        resultado = buscar_jugar(game, 0, talisman)

        self.assertTrue(resultado["pendientes"], resultado)
        self.assertTrue(talisman.jugandose)
        self.assertEqual(list(game.state.jugadores[0].castillo),
                         [talisman, a, b, suffix])
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.candidatos, (a.uid, b.uid))
        self.assertEqual(
            [e.datos["uid"] for e in game.log.of_type("mirar_carta")],
            [a.uid, b.uid],
        )
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])

        game.aplicar(Action.elegir_orden(b.uid))
        game.aplicar(Action.elegir_orden(a.uid))

        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertFalse(talisman.jugandose)
        self.assertFalse(talisman.movida_mientras_se_juega)
        self.assertCountEqual(list(game.state.jugadores[0].castillo), [b, a, suffix])
        self.assertEqual(
            [evento.datos.get("razon")
             for evento in game.log.of_type("barajar_castillo")],
            ["buscar"],
            "solo corresponde el barajado propio del cierre de Buscar",
        )
        self.assertEqual(len(game.state.log.of_type("talisman_resolucion_finalizada")), 1)
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(final.datos["estado"], "resuelto")
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        cierres = [e for e in game.log.of_type("mover")
                   if e.datos.get("carta") == talisman.uid
                   and e.datos.get("razon") == "talisman_resuelto"]
        self.assertEqual(len(cierres), 1)
        self.assertEqual(len(game.state.log.of_type("mirar_resuelto")), 1)
        self.assertEqual(len(game.state.log.of_type("mirar_orden")), 1)

    def test_talisman_es_ultima_carta_y_su_cierre_derrota_sin_pasos_exteriores(self):
        game = nueva(77903)
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "mirar", "params": {"n": 2, "de": "propio"},
        }])
        precio = int(DB.get(talisman.def_id).coste_oro or 0)
        oros(game, 0, precio)

        resultado = buscar_jugar(
            game, 0, talisman,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertEqual(resultado.get("errores"), {})
        self.assertEqual(game.state.ganador, 1)
        self.assertTrue(game.state.jugadores[0].ha_perdido)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(list(game.state.jugadores[0].castillo), [])
        self.assertEqual(game.log.of_type("mirar_carta"), [])
        self.assertEqual(game.log.of_type("mirar_resuelto")[0].datos["cantidad"], 0)
        self.assertEqual(game.log.of_type("robar"), [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        cierres = [e for e in game.log.of_type("mover")
                   if e.datos.get("carta") == talisman.uid
                   and e.datos.get("razon") == "talisman_resuelto"]
        self.assertEqual(len(cierres), 1)
        self.assertEqual(game.log.of_type("barajar_castillo"), [])

    def test_talisman_resuelve_programa_y_va_al_cementerio_sin_etb(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        precio = int(DB.get(talisman.def_id).coste_oro or 0)
        oros(game, 0, precio)

        resultado = buscar_jugar(game, 0, talisman)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(talisman.owner, 0)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(game.state.log.of_type("etb_dispara"), [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_talisman_de_castillo_rival_conserva_dueno_y_jugador_que_resuelve(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         1, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 1, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 2},
        }])
        precio = int(DB.get(talisman.def_id).coste_oro or 0)
        oros(game, 0, precio)

        resultado = buscar_jugar(
            game, 0, talisman, origen="castillo_rival", jugador_juega=0,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(talisman.owner, 1)
        self.assertIsNone(talisman.controller)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(final.jugador, 0)
        self.assertEqual(final.datos["owner"], 1)

    def test_exencion_impresa_conserva_coste_adicional_y_filtro_de_oro_virtual(self):
        for filtro, debe_resolver in (("Talismanes", True), ("Aliados", False)):
            with self.subTest(filtro=filtro):
                game = nueva(77911 + len(filtro))
                talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                                 0, Zone.CASTILLO)
                poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
                talisman.coste_adicional = 1
                declarar_resolucion(game, talisman, [{
                    "v": "generar_oro", "params": {"n": 1},
                }])
                jugador = game.state.jugadores[0]
                jugador.oro_virtual = 1
                jugador.oro_virtual_filtro = filtro

                buscar_jugar(game, 0, talisman, sin_pagar_coste_impreso=True)

                if debe_resolver:
                    self.assertIs(talisman.zona, Zone.CEMENTERIO)
                    self.assertEqual((jugador.oro_virtual,
                                      jugador.oro_virtual_filtro), (1, ""))
                    self.assertEqual(len(game.state.log.of_type("jugada_sin_coste")), 1)
                    self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
                else:
                    self.assertIs(talisman.zona, Zone.CASTILLO)
                    self.assertEqual((jugador.oro_virtual,
                                      jugador.oro_virtual_filtro), (1, "Aliados"))
                    self.assertEqual(game.state.log.of_type("coste_pagado"), [])
                    self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])

    def test_pago_mixto_virtual_y_fisico_para_talisman(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        talisman.coste_adicional = 2
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Talismanes"
        fisico, = oros(game, 0, 1)

        buscar_jugar(game, 0, talisman, sin_pagar_coste_impreso=True)

        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        # Se gastó el Oro virtual original; la resolución lo genera de nuevo.
        self.assertEqual(jugador.oro_virtual, 1)
        self.assertEqual(jugador.oro_virtual_filtro, "")
        self.assertIs(fisico.zona, Zone.ORO_PAGADO)
        pago, = game.state.log.of_type("coste_pagado")
        self.assertEqual(pago.datos["oros"], [fisico.uid])
        self.assertEqual(pago.datos["virtual"], 1)

    def test_programa_vacio_constructor_y_objetivo_se_rechazan_antes_de_pagar(self):
        casos = (
            ([], []),
            # F4 D.CTORTAL: `secuencia` ya se admite; `elegir_entre` sigue rechazado
            ([{"op": "elegir_entre", "opciones": [
                {"clave": "a", "pasos": [{"v": "generar_oro"}]},
                {"clave": "b", "pasos": [{"v": "generar_oro"}]}]}], []),
            ([{"v": "generar_oro", "params": {"n": 1}}],
             [{"tipo": "aliado", "cantidad": 1}]),
        )
        for indice, (programa, objetivos) in enumerate(casos):
            with self.subTest(indice=indice):
                game = nueva(77930 + indice)
                talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                                 0, Zone.CASTILLO)
                poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
                declarar_resolucion(
                    game, talisman, programa,
                    objetivos_declaracion=objetivos,
                )
                precio = int(DB.get(talisman.def_id).coste_oro or 0)
                oros(game, 0, precio)

                buscar_jugar(game, 0, talisman)

                self.assertIs(talisman.zona, Zone.CASTILLO)
                self.assertEqual(game.state.log.of_type("coste_pagado"), [])
                self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
                self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])

    def test_coste_impagable_no_consume_ni_publica_talisman_privado(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        nombre = game.state.nombre_de(talisman)

        resultado = buscar_jugar(game, 0, talisman)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada"), [])
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        for vista in (game.eventos_publicos(), game.eventos_para(1)):
            self.assertNotIn(str(talisman.uid), repr(vista))
            self.assertNotIn(nombre, repr(vista))

    def test_veto_de_origen_sigue_vigente_para_talisman(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0,
                         Zone.CASTILLO)
        talisman.coste_adicional = 1
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        fuente = poner(game, definicion(CardType.TOTEM), 1,
                       Zone.LINEA_APOYO)
        veto = _Declaracion(
            clave="fixture:no_jugar_talisman_desde_castillo",
            texto="No puedes jugar cartas desde Castillo.",
            objetivo="jugar_desde_zona", prohibe="jugar_desde_zona",
        )
        veto.alcance = "oponente"
        veto.zonas = ("castillo",)
        game.restricciones_declaradas[fuente.def_id] = [veto]

        buscar_jugar(game, 0, talisman, sin_pagar_coste_impreso=True)

        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        no_realizada, = game.state.log.of_type("buscar_jugar_no_realizada")
        self.assertFalse(no_realizada.datos["publica"])

    def test_eleccion_de_etb_anidado_llega_tras_cierre_de_la_jugada_y_programa_exterior(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0,
                         Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        oro = poner(game, definicion(CardType.ORO), 0, Zone.CEMENTERIO)
        candidatas = [
            poner(game, definicion(CardType.ALIADO), 0, Zone.DESTIERRO)
            for _ in range(2)
        ]
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        fuente = fuente_buscar(game)
        oros(game, 0, 2)
        agregar_etb(game, oro, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "destierro_propio",
                "destino": "cementerio",
            },
        }])
        declarar_resolucion(game, talisman, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio",
                "destino": "oro_pagado", "seleccion": [oro.uid],
            },
        }])

        resultado = buscar_jugar(
            game, 0, talisman, sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
            fuente=fuente,
        )

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        game.aplicar(Action.elegir_opcion("pagar"))
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].clave, "buscar:0:destierro_propio")
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        # CP-038 extendido a Buscar (decisión del usuario 2026-10-06): el ETB
        # del Oro Pagado abre su elección tras cerrar la jugada del Talismán,
        # el barajado del Castillo y el programa exterior.
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        game.aplicar(Action.elegir_cartas((candidatas[0].uid,)))

        self.assertIs(oro.zona, Zone.ORO_PAGADO)
        self.assertIs(candidatas[0].zona, Zone.CEMENTERIO)
        self.assertIs(candidatas[1].zona, Zone.DESTIERRO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)
        self.assertEqual(len(game.state.log.of_type("talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        self.assertEqual(game.elecciones, [])

    def test_derrota_durante_el_programa_corta_destino_y_continuacion(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0,
                         Zone.DESTIERRO)
        declarar_resolucion(game, talisman, [{"v": "_fixture_talisman_derrota"}])
        previo = EFECTOS.get("_fixture_talisman_derrota")
        EFECTOS["_fixture_talisman_derrota"] = _vaciar_castillo_y_derrotar
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_talisman_derrota", None)
            if previo is None else EFECTOS.__setitem__(
                "_fixture_talisman_derrota", previo,
            )
        )
        ultima = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)

        buscar_jugar(
            game, 0, talisman, origen="destierro_propio",
            sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(ultima.zona, Zone.CEMENTERIO)
        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertFalse(talisman.jugandose)
        self.assertFalse(talisman.movida_mientras_se_juega)
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])

    def test_luego_espera_la_resolucion_del_talisman(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0,
                         Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        robada = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "castillo_propio", "destino": "jugar",
            "seleccion": [talisman.uid], "jugador_juega": 0,
            "autorizar_jugar_desde_origen": True,
            "sin_pagar_coste_impreso": True,
        }], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        eventos_robar = game.state.log.of_type("robar")
        self.assertEqual(len(eventos_robar), 1)
        uid_robada, = eventos_robar[0].datos["cartas"]
        elegida = next(
            carta for jugador in game.state.jugadores
            for carta in jugador.todas() if carta.uid == uid_robada
        )
        self.assertIs(elegida.zona, Zone.MANO)
        self.assertEqual(robada.zona, Zone.CASTILLO)

    def test_buscar_coste_y_coste_de_jugar_se_cobran_en_su_orden(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        talisman.coste_adicional = 1
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        fuente = fuente_buscar(game)
        precio = int(DB.get(talisman.def_id).coste_oro or 0)
        oros(game, 0, precio + 2)

        resultado = buscar_jugar(game, 0, talisman, fuente=fuente)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        game.aplicar(Action.elegir_opcion("pagar"))

        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        eventos = list(game.state.log)
        i_buscar = next(i for i, e in enumerate(eventos)
                        if e.tipo == "buscar_coste_adicional_pagado")
        i_declarada = next(i for i, e in enumerate(eventos)
                           if e.tipo == "carta_jugada_declarada")
        i_pago = next(i for i, e in enumerate(eventos)
                      if e.tipo == "coste_pagado"
                      and e.datos.get("carta") == talisman.uid)
        self.assertLess(i_buscar, i_declarada)
        self.assertLess(i_declarada, i_pago)

    def test_dos_elecciones_encadenadas_suspenden_cierre_y_programa_exterior(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        encontrada_1 = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        encontrada_2 = poner(game, definicion(CardType.ALIADO), 0, Zone.DESTIERRO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            }},
            {"v": "buscar", "params": {
                "n": 1, "origen": "destierro_propio", "destino": "mano",
            }},
        ])

        resultado = buscar_jugar(
            game, 0, talisman,
            sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertIs(talisman.zona, Zone.CASTILLO)
        game.aplicar(Action.elegir_cartas((encontrada_1.uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertIs(talisman.zona, Zone.CASTILLO)
        game.aplicar(Action.elegir_cartas((encontrada_2.uid,)))

        self.assertIs(encontrada_1.zona, Zone.MANO)
        self.assertIs(encontrada_2.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("talisman_resolucion_finalizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        eventos_robar = game.state.log.of_type("robar")
        self.assertEqual(len(eventos_robar), 1)
        uids_robadas = eventos_robar[0].datos["cartas"]
        self.assertEqual(len(uids_robadas), 1)
        robada = next(
            carta for jugador in game.state.jugadores
            for carta in jugador.todas()
            if carta.uid == uids_robadas[0]
        )
        self.assertIs(robada.zona, Zone.MANO)
        self.assertEqual(game.elecciones, [])

    def test_programa_que_mueve_el_talisman_no_lo_mueve_dos_veces(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CEMENTERIO)
        declarar_resolucion(game, talisman, [{"v": "_fixture_mover_talisman"}])
        previo = EFECTOS.get("_fixture_mover_talisman")
        EFECTOS["_fixture_mover_talisman"] = _mover_fuente_a_destierro
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_mover_talisman", None)
            if previo is None else EFECTOS.__setitem__("_fixture_mover_talisman", previo)
        )

        buscar_jugar(game, 0, talisman, origen="cementerio_propio",
                     sin_pagar_coste_impreso=True)

        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertEqual(talisman.owner, 0)
        movimientos = [e for e in game.state.log.of_type("mover")
                       if e.datos.get("carta") == talisman.uid]
        self.assertEqual(len(movimientos), 1)
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertTrue(final.datos["movido_por_efecto"])

    def test_destino_final_explicito_soportado(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CEMENTERIO)
        declarar_resolucion(
            game, talisman, [{"v": "generar_oro", "params": {"n": 1}}],
            destino_final="destierro",
        )

        buscar_jugar(game, 0, talisman, origen="cementerio_propio",
                     sin_pagar_coste_impreso=True)

        self.assertIs(talisman.zona, Zone.DESTIERRO)
        self.assertEqual(talisman.owner, 0)

    def test_aborto_activo_cierra_talisman_y_buscar_sin_programa_exterior(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{"v": "_fixture_talisman_abortar"}])
        previo = EFECTOS.get("_fixture_talisman_abortar")
        EFECTOS["_fixture_talisman_abortar"] = _abortar_resolucion
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_talisman_abortar", None)
            if previo is None else EFECTOS.__setitem__("_fixture_talisman_abortar", previo)
        )

        robar = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        resultado = buscar_jugar(
            game, 0, talisman, sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertTrue(resultado["hechos"])
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertIs(robar.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(final.datos["estado"], "aborto_de_efecto")

    def test_ultima_carta_del_castillo_finaliza_y_derrota_sin_barajar(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        declarar_resolucion(game, talisman, [{
            "v": "generar_oro", "params": {"n": 1},
        }])
        robar = poner(game, definicion(CardType.TALISMAN), 0, Zone.MANO)

        buscar_jugar(
            game, 0, talisman, sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("etb_dispara"), [])
        self.assertIs(robar.zona, Zone.MANO)


    def test_regresion_fallo_1_rechazo_previo_cantidad_negativa_y_booleano_invalido(self):
        casos = [
            ({"v": "desterrar", "params": {"n": -1}}, "desterrar negativa"),
            ({"v": "desterrar", "params": {"n": True}}, "desterrar booleana"),
            ({"v": "descartar", "params": {"n": 1, "al_azar": "invalido"}}, "descartar al_azar invalido"),
        ]
        for paso, etiqueta in casos:
            with self.subTest(etiqueta=etiqueta):
                game = nueva()
                talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                                 0, Zone.CEMENTERIO)
                [poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
                 for _ in range(5)]
                oros(game, 0, 5)
                declarar_resolucion(game, talisman, [paso])

                resultado = buscar_jugar(
                    game, 0, talisman, origen="cementerio_propio",
                )

                self.assertIs(talisman.zona, Zone.CEMENTERIO)
                self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
                self.assertEqual(game.state.log.of_type("coste_pagado"), [])
                self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
                self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
                buscar_ev = game.state.log.of_type("buscar_resuelto")
                self.assertTrue(buscar_ev)
                self.assertFalse(buscar_ev[0].datos.get("completado"))

    def test_regresion_fallo_2_rechazo_previo_constructores_y_proteccion_castillo(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        [poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
         for _ in range(5)]
        oros(game, 0, 5)
        declarar_resolucion(game, talisman, [{
            "v": "luego",
            "params": {
                "verbos_1": ["robar"],
                "verbos_2": ["generar_oro"],
                "n": 1,
            },
        }])

        resultado = buscar_jugar(
            game, 0, talisman, origen="castillo_propio",
            sin_pagar_coste_impreso=True,
        )

        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)

    def test_regresion_otros_constructores_rechazados_previamente(self):
        constructores = ["secuencia", "si", "hasta", "elegir_entre", "por_cada", "destruir_en"]
        for c in constructores:
            with self.subTest(constructor=c):
                game = nueva()
                talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                                 0, Zone.CEMENTERIO)
                declarar_resolucion(game, talisman, [{
                    "v": c, "params": {},
                }])
                oros(game, 0, 3)

                resultado = buscar_jugar(
                    game, 0, talisman, origen="cementerio_propio",
                )

                self.assertIs(talisman.zona, Zone.CEMENTERIO)
                self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
                self.assertEqual(game.state.log.of_type("coste_pagado"), [])
                self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])

    def test_regresion_fallo_1_error_ejecucion_no_prevalidable(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CEMENTERIO)
        oros(game, 0, 3)

        def _fixture_fallo_ejecucion(g, jug, **_):
            from myl.engine.efectos import ErrorDeEfecto
            raise ErrorDeEfecto("fallo sintético no prevalidable")

        previo = EFECTOS.get("_fixture_fallo_ejecucion")
        EFECTOS["_fixture_fallo_ejecucion"] = _fixture_fallo_ejecucion
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_fallo_ejecucion", None)
            if previo is None else EFECTOS.__setitem__("_fixture_fallo_ejecucion", previo)
        )

        declarar_resolucion(game, talisman, [{"v": "_fixture_fallo_ejecucion"}])

        resultado = buscar_jugar(
            game, 0, talisman, origen="cementerio_propio",
        )

        # 1. Pago y declaración se realizaron legítimamente
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("coste_pagado")), 1)
        # 2. La carta se finaliza físicamente a su destino final (Cementerio) y se limpian flags
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertFalse(talisman.jugandose)
        self.assertFalse(talisman.movida_mientras_se_juega)
        # 3. No registra éxito: estado != "resuelto"
        finales = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(len(finales), 1)
        self.assertNotEqual(finales[0].datos.get("estado"), "resuelto")
        self.assertEqual(finales[0].datos.get("estado"), "error_de_efecto")
        jugadas = game.state.log.of_type("carta_jugada")
        self.assertEqual(len(jugadas), 1)
        self.assertFalse(jugadas[0].datos.get("resolucion_completa"))
        # 4. El error se conserva en el resultado exterior
        self.assertTrue(resultado.get("errores"))
        self.assertIn("_fixture_fallo_ejecucion", resultado["errores"])
        # 5. Buscar no se considera completado con éxito
        buscar_ev = game.state.log.of_type("buscar_resuelto")
        self.assertTrue(buscar_ev)
        self.assertFalse(buscar_ev[0].datos.get("completado"))

    def test_regresion_luego_no_continua_tras_error_ejecucion(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CEMENTERIO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)

        def _fixture_fallo_ejecucion(g, jug, **_):
            from myl.engine.efectos import ErrorDeEfecto
            raise ErrorDeEfecto("fallo de ejecucion en talisman")

        previo = EFECTOS.get("_fixture_fallo_ejecucion")
        EFECTOS["_fixture_fallo_ejecucion"] = _fixture_fallo_ejecucion
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_fallo_ejecucion", None)
            if previo is None else EFECTOS.__setitem__("_fixture_fallo_ejecucion", previo)
        )

        declarar_resolucion(game, talisman, [{"v": "_fixture_fallo_ejecucion"}])

        resultado = aplicar_programa(game, [{
            "op": "luego",
            "verbos_1": ["buscar"], "verbos_2": ["robar"],
            "n": 1, "origen": "cementerio_propio", "destino": "jugar",
            "seleccion": [talisman.uid], "jugador_juega": 0,
            "autorizar_jugar_desde_origen": True,
            "sin_pagar_coste_impreso": True,
        }], 0)

        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertTrue(resultado.get("errores"))

    def test_regresion_error_despues_de_eleccion_suspension(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        cand1 = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        cand2 = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)

        def _fixture_fallo_posterior(g, jug, **_):
            from myl.engine.efectos import ErrorDeEfecto
            raise ErrorDeEfecto("fallo en paso posterior a eleccion")

        previo = EFECTOS.get("_fixture_fallo_posterior")
        EFECTOS["_fixture_fallo_posterior"] = _fixture_fallo_posterior
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_fallo_posterior", None)
            if previo is None else EFECTOS.__setitem__("_fixture_fallo_posterior", previo)
        )

        declarar_resolucion(game, talisman, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "cementerio_propio", "destino": "mano",
            }},
            {"v": "_fixture_fallo_posterior"},
        ])

        resultado = buscar_jugar(
            game, 0, talisman, sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(talisman.zona, Zone.CASTILLO)

        # Resolver la elección: ejecuta paso 1 y luego paso 2 que falla
        game.aplicar(Action.elegir_cartas((cand1.uid,)))

        self.assertIs(cand1.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertFalse(talisman.jugandose)
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(final.datos.get("estado"), "error_de_efecto")
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.elecciones, [])

    def test_regresion_error_tras_accion_anterior_no_se_repite_ni_finge_atomicidad(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CEMENTERIO)

        def _fixture_fallo_segundo(g, jug, **_):
            from myl.engine.efectos import ErrorDeEfecto
            raise ErrorDeEfecto("fallo en segundo paso")

        previo = EFECTOS.get("_fixture_fallo_segundo")
        EFECTOS["_fixture_fallo_segundo"] = _fixture_fallo_segundo
        self.addCleanup(
            lambda: EFECTOS.pop("_fixture_fallo_segundo", None)
            if previo is None else EFECTOS.__setitem__("_fixture_fallo_segundo", previo)
        )

        declarar_resolucion(game, talisman, [
            {"v": "generar_oro", "params": {"n": 2}},
            {"v": "_fixture_fallo_segundo"},
        ])

        resultado = buscar_jugar(
            game, 0, talisman, origen="cementerio_propio",
            sin_pagar_coste_impreso=True,
        )

        # Paso 1 se ejecutó y sus efectos persisten (no hay atomicidad mágica)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 2)
        # Talismán se finaliza físicamente
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertFalse(talisman.jugandose)
        # Cierre registra error y el resultado exterior lo conserva
        final, = game.state.log.of_type("talisman_resolucion_finalizada")
        self.assertEqual(final.datos.get("estado"), "error_de_efecto")
        self.assertTrue(resultado.get("errores"))
        self.assertIn("_fixture_fallo_segundo", resultado["errores"])

    def test_regresion_privacidad_rechazo_previo_desde_castillo(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, coste_min=1),
                         0, Zone.CASTILLO)
        [poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
         for _ in range(5)]
        oros(game, 0, 5)
        declarar_resolucion(game, talisman, [{
            "v": "desterrar", "params": {"n": -1},
        }])
        nombre = game.state.nombre_de(talisman)

        resultado = buscar_jugar(game, 0, talisman)

        self.assertIs(talisman.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("talisman_resolucion_finalizada"), [])
        # Privacidad: no se revela en eventos públicos ni para el rival
        for vista in (game.eventos_publicos(), game.eventos_para(1)):
            self.assertNotIn(str(talisman.uid), repr(vista))
            self.assertNotIn(nombre, repr(vista))

    def test_regresion_bloqueo_actual_robar_mismo_castillo(self):
        """Reproduce que Robar sobre el mismo Castillo actualmente se bloquea

        preventivamente, pero bajo el dictamen debe proceder omitiendo al Talismán.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        oros(game, 0, 5)
        declarar_resolucion(game, talisman, [{"v": "robar", "params": {"n": 1}}])

        resultado = buscar_jugar(game, 0, talisman)

        # Con el dictamen: no se bloquea, roba a 'aliado' y el talismán va al cementerio
        self.assertEqual(game.state.log.of_type("buscar_jugar_no_realizada"), [])
        self.assertIn(aliado.uid, [c.uid for c in game.state.jugadores[0].mano])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        buscar_ev = game.state.log.of_type("buscar_resuelto")
        self.assertTrue(buscar_ev)
        self.assertTrue(buscar_ev[-1].datos.get("completado", False))

    def test_regresion_bloqueo_actual_buscar_mismo_castillo(self):
        """Reproduce que Buscar sobre el mismo Castillo actualmente se bloquea

        preventivamente, pero bajo el dictamen debe proceder excluyendo al Talismán.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        oros(game, 0, 5)
        declarar_resolucion(game, talisman, [{
            "v": "buscar",
            "params": {
                "n": 1, "origen": "castillo_propio", "destino": "mano",
                "seleccion": [aliado.uid],
            },
        }])

        resultado = buscar_jugar(game, 0, talisman)

        self.assertEqual(game.state.log.of_type("buscar_jugar_no_realizada"), [])
        self.assertIn(aliado.uid, [c.uid for c in game.state.jugadores[0].mano])
        self.assertIs(aliado.zona, Zone.MANO)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        buscar_ev = game.state.log.of_type("buscar_resuelto")
        self.assertTrue(buscar_ev)
        self.assertTrue(buscar_ev[-1].datos.get("completado", False))

    def test_regresion_movimiento_ordinario_sobre_carta_siendo_jugada_debe_rechazarse(self):
        """Reproduce que un movimiento ordinario no debe poder mover una carta

        marcada como 'jugandose' sin autorización expresa.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        talisman.jugandose = True

        # Un movimiento ordinario no debe poder eludir la protección
        with self.assertRaises(Exception):
            game.state.mover(talisman, Zone.CEMENTERIO, razon="movimiento_ordinario")

    def test_regresion_buscar_ordinario_excluye_carta_siendo_jugada(self):
        """Reproduce que una búsqueda ordinaria no debe admitir seleccionar

        una carta que está siendo jugada.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        talisman.jugandose = True

        # Buscar ordinario seleccionando explícitamente el talismán debe ser rechazado
        resultado = aplicar_programa(game, [{
            "v": "buscar",
            "params": {
                "n": 1, "origen": "castillo_propio", "destino": "mano",
                "seleccion": [talisman.uid],
            },
        }], 0)
        self.assertTrue(resultado.get("abortar", False))
        self.assertIn("no es un candidato válido", resultado.get("errores", {}).get("buscar", ""))

    def test_robar_omite_carta_protegida_en_el_tope_sin_reordenar(self):
        """Si un Talismán se está jugando desde el Castillo y está en el tope,

        robar toma las siguientes cartas legales en orden, omitiendo la protegida.
        """
        game = nueva()
        # En deque: appendleft pone en el tope.
        # Queremos: tope = Talismán (protegido), luego Aliado 1, luego Aliado 2.
        aliado2 = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        aliado1 = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        # talisman está al final de append (fondo). Reordenamos en deque directamente:
        j0 = game.state.jugadores[0]
        j0.castillo.clear()
        j0.castillo.extend([talisman, aliado1, aliado2]) # index 0 es tope
        talisman.jugandose = True

        robadas = game.state.robar(0, 2)

        self.assertEqual(len(robadas), 2)
        self.assertEqual([c.uid for c in robadas], [aliado1.uid, aliado2.uid])
        self.assertIn(talisman, j0.castillo)
        self.assertEqual(len(j0.castillo), 1)
        self.assertEqual(j0.castillo[0].uid, talisman.uid)
        self.assertIs(talisman.zona, Zone.CASTILLO)

    def test_robar_omite_multiples_cartas_protegidas(self):
        """Múltiples cartas marcadas como jugandose son omitidas al robar."""
        game = nueva()
        t1 = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        t2 = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        a1 = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        j0 = game.state.jugadores[0]
        j0.castillo.clear()
        j0.castillo.extend([t1, t2, a1])
        t1.jugandose = True
        t2.jugandose = True

        robadas = game.state.robar(0, 1)

        self.assertEqual([c.uid for c in robadas], [a1.uid])
        self.assertEqual(len(j0.castillo), 2)
        self.assertEqual(list(j0.castillo), [t1, t2])

    def test_robar_con_solo_carta_protegida_no_causa_derrota_hasta_cierre(self):
        """Si la única carta en el Castillo es el Talismán jugándose:

        Robar intenta ejecutarse y obtiene 0 cartas sin causar derrota.
        La derrota ocurre solo al finalizar la jugada cuando el Talismán
        abandona físicamente el Castillo hacia el Cementerio.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        oros(game, 0, 5)
        declarar_resolucion(game, talisman, [{"v": "robar", "params": {"n": 1}}])

        # Solo está el talismán en el castillo
        j0 = game.state.jugadores[0]
        self.assertEqual(len(j0.castillo), 1)
        self.assertIs(j0.castillo[0], talisman)

        resultado = buscar_jugar(game, 0, talisman)

        # Durante la resolución de robar, se obtuvieron 0 cartas y no hubo derrota inmediata.
        # Al finalizar, el talismán se movió a Cementerio y en ese instante el Castillo quedó vacío -> derrota inmediata.
        self.assertEqual(game.state.ganador, 1) # P1 gana, P0 pierde por castillo vacío
        self.assertEqual(len(j0.mano), 0) # No robó nada
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertFalse(talisman.jugandose)

    def test_robar_de_castillo_rival_con_carta_protegida(self):
        """Robar del Castillo rival omite cartas protegidas en el rival."""
        game = nueva()
        t_rival = poner(game, definicion(CardType.TALISMAN), 1, Zone.CASTILLO)
        a_rival = poner(game, definicion(CardType.ALIADO), 1, Zone.CASTILLO)
        j1 = game.state.jugadores[1]
        j1.castillo.clear()
        j1.castillo.extend([t_rival, a_rival])
        t_rival.jugandose = True

        # P0 roba del Castillo de P1 usando el método de estado
        robadas = game.state.robar(1, 1)

        self.assertEqual([c.uid for c in robadas], [a_rival.uid])
        self.assertIn(t_rival, j1.castillo)

    def test_busqueda_interactiva_no_ofrece_carta_protegida(self):
        """Una búsqueda interactiva en el Castillo no ofrece como candidata

        a la carta que se está jugando.
        """
        from myl.engine.efectos import buscar_castillo
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        talisman.jugandose = True

        res = buscar_castillo(game, 0, n=1, origen="castillo_propio", destino="mano")

        self.assertEqual(res.get("estado"), "pendiente_de_seleccion")
        self.assertEqual(len(game.elecciones), 1)
        eleccion = game.elecciones[0]
        self.assertIn(aliado.uid, eleccion.candidatos)
        self.assertNotIn(talisman.uid, eleccion.candidatos)

    def test_revalidacion_de_buscar_excluye_carta_protegida(self):
        """La revalidación interactiva de búsqueda excluye una carta protegida."""
        from myl.engine.efectos import buscar_castillo
        game = nueva()
        aliado1 = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)
        aliado2 = poner(game, definicion(CardType.ALIADO), 0, Zone.CASTILLO)

        res = buscar_castillo(game, 0, n=2, origen="castillo_propio", destino="mano")
        eleccion = game.elecciones[0]
        self.assertTrue(eleccion.validador_eleccion((aliado1.uid,)))

        # Si aliado2 se marca como jugándose, deja de ser interactuable
        aliado2.jugandose = True
        self.assertFalse(eleccion.validador_eleccion((aliado2.uid,)))

    def test_consultas_de_costes_excluyen_cartas_protegidas(self):
        """Las consultas y pagos de coste excluyen cartas que se están jugando."""
        from myl.engine.costes import Coste, puede_pagar_accion, pagar_accion
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        talisman.jugandose = True

        coste = Coste(accion="botar", n=1, zona=Zone.CASTILLO)
        # Solo hay el talismán en Castillo y está protegido: no se puede pagar
        pagable, motivo = puede_pagar_accion(game, 0, coste)
        self.assertFalse(pagable)
        self.assertIn("0", motivo)

    def test_cierre_mueve_talisman_a_destino_final_incluso_si_es_ultima_carta(self):
        """El cierre reglamentario tras jugar el Talismán lo mueve al Cementerio

        y produce la derrota por Castillo vacío si era la última carta física.
        """
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        oros(game, 0, 5)
        # Efecto inocuo que no roba
        declarar_resolucion(game, talisman, [{"v": "generar_oro", "params": {"n": 1}}])

        self.assertEqual(len(game.state.jugadores[0].castillo), 1)
        resultado = buscar_jugar(game, 0, talisman)

        self.assertEqual(game.state.ganador, 1)
        self.assertIs(talisman.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].castillo), 0)

    def test_buscar_oro_pagado_con_protegida_baraja_en_huecos_y_etb_tras_cementerio(self):
        """CP-039/CP-038 extendidos a Buscar (decisión del usuario 2026-10-06).

        Un Talismán que resuelve desde su Castillo busca un Aliado y lo pone
        en Oro Pagado: el barajado deja fuera al Talismán (huecos), el
        Talismán va al Cementerio y solo entonces el ETB abre su elección.
        """
        from unittest.mock import patch
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = nueva(77910 + jugador)
                talisman = poner(game, definicion(CardType.TALISMAN),
                                 jugador, Zone.CASTILLO)
                aliado = poner(game, definicion(CardType.ALIADO), jugador,
                               Zone.CASTILLO)
                otras = [poner(game, definicion(CardType.ORO), jugador,
                               Zone.CASTILLO) for _ in range(3)]
                castillo = game.state.jugadores[jugador].castillo
                castillo.remove(talisman)
                castillo.insert(1, talisman)
                oros(game, jugador, 5)
                elegible = poner(game, definicion(CardType.TOTEM), jugador,
                                 Zone.CEMENTERIO)
                agregar_etb(game, aliado, [{
                    "v": "buscar", "params": {
                        "n": 1, "origen": "cementerio_propio",
                        "destino": "mano",
                    },
                }])
                declarar_resolucion(game, talisman, [{
                    "v": "buscar", "params": {
                        "n": 1, "origen": "castillo_propio",
                        "destino": "oro_pagado", "seleccion": [aliado.uid],
                    },
                }])
                barajadas = []
                clase = type(game.rng)
                original = clase.shuffle

                def espiar(rng, lista):
                    barajadas.append(list(lista))
                    return original(rng, lista)

                with patch.object(clase, "shuffle", espiar):
                    buscar_jugar(game, jugador, talisman)

                # Primero el barajado interno (en huecos, sin la protegida);
                # después el del propio Buscar/Jugar, ya sin Talismán.
                self.assertEqual(len(barajadas), 2)
                self.assertNotIn(talisman, barajadas[0])
                self.assertEqual({c.uid for c in barajadas[0]},
                                 {o.uid for o in otras})
                self.assertEqual(len(game.elecciones), 1)
                self.assertIs(talisman.zona, Zone.CEMENTERIO)
                self.assertFalse(talisman.jugandose)
                self.assertIs(aliado.zona, Zone.ORO_PAGADO)
                avisos = [
                    e for e in game.state.log.of_type(
                        "criterio_provisional_aplicado")
                    if e.datos.get("criterio") in ("CP-038", "CP-039")
                ]
                self.assertEqual(sorted(e.datos["criterio"] for e in avisos),
                                 ["CP-038", "CP-039"])
                game.aplicar(Action.elegir_cartas((elegible.uid,)))
                self.assertIs(elegible.zona, Zone.MANO)


if __name__ == "__main__":
    unittest.main(verbosity=2)
