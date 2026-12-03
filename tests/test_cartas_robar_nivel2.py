"""Auditoría del robo puro condicionado de Xanadú e Incensario Seráfico."""

from __future__ import annotations

import json
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, ActionType, CardDb, CardInst, CardType, Game, Zone  # noqa: E402
from myl.engine.efectos import contar_en_juego  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


from myl.engine.catalogo import cargar_catalogo  # noqa: E402

DB = CardDb.load()
PROGRAMAS = cargar_catalogo()

CLAVE_XANADU = "activada:xanadu_robar"
CLAVE_INCENSARIO = "activada:incensario_pagar_oro_robar2"


def nueva(seed: int) -> Game:
    g = Game(
        [
            construir_mazo(DB, seed=seed, nombre="A"),
            construir_mazo(DB, seed=seed + 1, nombre="B"),
        ],
        DB,
        seed=seed * 13,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def por_numero(numero: str):
    return next(d for d in DB.all() if d.numero.zfill(4) == numero)


def en_zona(g: Game, jugador: int, numero: str, zona: Zone) -> CardInst:
    d = por_numero(numero)
    c = CardInst(
        uid=g.state.nuevo_uid(),
        def_id=d.id,
        owner=jugador,
        controller=jugador if zona.en_juego else None,
        zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(c)
    return c


def mover_oros_reserva_a_cementerio(g: Game, jugador: int) -> None:
    p = g.state.jugadores[jugador]
    for oro in list(p.reserva_oro):
        g.state.mover(oro, Zone.CEMENTERIO, razon="preparar_prueba")
    p.oro_virtual = 0
    p.oro_virtual_filtro = ""


def acciones_de_habilidad(g: Game, uid: int) -> list[Action]:
    return [
        accion for accion in g.acciones_legales()
        if accion.tipo is ActionType.ACTIVAR_HABILIDAD and accion.uid == uid
    ]


class CartasRobarNivel2(unittest.TestCase):
    def test_declaraciones_json_y_completitud(self) -> None:
        xanadu = PROGRAMAS["cartas"]["0202"]
        incensario = PROGRAMAS["cartas"]["0265"]
        self.assertEqual(xanadu["nombre"], "Xanadú")
        self.assertEqual(incensario["nombre"], "Incensario Seráfico")
        for entrada in (xanadu, incensario):
            if entrada is xanadu:
                self.assertNotIn("programa", entrada)
            else:
                # D.TRIGMOV: el Incensario suma la disparada `entrada`.
                self.assertEqual([p["evento"] for p in entrada["programa"]],
                                 ["entrada"])
            self.assertIs(entrada["completo"], True)
            # Ambas cartas estan completas (Xanadu en F3 etapa 2; el
            # Incensario con D.TRIGMOV).
            self.assertIs(entrada["completo_carta"], True)
            self.assertGreater(len(entrada["pendiente"]), 60)
            self.assertEqual(len(entrada["activadas"]), 1)
            self.assertTrue(entrada["activadas"][0]["una_vez_por_turno"])

        declaracion_xanadu = xanadu["activadas"][0]
        self.assertEqual(declaracion_xanadu["clave"], CLAVE_XANADU)
        self.assertEqual(
            declaracion_xanadu["condiciones"],
            [{"tipo": "controlas_al_menos", "de": "totem", "n": 2}],
        )
        self.assertEqual(declaracion_xanadu["programa"][0]["params"], {"n": 1})

        declaracion_incensario = incensario["activadas"][0]
        self.assertEqual(declaracion_incensario["clave"], CLAVE_INCENSARIO)
        self.assertEqual(declaracion_incensario["coste"], {"tipo": "oro", "n": 1})
        self.assertEqual(declaracion_incensario["programa"][0]["params"], {"n": 2})

    def assert_robo_propio(
        self,
        g: Game,
        jugador: int,
        cantidad: int,
        tope_antes: list[int],
        mano_antes: list[int],
        castillo_rival: list[int],
        mano_rival: list[int],
    ) -> list[int]:
        p = g.state.jugadores[jugador]
        rival = g.state.jugadores[g.state.rival(jugador)]

        self.assertGreaterEqual(len(tope_antes), cantidad + 1)
        robadas = tope_antes[:cantidad]
        self.assertEqual([c.uid for c in p.castillo], tope_antes[cantidad:])
        self.assertEqual(
            [c.uid for c in p.mano if c.uid in set(robadas)], robadas
        )
        self.assertEqual(
            [c.uid for c in p.mano], mano_antes + robadas
        )
        for uid in robadas:
            carta = p.find(uid)
            self.assertIsNotNone(carta)
            self.assertEqual(carta.zona, Zone.MANO)
            self.assertEqual(carta.owner, jugador)
        self.assertEqual([c.uid for c in rival.castillo], castillo_rival)
        self.assertEqual([c.uid for c in rival.mano], mano_rival)
        self.assertIsNone(g.state.ganador)
        return robadas

    def preparar_xanadu(self, seed: int = 202) -> tuple[Game, CardInst]:
        g = nueva(seed)
        xanadu = en_zona(g, 0, "0202", Zone.LINEA_APOYO)
        return g, xanadu

    def test_xanadu_sola_no_cumple_dos_totems(self) -> None:
        g, xanadu = self.preparar_xanadu()
        self.assertEqual(contar_en_juego(g, 0, "totem"), 1)
        puede, motivo = g.puede_activar_habilidad(xanadu, CLAVE_XANADU)
        self.assertFalse(puede)
        self.assertEqual(motivo, "no cumple la condición de control")
        self.assertEqual(acciones_de_habilidad(g, xanadu.uid), [])

    def test_xanadu_no_cuenta_arma_como_totem(self) -> None:
        g, xanadu = self.preparar_xanadu()
        aliado = next(d for d in DB.by_type(CardType.ALIADO))
        portador = en_zona(g, 0, aliado.numero.zfill(4), Zone.LINEA_DEFENSA)
        arma = next(d for d in DB.by_type(CardType.ARMA))
        arma_inst = en_zona(g, 0, arma.numero.zfill(4), Zone.LINEA_APOYO)
        portador.armas.append(arma_inst.uid)

        self.assertEqual(contar_en_juego(g, 0, "totem"), 1)
        self.assertEqual(contar_en_juego(g, 0, "arma"), 1)
        self.assertFalse(g.puede_activar_habilidad(xanadu, CLAVE_XANADU)[0])
        self.assertEqual(acciones_de_habilidad(g, xanadu.uid), [])

    def test_xanadu_con_dos_totem_roba_una_vez_por_turno(self) -> None:
        g, xanadu = self.preparar_xanadu()
        # Todos los Totem del catalogo ya estan conectados: basta con que no
        # sea el Xanadu de la escena (colocar no registra habilidades).
        otro_totem = next(
            d for d in DB.by_type(CardType.TOTEM)
            if d.id != xanadu.def_id and not d.texto_flags)
        en_zona(g, 0, otro_totem.numero.zfill(4), Zone.LINEA_APOYO)
        self.assertEqual(contar_en_juego(g, 0, "totem"), 2)
        self.assertTrue(g.puede_activar_habilidad(xanadu, CLAVE_XANADU)[0])

        acciones = acciones_de_habilidad(g, xanadu.uid)
        self.assertEqual(len(acciones), 1)
        p, rival = g.state.jugadores[0], g.state.jugadores[1]
        tope_antes = [c.uid for c in g.state.jugadores[0].castillo]
        mano_antes = [c.uid for c in p.mano]
        castillo_rival = [c.uid for c in rival.castillo]
        mano_rival = [c.uid for c in rival.mano]
        robadas = tope_antes[:1]
        g.aplicar(acciones[0])
        self.assert_robo_propio(
            g, 0, 1, tope_antes, mano_antes, castillo_rival, mano_rival
        )
        self.assertEqual(
            [c.uid for c in g.state.jugadores[0].mano if c.uid in set(robadas)],
            robadas,
        )
        self.assertIn(CLAVE_XANADU, xanadu.habilidades_usadas)
        self.assertFalse(g.puede_activar_habilidad(xanadu, CLAVE_XANADU)[0])
        self.assertEqual(acciones_de_habilidad(g, xanadu.uid), [])

    def preparar_incensario(self, zona: Zone = Zone.RESERVA_ORO) -> tuple[Game, CardInst]:
        g = nueva(265)
        mover_oros_reserva_a_cementerio(g, 0)
        incensario = en_zona(g, 0, "0265", zona)
        return g, incensario

    def test_incensario_sin_oro_disponible_no_ofrece_activacion(self) -> None:
        # El propio Incensario sigue en juego, pero está agotado en Oro Pagado.
        g, incensario = self.preparar_incensario(Zone.ORO_PAGADO)
        self.assertEqual(g.state.jugadores[0].reserva_oro, [])
        puede, motivo = g.puede_activar_habilidad(incensario, CLAVE_INCENSARIO)
        self.assertFalse(puede)
        self.assertEqual(motivo, "oro insuficiente")
        self.assertEqual(acciones_de_habilidad(g, incensario.uid), [])

    def test_incensario_paga_oro_roba_dos_y_consume_uso(self) -> None:
        # El Incensario es el único Oro en Reserva y paga su propio coste.
        g, incensario = self.preparar_incensario()
        self.assertEqual(g.state.jugadores[0].reserva_oro, [incensario])
        p = g.state.jugadores[0]
        rival = g.state.jugadores[1]
        castillo_rival = [c.uid for c in rival.castillo]
        mano_rival = [c.uid for c in rival.mano]
        tope_antes = [c.uid for c in p.castillo]
        mano_antes = [c.uid for c in p.mano]

        self.assertTrue(g.puede_activar_habilidad(incensario, CLAVE_INCENSARIO)[0])
        acciones = acciones_de_habilidad(g, incensario.uid)
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])

        self.assertEqual(incensario.zona, Zone.ORO_PAGADO)
        self.assertIn(incensario, p.oro_pagado)
        movimientos = [
            e for e in g.state.log.events
            if e.tipo == "mover" and e.datos.get("carta") == incensario.uid
        ]
        self.assertTrue(any(e.datos.get("razon") == "coste_habilidad" for e in movimientos))
        self.assertEqual([c.uid for c in p.castillo], tope_antes[2:])
        robadas = tope_antes[:2]
        for uid in robadas:
            carta = p.find(uid)
            self.assertIsNotNone(carta)
            self.assertEqual(carta.zona, Zone.MANO)
            self.assertEqual(carta.owner, 0)
        self.assertEqual([c.uid for c in p.mano], mano_antes + robadas)
        self.assertEqual([c.uid for c in p.mano if c.uid in set(robadas)], robadas)
        self.assertEqual([c.uid for c in rival.castillo], castillo_rival)
        self.assertEqual([c.uid for c in rival.mano], mano_rival)
        self.assertIsNone(g.state.ganador)
        self.assertIn(CLAVE_INCENSARIO, incensario.habilidades_usadas)
        self.assertFalse(g.puede_activar_habilidad(incensario, CLAVE_INCENSARIO)[0])
        self.assertEqual(acciones_de_habilidad(g, incensario.uid), [])

    def test_incensario_puede_pagar_con_oro_virtual(self) -> None:
        g, incensario = self.preparar_incensario(Zone.ORO_PAGADO)
        p = g.state.jugadores[0]
        rival = g.state.jugadores[1]
        p.oro_virtual = 1
        tope_antes = [c.uid for c in p.castillo]
        mano_antes = [c.uid for c in p.mano]
        castillo_rival = [c.uid for c in rival.castillo]
        mano_rival = [c.uid for c in rival.mano]

        acciones = acciones_de_habilidad(g, incensario.uid)
        self.assertEqual(len(acciones), 1)
        g.aplicar(acciones[0])
        self.assertEqual(p.oro_virtual, 0)
        self.assertEqual([c.uid for c in p.castillo], tope_antes[2:])
        self.assertEqual([c.uid for c in p.mano], mano_antes + tope_antes[:2])
        for uid in tope_antes[:2]:
            carta = p.find(uid)
            self.assertIsNotNone(carta)
            self.assertEqual(carta.owner, 0)
            self.assertEqual(carta.zona, Zone.MANO)
        self.assertEqual([c.uid for c in rival.castillo], castillo_rival)
        self.assertEqual([c.uid for c in rival.mano], mano_rival)


if __name__ == "__main__":
    unittest.main(verbosity=2)
