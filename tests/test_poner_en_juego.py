"""Regresiones de la etapa 2: entrada unitaria por efecto."""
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
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, aplicar_programa, poner_en_juego,
)


DB = CardDb.load()


def nueva(seed: int = 62001) -> Game:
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
    return game


def definicion(tipo: CardType, game: Game | None = None, *, sin_habilidad=False):
    if sin_habilidad and game is not None:
        return definicion_libre(game, tipo)
    return next(d for d in DB.all() if d.tipo is tipo)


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


def snapshot(game: Game):
    zonas = tuple(
        (p.indice, z.value,
         tuple((id(c), tuple((f.name, repr(getattr(c, f.name)))
                             for f in c.__dataclass_fields__.values()))
               for c in p.zona(z)))
        for p in game.state.jugadores for z in Zone
    )
    log = tuple((e.tipo, e.jugador, repr(e.datos), e.destinatarios_privados)
                for e in game.state.log.events)
    elecciones = tuple(
        (e.clave, tuple(e.candidatos), tuple(e.opciones),
         tuple(e.eleccion_uids), tuple(map(repr, e.programa_restante)))
        for e in game.elecciones
    )
    jugadores = tuple(
        (p.oro_puesto_este_turno, p.ha_hecho_accion_en_vigilia,
         repr(p.oro_virtual), p.ha_perdido)
        for p in game.state.jugadores
    )
    return (
        zonas, log, elecciones, jugadores, game.state.ganador,
        repr(game.rng.getstate()), game.state._siguiente_identidad_copia,
    )


def eventos(game: Game, tipo: str):
    return game.state.log.of_type(tipo)


def eventos_vista(game: Game, jugador):
    return game.eventos_publicos() if jugador is None else game.eventos_para(jugador)


def agregar_etb(game: Game, inst: CardInst, pasos: list[dict], *, clave=None):
    game.habilidades[inst.def_id] = {
        "nombre": "Fixture poner_en_juego",
        "programa": [{
            "evento": "etb", "clave": clave or f"fixture:pj:{inst.uid}",
            "op": "secuencia", "pasos": pasos,
        }],
        "completo": False, "completo_carta": False,
    }


def veto_entrada(game: Game, *, jugador: int, carta: CardInst | None = None):
    fuente = carta or poner(
        game, definicion(CardType.ALIADO, game, sin_habilidad=True),
        jugador, Zone.LINEA_DEFENSA,
    )
    game.restricciones_declaradas[fuente.def_id] = [_Declaracion(
        clave=f"fixture:no_poner_en_juego:{fuente.uid}",
        texto="No se pueden poner cartas en juego por efectos.",
        objetivo="poner_en_juego_por_efectos",
        prohibe="poner_en_juego_por_efectos",
    )]
    return fuente


