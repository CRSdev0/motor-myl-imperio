"""Utilidades de prueba para la edicion Libertadores.

La edicion vive en una base separada ``myl_libertadores.sqlite`` y en
``datos/programas_libertadores/``. Los numeros globales son 2001..2257 (el
2186 no existe: la ficha 186 no esta transcrita) para no colisionar con
Angeles y Demonios (001..302) ni con Dracula (1001..1240).

Los helpers son deliberadamente independientes de ``plantilla_cartas`` y de
``plantilla_dracula``: el catalogo y la base son otros, y un fixture de otra
edicion no debe tocar la partida de Libertadores.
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

RUTA_DB_LIBERTADORES = os.path.join(RAIZ, "myl_libertadores.sqlite")
DB_LIBERTADORES = CardDb.load(RUTA_DB_LIBERTADORES)
DIR_PROGRAMAS_LIBERTADORES = os.path.join(
    RAIZ, "datos", "programas_libertadores")
F.construir_grupos(DB_LIBERTADORES)

with open(os.path.join(DIR_PROGRAMAS_LIBERTADORES, "libertadores.json"),
          encoding="utf-8") as _fh:
    CATALOGO_LIBERTADORES = json.load(_fh)

#: numero de archivo (001..257) -> numero global ("2001".."2257").
_POR_ARCHIVO = {
    int(e["numero_archivo"]): clave
    for clave, e in CATALOGO_LIBERTADORES["cartas"].items()
}

#: Campos de una entrada que implican comportamiento observable. Una carta sin
#: ninguno de ellos es un fixture inerte sin necesidad de neutralizarla.
CAMPOS_COMPORTAMIENTO = (
    "programa", "activadas", "continuas", "restricciones",
    "resolucion_talisman", "coste_propio", "modificadores_coste", "limites",
)


def _clave_global(numero: int | str) -> str:
    """Acepta el numero global (2001) o el de archivo (1)."""
    n = int(str(numero).lstrip("0"))
    if n >= 2000:
        return str(n)
    return _POR_ARCHIVO[n]


def partida_libertadores(seed: int = 1) -> Game:
    """Partida determinista con la edicion Libertadores y su catalogo."""
    # Las cartas sintéticas de algunos casos pertenecen a esta partida, no
    # al catálogo común. CardDb.load reutiliza definiciones inmutables.
    db = CardDb.load(RUTA_DB_LIBERTADORES)
    g = Game(
        [construir_mazo(db, seed=seed, nombre="A"),
         construir_mazo(db, seed=seed + 1, nombre="B")],
        db,
        seed=seed * 19,
        nombres=("A", "B"),
        programas_dir=DIR_PROGRAMAS_LIBERTADORES,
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


def def_de_libertadores(numero: int | str, db: CardDb = DB_LIBERTADORES):
    clave = _clave_global(numero)
    return next(d for d in db.all() if d.numero == clave)


def entrada_de_libertadores(numero: int | str) -> dict:
    return CATALOGO_LIBERTADORES["cartas"][_clave_global(numero)]


def colocar_libertadores(
    g: Game, jugador: int, numero: int | str, zona: Zone, *,
    controlador: int | None = None,
) -> CardInst:
    d = def_de_libertadores(numero, g.db)
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    if zona.en_juego:
        # Los fixtures que colocan una carta EN JUEGO deben registrar sus
        # disparadores (ETB, salida, jugada...); si no, el motor no los ve.
        g.registrar_habilidades_de(inst)
    return inst


def neutralizar_libertadores(g: Game, d) -> None:
    """Deja ``d`` sin caja de texto EN ESTA PARTIDA (fixture inerte)."""
    entrada = g.habilidades.get(d.id)
    if entrada:
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
    g.continuas_declaradas.pop(d.id, None)
    g.restricciones_declaradas.pop(d.id, None)


def _entrada_vacia(d) -> bool:
    e = CATALOGO_LIBERTADORES["cartas"].get(str(d.numero)) or {}
    return not any(e.get(k) for k in CAMPOS_COMPORTAMIENTO)


def relleno_libertadores(
    g: Game, jugador: int, zona: Zone, n: int, *,
    tipo: CardType = CardType.ALIADO, excluir=(),
) -> list[CardInst]:
    """``n`` cartas de relleno de la edicion, inertes en esta partida.

    Prefiere definiciones sin comportamiento declarado; si el lote las agota,
    neutraliza la entrada en ``game.habilidades`` (nunca el catalogo). Nunca
    reutiliza una definicion ya presente en la mesa o en otra zona de ningun
    jugador.
    """
    excluidas = {def_de_libertadores(x).id for x in excluir}
    usadas = {
        c.def_id
        for p in g.state.jugadores for z in Zone for c in p.zona(z)
    }
    cands = [
        d for d in DB_LIBERTADORES.by_type(tipo)
        if d.id not in excluidas and d.id not in usadas
    ]
    if not cands:
        raise AssertionError(
            f"no hay {tipo.value} de Libertadores para el relleno")
    cands.sort(key=lambda d: (not _entrada_vacia(d), d.numero))
    out: list[CardInst] = []
    for i in range(n):
        d = cands[i % len(cands)]
        neutralizar_libertadores(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        out.append(inst)
    return out


def jugar_libertadores(
    g: Game, inst: CardInst, objetivo: int | None = None) -> None:
    """Juega ``inst`` desde la Mano en Vigilia Libre pagando su coste."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    for _ in range(DB_LIBERTADORES.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(j)
    g.aplicar(Action.jugar(inst.uid, objetivo))


