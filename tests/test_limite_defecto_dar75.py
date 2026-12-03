"""Limite por defecto de las habilidades activadas (DAR 7.5).

Texto literal (docs/dar/secciones/07_habilidades.md, 7.5): «Todas las
habilidades por regla general se pueden utilizar una vez por turno, a menos que
se especifique lo contrario.»

Contrato implementado en ``Game._una_vez_por_turno``:

  * Una activada que NO declara ``una_vez_por_turno`` recibe el limite por
    defecto (una vez por turno).
  * Una activada que declara ``una_vez_por_turno: False`` expresa
    «se especifique lo contrario» y no tiene limite.
  * ``una_vez_por_turno: True`` conserva su comportamiento.
  * El limite vive en la copia: cambiar de zona lo reinicia (Glosario «Copia»).
  * La consulta de acciones legales sigue siendo pura.
"""

from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone
from myl.engine.efectos import EFECTOS
from myl.engine.game import GameError
from myl.engine.timing import TP

DB = CardDb.load()
CLAVE_EFECTO = "_test_limite_defecto_post"


def nueva(seed: int = 7311) -> Game:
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
    for p in g.state.jugadores:
        p.reserva_oro.clear()
        p.oro_pagado.clear()
        p.linea_defensa.clear()
        p.linea_ataque.clear()
        p.linea_apoyo.clear()
        p.cementerio.clear()
        p.oro_virtual = 0
    return g


def fuente_en_juego(g: Game) -> CardInst:
    d = next((d for d in DB.by_type(CardType.ALIADO)
              if d.id not in g.habilidades), None)
    if d is None:
        # El pool «sin entrada» puede agotarse al completar el catalogo: se
        # toma un Aliado real y se deja inerte EN ESTA partida.
        d = next(iter(DB.by_type(CardType.ALIADO)))
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
        g.continuas_declaradas.pop(d.id, None)
        g.restricciones_declaradas.pop(d.id, None)
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=0, controller=0,
        zona=Zone.LINEA_DEFENSA, texto_flags=d.texto_flags,
    )
    g.state.jugadores[0].linea_defensa.append(inst)
    return inst


def declarar(g: Game, fuente: CardInst, **extra) -> dict:
    decl = {"clave": "fixture:dar75", "programa": [{"v": CLAVE_EFECTO}]}
    decl.update(extra)
    g.habilidades[fuente.def_id] = {"activadas": [decl]}
    return decl


def foto(g: Game):
    st = g.state
    return (
        tuple((j.indice, z, tuple(c.uid for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log.events), tuple(g.elecciones), g.rng.getstate(),
        tuple((c.uid, tuple(sorted(c.habilidades_usadas.items())))
              for j in st.jugadores for c in j.todas()),
    )


def siguiente_turno_del_mismo_jugador(g: Game) -> None:
    """Avanza el contador de turno conservando el turno de P0 (simula el ciclo)."""
    g.state.turno += 2
    g.state.tp = TP.VIGILIA_LIBRE


class LimitePorDefectoDAR75(unittest.TestCase):
    def setUp(self):
        self.ejecuciones = []
        EFECTOS[CLAVE_EFECTO] = lambda game, jugador, **p: (
            self.ejecuciones.append(p.get("fuente").uid) or {"hecho": True}
        )

    def tearDown(self):
        EFECTOS.pop(CLAVE_EFECTO, None)

    def test_1_sin_declarar_limite_solo_una_vez_por_turno(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente)
        self.assertEqual(
            sum(1 for a in g.acciones_legales(0) if a.uid == fuente.uid), 1)
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual(self.ejecuciones, [fuente.uid])
        self.assertIn("fixture:dar75", fuente.habilidades_usadas)
        self.assertFalse(
            any(a.uid == fuente.uid and a.tipo.name == "ACTIVAR_HABILIDAD"
                for a in g.acciones_legales(0)),
            "la segunda activación no debe ofrecerse en el mismo turno",
        )
        antes = foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual(foto(g), antes, "el rechazo no muta estado")
        self.assertEqual(self.ejecuciones, [fuente.uid])

    def test_2_se_reinicia_al_turno_siguiente(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente)
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertFalse(g.puede_activar_habilidad(fuente, "fixture:dar75")[0])
        siguiente_turno_del_mismo_jugador(g)
        self.assertTrue(g.puede_activar_habilidad(fuente, "fixture:dar75")[0])
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual(self.ejecuciones, [fuente.uid, fuente.uid])

    def test_3_una_vez_false_explicito_no_tiene_limite(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente, una_vez_por_turno=False)
        g.aplicar(Action.habilidad(fuente.uid))
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertEqual(self.ejecuciones, [fuente.uid, fuente.uid])
        self.assertFalse(fuente.habilidades_usadas)

    def test_4_una_vez_true_explicito_conserva_su_limite(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente, una_vez_por_turno=True)
        g.aplicar(Action.habilidad(fuente.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))

    def test_5_limite_en_tu_turno_conserva_su_ventana_y_recibe_el_defecto(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente, limite="en_tu_turno")
        g.aplicar(Action.habilidad(fuente.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))
        # Fuera del turno del controlador sigue sin poder usarse.
        siguiente_turno_del_mismo_jugador(g)
        g.state.turno_de = 1
        self.assertFalse(g.puede_activar_habilidad(fuente, "fixture:dar75")[0])

    def test_6_cambiar_de_zona_es_copia_nueva_y_reinicia_el_uso(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente)
        g.aplicar(Action.habilidad(fuente.uid))
        self.assertFalse(g.puede_activar_habilidad(fuente, "fixture:dar75")[0])
        g.state.mover(fuente, Zone.LINEA_ATAQUE, razon="test", controlador=0)
        self.assertTrue(g.puede_activar_habilidad(fuente, "fixture:dar75")[0])

    def test_7_consultas_son_puras_con_y_sin_uso_previo(self):
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente)
        antes = foto(g)
        g.acciones_legales(0)
        g.puede_activar_habilidad(fuente, "fixture:dar75")
        self.assertEqual(foto(g), antes)
        g.aplicar(Action.habilidad(fuente.uid))
        antes = foto(g)
        g.acciones_legales(0)
        g.puede_activar_habilidad(fuente, "fixture:dar75")
        self.assertEqual(foto(g), antes)

    def test_8_una_vez_no_booleano_se_trata_como_limitado(self):
        # Conservador: solo el False estricto expresa «sin limite».
        g = nueva()
        fuente = fuente_en_juego(g)
        declarar(g, fuente, una_vez_por_turno=0)
        g.aplicar(Action.habilidad(fuente.uid))
        with self.assertRaises(GameError):
            g.aplicar(Action.habilidad(fuente.uid))


if __name__ == "__main__":
    unittest.main(verbosity=1)
