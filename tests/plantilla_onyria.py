"""Utilidades de prueba para la edicion Onyria.

La edicion vive en una base separada ``myl_onyria.sqlite`` y en
``datos/programas_onyria/``. Los numeros globales son 3001..3385 (el
3310 no existe: la ficha 310 es la portada y no esta transcrita) para no
colisionar con Angeles y Demonios (001..302), Dracula (1001..1240) ni
Libertadores (2001..2257).

Los helpers son deliberadamente independientes de ``plantilla_cartas``,
``plantilla_dracula`` y ``plantilla_libertadores``: el catalogo y la base
son otros, y un fixture de otra edicion no debe tocar la partida de Onyria.
"""
from __future__ import annotations

import json
import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import (  # noqa: E402
    Action, CardDb, CardInst, CardType, Game, Zone,
)
from myl.engine import filtros as F  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

RUTA_DB_ONYRIA = os.path.join(RAIZ, "myl_onyria.sqlite")
DB_ONYRIA = CardDb.load(RUTA_DB_ONYRIA)
DIR_PROGRAMAS_ONYRIA = os.path.join(RAIZ, "datos", "programas_onyria")
F.construir_grupos(DB_ONYRIA)

with open(os.path.join(DIR_PROGRAMAS_ONYRIA, "onyria.json"),
          encoding="utf-8") as _fh:
    CATALOGO_ONYRIA = json.load(_fh)

#: numero de archivo (001..385, sin 310) -> numero global ("3001".."3385").
_POR_ARCHIVO = {
    int(e["numero_archivo"]): clave
    for clave, e in CATALOGO_ONYRIA["cartas"].items()
}

#: Campos de una entrada que implican comportamiento observable.
CAMPOS_COMPORTAMIENTO = (
    "programa", "activadas", "continuas", "restricciones",
    "resolucion_talisman", "coste_propio", "modificadores_coste", "limites",
)


def _clave_global(numero: int | str) -> str:
    """Acepta el numero global (3001) o el de archivo (1)."""
    n = int(str(numero).lstrip("0"))
    if n >= 3000:
        return str(n)
    return _POR_ARCHIVO[n]