class PonerEnJuegoEtapa2(unittest.TestCase):
    def test_01_aliado_y_totem_entran_desde_los_cuatro_origenes(self):
        origenes = (
            (Zone.MANO, "mano"),
            (Zone.CEMENTERIO, "cementerio"),
            (Zone.DESTIERRO, "destierro"),
            (Zone.CASTILLO, "castillo"),
        )
        for jugador in (0, 1):
            for tipo in (CardType.ALIADO, CardType.TOTEM):
                for zona, declaracion in origenes:
                    with self.subTest(jugador=jugador, tipo=tipo.value,
                                      origen=zona.value):
                        game = nueva(seed=62010 + jugador)
                        carta = poner(
                            game, definicion(tipo, game, sin_habilidad=True),
                            jugador, zona,
                        )
                        self.assertIsNone(carta.identidad_copia)
                        rng = game.rng.getstate()
                        resultado = poner_en_juego(
                            game, jugador, carta=carta.uid, desde=declaracion,
                        )
                        destino = (Zone.LINEA_DEFENSA
                                   if tipo is CardType.ALIADO
                                   else Zone.LINEA_APOYO)
                        self.assertEqual(resultado["movidas"], [carta.uid])
                        self.assertIs(carta.zona, destino)
                        self.assertIs(
                            carta,
                            game.state.jugadores[jugador].zona(destino)[0],
                        )
                        self.assertIsNotNone(carta.identidad_copia)
                        self.assertEqual(game.rng.getstate(), rng)

    def test_02_destinatario_default_y_explicito_conserva_owner(self):
        game = nueva()
        aliado = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                       0, Zone.MANO)
        resultado = poner_en_juego(game, 1, carta=aliado, desde="mano_rival")
        self.assertEqual(resultado["destinatario"], 1)
        self.assertEqual((aliado.owner, aliado.controller), (0, 1))
        self.assertIs(aliado.zona, Zone.LINEA_DEFENSA)

        otro = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                     0, Zone.CEMENTERIO)
        resultado = poner_en_juego(
            game, 0, carta=otro.uid, desde="cementerio", destinatario="rival",
        )
        self.assertEqual(resultado["destinatario"], 1)
        self.assertEqual((otro.owner, otro.controller), (0, 1))
        self.assertIn(otro, game.state.jugadores[1].linea_apoyo)

    def test_03_fuente_causal_distinta_y_fuente_ausente(self):
        game = nueva()
        fuente = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                       0, Zone.LINEA_APOYO)
        objetivo = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                         0, Zone.MANO)
        resultado = aplicar_programa(
            game, [{"v": "poner_en_juego", "carta": objetivo.uid,
                    "desde": "mano"}], 0, fuente=fuente,
        )
        self.assertFalse(resultado["errores"])
        self.assertEqual(objetivo.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(fuente.zona, Zone.LINEA_APOYO)

        sin_fuente = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                           0, Zone.DESTIERRO)
        resultado = poner_en_juego(
            game, 0, carta=sin_fuente.uid, desde="destierro",
        )
        self.assertEqual(resultado["movidas"], [sin_fuente.uid])

        fuente_objetivo = poner(
            game, definicion(CardType.ALIADO, game, sin_habilidad=True),
            0, Zone.MANO,
        )
        resultado = poner_en_juego(
            game, 0, carta=fuente_objetivo, fuente=fuente_objetivo,
            desde="mano",
        )
        self.assertEqual(resultado["movidas"], [fuente_objetivo.uid])

    def test_04_uid_y_referencia_explicitas(self):
        game = nueva()
        d = definicion(CardType.ALIADO, game, sin_habilidad=True)
        por_uid = poner(game, d, 0, Zone.MANO)
        por_ref = poner(game, d, 0, Zone.CEMENTERIO)
        self.assertEqual(poner_en_juego(
            game, 0, carta=por_uid.uid, desde="mano",
        )["movidas"], [por_uid.uid])
        self.assertEqual(poner_en_juego(
            game, 0, carta=por_ref, desde="cementerio",
        )["movidas"], [por_ref.uid])

    def test_05_rechazos_tecnicos_conservan_instantanea(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                      0, Zone.MANO)
        falsa = CardInst(
            uid=carta.uid, def_id=carta.def_id, owner=carta.owner,
            controller=None, zona=Zone.MANO,
        )
        invalidos = (
            {"jugador": True, "carta": carta.uid, "desde": "mano"},
            {"jugador": 0, "carta": 999999, "desde": "mano"},
            {"jugador": 0, "carta": True, "desde": "mano"},
            {"jugador": 0, "carta": 1.5, "desde": "mano"},
            {"jugador": 0, "carta": "1", "desde": "mano"},
            {"jugador": 0, "carta": falsa, "desde": "mano"},
            {"jugador": 0, "carta": carta.uid, "desde": "cementerio"},
            {"jugador": 0, "carta": carta.uid, "desde": "castillo"},
            {"jugador": 0, "carta": carta.uid, "desde": None},
            {"jugador": 0, "carta": carta.uid, "desde": "mano",
             "destinatario": True},
            {"jugador": 0, "carta": carta.uid, "desde": "mano",
             "destinatario": 2},
        )
        antes = snapshot(game)
        for argumentos in invalidos:
            with self.subTest(argumentos=argumentos):
                jugador = argumentos.pop("jugador")
                with self.assertRaises(ErrorDeEfecto):
                    poner_en_juego(game, jugador, **argumentos)
                self.assertEqual(snapshot(game), antes)

        carta_rival = poner(
            game, definicion(CardType.ALIADO, game, sin_habilidad=True),
            1, Zone.MANO,
        )
        antes = snapshot(game)
        with self.assertRaises(ErrorDeEfecto):
            poner_en_juego(game, 0, carta=carta_rival.uid, desde="mano")
        self.assertEqual(snapshot(game), antes)

    def test_06_uid_duplicada_y_zona_incoherente_rechazan_sin_mutar(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                      0, Zone.MANO)
        clon = CardInst(
            uid=carta.uid, def_id=carta.def_id, owner=0,
            controller=None, zona=Zone.MANO,
        )
        game.state.jugadores[1].mano.append(clon)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "presencia física"):
            poner_en_juego(game, 0, carta=carta.uid, desde="mano")
        self.assertEqual(snapshot(game), antes)
        game.state.jugadores[1].mano.remove(clon)

        carta.zona = Zone.CEMENTERIO
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "declara"):
            poner_en_juego(game, 0, carta=carta.uid, desde="mano")
        self.assertEqual(snapshot(game), antes)

    def test_07_origen_rival_y_destinatario_independientes(self):
        game = nueva()
        carta = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                      0, Zone.MANO, tenedor=1)
        resultado = poner_en_juego(
            game, 0, carta=carta.uid, desde="mano_rival", destinatario=0,
        )
        self.assertEqual(resultado["movidas"], [carta.uid])
        self.assertEqual((carta.owner, carta.controller), (0, 0))
        self.assertIn(carta, game.state.jugadores[0].linea_apoyo)

    def test_08_etapa5_habilita_arma_y_oro_y_talisman_sigue_excluido(self):
        game = nueva()
        talisman = poner(game, definicion(CardType.TALISMAN, game), 0, Zone.MANO)
        antes = snapshot(game)
        with self.assertRaisesRegex(ErrorDeEfecto, "no admite cartas de tipo"):
            poner_en_juego(game, 0, carta=talisman.uid, desde="mano")
        self.assertEqual(snapshot(game), antes)

        arma = poner(game, definicion(CardType.ARMA, game, sin_habilidad=True),
                     0, Zone.MANO)
        antes_arma = snapshot(game)
        resultado_arma = poner_en_juego(
            game, 0, carta=arma.uid, desde="mano",
        )
        self.assertEqual(resultado_arma["sin_portador"], [arma.uid])
        self.assertEqual(resultado_arma["movidas"], [])
        self.assertEqual(snapshot(game), antes_arma)

        oro = poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                    0, Zone.MANO)
        resultado_oro = poner_en_juego(game, 0, carta=oro.uid, desde="mano")
        self.assertEqual(resultado_oro["entrantes"], [oro.uid])
        self.assertIs(oro.zona, Zone.RESERVA_ORO)

        aliado = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                       0, Zone.MANO)
        antes = snapshot(game)
        for nombre, valor in (("n", 1), ("filtro", "Aliado"),
                              ("hasta", True), ("seleccion", (aliado.uid,)),
                              ("quien_elige", 1), ("misterioso", True)):
            with self.subTest(parametro=nombre):
                resultado = aplicar_programa(
                    game, [{"v": "poner_en_juego", "carta": aliado.uid,
                            "desde": "mano", nombre: valor}], 0,
                )
                self.assertTrue(resultado["errores"])
                self.assertEqual(snapshot(game), antes)

    def test_09_proteccion_es_bloqueo_privado_por_tenedor(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                      0, Zone.MANO, tenedor=1)
        carta.jugandose = True
        antes_rng = game.rng.getstate()
        resultado = poner_en_juego(
            game, 0, carta=carta.uid, desde="mano_rival", destinatario=0,
        )
        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertEqual(resultado["bloqueadas"], [carta.uid])
        self.assertIs(carta.zona, Zone.MANO)
        self.assertFalse(any(e.get("tipo") == "poner_en_juego_bloqueado"
                             for e in eventos_vista(game, None)))
        self.assertFalse(any(e.get("tipo") == "poner_en_juego_bloqueado"
                             for e in eventos_vista(game, 0)))
        privado_tenedor = [e for e in eventos_vista(game, 1)
                           if e.get("tipo") == "poner_en_juego_bloqueado"]
        self.assertEqual(len(privado_tenedor), 1)
        self.assertEqual(privado_tenedor[0].get("carta"), carta.uid)
        self.assertEqual(game.rng.getstate(), antes_rng)

    def test_10_castillo_privado_y_bloqueo_por_veto_de_entrada(self):
        game = nueva()
        veto_entrada(game, jugador=0)
        carta = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                      1, Zone.CASTILLO)
        resultado = poner_en_juego(
            game, 0, carta=carta.uid, desde="castillo_rival", destinatario=0,
        )
        self.assertEqual(resultado["estado"], "bloqueada")
        self.assertIs(carta.zona, Zone.CASTILLO)
        self.assertFalse(any(e.get("tipo") == "poner_en_juego_bloqueado"
                             for e in eventos_vista(game, None)))
        self.assertFalse(any(e.get("tipo") == "poner_en_juego_bloqueado"
                             for e in eventos_vista(game, 0)))
        self.assertTrue(any(e.get("tipo") == "poner_en_juego_bloqueado"
                            and e.get("carta") == carta.uid
                            for e in eventos_vista(game, 1)))

        game = nueva()
        veto_entrada(game, jugador=0)
        publica = poner(
            game, definicion(CardType.ALIADO, game, sin_habilidad=True),
            0, Zone.CEMENTERIO,
        )
        resultado = poner_en_juego(
            game, 0, carta=publica.uid, desde="cementerio",
        )
        self.assertEqual(resultado["estado"], "bloqueada")
        for vista in (None, 0, 1):
            filas = [e for e in eventos_vista(game, vista)
                     if e.get("tipo") == "poner_en_juego_bloqueado"]
            self.assertEqual(len(filas), 1)
            self.assertEqual(filas[0].get("carta"), publica.uid)

    def test_11_veto_solo_de_jugar_no_impide_poner(self):
        game = nueva()
        fuente = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                       0, Zone.LINEA_DEFENSA)
        restriccion = _Declaracion(
            clave="fixture:no_jugar_desde_cementerio",
            texto="No puedes jugar cartas desde el Cementerio.",
            objetivo="jugar_desde_zona", prohibe="jugar_desde_zona",
        )
        restriccion.zonas = ("cementerio",)
        game.restricciones_declaradas[fuente.def_id] = [restriccion]
        carta = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                      0, Zone.CEMENTERIO)
        self.assertIsNotNone(game.prohibicion_jugar_desde_zona(0, Zone.CEMENTERIO))
        resultado = poner_en_juego(game, 0, carta=carta.uid, desde="cementerio")
        self.assertEqual(resultado["movidas"], [carta.uid])
        self.assertIs(carta.zona, Zone.LINEA_APOYO)

    def test_12_etb_unico_bajo_control_del_destinatario_y_sin_jugada(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
        agregar_etb(game, carta, [{"v": "generar_oro", "n": 1}])
        game.habilidades[carta.def_id]["programa"].append({
            "evento": "jugar", "clave": f"fixture:jugar:{carta.uid}",
            "op": "secuencia", "pasos": [{"v": "generar_oro", "n": 10}],
        })
        rng = game.rng.getstate()
        cuota = tuple(p.oro_puesto_este_turno for p in game.state.jugadores)
        resultado = aplicar_programa(
            game, [{"v": "poner_en_juego", "carta": carta.uid,
                    "desde": "mano", "destinatario": 1}], 0,
        )
        self.assertFalse(resultado["errores"])
        self.assertEqual(carta.controller, 1)
        self.assertEqual(game.state.jugadores[1].oro_virtual, 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(tuple(p.oro_puesto_este_turno
                               for p in game.state.jugadores), cuota)
        self.assertFalse(eventos(game, "coste_pagado"))
        self.assertFalse(eventos(game, "jugar_carta"))
        self.assertFalse(eventos(game, "jugar_dispara"))

    def test_13_continua_nueva_activa_antes_del_etb(self):
        game = nueva()
        ingresante = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
        siguiente = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                          0, Zone.MANO)
        game.restricciones_declaradas[ingresante.def_id] = [_Declaracion(
            clave="fixture:continua_prohibe_entrada",
            texto="No se pueden poner cartas en juego por efectos.",
            objetivo="poner_en_juego_por_efectos",
            prohibe="poner_en_juego_por_efectos",
        )]
        agregar_etb(game, ingresante, [{
            "v": "poner_en_juego", "carta": siguiente.uid, "desde": "mano",
        }])
        resultado = poner_en_juego(
            game, 0, carta=ingresante.uid, desde="mano",
        )
        self.assertEqual(ingresante.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(siguiente.zona, Zone.MANO)
        self.assertEqual(len(eventos(game, "poner_en_juego_bloqueado")), 1)
        self.assertEqual(resultado["movidas"], [ingresante.uid])

    def test_14_prohibicion_de_entrada_bloquea_y_no_sustituye(self):
        game = nueva()
        veto_entrada(game, jugador=0)
        carta = poner(game, definicion(CardType.ALIADO, game, sin_habilidad=True),
                      0, Zone.MANO)
        resultado = poner_en_juego(game, 0, carta=carta.uid, desde="mano")
        self.assertEqual(resultado["bloqueadas"], [carta.uid])
        self.assertEqual(resultado["movidas"], [])
        self.assertIs(carta.zona, Zone.MANO)

    def test_15_eleccion_etb_suspende_exterior_y_no_repite_entrada(self):
        game = nueva()
        carta = poner(game, definicion(CardType.TOTEM, game), 0, Zone.MANO)
        descartables = [
            poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                  0, Zone.MANO)
            for _ in range(2)
        ]
        agregar_etb(game, carta, [{"v": "descartar", "n": 1}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": carta.uid, "desde": "mano"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(carta.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertEqual(len(eventos(game, "mover")), 1)
        self.assertNotIn("generar_oro", repr(game.elecciones[0].programa_restante))  # ya corrió (ECL-017 Q1)
        game.aplicar(Action.elegir_cartas((descartables[0].uid,)))
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "mover")), 2)  # ingreso + descarte
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)
        self.assertFalse(game.elecciones)

    def test_16_elecciones_anidadas_terminan_antes_del_exterior(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game), 0, Zone.MANO)
        descartables = [
            poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                  0, Zone.MANO)
            for _ in range(3)
        ]
        agregar_etb(game, carta, [
            {"v": "descartar", "n": 1}, {"v": "descartar", "n": 1},
        ])
        aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": carta.uid, "desde": "mano"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertEqual(len(game.elecciones), 1)
        game.aplicar(Action.elegir_cartas((descartables[0].uid,)))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        game.aplicar(Action.elegir_cartas((descartables[1].uid,)))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
        self.assertEqual(len(eventos(game, "etb_dispara")), 1)

    def test_17_etb_capturado_sobrevive_a_salida_y_reentrada_de_fuente(self):
        for reingresar in (False, True):
            with self.subTest(reingresar=reingresar):
                game = nueva(seed=62017 + int(reingresar))
                fuente = poner(game, definicion(CardType.TOTEM, game),
                               0, Zone.MANO)
                objetivo_etb = poner(
                    game, definicion(CardType.ALIADO, game), 0, Zone.MANO,
                )
                descartables = [
                    poner(game, definicion(CardType.ORO, game, sin_habilidad=True),
                          0, Zone.MANO)
                    for _ in range(2)
                ]
                agregar_etb(game, objetivo_etb, [{"v": "descartar", "n": 1}])
                agregar_etb(game, fuente, [
                    {"v": "poner_en_juego", "carta": objetivo_etb.uid,
                     "desde": "mano"},
                    {"v": "generar_oro", "n": 1},
                ], clave=f"fixture:fuente:{fuente.uid}")
                poner_en_juego(game, 0, carta=fuente.uid, desde="mano")
                identidad_original = fuente.identidad_copia
                self.assertEqual(len(game.elecciones), 1)
                game.state.mover(fuente, Zone.CEMENTERIO, razon="fixture_sale")
                if reingresar:
                    game.state.mover(
                        fuente, Zone.LINEA_APOYO, razon="fixture_reingresa",
                        controlador=1,
                    )
                    self.assertNotEqual(fuente.identidad_copia, identidad_original)
                game.aplicar(Action.elegir_cartas((descartables[0].uid,)))
                self.assertEqual(game.state.jugadores[0].oro_virtual, 1)
                self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
                self.assertIs(fuente.zona,
                              Zone.LINEA_APOYO if reingresar else Zone.CEMENTERIO)
                self.assertNotIn(f"fixture:fuente:{fuente.uid}",
                                 fuente.habilidades_usadas)
                self.assertEqual(len(eventos(game, "etb_dispara")), 2)

    def test_18_no_redirige_objetivo_expresa_a_copia_nueva_de_fuente(self):
        for actor in (0, 1):
            for forma in ("referencia", "uid"):
                with self.subTest(actor=actor, forma=forma):
                    game = nueva(seed=62018 + actor * 10 + (forma == "uid"))
                    fuente = poner(
                        game,
                        definicion(CardType.ALIADO, game, sin_habilidad=True),
                        actor, Zone.CEMENTERIO,
                    )
                    agregar_etb(game, fuente, [{"v": "generar_oro", "n": 2}])
                    identidad_capturada = game.state.identidad_copia(fuente)
                    descartables = [
                        poner(game,
                              definicion(CardType.ORO, game, sin_habilidad=True),
                              actor, Zone.MANO)
                        for _ in range(2)
                    ]
                    objetivo = fuente if forma == "referencia" else fuente.uid
                    programa = [
                        {"v": "descartar", "n": 1},
                        {"v": "poner_en_juego", "desde": "mano",
                         "destinatario": "rival"},
                        {"v": "generar_oro", "n": 4},
                    ]
                    aplicar_programa(
                        game, programa, actor, carta=objetivo, fuente=fuente,
                        identidad_copia_fuente=identidad_capturada,
                    )
                    self.assertEqual(len(game.elecciones), 1)
                    game.state.mover(fuente, Zone.MANO, razon="fixture_reingresa")
                    identidad_nueva = fuente.identidad_copia
                    self.assertNotEqual(identidad_nueva, identidad_capturada)
                    movimientos_antes_de_confirmar = len(eventos(game, "mover"))
                    game.aplicar(Action.elegir_cartas((descartables[0].uid,)))

                    # El descarte confirmado es legítimo; Poner no debe mover
                    # la copia nueva ni reanudar el Generar Oro exterior.
                    self.assertIs(fuente.zona, Zone.MANO)
                    self.assertIsNone(fuente.controller)
                    self.assertEqual(fuente.identidad_copia, identidad_nueva)
                    self.assertEqual(descartables[0].zona, Zone.CEMENTERIO)
                    self.assertIs(descartables[1].zona, Zone.MANO)
                    self.assertEqual(
                        len(eventos(game, "mover")),
                        movimientos_antes_de_confirmar + 1,
                    )
                    self.assertFalse(eventos(game, "etb_dispara"))
                    self.assertEqual(game.state.jugadores[actor].oro_virtual, 0)
                    self.assertEqual(
                        game.state.jugadores[game.state.rival(actor)].oro_virtual, 0,
                    )
                    self.assertFalse(game.elecciones)

    def test_19_error_y_aborto_etb_cortan_programa_exterior(self):
        game = nueva()
        error_target = poner(game, definicion(CardType.TOTEM, game), 0, Zone.MANO)
        agregar_etb(game, error_target, [{"v": "generar_oro", "n": -1}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": error_target.uid, "desde": "mano"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertTrue(resultado["abortar"])
        self.assertTrue(resultado["errores"])
        self.assertEqual(error_target.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB

        game = nueva()
        restriccion = poner(
            game, definicion(CardType.ALIADO, game, sin_habilidad=True),
            0, Zone.LINEA_DEFENSA,
        )
        game.restricciones_declaradas[restriccion.def_id] = [_Declaracion(
            clave="fixture:no_mirar_castillo",
            texto="No puedes Mirar el Castillo rival.",
            objetivo="mano_castillo_del_controlador", prohibe="mirar",
        )]
        abort_target = poner(game, definicion(CardType.TOTEM, game), 1, Zone.MANO)
        agregar_etb(game, abort_target, [{
            "v": "mirar", "n": 1, "zona": "castillo", "de": "rival",
        }])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": abort_target.uid,
             "desde": "mano_rival", "destinatario": 1},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertTrue(resultado["abortar"])
        self.assertEqual(game.state.jugadores[1].oro_virtual, 0)
        self.assertEqual(abort_target.zona, Zone.LINEA_APOYO)

        # Una derrota que ocurre dentro del ETB también corta el resto de
        # ese programa y el paso exterior. Aquí el robo obligatorio intenta
        # tomar una carta de un Castillo vacío.
        game = nueva()
        defeat_target = poner(
            game, definicion(CardType.TOTEM, game), 0, Zone.MANO,
        )
        agregar_etb(game, defeat_target, [
            {"v": "robar", "params": {"n": 1}},
            {"v": "generar_oro", "n": 5},
        ])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": defeat_target.uid,
             "desde": "mano"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertEqual(defeat_target.zona, Zone.LINEA_APOYO)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 1)  # ECL-017 Q1: el exterior corre antes que el ETB
        self.assertTrue(resultado["abortar"])
        self.assertTrue(eventos(game, "etb_dispara"))

    def test_20_ultima_carta_de_castillo_derrota_antes_de_etb(self):
        game = nueva()
        carta = poner(game, definicion(CardType.ALIADO, game), 0, Zone.CASTILLO)
        agregar_etb(game, carta, [{"v": "generar_oro", "n": 1}])
        resultado = aplicar_programa(game, [
            {"v": "poner_en_juego", "carta": carta.uid, "desde": "castillo"},
            {"v": "generar_oro", "n": 1},
        ], 0)
        self.assertEqual(game.state.ganador, 1)
        self.assertEqual(carta.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.state.jugadores[0].oro_virtual, 0)
        self.assertEqual(resultado["hechos"][0]["poner_en_juego"]["estado"],
                         "abortada_derrota")
        self.assertFalse(eventos(game, "etb_dispara"))

    def test_21_resultado_y_movimiento_no_cobran_ni_barajan(self):
        game = nueva()
        carta = poner(game, definicion(CardType.TOTEM, game, sin_habilidad=True),
                      1, Zone.MANO, tenedor=0)
        rng = game.rng.getstate()
        saldo = tuple(len(game.state.jugadores[i].reserva_oro) for i in (0, 1))
        resultado = poner_en_juego(
            game, 0, carta=carta.uid, desde="mano", destinatario=1,
        )
        self.assertEqual(resultado["movidas"], [carta.uid])
        self.assertEqual(resultado["bloqueadas"], [])
        self.assertEqual(resultado["pendientes"], [])
        self.assertEqual(resultado["errores"], {})
        self.assertFalse(resultado["abortar"])
        self.assertEqual(game.rng.getstate(), rng)
        self.assertEqual(tuple(len(game.state.jugadores[i].reserva_oro)
                               for i in (0, 1)), saldo)
        self.assertFalse(eventos(game, "coste_pagado"))
        self.assertFalse(eventos(game, "jugar_carta"))
        self.assertFalse(eventos(game, "barajar"))

    def test_22_fuente_objetivo_en_copia_vigente_permitida_por_referencia_y_uid(self):
        for actor in (0, 1):
            for forma in ("referencia", "uid"):
                with self.subTest(actor=actor, forma=forma):
                    game = nueva(seed=62220 + actor * 10 + (forma == "uid"))
                    fuente = poner(
                        game,
                        definicion(CardType.ALIADO, game, sin_habilidad=True),
                        actor, Zone.MANO,
                    )
                    identidad_capturada = game.state.identidad_copia(fuente)
                    objetivo = fuente if forma == "referencia" else fuente.uid
                    resultado = poner_en_juego(
                        game, actor, carta=objetivo, desde="mano",
                        destinatario="rival", fuente=fuente,
                        identidad_copia_fuente=identidad_capturada,
                    )
                    receptor = game.state.rival(actor)
                    self.assertEqual(resultado["movidas"], [fuente.uid])
                    self.assertIs(fuente.zona, Zone.LINEA_DEFENSA)
                    self.assertEqual((fuente.owner, fuente.controller),
                                     (actor, receptor))

    def test_23_rechazo_directo_de_copia_obsoleta_es_atomico_por_uid_y_referencia(self):
        for actor in (0, 1):
            for forma in ("referencia", "uid"):
                with self.subTest(actor=actor, forma=forma):
                    game = nueva(seed=62320 + actor * 10 + (forma == "uid"))
                    fuente = poner(
                        game,
                        definicion(CardType.ALIADO, game, sin_habilidad=True),
                        actor, Zone.CEMENTERIO,
                    )
                    identidad_capturada = game.state.identidad_copia(fuente)
                    game.state.mover(fuente, Zone.MANO,
                                     razon="fixture_copia_nueva")
                    identidad_nueva = fuente.identidad_copia
                    self.assertNotEqual(identidad_nueva, identidad_capturada)
                    objetivo = fuente if forma == "referencia" else fuente.uid
                    antes = snapshot(game)
                    with self.assertRaisesRegex(ErrorDeEfecto,
                                                "copia nueva de la fuente"):
                        poner_en_juego(
                            game, actor, carta=objetivo, desde="mano",
                            destinatario="rival", fuente=fuente,
                            identidad_copia_fuente=identidad_capturada,
                        )
                    self.assertEqual(snapshot(game), antes)

    def test_24_fuente_obsoleta_no_bloquea_otro_objetivo_legal(self):
        for actor in (0, 1):
            with self.subTest(actor=actor):
                game = nueva(seed=62420 + actor)
                fuente = poner(
                    game,
                    definicion(CardType.ALIADO, game, sin_habilidad=True),
                    actor, Zone.CEMENTERIO,
                )
                identidad_capturada = game.state.identidad_copia(fuente)
                objetivo = poner(
                    game,
                    definicion(CardType.TOTEM, game, sin_habilidad=True),
                    actor, Zone.MANO,
                )
                game.state.mover(fuente, Zone.MANO,
                                 razon="fixture_fuente_sale")
                identidad_nueva = fuente.identidad_copia
                resultado = poner_en_juego(
                    game, actor, carta=objetivo.uid, desde="mano",
                    destinatario="rival", fuente=fuente,
                    identidad_copia_fuente=identidad_capturada,
                )
                receptor = game.state.rival(actor)
                self.assertEqual(resultado["movidas"], [objetivo.uid])
                self.assertIs(objetivo.zona, Zone.LINEA_APOYO)
                self.assertEqual((objetivo.owner, objetivo.controller),
                                 (actor, receptor))
                self.assertIs(fuente.zona, Zone.MANO)
                self.assertEqual(fuente.identidad_copia, identidad_nueva)


if __name__ == "__main__":
    unittest.main(verbosity=2)