def poner_oro_libertadores(g: Game, inst: CardInst) -> None:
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


def eventos_libertadores(g: Game, tipo: str) -> list:
    return [e for e in g.state.log.events if e.tipo == tipo]


def uids(cartas) -> list[int]:
    return [c.uid for c in cartas]


def activaciones_libertadores(
    g: Game, fuente: CardInst, jugador: int = 0) -> list:
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar_libertadores(
    g: Game, fuente: CardInst, indice: int = 0, *objetivos,
    opcion=None, elegir=(),
) -> None:
    """Activa la opcion ``indice`` de la habilidad de ``fuente`` y resuelve."""
    acc = [a for a in activaciones_libertadores(g, fuente, fuente.owner)
           if a.objetivo == indice or a.objetivo is None]
    if not acc:
        raise AssertionError((indice, activaciones_libertadores(
            g, fuente, fuente.owner)))
    g.aplicar(acc[0])
    responder_libertadores(g, opcion=opcion, elegir=objetivos or elegir)


def responder_libertadores(
    g: Game, *, opcion=None, elegir=(), aceptar: bool = True,
    vaciar: bool = False, limite: int = 40,
) -> None:
    """Contesta las elecciones pendientes de una partida Libertadores.

    ``opcion``: id de opcion/modo a preferir (si no esta, la primera).
    ``elegir``: UID preferidos en elecciones de cartas; se completa hasta el
    minimo con las primeras candidatas.
    ``aceptar``: en la declaracion de disparadores, acepta todos (False los
    declina).
    ``vaciar``: en elecciones de cartas elige la lista vacia (fallo voluntario).
    Las ventanas de respuesta se cierran sin responder.
    """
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
            # Protocolo acumulativo: la eleccion conserva lo ya elegido y una
            # accion que lo "olvide" se rechaza. Se parte de lo acumulado.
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
                # Comodidad: una eleccion opcional de la que no se ha pedido
                # nada concreto toma la primera candidata. Los tests de fallo
                # voluntario pasan ``vaciar=True``.
                pref = [e.candidatos[0]]
            g.aplicar(Action.elegir_cartas(tuple(pref)))
    raise AssertionError("eleccion sin terminar")


class PlantillaLibertadores(unittest.TestCase):
    """Base: comprueba que la entrada del catalogo cuadra con la DB."""

    def assert_entrada(self, numero, *, completo_carta: bool) -> dict:
        d = def_de_libertadores(numero)
        e = entrada_de_libertadores(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        self.assertIn(
            d.id, partida_libertadores().habilidades, "el motor no la cargo")
        return e
