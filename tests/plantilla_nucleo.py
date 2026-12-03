"""Helpers e invariantes para las pruebas de nucleo (plan 131/134/135).

Estas utilidades no sustituyen a ``plantilla_dracula``: la envuelven para
montar partidas minimas, comprobar invariantes comunes y calcular huellas
deterministas. Los tests de nucleo viven en ``test_nucleo_*.py``.
"""
from __future__ import annotations

import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    CardType, Zone, colocar_dracula, def_de_dracula, eventos_dracula,
    neutralizar_dracula, partida_dracula, responder_dracula,
)
from myl.engine import Action  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

P0, P1 = 0, 1


def partida_nucleo(seed: int, *, turno: int = 5, oro: int = 0):
    """Partida Dracula vacia, en Vigilia Libre de P0, con Oro de prueba."""
    g = partida_dracula(seed)
    for j in (P0, P1):
        for z in Zone:
            g.state.jugadores[j].zona(z).clear()
    g.elecciones.clear()
    g.state.log.clear()
    g.state.ganador = None
    g.state.turno = turno
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    return g


def poner(g, jugador: int, numero, zona: Zone):
    """Carta de fixture inerte (sin comportamiento) en ``zona``."""
    neutralizar_dracula(g, def_de_dracula(numero))
    return colocar_dracula(g, jugador, numero, zona)


def viva(g, jugador: int, numero, zona: Zone, *, controlador=None):
    """Carta con su comportamiento real de catalogo."""
    return colocar_dracula(g, jugador, numero, zona,
                           controlador=controlador)


def oro(g, jugador: int, n: int) -> None:
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def eventos(g, tipo: str) -> list:
    return eventos_dracula(g, tipo)


def todas(g) -> list:
    return [c for p in g.state.jugadores for z in Zone for c in p.zona(z)]


def resolver(g, *, elegir=(), opcion=None, aceptar=True, limite=60) -> None:
    responder_dracula(
        g, elegir=elegir, opcion=opcion, aceptar=aceptar, limite=limite)


def _flags_log(g, tipo: str) -> dict[int, int]:
    salida: dict[int, int] = {}
    for e in g.state.log.events:
        if e.tipo != tipo:
            continue
        uid = e.datos.get("carta")
        if type(uid) is int:
            salida[uid] = salida.get(uid, 0) + 1
    return salida


def assert_invariantes(tc, g) -> None:
    """Invariantes comunes del plan de nucleo.

    Se llama SIEMPRE tras resolver por completo una accion (sin elecciones ni
    marcos abiertos). Falla con un mensaje que identifica la invariante.
    """
    tc.assertEqual(g.en_curso, [], "INV-1: quedan marcos abiertos")
    tc.assertEqual(g.elecciones, [], "INV-5: quedan elecciones pendientes")
    vistas: dict[int, tuple] = {}
    for p in g.state.jugadores:
        for z in Zone:
            for c in p.zona(z):
                previa = vistas.get(c.uid)
                tc.assertIsNone(
                    previa,
                    f"INV-4: UID {c.uid} en dos zonas {previa} y {z.value}")
                vistas[c.uid] = (p.indice, z)
                tc.assertFalse(
                    c.jugandose,
                    f"INV-2: la carta {c.uid} sigue jugandose")
    anuladas = _flags_log(g, "jugada_anulada")
    sin_efecto = _flags_log(g, "jugada_sin_efecto")
    for uid, n in anuladas.items():
        tc.assertEqual(n, 1, f"INV-7: {uid} anulada {n} veces")
        tc.assertNotIn(
            uid, sin_efecto,
            f"INV-7: {uid} figura anulada y sin efecto a la vez")


def hash_log(g) -> str:
    """Huella canonica del log (tipo, jugador y datos ordenados)."""
    h = hashlib.sha256()
    for e in g.state.log.events:
        datos = sorted((str(k), repr(v)) for k, v in e.datos.items())
        h.update(repr((e.tipo, e.jugador, datos)).encode("utf-8", "replace"))
    return h.hexdigest()


def huella_estado(g) -> tuple:
    """Resumen canonico del estado para comparar dos ejecuciones."""
    zonas = []
    for p in g.state.jugadores:
        for z in Zone:
            zona = sorted((c.uid, c.def_id, c.controller)
                          for c in p.zona(z))
            zonas.append((p.indice, z.value, tuple(zona)))
    return (
        g.state.ganador, g.state.turno, g.state.turno_de,
        tuple(zonas), hash_log(g),
    )
