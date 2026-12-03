"""Auditoría de Buscar → jugar Armas por la ruta común (fixtures sintéticos)."""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plantilla_cartas import definicion_libre  # noqa: E402

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.continuas import _Declaracion  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 76231) -> Game:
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
    game.state.tp = TP.VIGILIA_LIBRE
    game.state.turno_de = 0
    return game


def _con_programa() -> set[str]:
    """Numeros de carta con entrada en el catalogo (el fixture los evita: una
    carta conectada cambia el flujo que se prueba; F4 D.FUERZA, #043)."""
    from myl.engine.catalogo import cargar_catalogo

    return {k.lstrip("0") for k in cargar_catalogo()["cartas"]}


def definicion(tipo: CardType, coste_min: int | None = None):
    # El pool sin entrada se agota al conectar el catalogo: se acepta una
    # conectada SIN disparadores (su ETB si se ejecutaria al jugarla por la
    # ruta de `buscar`).
    return definicion_libre(None, tipo, coste_min=coste_min,
                            sin_programa=True)


def poner(game: Game, d, owner: int, zona: Zone) -> CardInst:
    from plantilla_cartas import neutralizar

    neutralizar(game, d)
    inst = CardInst(
        uid=game.state.nuevo_uid(), def_id=d.id, owner=owner,
        controller=owner if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    game.state.jugadores[owner].zona(zona).append(inst)
    return inst


def buscar_jugar_arma(
    game: Game, arma: CardInst, *, portador: int | None = None,
    origen: str = "castillo_propio", jugador: int = 0,
    sin_pagar_coste_impreso: bool = False, resto: list[dict] | None = None,
):
    params = {
        "n": 1, "origen": origen, "destino": "jugar",
        "seleccion": [arma.uid], "jugador_juega": jugador,
        "autorizar_jugar_desde_origen": True,
        "sin_pagar_coste_impreso": sin_pagar_coste_impreso,
    }
    if portador is not None:
        params["portador"] = portador
    programa = [{"v": "buscar", "params": params}]
    programa.extend(resto or ())
    return aplicar_programa(game, programa, jugador)


def oros(game: Game, jugador: int, cantidad: int) -> list[CardInst]:
    return [poner(game, definicion(CardType.ORO), jugador, Zone.RESERVA_ORO)
            for _ in range(cantidad)]


def agregar_etb(game: Game, inst: CardInst, pasos: list[dict]) -> None:
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture Buscar/Jugar Arma",
        "programa": [{
            "evento": "etb", "clave": "fixture:etb_arma_buscar",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False, "completo_carta": False,
    }


def imponer_coste_buscar(game: Game, fuente: CardInst, n: int = 1) -> None:
    declaracion = _Declaracion(
        clave="fixture:coste_buscar_antes_de_jugar_arma",
        texto=f"Para Buscar, paga {n} Oro",
        condiciones=[], objetivo="", prohibe="",
    )
    declaracion.alcance = "controlador"
    declaracion.costes_adicionales = [{
        "accion": "buscar", "pagador": "controlador",
        "origenes": ["castillo_propio"],
        "coste": {"tipo": "oro", "n": n},
    }]
    game.restricciones_declaradas.setdefault(fuente.def_id, []).append(
        declaracion,
    )


def agregar_eleccion_al_jugar_sin_coste(
    game: Game, inst: CardInst,
) -> None:
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture de elección al jugar sin coste",
        "programa": [{
            "evento": "jugada_sin_coste",
            "clave": "fixture:eleccion_jugada_sin_coste",
            "op": "elegir_entre",
            "opciones": [
                {"clave": "seguir_a", "pasos": []},
                {"clave": "seguir_b", "pasos": []},
            ],
        }],
        "completo": False, "completo_carta": False,
    }
    game.registrar_habilidades_de(inst)


class BuscarJugarArmas(unittest.TestCase):
    def test_portador_explicito_en_linea_ataque_es_legal(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacante = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        pagos = oros(game, 0, int(d_arma.coste_oro or 0))
        game.state.tp = TP.REACT_ATAQUE

        resultado = buscar_jugar_arma(game, arma, portador=atacante.uid)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, atacante.armas)
        self.assertEqual((arma.owner, arma.controller), (0, 0))
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in pagos))
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

    def test_portador_unico_en_linea_ataque_se_enumera_y_se_selecciona(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacante = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        pagos = oros(game, 0, int(d_arma.coste_oro or 0))
        game.state.tp = TP.REACT_ATAQUE

        resultado = buscar_jugar_arma(game, arma)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.elecciones, [])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, atacante.armas)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in pagos))
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

    def test_varios_portadores_en_ataque_abren_eleccion_determinista(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacantes = [
            poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_ATAQUE)
            for _ in range(2)
        ]
        oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].candidatos,
                         tuple(c.uid for c in atacantes))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        game.aplicar(Action.elegir_cartas((atacantes[1].uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(atacantes[0].armas, [])
        self.assertEqual(atacantes[1].armas, [arma.uid])
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

    def test_eleccion_incluye_portadores_de_defensa_y_ataque_en_orden_fijo(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        defensa = poner(game, definicion(CardType.ALIADO), 0,
                        Zone.LINEA_DEFENSA)
        ataque = poner(game, definicion(CardType.ALIADO), 0,
                       Zone.LINEA_ATAQUE)
        oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].candidatos,
                         (defensa.uid, ataque.uid))
        game.aplicar(Action.elegir_cartas((ataque.uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(ataque.armas, [arma.uid])
        self.assertEqual(defensa.armas, [])

    def test_aliado_atacante_con_arma_ya_portada_no_es_legal(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacante = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        ya_portada = poner(game, definicion(CardType.ARMA), 0,
                           Zone.LINEA_APOYO)
        atacante.armas.append(ya_portada.uid)
        pagos = oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        buscar_jugar_arma(game, arma)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual(atacante.armas, [ya_portada.uid])
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])

    def test_aliado_atacante_con_prohibicion_de_portar_no_es_legal(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacante = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        fuente = poner(game, definicion(CardType.TOTEM), 1,
                       Zone.LINEA_APOYO)
        game.restricciones_declaradas[fuente.def_id] = [_Declaracion(
            clave="fixture:no_portar_ataque",
            texto="Los Aliados oponentes no pueden portar Armas.",
            objetivo="aliados_oponentes", prohibe="no_portar_arma",
        )]
        pagos = oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        buscar_jugar_arma(game, arma)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual(atacante.armas, [])
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])

    def test_aliado_atacante_rival_es_portador_si_no_hay_restriccion(self):
        """Regla confirmada: un Arma generica puede portarse en un Aliado rival."""
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado_rival = poner(game, definicion(CardType.ALIADO), 1,
                             Zone.LINEA_ATAQUE)
        pagos = oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma, portador=aliado_rival.uid)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((arma.owner, arma.controller), (0, 1))
        self.assertEqual((aliado_rival.owner, aliado_rival.controller), (1, 1))
        self.assertIn(arma.uid, aliado_rival.armas)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in pagos))

    def test_aliado_atacante_rival_se_rechaza_si_el_texto_exige_propios(self):
        """La restriccion escrita del Arma sigue mandando sobre el defecto."""
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        game.habilidades.setdefault(arma.def_id, {})["portadores"] = "propios"
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado_rival = poner(game, definicion(CardType.ALIADO), 1,
                             Zone.LINEA_ATAQUE)
        pagos = oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        buscar_jugar_arma(game, arma, portador=aliado_rival.uid)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual(aliado_rival.armas, [])
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])

    def test_aliado_de_otro_dueno_controlado_por_jugador_puede_portar(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 1,
                       Zone.LINEA_DEFENSA)
        game.state.mover(
            aliado, Zone.LINEA_ATAQUE, controlador=0,
            razon="fixture_control_de_aliado_ajeno",
        )
        oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        buscar_jugar_arma(game, arma, portador=aliado.uid)

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((aliado.owner, aliado.controller), (1, 0))
        self.assertEqual((arma.owner, arma.controller), (0, 0))
        self.assertEqual(aliado.armas, [arma.uid])

    def test_portador_movido_de_defensa_a_ataque_durante_eleccion_sigue_legal(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        defensa = poner(game, definicion(CardType.ALIADO), 0,
                        Zone.LINEA_DEFENSA)
        elegido = poner(game, definicion(CardType.ALIADO), 0,
                        Zone.LINEA_DEFENSA)
        oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].candidatos,
                         (defensa.uid, elegido.uid))
        game.state.mover(
            elegido, Zone.LINEA_ATAQUE, controlador=0,
            razon="fixture_atacante_durante_eleccion",
        )
        game.aplicar(Action.elegir_cartas((elegido.uid,)))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(elegido.zona, Zone.LINEA_ATAQUE)
        self.assertEqual(elegido.armas, [arma.uid])

    def test_portador_en_coleccion_fisica_incoherente_se_rechaza(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        atacante = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        game.state.jugadores[0].linea_ataque.remove(atacante)
        game.state.jugadores[1].linea_ataque.append(atacante)
        pagos = oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))

        buscar_jugar_arma(game, arma, portador=atacante.uid)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual(atacante.armas, [])
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])

    def test_jugar_arma_ordinaria_sigue_limitada_a_vigilia(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.MANO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado_ataque = poner(game, definicion(CardType.ALIADO), 0,
                              Zone.LINEA_ATAQUE)
        aliado_defensa = poner(game, definicion(CardType.ALIADO), 0,
                               Zone.LINEA_DEFENSA)
        aliado_defensa.turno_entrada_juego = 0
        oros(game, 0, int(DB.get(arma.def_id).coste_oro or 0))
        game.state.activo = 0
        game.state.inactivo = 1
        game.state.turno_de = 0
        game.state.tp = TP.DECLARAR_ATAQUE

        legales = game.acciones_legales(0)

        self.assertTrue(aliado_ataque.zona is Zone.LINEA_ATAQUE)
        self.assertTrue(any(
            accion.tipo is Action.atacar([aliado_defensa.uid]).tipo
            for accion in legales
        ))
        self.assertFalse(any(
            accion.tipo is Action.jugar(
                arma.uid, objetivo=aliado_ataque.uid,
            ).tipo
            for accion in legales
        ))

    def test_busca_y_juega_arma_con_portador_explicito_por_ruta_comun(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        respaldo = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        oro = oros(game, 0, int(d_arma.coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma, portador=aliado.uid)

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((arma.owner, arma.controller), (0, 0))
        self.assertIn(arma.uid, aliado.armas)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in oro))
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertIs(respaldo.zona, Zone.CASTILLO)

    def test_portador_se_elige_antes_de_pagar_y_luego_sigue_el_programa(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliados = [
            poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
            for _ in range(2)
        ]
        oro = oros(game, 0, int(d_arma.coste_oro or 0))
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)

        resultado = buscar_jugar_arma(
            game, arma, resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(resultado["pendientes"]), 1)
        pendiente = game.elecciones[0]
        self.assertEqual(pendiente.jugador, 0)
        self.assertEqual(pendiente.minimo, 1)
        self.assertEqual(pendiente.maximo, 1)
        self.assertEqual(set(pendiente.candidatos), {a.uid for a in aliados})
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in oro))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])

        elegido = aliados[1]
        game.aplicar(Action.elegir_cartas((elegido.uid,)))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, elegido.armas)
        self.assertNotIn(arma.uid, aliados[0].armas)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in oro))
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)

    def test_coste_de_buscar_precede_al_juego_y_no_se_repite_al_elegir_portador(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        robar = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 0, zona)
            for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE)
        ]
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        imponer_coste_buscar(game, fuente)
        pagos = oros(game, 0, 1 + int(d_arma.coste_oro or 0))

        resultado = buscar_jugar_arma(
            game, arma,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].opciones, ("pagar", "no_pagar"))
        self.assertEqual(game.state.log.of_type("buscar_coste_adicional_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))

        game.aplicar(Action.elegir_opcion("pagar"))

        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].clave, "jugar_arma_portador:0")
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(sum(c.zona is Zone.ORO_PAGADO for c in pagos), 1)
        self.assertEqual(sum(c.zona is Zone.RESERVA_ORO for c in pagos),
                         len(pagos) - 1)

        game.aplicar(Action.elegir_cartas((portadores[0].uid,)))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portadores[0].armas)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in pagos))
        self.assertEqual(len(game.state.log.of_type("buscar_coste_adicional_pagado")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertIs(robar.zona, Zone.MANO)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)

    def test_sin_portador_legal_no_cobra_ni_declara(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        for _ in range(2):
            aliado = poner(game, definicion(CardType.ALIADO), 0,
                           Zone.LINEA_DEFENSA)
            poner(game, definicion(CardType.ARMA), 0, Zone.LINEA_APOYO)
            aliado.armas.append(game.state.jugadores[0].linea_apoyo[-1].uid)
        oro = oros(game, 0, int(d_arma.coste_oro or 0))

        buscar_jugar_arma(game, arma)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in oro))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertNotIn(str(arma.uid), repr(game.eventos_publicos()))
        self.assertNotIn(DB.get(arma.def_id).nombre,
                         repr(game.eventos_publicos()))
        self.assertNotIn(str(arma.uid), repr(game.eventos_para(1)))

    def test_portador_explicito_fuera_de_juego_se_rechaza_sin_pago(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        fuera = poner(game, definicion(CardType.ALIADO), 0, Zone.CEMENTERIO)
        oro = oros(game, 0, int(d_arma.coste_oro or 0))

        buscar_jugar_arma(game, arma, portador=fuera.uid)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in oro))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])

    def test_arma_del_castillo_rival_conserva_dueno_y_toma_control_del_portador(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 1, Zone.CASTILLO)
        respaldo = poner(game, definicion(CardType.TALISMAN), 1, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        # La legalidad se basa en quién controla al Portador, no en su dueño.
        aliado.owner = 1
        coste = int(d_arma.coste_oro or 0)
        pagos = oros(game, 0, coste)

        resultado = buscar_jugar_arma(
            game, arma, origen="castillo_rival", jugador=0,
            portador=aliado.uid,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((arma.owner, arma.controller), (1, 0))
        self.assertIn(arma.uid, aliado.armas)
        self.assertIn(arma, game.state.jugadores[0].linea_apoyo)
        self.assertNotIn(arma, game.state.jugadores[1].linea_apoyo)
        self.assertIs(respaldo.zona, Zone.CASTILLO)
        self.assertTrue(all(c.zona is Zone.ORO_PAGADO for c in pagos))

        # El arrastre posterior vuelve a la zona del dueño del Arma y limpia
        # tanto el controlador como el vínculo con el portador.
        self.assertEqual(game.destruir_varias([aliado]), [aliado.uid])
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(arma.owner, 1)
        self.assertIsNone(arma.controller)
        self.assertNotIn(arma.uid, aliado.armas)

    def test_exencion_impresa_y_oro_virtual_filtrado_a_armas(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CEMENTERIO)
        arma.coste_adicional = 1
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"

        resultado = buscar_jugar_arma(
            game, arma, origen="cementerio_propio", portador=aliado.uid,
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertTrue(arma.jugada_sin_coste_impreso)
        self.assertEqual((jugador.oro_virtual,
                          jugador.oro_virtual_filtro), (0, ""))
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)

        otro = nueva(seed=76232)
        arma_2 = poner(otro, definicion(CardType.ARMA, coste_min=1),
                       0, Zone.CEMENTERIO)
        arma_2.coste_adicional = 1
        aliado_2 = poner(otro, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_DEFENSA)
        jugador_2 = otro.state.jugadores[0]
        jugador_2.oro_virtual = 1
        jugador_2.oro_virtual_filtro = "Aliados"

        buscar_jugar_arma(
            otro, arma_2, origen="cementerio_propio", portador=aliado_2.uid,
            sin_pagar_coste_impreso=True,
        )

        self.assertIs(arma_2.zona, Zone.CEMENTERIO)
        self.assertEqual((jugador_2.oro_virtual,
                          jugador_2.oro_virtual_filtro), (1, "Aliados"))
        self.assertEqual(otro.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(otro.state.log.of_type("coste_pagado"), [])

    def test_sin_portador_legal_por_restriccion_no_declara_ni_cobra(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        aliado = poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
        fuente = poner(game, definicion(CardType.TOTEM), 1, Zone.LINEA_APOYO)
        game.restricciones_declaradas[fuente.def_id] = [_Declaracion(
            clave="fixture:no_portar_arma",
            texto="Los Aliados oponentes no pueden portar Armas.",
            objetivo="aliados_oponentes", prohibe="no_portar_arma",
        )]
        pagos = oros(game, 0, int(d_arma.coste_oro or 0))

        buscar_jugar_arma(game, arma)

        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertFalse(aliado.armas)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])

    def test_eleccion_revalida_portador_antes_de_cualquier_cobro(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 0, zona)
            for zona in (Zone.LINEA_ATAQUE, Zone.LINEA_DEFENSA)
        ]
        pagos = oros(game, 0, int(d_arma.coste_oro or 0))

        buscar_jugar_arma(game, arma)
        pendiente = game.elecciones[0]
        invalido, valido = portadores
        game.state.mover(invalido, Zone.CEMENTERIO, razon="fixture_portador_sale")
        cantidad_eventos = len(game.state.log)

        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas((invalido.uid,)))

        self.assertIs(game.elecciones[0], pendiente)
        self.assertEqual(tuple(pendiente.eleccion_uids), ())
        self.assertEqual(len(game.state.log), cantidad_eventos)
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertTrue(all(c.zona is Zone.RESERVA_ORO for c in pagos))
        game.aplicar(Action.elegir_cartas((valido.uid,)))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, valido.armas)

    def test_eleccion_privada_no_publica_arma_hasta_declaracion(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
            for _ in range(2)
        ]
        oros(game, 0, int(d_arma.coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma)

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertNotIn(str(arma.uid), repr(game.eventos_publicos()))
        self.assertNotIn(DB.get(arma.def_id).nombre, repr(game.eventos_publicos()))
        self.assertNotIn(str(arma.uid), repr(game.eventos_para(1)))
        # El UID del Arma tampoco aparece en la clave pública de la elección.
        self.assertNotIn(str(arma.uid), game.elecciones[0].clave)
        game.aplicar(Action.elegir_cartas((portadores[0].uid,)))
        declaracion = game.state.log.of_type("carta_jugada_declarada")
        self.assertEqual(len(declaracion), 1)
        self.assertEqual(declaracion[0].datos["carta"], arma.uid)

    def test_jugador_que_juega_decide_portador_y_buscar_conserva_controlador(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     1, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 1, Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 1, Zone.LINEA_DEFENSA)
            for _ in range(2)
        ]
        carta_de_p0 = poner(game, definicion(CardType.TALISMAN),
                            0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        oros(game, 1, int(DB.get(arma.def_id).coste_oro or 0))

        resultado = aplicar_programa(game, [
            {"v": "buscar", "params": {
                "n": 1, "origen": "castillo_rival", "destino": "jugar",
                "seleccion": [arma.uid], "jugador_juega": "rival",
                "autorizar_jugar_desde_origen": True,
            }},
            {"v": "robar", "params": {"n": 1}},
        ], 0)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].jugador, 1)
        self.assertEqual(game.state.log.of_type("robar"), [])
        game.aplicar(Action.elegir_cartas((portadores[1].uid,)))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual((arma.owner, arma.controller), (1, 1))
        self.assertIn(arma.uid, portadores[1].armas)
        self.assertIs(carta_de_p0.zona, Zone.MANO)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        evento_robo, = game.state.log.of_type("robar")
        self.assertEqual(evento_robo.jugador, 0)
        self.assertEqual(evento_robo.datos["cartas"], [carta_de_p0.uid])

    def test_portador_ya_ocupado_no_se_ofrece_si_hay_otro_legal(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        ocupado = poner(game, definicion(CardType.ALIADO), 0,
                        Zone.LINEA_DEFENSA)
        otra_arma = poner(game, definicion(CardType.ARMA), 0,
                          Zone.LINEA_APOYO)
        ocupado.armas.append(otra_arma.uid)
        libre = poner(game, definicion(CardType.ALIADO), 0,
                      Zone.LINEA_DEFENSA)
        oros(game, 0, int(d_arma.coste_oro or 0))

        resultado = buscar_jugar_arma(game, arma)

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.elecciones, [])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, libre.armas)
        self.assertEqual(ocupado.armas, [otra_arma.uid])

    def test_eleccion_de_portador_espera_etb_con_otra_eleccion(self):
        game = nueva()
        d_arma = definicion(CardType.ARMA, coste_min=1)
        arma = poner(game, d_arma, 0, Zone.CASTILLO)
        respaldo = poner(game, definicion(CardType.TALISMAN), 0,
                         Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 0, zona)
            for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE)
        ]
        candidatas_etb = [
            poner(game, definicion(CardType.TALISMAN), 0, Zone.DESTIERRO)
            for _ in range(2)
        ]
        robar = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        oros(game, 0, int(d_arma.coste_oro or 0))
        agregar_etb(game, arma, [{
            "v": "buscar", "params": {
                "n": 1, "origen": "destierro_propio",
                "destino": "cementerio",
            },
        }])

        resultado = buscar_jugar_arma(
            game, arma, resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertTrue(resultado["pendientes"])
        self.assertEqual(game.elecciones[0].clave,
                         "jugar_arma_portador:0")
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])
        game.aplicar(Action.elegir_cartas((portadores[1].uid,)))

        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portadores[1].armas)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].clave,
                         "buscar:0:destierro_propio")
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.log.of_type("barajar_castillo"), [])

        game.aplicar(Action.elegir_cartas((candidatas_etb[0].uid,)))

        self.assertIs(candidatas_etb[0].zona, Zone.CEMENTERIO)
        self.assertIs(candidatas_etb[1].zona, Zone.DESTIERRO)
        self.assertIs(robar.zona, Zone.MANO)
        self.assertIs(respaldo.zona, Zone.CASTILLO)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 1)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(game.state.log.of_type("robar")), 1)
        self.assertLess(
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "buscar_resuelto"),
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "barajar_castillo"),
        )
        self.assertLess(
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "barajar_castillo"),
            next(i for i, e in enumerate(game.state.log)
                 if e.tipo == "robar"),
        )
        self.assertEqual(game.elecciones, [])

    def test_portador_invalido_durante_disparador_no_completa_luego(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        portadores = [
            poner(game, definicion(CardType.ALIADO), 0, zona)
            for zona in (Zone.LINEA_ATAQUE, Zone.LINEA_DEFENSA)
        ]
        arma.coste_adicional = 1
        game.state.jugadores[0].oro_virtual = 1
        game.state.jugadores[0].oro_virtual_filtro = "Armas"
        robar = poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        fuente = poner(game, definicion(CardType.TOTEM), 0,
                       Zone.LINEA_APOYO)
        agregar_eleccion_al_jugar_sin_coste(game, fuente)

        resultado = aplicar_programa(game, [{
            "op": "luego", "verbos_1": ["buscar"],
            "verbos_2": ["robar"], "n": 1,
            "origen": "castillo_propio", "destino": "jugar",
            "seleccion": [arma.uid], "jugador_juega": 0,
            "autorizar_jugar_desde_origen": True,
            "sin_pagar_coste_impreso": True,
        }], 0)

        self.assertTrue(resultado["pendientes"])
        game.aplicar(Action.elegir_cartas((portadores[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].opciones,
                         ("seguir_a", "seguir_b"))
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        portador = portadores[0]
        game.state.mover(portador, Zone.CEMENTERIO,
                         razon="fixture_portador_sale_tras_declarar")

        game.aplicar(Action.elegir_opcion("seguir_a"))

        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIsNone(arma.controller)
        self.assertNotIn(arma.uid, portador.armas)
        self.assertIs(robar.zona, Zone.CASTILLO)
        self.assertEqual(game.state.log.of_type("robar"), [])
        self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        self.assertEqual(len(game.state.log.of_type("luego_primera_completa")), 0)
        self.assertEqual(len(game.state.log.of_type("luego_no_se_resuelve")), 1)
        self.assertEqual(game.elecciones, [])

    def test_portador_revalidado_tras_pago_si_cambia_control_capacidad_o_prohibicion(self):
        for cambio in ("control", "capacidad", "prohibicion"):
            with self.subTest(cambio=cambio):
                game = nueva(76310 + len(cambio))
                arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                             0, Zone.CASTILLO)
                poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
                portador = poner(game, definicion(CardType.ALIADO), 0,
                                 Zone.LINEA_ATAQUE)
                otro = poner(game, definicion(CardType.ALIADO), 0,
                             Zone.LINEA_DEFENSA)
                arma.coste_adicional = 1
                game.state.jugadores[0].oro_virtual = 1
                game.state.jugadores[0].oro_virtual_filtro = "Armas"
                fuente_jugada = poner(game, definicion(CardType.TOTEM), 0,
                                      Zone.LINEA_APOYO)
                agregar_eleccion_al_jugar_sin_coste(game, fuente_jugada)
                otra_fuente_def = next(
                    d for d in DB.all()
                    if d.tipo is CardType.TOTEM
                    and d.id != fuente_jugada.def_id
                )
                otra_fuente = poner(game, otra_fuente_def, 1,
                                    Zone.LINEA_APOYO)
                poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)

                resultado = aplicar_programa(game, [{
                    "op": "luego", "verbos_1": ["buscar"],
                    "verbos_2": ["robar"], "n": 1,
                    "origen": "castillo_propio", "destino": "jugar",
                    "seleccion": [arma.uid], "jugador_juega": 0,
                    "autorizar_jugar_desde_origen": True,
                    "sin_pagar_coste_impreso": True,
                }], 0)
                self.assertTrue(resultado["pendientes"])
                game.aplicar(Action.elegir_cartas((portador.uid,)))
                self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
                self.assertEqual(
                    len(game.elecciones), 1,
                    [(e.clave, e.opciones, e.jugador) for e in game.elecciones],
                )

                if cambio == "control":
                    game.state.mover(
                        portador, Zone.LINEA_DEFENSA, controlador=1,
                        razon="fixture_portador_cambia_control_tras_pago",
                    )
                elif cambio == "capacidad":
                    ya_portada = poner(
                        game, definicion(CardType.ARMA), 0,
                        Zone.LINEA_APOYO,
                    )
                    portador.armas.append(ya_portada.uid)
                else:
                    game.restricciones_declaradas[otra_fuente.def_id] = [
                        _Declaracion(
                            clave="fixture:no_portar_durante_suspension",
                            texto="Los Aliados oponentes no pueden portar Armas.",
                            objetivo="aliados_oponentes",
                            prohibe="no_portar_arma",
                        ),
                    ]

                game.aplicar(Action.elegir_opcion("seguir_a"))

                if cambio == "control":
                    # Cambiar el control a un Aliado rival ya es legal con el
                    # defecto general: el Arma entra y sigue a su portador.
                    self.assertIs(arma.zona, Zone.LINEA_APOYO)
                    self.assertEqual(arma.owner, 0)
                    self.assertEqual(arma.controller, 1)
                    self.assertEqual(portador.controller, 1)
                    self.assertIn(arma.uid, portador.armas)
                    continue
                self.assertIs(arma.zona, Zone.CEMENTERIO)
                self.assertEqual(arma.owner, 0)
                self.assertNotIn(arma.uid, portador.armas)
                self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
                self.assertEqual(len(game.state.log.of_type("carta_jugada_declarada")), 1)
                self.assertEqual(game.state.log.of_type("carta_jugada"), [])
                self.assertEqual(game.state.log.of_type("robar"), [])
                self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
                self.assertEqual(len(game.state.log.of_type("luego_no_se_resuelve")), 1)
                self.assertEqual(otro.armas, [])

    def test_recargo_impagable_no_consume_oro_virtual_ni_revela_arma(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        poner(game, definicion(CardType.TALISMAN), 0, Zone.CASTILLO)
        portador = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_ATAQUE)
        arma.coste_adicional = 2
        jugador = game.state.jugadores[0]
        jugador.oro_virtual = 1
        jugador.oro_virtual_filtro = "Armas"

        resultado = buscar_jugar_arma(
            game, arma, portador=portador.uid,
            sin_pagar_coste_impreso=True,
        )

        self.assertEqual(resultado["errores"], {})
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertEqual((jugador.oro_virtual,
                          jugador.oro_virtual_filtro), (1, "Armas"))
        self.assertEqual(game.state.log.of_type("coste_pagado"), [])
        self.assertEqual(game.state.log.of_type("carta_jugada_declarada"), [])
        self.assertEqual(len(game.state.log.of_type("buscar_jugar_no_realizada")), 1)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 1)
        publico = repr(game.eventos_publicos())
        self.assertNotIn(str(arma.uid), publico)
        self.assertNotIn(DB.get(arma.def_id).nombre, publico)

    def test_arma_jugada_por_buscar_conserva_arrastre_en_salidas(self):
        for salida in ("destruir", "desterrar", "barajar"):
            with self.subTest(salida=salida):
                game = nueva(76300 + len(salida))
                d_arma = definicion(CardType.ARMA, coste_min=1)
                arma = poner(game, d_arma, 1, Zone.CASTILLO)
                poner(game, definicion(CardType.TALISMAN), 1,
                     Zone.CASTILLO)
                portador = poner(game, definicion(CardType.ALIADO), 0,
                                 Zone.LINEA_ATAQUE)
                oros(game, 0, int(d_arma.coste_oro or 0))

                resultado = buscar_jugar_arma(
                    game, arma, portador=portador.uid,
                    origen="castillo_rival",
                )
                self.assertEqual(resultado["errores"], {})
                self.assertIs(arma.zona, Zone.LINEA_APOYO)
                self.assertEqual((arma.owner, arma.controller), (1, 0))
                self.assertIn(arma.uid, portador.armas)

                if salida == "destruir":
                    self.assertEqual(game.destruir_varias([portador]),
                                     [portador.uid])
                    zona_esperada = Zone.CEMENTERIO
                elif salida == "desterrar":
                    self.assertTrue(game.desterrar(portador))
                    zona_esperada = Zone.DESTIERRO
                else:
                    # Usa el movimiento normal de salida que emplea Barajar
                    # desde la mesa: el Arma acompaña al Portador al Castillo
                    # de su propio dueño y pierde su controlador.
                    game.state.mover(
                        portador, Zone.CASTILLO, index="fondo",
                        razon="barajado",
                    )
                    zona_esperada = Zone.CASTILLO

                self.assertIs(portador.zona, zona_esperada)
                self.assertIs(arma.zona, zona_esperada)
                self.assertIn(arma, game.state.jugadores[arma.owner].zona(
                    zona_esperada))
                self.assertEqual(arma.owner, 1)
                self.assertIsNone(arma.controller)
                self.assertEqual(portador.armas, [])

    def test_ultima_carta_del_castillo_corta_entrada_y_continuacion(self):
        game = nueva()
        arma = poner(game, definicion(CardType.ARMA, coste_min=1),
                     0, Zone.CASTILLO)
        portador = poner(game, definicion(CardType.ALIADO), 0,
                         Zone.LINEA_DEFENSA)
        agregar_etb(game, arma, [{"v": "robar", "params": {"n": 1}}])

        resultado = buscar_jugar_arma(
            game, arma, portador=portador.uid,
            sin_pagar_coste_impreso=True,
            resto=[{"v": "robar", "params": {"n": 1}}],
        )

        self.assertEqual(resultado["errores"], {})
        self.assertEqual(game.state.ganador, 1)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, portador.armas)
        self.assertEqual(len(game.state.log.of_type("carta_jugada")), 0)
        self.assertEqual(len(game.state.log.of_type("etb_dispara")), 0)
        self.assertEqual(len(game.state.log.of_type("barajar_castillo")), 0)
        self.assertEqual(len(game.state.log.of_type("robar")), 0)
        self.assertEqual(len(game.state.jugadores[0].mano), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
