"""Auditoria de los ocho ETB de robo de Nivel 1.

Cada caso carga el programa real de ``programas_6b.json`` y entra al juego
por el camino correspondiente: jugar Aliado/Arma o poner un Oro en Reserva.
Se comprueba el texto de la DB, el ETB registrado, la cantidad exacta, el orden
del tope del Castillo y que cada carta robada siga perteneciendo al jugador.
"""

from __future__ import annotations

import json
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


from myl.engine.catalogo import cargar_catalogo  # noqa: E402

DB = CardDb.load()
F.construir_grupos(DB)
PROGRAMAS = cargar_catalogo()

# numero, nombre, tipo de entrada, cantidad, frase literal del ETB
CASOS_ALIADOS = (
    ("0091", "Lilith", CardType.ALIADO, 1, "Roba una carta"),
    ("0156", "Yomiel", CardType.ALIADO, 2, "Roba dos cartas"),
    ("0282", "Guerrillero Rodriguez", CardType.ALIADO, 1, "Roba una carta"),
)
CASOS_OROS = (
    ("0112", "Diadema Angelical", CardType.ORO, 1, "Roba una carta"),
    ("0253", "Arpa de David", CardType.ORO, 1, "Roba una carta"),
)
CASOS_ARMAS = (
    ("0171", "Alas de Angel", CardType.ARMA, 2, "Roba dos cartas"),
    ("0256", "Cañón Helios", CardType.ARMA, 2, "Roba dos cartas"),
    ("0294", "Cañón Helios", CardType.ARMA, 2, "Roba dos cartas"),
)


def nueva(seed: int) -> Game:
    """Crea una partida real y resuelve el mulligan de forma determinista."""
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


def en_mano(g: Game, jugador: int, def_id: int) -> CardInst:
    d = DB.get(def_id)
    inst = CardInst(
        uid=g.state.nuevo_uid(),
        def_id=def_id,
        owner=jugador,
        controller=jugador,
        zona=Zone.MANO,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].mano.append(inst)
    return inst


def _norm_texto(texto: str | None) -> str:
    """Texto comparable: minusculas, sin acentos y con espacios colapsados."""
    import unicodedata

    plano = unicodedata.normalize("NFKD", texto or "")
    plano = "".join(c for c in plano if not unicodedata.combining(c))
    return " ".join(plano.lower().split())


