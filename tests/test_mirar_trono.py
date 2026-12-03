"""ETB real de #025 y reparto genérico de cartas miradas."""
from __future__ import annotations

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, Game, Zone
from myl.engine.actions import ActionType
from myl.engine.cards import CardInst
from myl.engine.game import GameError
from myl.engine.timing import TP


DB = CardDb.load()


def carta(numero: int):
    return next(d for d in DB.all() if d.numero == str(numero).zfill(3))


def nueva(seed: int = 840) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")], DB,
             seed=seed + 2)
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for zona in Zone:
            p.zona(zona).clear()
    g.elecciones.clear()
    g.state.activo = g.state.turno_de = 0
    g.state.inactivo = 1
    g.state.tp = TP.PONER_ORO
    g.state.log.clear()
    return g


def poner(g: Game, jugador: int, numero: int, zona: Zone) -> CardInst:
    d = carta(numero)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def lanzar_trono(cant_castillo: int, seed: int = 850):
    g = nueva(seed)
    fuente = poner(g, 0, 25, Zone.MANO)
    nums = [53, 234, 56, 277, 64, 163, 227]
    mazo = [poner(g, 0, numero, Zone.CASTILLO)
            for numero in nums[:cant_castillo]]
    rng = g.rng.getstate()
    accion = Action.oro(fuente.uid)
    if accion not in g.acciones_legales(0):
        raise AssertionError("Action.oro() no ofrece el Oro #025 desde Mano")
    g.aplicar(accion)
    return g, fuente, mazo, rng


def elegir_carta(g: Game, uid: int) -> None:
    accion = Action.elegir_cartas([uid])
    if accion not in g.acciones_legales(0):
        raise AssertionError(f"UID {uid} no está entre las elecciones legales")
    g.aplicar(accion)


def todas(g: Game) -> list[CardInst]:
    return [c for p in g.state.jugadores for c in p.todas()]


