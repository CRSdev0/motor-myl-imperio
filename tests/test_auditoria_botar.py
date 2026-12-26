"""Auditoria unitaria del dano/BOTAR y los Escudos de Daño del DAR."""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import CardDb, CardInst, CardType, Game, Zone
from myl.engine.costes import Coste, pagar_accion
from myl.engine.efectos import _aplicar_paso, botar
from myl.engine.timing import TP


DB = CardDb.load()


def nueva() -> Game:
    g = Game(
        [construir_mazo(DB, seed=810, nombre="A"),
         construir_mazo(DB, seed=811, nombre="B")],
        DB,
        seed=812,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(numero: str):
    normalizado = numero.lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == normalizado)


class AuditoriaBotar(unittest.TestCase):
    def agregar_castillo(self, game: Game, jugador: int,
                         numeros: list[str]) -> list[CardInst]:
        p = game.st.jugadores[jugador]
        p.castillo.clear()
        cartas: list[CardInst] = []
        for numero in numeros:
            d = por_numero(numero)
            c = CardInst(
                uid=game.st.nuevo_uid(), def_id=d.id, owner=jugador,
                controller=None, zona=Zone.CASTILLO,
                texto_flags=d.texto_flags,
            )
            p.castillo.append(c)
            cartas.append(c)
        return cartas

    def agregar_aliado_en_mesa(self, game: Game, jugador: int) -> CardInst:
        d = next(
            carta for carta in DB.all()
            if carta.tipo is CardType.ALIADO and carta.fuerza is not None
        )
        c = CardInst(
            uid=game.st.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador, zona=Zone.LINEA_DEFENSA,
            texto_flags=d.texto_flags,
        )
        game.st.jugadores[jugador].linea_defensa.append(c)
        return c

    def eventos(self, game: Game, tipo: str):
        return [e for e in game.st.log.events if e.tipo == tipo]

    def test_escudo_dano_combate(self):
        g = nueva()
        primero = self.agregar_castillo(g, 1, ["007", "011", "281", "027", "047", "051", "075"])

        # Resuelve cinco puntos por la ruta real de asignación de daño de
        # combate. La fuerza modificada hace determinista el escenario.
        atacante_def = next(
            d for d in DB.all()
            if d.tipo is CardType.ALIADO and d.fuerza is not None
        )
        atacante = CardInst(
            uid=g.st.nuevo_uid(), def_id=atacante_def.id, owner=0,
            controller=0, zona=Zone.LINEA_ATAQUE,
            texto_flags=atacante_def.texto_flags,
        )
        atacante.turno_entrada_juego = g.st.turno - 1
        atacante.fuerza_mod = 5 - atacante_def.fuerza
        g.st.jugadores[0].linea_ataque.append(atacante)
        g.st.turno_de = 0
        g.st.tp = TP.DECLARAR_BLOQUEO
        g.atacantes = [atacante.uid]
        g._asignar_dano()

        p1 = g.st.jugadores[1]
        self.assertEqual([c.zona for c in primero[:2]],
                         [Zone.CEMENTERIO, Zone.CEMENTERIO])
        self.assertEqual(primero[2].zona, Zone.DESTIERRO)
        self.assertEqual([c.uid for c in p1.castillo],
                         [c.uid for c in primero[3:]])
        self.assertEqual(len(p1.castillo), 4)
        self.assertIsNone(g.st.ganador)

        escudos = self.eventos(g, "escudo_dano")
        self.assertEqual(len(escudos), 1)
        self.assertEqual(escudos[0].datos["carta"], primero[2].uid)
        self.assertEqual(escudos[0].datos["danos_cancelados"], 2)
        dano = self.eventos(g, "danar_castillo")[-1]
        self.assertEqual(dano.datos["aplicado"], 3)
        self.assertTrue(dano.datos["corte_escudo"])
        self.assertEqual(dano.datos["carta_escudo"], primero[2].uid)

    def test_escudo_dano_efecto_directo(self):
        g = nueva()
        primero = self.agregar_castillo(g, 1, ["007", "233", "011", "027", "047", "051"])

        movidas = botar(g, 0, n=5, a="rival")

        self.assertEqual(movidas, [primero[0].uid, primero[1].uid])
        self.assertEqual(primero[0].zona, Zone.CEMENTERIO)
        self.assertEqual(primero[1].zona, Zone.DESTIERRO)
        self.assertEqual(len(g.st.jugadores[1].castillo), 4)
        self.assertEqual(g.st.jugadores[0].cementerio, [])
        evento = self.eventos(g, "escudo_dano")[-1]
        self.assertEqual(evento.datos["danos_cancelados"], 3)
        botar_evento = self.eventos(g, "botar_castillo")[-1]
        self.assertTrue(botar_evento.datos["corte_escudo"])
        self.assertEqual(botar_evento.datos["carta_escudo"], primero[1].uid)

    def test_escudo_abraham_089(self):
        g = nueva()
        primero = self.agregar_castillo(g, 1, ["089", "007", "011"])

        aplicadas = g.st.danar_castillo(1, 3)

        self.assertEqual(aplicadas, 1)
        self.assertEqual(primero[0].zona, Zone.DESTIERRO)
        self.assertEqual([c.uid for c in g.st.jugadores[1].castillo],
                         [primero[1].uid, primero[2].uid])
        self.assertEqual(self.eventos(g, "escudo_dano")[-1].datos["danos_cancelados"], 2)
        self.assertIsNone(g.st.ganador)

    def test_coste_no_activa_escudo(self):
        g = nueva()
        primero = self.agregar_castillo(g, 0, ["281", "007", "011", "027"])

        pagado = pagar_accion(g, 0, Coste(accion="botar", n=2))

        self.assertEqual(pagado.cartas, [primero[0].uid, primero[1].uid])
        self.assertEqual([c.zona for c in primero[:2]],
                         [Zone.CEMENTERIO, Zone.CEMENTERIO])
        self.assertFalse(self.eventos(g, "escudo_dano"))
        self.assertEqual(len(g.st.jugadores[0].castillo), 2)
        self.assertIsNone(g.st.ganador)

        g2 = nueva()
        primera = self.agregar_castillo(g2, 0, ["281", "007", "011"])
        g2.st.botar_castillo(0, 1, es_dano=False)
        self.assertEqual(primera[0].zona, Zone.CEMENTERIO)
        self.assertFalse(self.eventos(g2, "escudo_dano"))
        self.assertFalse(self.eventos(g2, "botar_castillo")[-1].datos["corte_escudo"])

    def test_corte_temprano_cada_jugador(self):
        g = nueva()
        primero = self.agregar_castillo(g, 0, ["007", "011"])
        rival = self.agregar_castillo(g, 1, ["027"] * 10)
        g.st.turno_de = 0

        movidas = botar(g, 1, n=4, a="cada_jugador")

        # El FAQ exige rondas simultáneas, no que un jugador bota todo primero.
        self.assertEqual(movidas, [c.uid for par in zip(primero, rival[:2]) for c in par])
        self.assertEqual(g.st.ganador, 1)
        self.assertEqual(g.st.log.events[-1].tipo, "fin")
        self.assertEqual(g.st.log.events[-1].datos["motivo"], "castillo_vacio_al_botar")
        self.assertEqual(len(g.st.jugadores[1].castillo), 8)
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in rival[:2]))
        self.assertTrue(all(c.zona is Zone.CASTILLO for c in rival[2:]))

    def test_botar_cantidad_dinamica(self):
        g = nueva()
        castillo = self.agregar_castillo(g, 0, ["007", "011", "027", "047", "051"])
        aliados = [self.agregar_aliado_en_mesa(g, 0) for _ in range(3)]

        movidas = botar(
            g, 0,
            n={"tipo": "conteo", "filtro": "aliado", "a": "propio"},
        )

        self.assertEqual(movidas, [c.uid for c in castillo[:3]])
        self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in castillo[:3]))
        calculos = self.eventos(g, "botar_calculo")
        self.assertEqual(calculos[-1].datos["resultado"], len(aliados))

        restantes = [c.uid for c in g.st.jugadores[0].castillo]
        self.assertEqual(
            botar(g, 0, n={"tipo": "conteo", "filtro": "aliado", "a": "rival"}),
            [],
        )
        self.assertEqual([c.uid for c in g.st.jugadores[0].castillo], restantes)
        self.assertTrue(self.eventos(g, "botar_cantidad_cero"))
        self.assertEqual(botar(g, 0, n=-2), [])
        self.assertEqual([c.uid for c in g.st.jugadores[0].castillo], restantes)

        # El despacho de programas conserva la misma expresión hasta la
        # primitiva; se evalúa una sola vez y ejecuta la cantidad resultante.
        g2 = nueva()
        castillo2 = self.agregar_castillo(g2, 0, ["007", "011", "027", "047"])
        self.agregar_aliado_en_mesa(g2, 0)
        self.agregar_aliado_en_mesa(g2, 0)
        _aplicar_paso(g2, {
            "v": "botar",
            "params": {"n": {"tipo": "conteo", "filtro": "aliado", "a": "propio"}},
        }, 0)
        self.assertEqual([c.zona for c in castillo2[:2]],
                         [Zone.CEMENTERIO, Zone.CEMENTERIO])
        self.assertEqual(len(self.eventos(g2, "botar_calculo")), 1)

    def test_botar_destino_destierro(self):
        g = nueva()
        primero = self.agregar_castillo(g, 0, ["007", "011", "027"])

        self.assertEqual(botar(g, 0, n=2, destino="destierro"),
                         [c.uid for c in primero[:2]])
        self.assertEqual([c.zona for c in primero[:2]],
                         [Zone.DESTIERRO, Zone.DESTIERRO])
        self.assertEqual(g.st.jugadores[0].cementerio, [])

        g2 = nueva()
        final = self.agregar_castillo(g2, 0, ["007", "011"])
        botar(g2, 0, n=2, destino="destierro")
        self.assertEqual([c.zona for c in final], [Zone.DESTIERRO, Zone.DESTIERRO])
        self.assertEqual(g2.st.ganador, 1)
        self.assertEqual(g2.st.log.events[-1].datos["motivo"], "castillo_vacio_al_botar")


if __name__ == "__main__":
    unittest.main(verbosity=2)