class CartasRobarNivel1(unittest.TestCase):
    def assert_programa_etb(self, numero: str, nombre: str, cantidad: int,
                            frase: str) -> None:
        d = por_numero(numero)
        self.assertEqual(d.nombre, nombre)
        self.assertIn(frase, d.habilidad or "")

        entrada = PROGRAMAS["cartas"][numero]
        self.assertEqual(entrada["nombre"], nombre)
        completas = ("0171", "0156", "0112", "0032", "0253", "0091",
                     "0256", "0294", "0282")
        if numero in completas:
            # Las cartas completas llevan el `texto` IMPRESO completo aunque el
            # ETB sea solo su primera frase (#171 Alas de Angel, #156 Yomiel,
            # #112 Diadema Angelical, #253 Arpa de David, #091 Lilith). Se
            # compara normalizado: el impreso puede traer saltos de linea o
            # espacios finales que no cambian el texto.
            self.assertEqual(_norm_texto(entrada["texto"]),
                             _norm_texto(d.habilidad))
            self.assertIn(f"Cuando entra en juego, {frase}.", entrada["texto"])
        else:
            self.assertEqual(entrada["texto"], f"Cuando entra en juego, {frase}.")
        self.assertIs(entrada["completo"], True)
        # #171 Alas de Angel se completo en F4 ECL-012 (Q3): el resto sigue parcial.
        # D.TRIGMOV: #156 Yomiel tambien se completo; ECL-029 P8b: #112
        # Diadema Angelical (activada desde la Mano); AMB-132: #253 Arpa de David;
        # F4 lote I: #091 Lilith.
        self.assertIs(entrada["completo_carta"],
                      numero in ("0171", "0156", "0112", "0032", "0253",
                                 "0091", "0256", "0294", "0282"))
        self.assertTrue(entrada.get("pendiente"), "la carta debe declarar lo que falta")
        # #112 y #156 amplian el ETB con disparadas `salida` / `movida`
        # (fragmento oleada3_trigmov.json); el ETB sigue siendo el primero.
        # #091 añade el observador `buscar` (F4 lote I).
        self.assertEqual(len(entrada["programa"]),
                         2 if numero in ("0112", "0156", "0032", "0256",
                                         "0294", "0091") else 1)

        etb = entrada["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["clave"], f"etb:roba{cantidad}")
        self.assertEqual(etb["op"], "secuencia")
        self.assertEqual(len(etb["pasos"]), 1)
        self.assertEqual(etb["pasos"][0]["v"], "robar")
        self.assertEqual(etb["pasos"][0]["params"], {"n": cantidad})

    def assert_robo_desde_tope(self, g: Game, jugador: int, cantidad: int,
                               tope_antes: list[int], castillo_rival: list[int],
                               mano_rival: list[int], mano_antes: list[int],
                               uid_fuente: int) -> None:
        p = g.state.jugadores[jugador]
        rival = g.state.jugadores[1 - jugador]
        robadas = tope_antes[:cantidad]

        self.assertGreaterEqual(len(tope_antes), cantidad + 1)
        self.assertEqual([c.uid for c in p.castillo], tope_antes[cantidad:])
        self.assertEqual(
            [c.uid for c in p.mano if c.uid in set(robadas)], robadas
        )
        self.assertEqual(
            [c.uid for c in p.mano],
            [uid for uid in mano_antes if uid != uid_fuente] + robadas,
        )
        for uid in robadas:
            carta = p.find(uid)
            self.assertIsNotNone(carta)
            self.assertEqual(carta.zona, Zone.MANO)
            self.assertEqual(carta.owner, jugador)

        self.assertEqual([c.uid for c in rival.castillo], castillo_rival)
        self.assertEqual([c.uid for c in rival.mano], mano_rival)
        self.assertIsNone(g.state.ganador)

        etb = [
            e for e in g.state.log.events
            if e.tipo == "etb_dispara" and e.datos.get("carta") == uid_fuente
        ]
        self.assertEqual(len(etb), 1)
        self.assertEqual(etb[0].datos.get("habilidades"), [f"etb:roba{cantidad}"])
        self.assertIs(etb[0].datos.get("completa"), True)
        self.assertIs(etb[0].datos.get("completa_carta"),
                      g.habilidades[g.state.jugadores[jugador].find(uid_fuente).def_id]["completo_carta"])

    def _assert_etb_en_juego(self, caso) -> None:
        numero, nombre, tipo, cantidad, frase = caso
        self.assert_programa_etb(numero, nombre, cantidad, frase)
        g = nueva(seed=int(numero))
        jugador = 0
        p = g.state.jugadores[jugador]
        rival = g.state.jugadores[1 - jugador]
        inst = en_mano(g, jugador, por_numero(numero).id)
        mano_antes = [c.uid for c in p.mano]
        tope_antes = [c.uid for c in p.castillo]
        castillo_rival = [c.uid for c in rival.castillo]
        mano_rival = [c.uid for c in rival.mano]
        self.assertGreaterEqual(len(p.reserva_oro), por_numero(numero).coste_oro or 0)

        portador = None
        if tipo is CardType.ARMA:
            aliado = next(d for d in DB.all() if d.tipo is CardType.ALIADO)
            portador = CardInst(
                uid=g.state.nuevo_uid(),
                def_id=aliado.id,
                owner=jugador,
                controller=jugador,
                zona=Zone.LINEA_DEFENSA,
                texto_flags=aliado.texto_flags,
            )
            p.linea_defensa.append(portador)

        g.aplicar(Action.jugar(inst.uid, portador.uid if portador else None))

        if tipo is CardType.ALIADO:
            self.assertEqual(inst.zona, Zone.LINEA_DEFENSA)
        else:
            self.assertEqual(inst.zona, Zone.LINEA_APOYO)
            self.assertIn(inst.uid, portador.armas)
        self.assertEqual(inst.owner, jugador)
        self.assert_robo_desde_tope(
            g, jugador, cantidad, tope_antes, castillo_rival, mano_rival,
            mano_antes, inst.uid,
        )

    def _assert_etb_oro(self, caso) -> None:
        numero, nombre, tipo, cantidad, frase = caso
        self.assertIs(tipo, CardType.ORO)
        self.assert_programa_etb(numero, nombre, cantidad, frase)
        g = nueva(seed=int(numero))
        jugador = 0
        p = g.state.jugadores[jugador]
        rival = g.state.jugadores[1 - jugador]
        inst = en_mano(g, jugador, por_numero(numero).id)
        mano_antes = [c.uid for c in p.mano]
        tope_antes = [c.uid for c in p.castillo]
        castillo_rival = [c.uid for c in rival.castillo]
        mano_rival = [c.uid for c in rival.mano]

        # Se pone mediante una accion en la ventana PONER_ORO de la Vigilia.
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        g.state.turno_de = jugador
        g.state.activo = jugador
        g.state.tp = TP.PONER_ORO
        g.aplicar(Action.oro(inst.uid))

        self.assertEqual(inst.zona, Zone.RESERVA_ORO)
        self.assertEqual(inst.owner, jugador)
        self.assert_robo_desde_tope(
            g, jugador, cantidad, tope_antes, castillo_rival, mano_rival,
            mano_antes, inst.uid,
        )

    def test_0091_lilith(self) -> None:
        self._assert_etb_en_juego(CASOS_ALIADOS[0])

    def test_0112_diadema_angelical(self) -> None:
        self._assert_etb_oro(CASOS_OROS[0])

    def test_0156_yomiel(self) -> None:
        self._assert_etb_en_juego(CASOS_ALIADOS[1])

    def test_0171_alas_de_angel(self) -> None:
        self._assert_etb_en_juego(CASOS_ARMAS[0])

    def test_0253_arpa_de_david(self) -> None:
        self._assert_etb_oro(CASOS_OROS[1])

    def test_0256_canon_helios(self) -> None:
        self._assert_etb_en_juego(CASOS_ARMAS[1])

    def test_0282_guerrillero_rodriguez(self) -> None:
        self._assert_etb_en_juego(CASOS_ALIADOS[2])

    def test_0294_canon_helios_reimpresion(self) -> None:
        self._assert_etb_en_juego(CASOS_ARMAS[2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