class EtbTronoReal(unittest.TestCase):
    def test_etb_desde_action_oro_elige_mano_y_fondo_y_preserva_sufijo(self):
        g, fuente, mazo, rng = lanzar_trono(5)
        miradas = mazo[:3]
        sufijo = mazo[3:]
        for inst in mazo:
            inst.habilidades_usadas["marca_prueba"] = (g.state.turno, "castillo")
        marca_mirada = [dict(c.habilidades_usadas) for c in miradas]
        marca_sufijo = [dict(c.habilidades_usadas) for c in sufijo]
        antes = list(mazo)

        self.assertIs(fuente.zona, Zone.RESERVA_ORO)
        self.assertEqual([e.datos["uid"] for e in g.log.of_type("mirar_carta")],
                         [c.uid for c in miradas])
        self.assertEqual(g.elecciones[0].candidatos,
                         tuple(c.uid for c in miradas))
        self.assertTrue(g.elecciones[0].privada)
        self.assertEqual(g.elecciones_para(1), ())
        self.assertEqual(g.acciones_legales(1), [])
        self.assertEqual(list(g.state.jugadores[0].castillo), antes)
        self.assertEqual(g.state.jugadores[0].mano, [])
        self.assertFalse(any(e.datos.get("razon") == "mirar_a_mano"
                             for e in g.log.of_type("mover")))

        # Una identidad ajena al prefijo mirado y una repetición se rechazan
        # antes de registrar la acción o tocar el estado.
        for accion in (Action.elegir_cartas([sufijo[0].uid]),
                       Action.elegir_cartas([miradas[0].uid, miradas[0].uid])):
            castillo_antes = list(g.state.jugadores[0].castillo)
            mano_antes = list(g.state.jugadores[0].mano)
            log_antes = len(g.log)
            with self.assertRaises(GameError):
                g.aplicar(accion)
            self.assertEqual(list(g.state.jugadores[0].castillo), castillo_antes)
            self.assertEqual(g.state.jugadores[0].mano, mano_antes)
            self.assertEqual(len(g.log), log_antes)

        mano = miradas[2]
        fondo = miradas[0]
        resto_tope = miradas[1]
        elegir_carta(g, mano.uid)
        self.assertEqual(g.elecciones[0].candidatos,
                         (miradas[0].uid, miradas[1].uid))
        self.assertEqual(list(g.state.jugadores[0].castillo), antes)
        self.assertEqual(g.state.jugadores[0].mano, [])

        # Una acción normal y la carta ya asignada tampoco son legales durante
        # la segunda elección.
        for accion in (Action(ActionType.CERRAR_VENTANA_ORO),
                       Action.elegir_cartas([mano.uid])):
            castillo_antes = list(g.state.jugadores[0].castillo)
            log_antes = len(g.log)
            with self.assertRaises(GameError):
                g.aplicar(accion)
            self.assertEqual(list(g.state.jugadores[0].castillo), castillo_antes)
            self.assertEqual(len(g.log), log_antes)

        elegir_carta(g, fondo.uid)
        self.assertFalse(g.elecciones)
        esperado = [resto_tope, *sufijo, fondo]
        self.assertEqual(g.state.jugadores[0].mano, [mano])
        self.assertEqual(list(g.state.jugadores[0].castillo), esperado)
        self.assertEqual(g.rng.getstate(), rng)
        self.assertFalse(g.log.of_type("barajar_castillo"))
        self.assertEqual(dict(resto_tope.habilidades_usadas), marca_mirada[1])
        self.assertEqual(dict(fondo.habilidades_usadas), marca_mirada[0])
        self.assertEqual([dict(c.habilidades_usadas) for c in sufijo],
                         marca_sufijo)
        self.assertFalse(mano.habilidades_usadas)
        self.assertEqual(mano.owner, 0)
        self.assertTrue(all(c.owner == 0 and c.controller is None
                            and c.zona is Zone.CASTILLO
                            for c in (resto_tope, fondo, *sufijo)))

        fisicas = todas(g)
        self.assertEqual(len({c.uid for c in fisicas}), len(fisicas))
        self.assertEqual({c.uid for c in fisicas},
                         {fuente.uid, *(c.uid for c in mazo)})

        publico = g.eventos_publicos()
        oponente = g.eventos_para(1)
        propio = g.eventos_para(0)
        serial_publico = json.dumps(publico, ensure_ascii=False)
        serial_oponente = json.dumps(oponente, ensure_ascii=False)
        for c in mazo:
            self.assertNotIn(carta_por_inst(c).nombre, serial_publico)
            self.assertNotIn(carta_por_inst(c).nombre, serial_oponente)
        self.assertFalse(any(e["tipo"].startswith("mirar_")
                             or e["tipo"] == "eleccion_resuelta"
                             for e in publico + oponente))
        auto = json.loads(g.log.to_json_para(0))
        evento_mirado = next(e for e in auto if e.get("uid") == mano.uid)
        self.assertEqual(evento_mirado["tipo"], "mirar_carta")
        self.assertEqual(evento_mirado["tipo_carta"],
                         carta_por_inst(mano).tipo.value)
        self.assertTrue(any(e["tipo"] == "mirar_destinos_resueltos"
                            for e in propio))
        self.assertTrue(any(e["tipo"] == "eleccion_resuelta"
                            for e in propio))
        movimientos_privados = [e for e in propio if e["tipo"] == "mover"
                                and e.get("razon") == "mirar_a_mano"]
        self.assertEqual(len(movimientos_privados), 1)

    def test_castillos_cortos_0_1_y_2_se_resuelven_en_medida_de_lo_posible(self):
        # Cero disponibles: no hay elección ni movimiento.
        g0, _fuente0, mazo0, rng0 = lanzar_trono(0, seed=861)
        self.assertFalse(g0.elecciones)
        self.assertFalse(g0.log.of_type("mirar_carta", "barajar_castillo"))
        self.assertEqual(mazo0, [])
        self.assertEqual(g0.rng.getstate(), rng0)

        # Una disponible: la secuencia estricta cumple primero «pon una de ahí
        # en tu mano». Al salir la última carta del Castillo, la derrota es
        # inmediata; «otra» y «el resto» ya no tienen cartas disponibles.
        g1, _fuente1, mazo1, rng1 = lanzar_trono(1, seed=862)
        self.assertFalse(g1.elecciones)
        self.assertEqual(g1.state.jugadores[0].mano, mazo1)
        self.assertEqual(list(g1.state.jugadores[0].castillo), [])
        self.assertEqual(g1.rng.getstate(), rng1)
        self.assertEqual(mazo1[0].owner, 0)
        self.assertTrue(g1.state.jugadores[0].ha_perdido)
        self.assertFalse(g1.state.jugadores[1].ha_perdido)
        self.assertEqual(g1.state.ganador, 1)
        self.assertEqual([e.datos.get("motivo") for e in g1.log.of_type("fin")],
                         ["castillo_vacio_al_mirar"])
        resuelto = g1.log.of_type("mirar_destinos_resueltos")[-1].datos
        self.assertEqual(resuelto["a_mano"], [mazo1[0].uid])
        self.assertEqual(resuelto["al_fondo"], [])
        self.assertEqual(resuelto["orden_tope"], [])
        self.assertTrue(g1.terminada)

        # Dos disponibles: se elige cuál va a la Mano; la distinta va al fondo.
        g2, _fuente2, mazo2, rng2 = lanzar_trono(2, seed=863)
        self.assertEqual(g2.elecciones[0].candidatos,
                         tuple(c.uid for c in mazo2))
        elegir_carta(g2, mazo2[1].uid)
        self.assertFalse(g2.elecciones)
        self.assertEqual(g2.state.jugadores[0].mano, [mazo2[1]])
        self.assertEqual(list(g2.state.jugadores[0].castillo), [mazo2[0]])
        self.assertIsNone(g2.state.ganador)
        self.assertEqual(g2.rng.getstate(), rng2)
        self.assertFalse(g2.log.of_type("barajar_castillo"))

    def test_programa_etb_completo_y_carta_completa(self):
        from myl.engine.catalogo import cargar_catalogo
        programa = cargar_catalogo()["cartas"]["0025"]
        self.assertTrue(programa["completo"])
        self.assertTrue(programa["completo_carta"])
        self.assertEqual(len(programa["continuas"]), 1)
        self.assertEqual(programa["continuas"][0]["clave"],
                         "cont:trono_cielo_oro_doble")


