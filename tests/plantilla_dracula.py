"""Utilidades de prueba para la edicion Dracula.

La edicion vive en una base separada ``myl_dracula.sqlite`` y en
``datos/programas_dracula/``. Los numeros globales son 1001..1240 para no
colisionar con Angeles y Demonios (001..302).

Los helpers de esta plantilla son deliberadamente independientes de
``plantilla_cartas``: el catalogo y la base son otros, y un fixture de AyD que
neutralice una definicion no debe tocar la partida de Dracula.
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

DB_DRACULA = CardDb.load(os.path.join(RAIZ, "myl_dracula.sqlite"))
DIR_PROGRAMAS_DRACULA = os.path.join(RAIZ, "datos", "programas_dracula")
F.construir_grupos(DB_DRACULA)

with open(os.path.join(DIR_PROGRAMAS_DRACULA, "dracula.json"),
          encoding="utf-8") as _fh:
    CATALOGO_DRACULA = json.load(_fh)

#: Campos de una entrada que implican comportamiento observable. Una carta sin
#: ninguno de ellos es un fixture inerte sin necesidad de neutralizarla.
CAMPOS_COMPORTAMIENTO = (
    "programa", "activadas", "continuas", "restricciones",
    "resolucion_talisman", "coste_propio", "modificadores_coste", "limites",
)


def partida_dracula(seed: int = 1) -> Game:
    """Partida determinista con la edicion Dracula y su catalogo."""
    # Las cartas sintéticas de algunos casos pertenecen a esta partida, no
    # al catálogo común. CardDb.load reutiliza definiciones inmutables.
    db = CardDb.load(os.path.join(RAIZ, "myl_dracula.sqlite"))
    g = Game(
        [construir_mazo(db, seed=seed, nombre="A"),
         construir_mazo(db, seed=seed + 1, nombre="B")],
        db,
        seed=seed * 19,
        nombres=("A", "B"),
        programas_dir=DIR_PROGRAMAS_DRACULA,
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
    # El robo ordinario del primer turno no aplica a una partida de prueba ya
    # montada: los efectos «Roba N» no dependen de este contador, pero algunos
    # tests lo consultan para describir el turno.
    g.primer_turno = False
    return g


def def_de_dracula(numero: int | str, db: CardDb = DB_DRACULA):
    n = str(numero).lstrip("0")
    return next(d for d in db.all()
                if d.numero.lstrip("0") == n)


def entrada_de_dracula(numero: int | str) -> dict:
    n = str(numero).lstrip("0")
    return next(e for k, e in CATALOGO_DRACULA["cartas"].items()
                if k.lstrip("0") == n)


def colocar_dracula(
    g: Game, jugador: int, numero: int | str, zona: Zone, *,
    controlador: int | None = None,
) -> CardInst:
    d = def_de_dracula(numero, g.db)
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def neutralizar_dracula(g: Game, d) -> None:
    """Deja ``d`` sin caja de texto EN ESTA PARTIDA (fixture inerte).

    No toca la definicion impresa ni el catalogo: pisa ``game.habilidades`` y
    retira las declaraciones prerregistradas, igual que el fixture de AyD.
    """
    entrada = g.habilidades.get(d.id)
    if entrada:
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
    g.continuas_declaradas.pop(d.id, None)
    g.restricciones_declaradas.pop(d.id, None)


def _entrada_vacia(d) -> bool:
    e = CATALOGO_DRACULA["cartas"].get(str(d.numero)) or {}
    return not any(e.get(k) for k in CAMPOS_COMPORTAMIENTO)


def relleno_dracula(
    g: Game, jugador: int, zona: Zone, n: int, *,
    tipo: CardType = CardType.ALIADO, excluir=(),
) -> list[CardInst]:
    """``n`` cartas de relleno de la edicion, inertes en esta partida.

    Prefiere definiciones sin comportamiento declarado; si el lote las agota,
    neutraliza la entrada en ``game.habilidades`` (nunca el catalogo). Nunca
    reutiliza una definicion ya presente en la mesa o en otra zona de ningun
    jugador.
    """
    excluidas = {def_de_dracula(x).id for x in excluir}
    usadas = {
        c.def_id
        for p in g.state.jugadores for z in Zone for c in p.zona(z)
    }
    cands = [
        d for d in DB_DRACULA.by_type(tipo)
        if d.id not in excluidas and d.id not in usadas
    ]
    if not cands:
        raise AssertionError(f"no hay {tipo.value} de Dracula para el relleno")
    cands.sort(key=lambda d: (not _entrada_vacia(d), d.numero))
    out: list[CardInst] = []
    for i in range(n):
        d = cands[i % len(cands)]
        neutralizar_dracula(g, d)
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        out.append(inst)
    return out


def jugar_dracula(g: Game, inst: CardInst, objetivo: int | None = None) -> None:
    """Juega ``inst`` desde la Mano en Vigilia Libre pagando su coste.

    Usa Oro de prueba (def_id -1) por el camino real de pago, de modo que los
    recargos y la validacion previa se ejercitan igual que en una partida.
    """
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False
    for _ in range(DB_DRACULA.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(j)
    g.aplicar(Action.jugar(inst.uid, objetivo))


def poner_oro_dracula(g: Game, inst: CardInst) -> None:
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


def eventos_dracula(g: Game, tipo: str) -> list:
    return [e for e in g.state.log.events if e.tipo == tipo]


def uids(cartas) -> list[int]:
    return [c.uid for c in cartas]


def activaciones_dracula(g: Game, fuente: CardInst, jugador: int = 0) -> list:
    return [a for a in g.acciones_legales(jugador)
            if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == fuente.uid]


def activar_dracula(
    g: Game, fuente: CardInst, indice: int = 0, *objetivos,
    opcion=None, elegir=(),
) -> None:
    """Activa la opcion ``indice`` de la habilidad de ``fuente`` y resuelve."""
    acc = [a for a in activaciones_dracula(g, fuente, fuente.owner)
           if a.objetivo == indice or a.objetivo is None]
    if not acc:
        raise AssertionError((indice, activaciones_dracula(
            g, fuente, fuente.owner)))
    g.aplicar(acc[0])
    responder_dracula(g, opcion=opcion, elegir=objetivos or elegir)


def responder_dracula(
    g: Game, *, opcion=None, elegir=(), aceptar: bool = True,
    vaciar: bool = False, limite: int = 40,
) -> None:
    """Contesta las elecciones pendientes de una partida Dracula.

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


class PlantillaDracula(unittest.TestCase):
    """Base: comprueba que la entrada del catalogo cuadra con la DB."""

    def assert_entrada(self, numero, *, completo_carta: bool) -> dict:
        d = def_de_dracula(numero)
        e = entrada_de_dracula(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        self.assertIn(
            d.id, partida_dracula().habilidades, "el motor no la cargo")
        return e