def partida_onyria(seed: int = 1) -> Game:
    """Partida determinista con la edicion Onyria y su catalogo."""
    # Las cartas sintéticas de algunos casos pertenecen a esta partida, no
    # al catálogo común. CardDb.load reutiliza definiciones inmutables.
    db = CardDb.load(RUTA_DB_ONYRIA)
    g = Game(
        [construir_mazo(db, seed=seed, nombre="A"),
         construir_mazo(db, seed=seed + 1, nombre="B")],
        db,
        seed=seed * 23,
        nombres=("A", "B"),
        programas_dir=DIR_PROGRAMAS_ONYRIA,
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for z in Zone:
            p.zona(z).clear()
        p.ha_perdido = False
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        p.oro_virtual = 0
    g.elecciones.clear()
    g.state.log.clear()
    g.state.ganador = None
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    return g


def def_de_onyria(numero: int | str, db: CardDb = DB_ONYRIA):
    clave = _clave_global(numero)
    return next(d for d in db.all() if d.numero == clave)


def entrada_de_onyria(numero: int | str) -> dict:
    return CATALOGO_ONYRIA["cartas"][_clave_global(numero)]


def colocar_onyria(
    g: Game, jugador: int, numero: int | str, zona: Zone, *,
    controlador: int | None = None,
) -> CardInst:
    d = def_de_onyria(numero, g.db)
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    if zona.en_juego:
        g.registrar_habilidades_de(inst)
    return inst


def neutralizar_onyria(g: Game, d) -> None:
    """Deja ``d`` sin caja de texto EN ESTA PARTIDA (fixture inerte)."""
    entrada = g.habilidades.get(d.id)
    if entrada:
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
    g.continuas_declaradas.pop(d.id, None)
    g.restricciones_declaradas.pop(d.id, None)


def _entrada_vacia(d) -> bool:
    e = CATALOGO_ONYRIA["cartas"].get(str(d.numero)) or {}
    return not any(e.get(k) for k in CAMPOS_COMPORTAMIENTO)


def relleno_onyria(
    g: Game, jugador: int, zona: Zone, n: int, *,
    tipo: CardType = CardType.ALIADO, excluir=(),
) -> list[CardInst]:
    """``n`` cartas de relleno de la edicion, inertes en esta partida."""
    excluidas = {def_de_onyria(x).id for x in excluir}
    usadas = {
        c.def_id
        for p in g.state.jugadores for z in Zone for c in p.zona(z)
    }
    cands = [
        d for d in DB_ONYRIA.by_type(tipo)
        if d.id not in excluidas and d.id not in usadas
    ]
    if not cands:
        raise AssertionError(
            f"no hay {tipo.value} de Onyria para el relleno")
    cands.sort(key=lambda d: (not _entrada_vacia(d), d.numero))
    out: list[CardInst] = []
    for i in range(n):
        d = cands[i % len(cands)]
        neutralizar_onyria(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        out.append(inst)
    return out


def jugar_onyria(
    g: Game, inst: CardInst, objetivo: int | None = None,
) -> None:
    """Juega ``inst`` desde la Mano en Vigilia Libre pagando su coste."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    for _ in range(DB_ONYRIA.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(j)
    g.aplicar(Action.jugar(inst.uid, objetivo))


def poner_oro_onyria(g: Game, inst: CardInst) -> None:
    """Pone un Oro de la Mano en la Reserva por el camino real (dispara su ETB)."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    p = g.state.jugadores[j]
    p.oro_puesto_este_turno = False
    p.ha_hecho_accion_en_vigilia = False
    g.state.tp = TP.PONER_ORO
    g.primer_turno = False
    g._poner_oro(j, inst.uid)


def eventos_onyria(g: Game, tipo: str) -> list:
    return [e for e in g.state.log.events if e.tipo == tipo]


def uids(cartas) -> list[int]:
    return [c.uid for c in cartas]


def activaciones_onyria(
    g: Game, fuente: CardInst, jugador: int = 0,
) -> list:
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar_onyria(
    g: Game, fuente: CardInst, indice: int = 0, *objetivos,
    opcion=None, elegir=(),
) -> None:
    """Activa la opcion ``indice`` de la habilidad de ``fuente`` y resuelve."""
    acc = [a for a in activaciones_onyria(g, fuente, fuente.owner)
           if a.objetivo == indice or a.objetivo is None]
    if not acc:
        raise AssertionError((indice, activaciones_onyria(
            g, fuente, fuente.owner)))
    g.aplicar(acc[0])
    responder_onyria(g, opcion=opcion, elegir=objetivos or elegir)


def responder_onyria(
    g: Game, *, opcion=None, elegir=(), aceptar: bool = True,
    vaciar: bool = False, limite: int = 40,
) -> None:
    """Contesta las elecciones pendientes de una partida Onyria."""
    elegir = list(elegir or ())
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        tipo = e.tipo.value
        if tipo == "respuesta":
            g.aplicar(Action.no_responder())
        elif tipo == "opcion":
            clave = opcion if opcion in e.opciones else e.opciones[0]
            g.aplicar(Action.elegir_opcion(clave))
        elif tipo == "orden":
            pendientes = [c for c in e.candidatos
                          if c not in e.eleccion_uids]
            if pendientes:
                g.aplicar(Action.elegir_orden(pendientes[0]))
            else:
                return
        elif e.parametro in ("declaracion_disparadores",
                             "declaracion_salida"):
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos) if aceptar else ()))
        elif vaciar:
            g.aplicar(Action.elegir_cartas(()))
        else:
            pref = [u for u in e.eleccion_uids if u in e.candidatos][:e.maximo]
            for u in elegir:
                if (u in e.candidatos and u not in pref
                        and len(pref) < e.maximo):
                    pref.append(u)
            if len(pref) < e.minimo:
                pref += [
                    u for u in e.candidatos if u not in pref
                ][:e.minimo - len(pref)]
            if not pref and e.minimo == 0 and not elegir and e.candidatos:
                pref = [e.candidatos[0]]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


class PlantillaOnyria(unittest.TestCase):
    """Base: comprueba que la entrada del catalogo cuadra con la DB."""

    def assert_entrada(self, numero, *, completo_carta: bool) -> dict:
        d = def_de_onyria(numero)
        e = entrada_de_onyria(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        self.assertIn(
            d.id, partida_onyria().habilidades, "el motor no la cargo")
        return e