def carta_por_inst(inst: CardInst):
    return DB.get(inst.def_id)


class RepartoGenericoMirado(unittest.TestCase):
    def test_resto_mayor_a_uno_admite_orden_privado_sin_tocar_sufijo(self):
        from myl.engine.efectos import mirar

        g = nueva(871)
        mazo = [poner(g, 0, numero, Zone.CASTILLO)
                for numero in (53, 234, 56, 277, 64, 163, 227)]
        rng = g.rng.getstate()
        mirar(g, 0, n=5, destinos=["mano", "fondo"])
        miradas, sufijo = mazo[:5], mazo[5:]
        elegir_carta(g, miradas[4].uid)
        elegir_carta(g, miradas[0].uid)
        self.assertEqual(set(g.elecciones[0].candidatos),
                         {c.uid for c in (miradas[1], miradas[2], miradas[3])})
        orden = [miradas[3], miradas[1], miradas[2]]
        for inst in orden:
            g.aplicar(Action.elegir_orden(inst.uid))
        self.assertFalse(g.elecciones)
        self.assertEqual(g.state.jugadores[0].mano, [miradas[4]])
        self.assertEqual(list(g.state.jugadores[0].castillo),
                         [*orden, *sufijo, miradas[0]])
        self.assertEqual(g.rng.getstate(), rng)
        self.assertFalse(g.log.of_type("barajar_castillo"))
        self.assertTrue(all(c.owner == 0 and c.zona is Zone.CASTILLO
                            for c in (*orden, *sufijo, miradas[0])))


if __name__ == "__main__":
    unittest.main(verbosity=2)
