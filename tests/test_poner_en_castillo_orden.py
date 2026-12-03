"""Orden de objetivos directos e intercalación de Armas arrastradas."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.efectos import EFECTOS, aplicar_programa, poner_en_castillo
from myl.engine.game import GameError
from myl.engine.timing import TP
from myl.engine.triggers import Disparador


DB = CardDb.load()


def nueva(seed: int = 9201) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.turno = max(2, g.state.turno)
    g.state.tp = TP.VIGILIA_LIBRE
    for jugador in g.state.jugadores:
        for zona in Zone:
            jugador.zona(zona).clear()
    g.elecciones.clear()
    g.state.log.clear()
    return g


def por_tipo(tipo: CardType, coste: int | None = None) -> int:
    return next(
        carta.id for carta in DB.by_type(tipo)
        if coste is None or carta.coste_oro == coste
    )


def carta(
    g: Game, tipo: CardType = CardType.ALIADO, *,
    zona: Zone = Zone.MANO, owner: int = 0,
    controlador: int | None = None,
) -> CardInst:
    if zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO):
        tipo = CardType.ORO
    elif zona is Zone.LINEA_APOYO:
        tipo = CardType.TOTEM
    ctrl = (owner if zona.en_juego and controlador is None
            else controlador)
    def_id = por_tipo(tipo)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=def_id, owner=owner,
        controller=ctrl, zona=zona,
        texto_flags=DB.get(def_id).texto_flags,
    )
    fisico = ctrl if zona.en_juego and ctrl is not None else owner
    g.state.jugadores[fisico].zona(zona).append(inst)
    return inst


def ordenar(g: Game, uids: tuple[int, ...] | list[int]) -> None:
    for uid in uids:
        g.aplicar(Action.elegir_orden(uid))


def ordenar_salidas(g: Game) -> None:
    """ECL-015 Q1: las salidas simultaneas de un mismo jugador se ordenan por
    APNAP; se confirma el orden ofrecido (el de captura)."""
    while (g.elecciones and g.elecciones[0].parametro
           == "orden_disparadores_salida"):
        e = g.elecciones[0]
        g.aplicar(Action.elegir_orden(
            next(u for u in e.candidatos if u not in e.eleccion_uids)))


class TestOrdenPonerEnCastillo(unittest.TestCase):
    def preparar_x_y_w(self, orden_directo: tuple[str, str]):
        g = nueva()
        fondo_previo = carta(g, zona=Zone.CASTILLO, owner=1)
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="rival", posicion="tope",
            seleccion=[x.uid, y.uid], actor=0,
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})
        ordenar(g, tuple(x.uid if k == "X" else y.uid
                         for k in orden_directo))
        self.assertEqual(len(g.elecciones), 1)
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {x.uid, y.uid, w.uid})
        return g, x, y, w, fondo_previo

    def test_las_seis_intercalaciones_conservan_la_subsecuencia_directa(self) -> None:
        casos = (
            (("X", "Y"), ("W", "X", "Y")),
            (("X", "Y"), ("X", "W", "Y")),
            (("X", "Y"), ("X", "Y", "W")),
            (("Y", "X"), ("W", "Y", "X")),
            (("Y", "X"), ("Y", "W", "X")),
            (("Y", "X"), ("Y", "X", "W")),
        )
        for directo, final in casos:
            with self.subTest(directo=directo, final=final):
                g, x, y, w, viejo = self.preparar_x_y_w(directo)
                por_letra = {"X": x.uid, "Y": y.uid, "W": w.uid}
                ordenar(g, tuple(por_letra[k] for k in final))
                self.assertFalse(g.elecciones)
                esperado = [por_letra[k] for k in final]
                self.assertEqual(
                    [c.uid for c in g.state.jugadores[1].castillo],
                    [*esperado, viejo.uid],
                )
                self.assertFalse(g.state.log.of_type("barajar_castillo"))

    def test_inversion_directa_rechazada_sin_cambiar_el_prefijo(self) -> None:
        g, x, y, w, _ = self.preparar_x_y_w(("X", "Y"))
        pend = g.elecciones[0]
        antes = (pend.eleccion_uids, len(g.state.log.events))
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_orden(y.uid))
        self.assertEqual((pend.eleccion_uids, len(g.state.log.events)), antes)
        self.assertEqual(
            {a.uid for a in g.acciones_legales()}, {w.uid, x.uid},
        )

    def test_tope_fondo_y_dueno_distinto_del_actor(self) -> None:
        for posicion in ("tope", "fondo"):
            with self.subTest(posicion=posicion):
                g = nueva()
                viejo_0 = carta(g, zona=Zone.CASTILLO, owner=0)
                viejo_1 = carta(g, zona=Zone.CASTILLO, owner=1)
                x = carta(g, zona=Zone.LINEA_DEFENSA,
                          owner=1, controlador=1)
                y = carta(g, zona=Zone.LINEA_ATAQUE,
                          owner=1, controlador=1)
                rng_antes = g.rng.getstate()
                res = poner_en_castillo(
                    g, 0, n=2, origen="en_juego", a="rival",
                    posicion=posicion, seleccion=[x.uid, y.uid], actor=0,
                )
                self.assertEqual(res["estado"], "pendiente_orden")
                ordenar(g, (y.uid, x.uid))
                castillo_0 = list(g.state.jugadores[0].castillo)
                castillo_1 = list(g.state.jugadores[1].castillo)
                if posicion == "tope":
                    self.assertEqual(castillo_1, [y, x, viejo_1])
                else:
                    self.assertEqual(castillo_1, [viejo_1, y, x])
                self.assertEqual(castillo_0, [viejo_0])
                self.assertEqual(g.rng.getstate(), rng_antes)
                self.assertFalse(g.state.log.of_type("barajar_castillo"))

    def test_accion_delegada_la_decide_actor_y_no_dueno_automatico(self) -> None:
        g = nueva()
        x = carta(g, zona=Zone.LINEA_DEFENSA, owner=0, controlador=0)
        y = carta(g, zona=Zone.LINEA_ATAQUE, owner=0, controlador=0)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="propio", posicion="tope",
            seleccion=[x.uid, y.uid], actor=1,
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(g.elecciones[0].jugador, 1)
        ordenar(g, (y.uid, x.uid))
        self.assertEqual(list(g.state.jugadores[0].castillo), [y, x])

    def test_varios_portadores_y_armas_se_intercalan_sin_invertir_directas(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        z = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        y.armas.append(z.uid)
        res = poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="rival", posicion="fondo",
            seleccion=[x.uid, y.uid], actor=0,
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        ordenar(g, (x.uid, y.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)
        ordenar(g, (w.uid, x.uid, z.uid, y.uid))
        self.assertEqual(list(g.state.jugadores[1].castillo), [w, x, z, y])
        movimientos = [
            e for e in g.state.log.of_type("mover")
            if e.datos.get("carta") in {x.uid, y.uid, w.uid, z.uid}
        ]
        self.assertEqual(len(movimientos), 4)
        self.assertEqual(len({e.datos["carta"] for e in movimientos}), 4)

    def test_arma_directa_y_arrastrada_no_se_duplica_en_el_orden_multiple(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        res = poner_en_castillo(
            g, 0, n=3, origen="en_juego", a="rival", posicion="fondo",
            seleccion=[x.uid, w.uid, y.uid], actor=0,
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        ordenar(g, (x.uid, w.uid, y.uid))
        movimientos = [
            e for e in g.state.log.of_type("mover")
            if e.datos.get("carta") in {x.uid, w.uid, y.uid}
        ]
        self.assertEqual(len(movimientos), 3)
        self.assertEqual({e.datos["carta"] for e in movimientos},
                         {x.uid, w.uid, y.uid})
        self.assertIn(w, g.state.jugadores[1].castillo)

    def test_filtro_perdido_entre_fases_rechaza_sin_programa_exterior(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        estado = {"valida": True}
        llamadas: list[int] = []

        def filtro(definicion, contexto):
            return estado["valida"] and definicion.tipo is CardType.ALIADO

        def despues(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_filtro_entre_fases"
        EFECTOS[clave] = despues
        try:
            aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "rival",
                        "filtro": filtro, "seleccion": [x.uid, y.uid],
                        "posicion": "tope",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            self.assertEqual(g.elecciones[0].jugador, 0)
            ordenar(g, (x.uid, y.uid))
            self.assertEqual(g.elecciones[0].jugador, 1)
            estado["valida"] = False
            ordenar(g, (w.uid, x.uid, y.uid))
            self.assertFalse(g.elecciones)
            self.assertIn(x, g.state.jugadores[1].linea_defensa)
            self.assertIn(y, g.state.jugadores[1].linea_ataque)
            self.assertIn(w, g.state.jugadores[1].linea_defensa)
            self.assertFalse(g.state.log.of_type("mover"))
            self.assertEqual(llamadas, [])
        finally:
            EFECTOS.pop(clave, None)

    def test_proteccion_adquirida_tras_orden_directo_bloquea_solo_su_grupo(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        z = carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        y.armas.append(z.uid)
        poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="rival", posicion="tope",
            seleccion=[x.uid, y.uid], actor=0,
        )
        ordenar(g, (x.uid, y.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)
        x.no_puede_salir_hasta_turno = g.state.turno + 1
        ordenar(g, (w.uid, x.uid, z.uid, y.uid))
        self.assertEqual(list(g.state.jugadores[1].castillo), [z, y])
        self.assertIn(x, g.state.jugadores[1].linea_defensa)
        self.assertIn(w, g.state.jugadores[1].linea_defensa)
        self.assertEqual(x.armas, [w.uid])
        bloqueos = g.state.log.of_type("poner_en_castillo_bloqueado")
        self.assertTrue(any(e.datos.get("carta") == x.uid for e in bloqueos))

    def test_proteccion_que_desaparece_solicita_orden_faltante(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y.armas.append(w.uid)
        x.no_puede_salir_hasta_turno = g.state.turno + 1
        poner_en_castillo(
            g, 0, n=2, origen="en_juego", a="rival", posicion="tope",
            seleccion=[x.uid, y.uid], actor=0,
        )
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertEqual(set(g.elecciones[0].candidatos), {y.uid, w.uid})
        x.no_puede_salir_hasta_turno = 0
        ordenar(g, (w.uid, y.uid))
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(set(g.elecciones[0].candidatos), {x.uid, y.uid})
        self.assertNotIn(x, g.state.jugadores[1].castillo)
        ordenar(g, (y.uid, x.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)
        ordenar(g, (w.uid, y.uid, x.uid))
        self.assertEqual(list(g.state.jugadores[1].castillo), [w, y, x])

    def test_privacidad_de_decisiones_y_movimientos_no_publica_el_orden(self) -> None:
        g, x, y, w, _ = self.preparar_x_y_w(("X", "Y"))
        ordenar(g, (w.uid, x.uid, y.uid))
        self.assertFalse(g.eventos_publicos() and any(
            e["tipo"] in ("eleccion_resuelta", "eleccion_parcial")
            for e in g.eventos_publicos()
        ))
        self.assertTrue(any(e["tipo"] == "eleccion_resuelta"
                            for e in g.eventos_para(0)))
        self.assertTrue(any(e["tipo"] == "eleccion_resuelta"
                            for e in g.eventos_para(1)))
        self.assertFalse(any(e["tipo"] == "eleccion_resuelta"
                             for e in g.eventos_para(0)
                             if e.get("jugador") == 1))
        orden_movimientos = [
            e.datos["carta"] for e in g.state.log.of_type("mover")
            if e.datos.get("carta") in {x.uid, y.uid, w.uid}
        ]
        self.assertEqual(orden_movimientos, sorted(orden_movimientos))

    def test_programa_exterior_espera_todas_las_fases_y_solo_ejecuta_una_vez(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        ejecuciones: list[int] = []

        def despues(game, jugador, **params):
            ejecuciones.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_orden_programa_exterior"
        EFECTOS[clave] = despues
        try:
            res = aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "rival",
                        "seleccion": [x.uid, y.uid], "posicion": "fondo",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            self.assertTrue(res["pendientes"])
            self.assertEqual(ejecuciones, [])
            ordenar(g, (x.uid, y.uid))
            self.assertEqual(ejecuciones, [])
            ordenar(g, (w.uid, x.uid, y.uid))
            self.assertEqual(ejecuciones, [0])
            self.assertEqual(list(g.state.jugadores[1].castillo), [w, x, y])
        finally:
            EFECTOS.pop(clave, None)

    def test_lote_se_mueve_antes_de_salida_suspendida_y_luego_reanuda_una_vez(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=0, controlador=0)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=0, controlador=0)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=0, controlador=0)
        viejo_a = carta(g, zona=Zone.CASTILLO, owner=0)
        viejo_b = carta(g, zona=Zone.CASTILLO, owner=0)
        x.armas.append(w.uid)
        g.registro.registrar(
            x.uid,
            Disparador(
                "salida", "salida_pide_mirar", [],
                params={"programa": [{
                    "v": "mirar",
                    "params": {"n": 2, "zona": "castillo", "de": "propio"},
                }]},
            ),
        )
        for inst in (y, w):
            g.registro.registrar(
                inst.uid,
                Disparador("salida", f"salida_{inst.uid}", [], params={}),
            )
        ejecuciones: list[int] = []

        def despues(game, jugador, **params):
            ejecuciones.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_despues_salida"
        EFECTOS[clave] = despues
        try:
            resultado = aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "propio",
                        "seleccion": [x.uid, y.uid], "posicion": "tope",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            self.assertTrue(resultado["pendientes"])
            ordenar(g, (y.uid, x.uid, w.uid))
            ordenar_salidas(g)
            self.assertEqual(len(g.elecciones), 1)
            self.assertTrue(g.elecciones[0].clave.startswith("mirar_orden:"))
            self.assertEqual(list(g.state.jugadores[0].castillo),
                             [y, x, w, viejo_a, viejo_b])
            # ECL-017 Q1: las salidas se declaran al terminar el efecto
            # completo, así que el paso exterior ya corrió (una sola vez).
            self.assertEqual(ejecuciones, [0])
            mover_ticks = [
                e.tick for e in g.state.log.of_type("mover")
                if e.datos.get("carta") in {x.uid, y.uid, w.uid}
            ]
            salida_ticks = [
                e.tick for e in g.state.log.of_type("salida_dispara")
                if e.datos.get("carta") in {x.uid, y.uid, w.uid}
            ]
            self.assertEqual(len(mover_ticks), 3)
            self.assertTrue(salida_ticks and max(mover_ticks) < min(salida_ticks))
            pend = g.elecciones[0]
            ordenar(g, tuple(reversed(pend.candidatos)))
            self.assertFalse(g.elecciones)
            self.assertEqual(ejecuciones, [0])
            for inst in (x, y, w):
                self.assertEqual(
                    len([e for e in g.state.log.of_type("salida_dispara")
                         if e.datos.get("carta") == inst.uid]), 1,
                )
            self.assertEqual(
                len([e for e in g.state.log.of_type("mover")
                     if e.datos.get("carta") in {x.uid, y.uid, w.uid}]), 3,
            )
        finally:
            EFECTOS.pop(clave, None)

    def test_salida_anidada_con_aborto_error_o_derrota_conserva_el_lote(self) -> None:
        for resultado_salida in ("aborto", "error", "derrota"):
            with self.subTest(resultado=resultado_salida):
                g = nueva()
                x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                          owner=0, controlador=0)
                y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                          owner=0, controlador=0)
                w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                          owner=0, controlador=0)
                viejo = carta(g, zona=Zone.CASTILLO, owner=0)
                x.armas.append(w.uid)
                clave_aborto = "_test_poner_castillo_salida_aborta"

                def abortar(game, jugador, **params):
                    return {"abortar": True}

                if resultado_salida == "aborto":
                    EFECTOS[clave_aborto] = abortar
                    salida = Disparador(
                        "salida", "salida_aborta", [clave_aborto], params={},
                    )
                elif resultado_salida == "error":
                    salida = Disparador(
                        "salida", "salida_error", ["mirar"],
                        params={"zona": "zona_desconocida"},
                    )
                else:
                    salida = Disparador(
                        "salida", "salida_derrota", ["robar"],
                        params={"n": 99},
                    )
                g.registro.registrar(x.uid, salida)
                for inst in (y, w):
                    g.registro.registrar(
                        inst.uid,
                        Disparador("salida", f"salida_{inst.uid}", [], params={}),
                    )
                exterior: list[int] = []

                def despues(game, jugador, **params):
                    exterior.append(jugador)
                    return {"hecho": True}

                clave_exterior = "_test_poner_castillo_salida_exterior"
                EFECTOS[clave_exterior] = despues
                try:
                    aplicar_programa(
                        g,
                        [
                            {"v": "poner_en_castillo", "params": {
                                "n": 2, "origen": "en_juego", "a": "propio",
                                "seleccion": [x.uid, y.uid], "posicion": "tope",
                            }},
                            {"v": clave_exterior, "params": {}},
                        ], 0,
                    )
                    ordenar(g, (w.uid, x.uid, y.uid))
                    ordenar_salidas(g)
                    mover_castillo = [
                        e for e in g.state.log.of_type("mover")
                        if e.datos.get("carta") in {x.uid, y.uid, w.uid}
                        and e.datos.get("a") == Zone.CASTILLO.value
                    ]
                    salida_ticks = [
                        e.tick for e in g.state.log.of_type("salida_dispara")
                        if e.datos.get("carta") in {x.uid, y.uid, w.uid}
                    ]
                    self.assertEqual(len(mover_castillo), 3)
                    self.assertTrue(salida_ticks)
                    self.assertLess(max(e.tick for e in mover_castillo),
                                    min(salida_ticks))
                    # ECL-017 Q1: el paso exterior termina antes de que se
                    # declaren las salidas, aborten o no.
                    self.assertEqual(exterior, [0])
                    if resultado_salida in ("aborto", "error"):
                        self.assertIn(x, g.state.jugadores[0].castillo)
                        self.assertIn(y, g.state.jugadores[0].castillo)
                        self.assertIn(w, g.state.jugadores[0].castillo)
                        self.assertFalse(g.elecciones)
                    else:
                        self.assertEqual(g.state.ganador, 1)
                        self.assertIn(viejo, g.state.jugadores[0].mano)
                finally:
                    EFECTOS.pop(clave_exterior, None)
                    if resultado_salida == "aborto":
                        EFECTOS.pop(clave_aborto, None)

    def test_rechazo_por_copia_nueva_entre_fases_no_mueve_ni_continua(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        w = carta(g, CardType.ARMA, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        x.armas.append(w.uid)
        llamadas: list[int] = []

        def despues(game, jugador, **params):
            llamadas.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_orden_copia"
        EFECTOS[clave] = despues
        try:
            aplicar_programa(
                g,
                [
                    {"v": "poner_en_castillo", "params": {
                        "n": 2, "origen": "en_juego", "a": "rival",
                        "seleccion": [x.uid, y.uid], "posicion": "tope",
                    }},
                    {"v": clave, "params": {}},
                ], 0,
            )
            identidad = g.state.identidad_copia(y)
            ordenar(g, (x.uid, y.uid))
            self.assertEqual(g.elecciones[0].jugador, 1)
            g.state.mover(y, Zone.MANO, razon="prueba_reentrada_orden")
            g.state.mover(y, Zone.LINEA_ATAQUE, controlador=1,
                          razon="prueba_reentrada_orden")
            self.assertNotEqual(g.state.identidad_copia(y), identidad)
            ordenar(g, (w.uid, x.uid, y.uid))
            self.assertIn(x, g.state.jugadores[1].linea_defensa)
            self.assertIn(y, g.state.jugadores[1].linea_ataque)
            self.assertIn(w, g.state.jugadores[1].linea_defensa)
            self.assertEqual(llamadas, [])
            self.assertFalse(g.elecciones)
            self.assertFalse(g.state.log.of_type("poner_en_castillo_salidas"))
        finally:
            EFECTOS.pop(clave, None)

    def test_precedencia_transitiva_rechaza_ciclo_a_traves_de_directa_bloqueada(self) -> None:
        g = nueva()
        x, y, z = (
            carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
            for _ in range(3)
        )
        wx, wy, wz = (
            carta(g, CardType.ARMA, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
            for _ in range(3)
        )
        x.armas.append(wx.uid)
        y.armas.append(wy.uid)
        z.armas.append(wz.uid)
        z.no_puede_salir_hasta_turno = g.state.turno + 1

        exteriores: list[int] = []

        def despues(game, jugador, **params):
            exteriores.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_precedencia_transitiva_exterior"
        EFECTOS[clave] = despues
        self.addCleanup(EFECTOS.pop, clave, None)

        aplicar_programa(
            g,
            [
                {"v": "poner_en_castillo", "params": {
                    "n": 3, "origen": "en_juego", "a": "rival",
                    "seleccion": [x.uid, y.uid, z.uid],
                    "posicion": "tope",
                }},
                {"v": clave, "params": {}},
            ], 0,
        )
        self.assertTrue(g.elecciones)
        ordenar(g, (x.uid, y.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)

        # X queda temporalmente bloqueado y Z pasa a ser movible. La
        # intercalación vigente no contiene Z; al terminarla se pide ordenar
        # Y y Z sin olvidar la precedencia ya confirmada X antes que Y.
        x.no_puede_salir_hasta_turno = g.state.turno + 1
        z.no_puede_salir_hasta_turno = 0
        ordenar(g, (wx.uid, x.uid, wy.uid, y.uid))
        self.assertEqual(g.elecciones[0].jugador, 0)
        ordenar(g, (y.uid, z.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)

        # Y queda bloqueado y X se libera. X -> Y -> Z obliga a X antes que Z,
        # aunque Y no forme parte del orden movible actual.
        y.no_puede_salir_hasta_turno = g.state.turno + 1
        x.no_puede_salir_hasta_turno = 0
        ordenar(g, (wy.uid, y.uid, wz.uid, z.uid))
        # La relación X -> Y -> Z ya determina X antes que Z. Solo pide a B
        # la intercalación de las Armas; no vuelve a pedir el orden directo.
        self.assertEqual(g.elecciones[0].jugador, 1)
        pend = g.elecciones[0]
        self.assertEqual(set(pend.candidatos), {x.uid, z.uid, wx.uid, wz.uid})
        plan = pend.al_resolver.__defaults__[0]
        grupo = plan["grupos"][0]

        antes = (
            tuple(pend.eleccion_uids),
            tuple(g.state.log.events),
            set(grupo["precedencias_directas"]),
            tuple((c.uid, c.zona, c.controller)
                  for p in g.state.jugadores for zona in Zone for c in p.zona(zona)),
            g.rng.getstate(),
        )
        acciones_legales = {accion.uid for accion in g.acciones_legales()}
        self.assertIn(x.uid, acciones_legales)
        self.assertIn(wx.uid, acciones_legales)
        self.assertIn(wz.uid, acciones_legales)
        self.assertNotIn(z.uid, acciones_legales)
        with self.assertRaises(GameError):
            g.aplicar(Action.elegir_orden(z.uid))
        despues = (
            tuple(pend.eleccion_uids),
            tuple(g.state.log.events),
            set(grupo["precedencias_directas"]),
            tuple((c.uid, c.zona, c.controller)
                  for p in g.state.jugadores for zona in Zone for c in p.zona(zona)),
            g.rng.getstate(),
        )
        self.assertEqual(despues, antes)
        self.assertEqual(exteriores, [])

        # Al liberar Y durante la intercalación válida, el cierre deriva X,Y,Z
        # sin pedir otra decisión directa al actor.
        self.assertEqual(g.elecciones[0].jugador, 1)
        y.no_puede_salir_hasta_turno = 0
        ordenar(g, (wx.uid, x.uid, wz.uid, z.uid))
        self.assertEqual(g.elecciones[0].jugador, 1)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {x.uid, y.uid, z.uid, wx.uid, wy.uid, wz.uid})
        ordenar(g, (wx.uid, x.uid, wy.uid, y.uid, wz.uid, z.uid))
        self.assertFalse(g.elecciones)
        self.assertEqual(
            [c.uid for c in g.state.jugadores[1].castillo],
            [wx.uid, x.uid, wy.uid, y.uid, wz.uid, z.uid],
        )
        self.assertEqual(exteriores, [0])

    def test_orden_parcial_con_extensiones_legales_sigue_siendo_eleccion(self) -> None:
        g = nueva()
        cartas = [
            carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
            for _ in range(3)
        ]
        res = poner_en_castillo(
            g, 0, n=3, origen="en_juego", a="rival", posicion="fondo",
            seleccion=[inst.uid for inst in cartas], actor=0,
        )
        self.assertEqual(res["estado"], "pendiente_orden")
        self.assertEqual(g.elecciones[0].jugador, 0)
        self.assertEqual(
            {accion.uid for accion in g.acciones_legales()},
            {inst.uid for inst in cartas},
        )
        self.assertFalse(g.state.log.of_type("mover"))

    def test_ciclo_defensivo_se_rechaza_sin_mover_ni_reanudar_exterior(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        exteriores: list[int] = []

        def despues(game, jugador, **params):
            exteriores.append(jugador)
            return {"hecho": True}

        clave = "_test_poner_castillo_ciclo_defensivo_exterior"
        EFECTOS[clave] = despues
        self.addCleanup(EFECTOS.pop, clave, None)
        aplicar_programa(
            g,
            [
                {"v": "poner_en_castillo", "params": {
                    "n": 2, "origen": "en_juego", "a": "rival",
                    "seleccion": [x.uid, y.uid], "posicion": "tope",
                }},
                {"v": clave, "params": {}},
            ], 0,
        )
        pend = g.elecciones[0]
        plan = pend.al_resolver.__defaults__[0]
        grupo = plan["grupos"][0]
        grupo["precedencias_directas"].update({(x.uid, y.uid), (y.uid, x.uid)})

        resultado = g._continuar_plan_poner_en_castillo(plan)
        self.assertEqual(resultado["estado"], "rechazado_al_revalidar")
        self.assertEqual(
            resultado["errores"]["poner_en_castillo"],
            "precedencias_directas_incoherentes",
        )
        self.assertTrue(g.state.log.of_type("mover") == [])
        self.assertIn(x, g.state.jugadores[1].linea_defensa)
        self.assertIn(y, g.state.jugadores[1].linea_ataque)
        self.assertEqual(exteriores, [])

    def test_rechazo_de_ciclo_no_compromete_precedencias(self) -> None:
        g = nueva()
        x = carta(g, CardType.ALIADO, zona=Zone.LINEA_DEFENSA,
                  owner=1, controlador=1)
        y = carta(g, CardType.ALIADO, zona=Zone.LINEA_ATAQUE,
                  owner=1, controlador=1)
        z = carta(g, CardType.ALIADO, zona=Zone.LINEA_APOYO,
                  owner=1, controlador=1)
        grupo = {
            "directas": (x, y, z),
            "precedencias_directas": {(x.uid, y.uid), (y.uid, z.uid)},
        }
        antes = set(grupo["precedencias_directas"])
        self.assertFalse(Game._registrar_precedencias_directas_poner_en_castillo(
            grupo, (z.uid, x.uid),
        ))
        self.assertEqual(grupo["precedencias_directas"], antes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
