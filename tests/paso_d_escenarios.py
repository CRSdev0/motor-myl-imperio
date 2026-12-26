"""Escenarios deterministas para fijar la equivalencia de la Etapa 4 (F1).

No es una suite: lo importan `tests/test_paso_d.py` y el generador de
referencias. Solo usa API anterior a la Etapa 4 (Game, Action, helpers de
fixtures), de modo que el mismo archivo se puede ejecutar contra el commit
`c5b4d58` (antes de marcos y Paso D) y contra el código actual y comparar:

  * `huella(game)`: SHA-256 del log completo (tipo, jugador, datos ordenados),
    más el estado de ambos RNG, ganador y turno.
  * `huellas_partidas(n)`: partidas sembradas completas del auditor.
  * `huellas_escenarios()`: jugadas con fixtures de Talismanes y activadas
    (el catálogo real no tiene `resolucion_talisman`).
"""
from __future__ import annotations

import hashlib
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for ruta in (RAIZ, os.path.join(RAIZ, "tools")):
    if ruta not in sys.path:
        sys.path.insert(0, ruta)

from myl.engine import Action, ActionType, CardType, Zone  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


# Las referencias de este archivo se calcularon con el catalogo ANTERIOR a F4
# (c5b4d58 y el catalogo de entonces). Conectar cartas (F4) cambia las partidas
# reales, asi que la equivalencia se mide contra un catalogo congelado: solo
# `_comun.json` + `base.json` de datos/programas/ (sin lotes ni reimpresiones
# generadas). Es una copia temporal; el catalogo real no se toca.
import shutil  # noqa: E402
import tempfile  # noqa: E402
from contextlib import contextmanager  # noqa: E402

from myl.engine import catalogo as _catalogo  # noqa: E402


@contextmanager
def catalogo_previo_a_f4():
    with tempfile.TemporaryDirectory(prefix="catalogo_previo_f4_") as destino:
        for nombre in (_catalogo.ARCHIVO_COMUN, _catalogo.ARCHIVO_BASE):
            shutil.copy(os.path.join(_catalogo.DIR_PROGRAMAS, nombre), destino)
        with _catalogo._usar_catalogo_fixture(destino):
            yield


@contextmanager
def mulligan_previo_a_dar_2026():
    """Congela el arranque y el Botar múltiple de la referencia histórica.

    El mulligan y el Botar simultáneo modernos se comprueban en sus suites
    dirigidas. No normalizamos ni descartamos eventos de la huella.
    """
    from contextlib import ExitStack
    from unittest.mock import patch

    from myl.engine import Game

    # El propio commit de referencia ya usa el mulligan historico.
    if not hasattr(ActionType, "MULLIGAN_CAMBIAR_GRATIS"):
        yield
        return

    setup = Game._setup
    cambiar = Game._mul_cambiar

    def setup_previo(game):
        setup(game)
        game.pendientes_mul = [p.indice for p in game.state.jugadores]

    def opciones_previas(game, jugador):
        p = game.state.jugadores[jugador]
        opciones = [Action(ActionType.MULLIGAN_QUEDARSE)]
        if len(p.mano) > 1 and p.castillo:
            opciones.append(Action(ActionType.MULLIGAN_CAMBIAR))
        return opciones

    def cambiar_previo(game, jugador, *, gratis):
        p = game.state.jugadores[jugador]
        if not gratis and not p.mulligan_gratis_usado:
            gratis = game._oros_en_mano_mulligan(jugador) <= 1
        cambiar(game, jugador, gratis=gratis)
        game._mul_irse(jugador)

    def botar_previo(game, cantidades, *, jugador, fuente, destino,
                      no_reducible=False):
        # El snapshot anterior al Paso D también usa Botar por jugador
        # completo, no las rondas simultáneas del FAQ de octubre de 2026.
        # Reproducimos ese efecto aquí sin filtrar ni recalcular huellas.
        from myl.engine import CardInst
        from myl.engine.efectos import _avisar
        from myl.engine.zones import CRITERIO_CP091

        st = game.state
        todas = []
        for i, n in cantidades.items():
            previo = game._causante_efecto_activo
            game._causante_efecto_activo = jugador
            try:
                st.botar_castillo(i, n, destino=destino, es_dano=True,
                                  causante=jugador, no_reducible=no_reducible)
            finally:
                game._causante_efecto_activo = previo
            movidas = list(st.ultimas_botadas)
            todas.extend(movidas)
            if i != jugador and movidas:
                st.registrar_historial(
                    jugador, "dano_hecho",
                    inst=fuente if isinstance(fuente, CardInst) else None,
                    cantidad=len(movidas))
                if st.historial_leido("dano_hecho"):
                    _avisar(game, CRITERIO_CP091, jugador)
                game.disparar_dano_de_aliado(fuente)
            game.despachar_botadas(movidas, causante=jugador, fuente=fuente)
            if st.terminada:
                break
        return todas

    with ExitStack() as cambios:
        from myl.engine import resultado_duelo

        cambios.enter_context(patch.object(
            resultado_duelo, "botar_simultaneo", botar_previo))
        cambios.enter_context(patch.object(Game, "_setup", setup_previo))
        cambios.enter_context(patch.object(Game, "_acciones_mulligan", opciones_previas))
        cambios.enter_context(patch.object(Game, "_mul_cambiar", cambiar_previo))
        yield


def huella(game, *, filtrar=None, orden_libre=False) -> str:
    """``filtrar(i, e, eventos)`` -> True descarta el evento ``e`` (índice i).

    ``orden_libre``: el multiconjunto de eventos en vez de la secuencia (para
    comparar modos que solo reordenan eventos, p. ej. la ventana del Paso D de
    las disparadas, que suspende el disparador y deja continuar al llamador)."""
    h = hashlib.sha256()
    eventos = game.log.events
    firmas = []
    for i, e in enumerate(eventos):
        if filtrar is not None and filtrar(i, e, eventos):
            continue
        firmas.append(repr((
            e.tipo, e.jugador,
            sorted(e.datos.items(), key=lambda kv: kv[0]),
        )).encode("utf-8", "replace"))
    if orden_libre:
        firmas.sort()
    for firma in firmas:
        h.update(firma)
    st = game.state
    h.update(repr((
        game.rng.getstate(), st.rng.getstate(), st.ganador, st.turno,
        st.tp.name,
    )).encode("utf-8", "replace"))
    return h.hexdigest()[:24]


def huellas_partidas(n: int, jugar=None, filtrar=None,
                     orden_libre=False) -> list[str]:
    import auditar_partidas as A

    # La referencia del Paso D se calculo con el pool de mazos ANTERIOR a
    # F4 D.COSTE. Desde `4b7af04`, `construir_mazo` ya no excluye las 14
    # cartas con «Reduce su coste» (objetivo de la auditoria), lo que cambia
    # los mazos sembrados. Para que esta equivalencia siga midiendo el MOTOR
    # y no la composicion de mazos, se conserva el pool previo solo aqui.
    original = A.construir_mazo

    def _mazo_previo(db, *args, **kw):
        kw.pop("excluir_pendientes", None)
        return original(db, *args, excluir_pendientes=True, **kw)

    A.construir_mazo = _mazo_previo
    try:
        jugar = jugar or A.jugar_partida
        return [f"{s}:{huella(jugar(s), filtrar=filtrar, orden_libre=orden_libre)}"
                for s in range(n)]
    finally:
        A.construir_mazo = original


# ----------------------------------------------------------------------
# Escenarios con fixtures
# ----------------------------------------------------------------------
def _resolver_todo(game, limite=60):
    n = 0
    while game.elecciones and n < limite:
        game.aplicar(game.acciones_legales()[0])
        n += 1


def _importar():
    from tests import test_guerra_prioridad as G
    from tests import test_talismanes_objetivos as O
    from tests.test_buscar_jugar_talismanes import (
        DB, declarar_resolucion, definicion, nueva, oros, poner,
    )
    return G, O, DB, declarar_resolucion, definicion, nueva, oros, poner


def esc_vigilia_talisman():
    G, O, *_ = _importar()
    game = G.preparar(91001)
    t = G.talisman(game, 0)
    game.aplicar(Action.jugar(t.uid))
    return game


def esc_vigilia_aliado():
    G, O, DB, decl, definicion, nueva, oros, poner = _importar()
    game = G.preparar(91002)
    d = definicion(CardType.ALIADO)
    a = poner(game, d, 0, Zone.MANO)
    oros(game, 0, int(d.coste_oro or 0))
    game.aplicar(Action.jugar(a.uid))
    return game


def esc_vigilia_arma():
    G, O, DB, decl, definicion, nueva, oros, poner = _importar()
    game = G.preparar(91003)
    portador = poner(game, O.def_limpia(game, CardType.ALIADO), 0,
                     Zone.LINEA_DEFENSA)
    d = definicion(CardType.ARMA)
    arma = poner(game, d, 0, Zone.MANO)
    oros(game, 0, int(d.coste_oro or 0))
    game.aplicar(Action.jugar(arma.uid, objetivo=portador.uid))
    return game


def esc_guerra_jugar_y_pasar():
    G, *_ = _importar()
    game = G.guerra(91004)
    t = G.talisman(game, 1)
    game.aplicar(Action.jugar(t.uid))
    game.aplicar(Action.pasar())
    game.aplicar(Action.pasar())
    return game


def esc_activada_vigilia():
    G, *_ = _importar()
    game = G.preparar(91005)
    f = G.fuente_en_juego(game, 0)
    G.activada(game, f)
    game.aplicar(Action.habilidad(f.uid))
    return game


def esc_activada_guerra():
    G, *_ = _importar()
    game = G.guerra(91006)
    f = G.fuente_en_juego(game, 1)
    G.activada(game, f, momentos=["guerra"])
    game.aplicar(Action.habilidad(f.uid))
    game.aplicar(Action.pasar())
    return game


def esc_objetivos_expulsar():
    G, O, *_ = _importar()
    game = O.preparar(91007)
    for _ in range(3):
        O.aliado(game, 1, coste=1)
    O.expulsar(game, 0)
    t = next(a for a in game.acciones_legales()
             if a.tipo is ActionType.JUGAR_CARTA)
    game.aplicar(t)
    _resolver_todo(game)
    return game


def esc_objetivos_pecado():
    G, O, *_ = _importar()
    game = O.preparar(91008)
    for _ in range(3):
        O.aliado(game, 1)
    O.pecado(game, 0)
    t = next(a for a in game.acciones_legales()
             if a.tipo is ActionType.JUGAR_CARTA)
    game.aplicar(t)
    _resolver_todo(game)
    return game


def esc_activada_subir():
    G, *_ = _importar()
    from tests.test_coste_subir import en_zona, nueva as nueva_s, set_activada

    game = nueva_s(91009)
    fuente = en_zona(game, Zone.LINEA_DEFENSA)
    otro = en_zona(game, Zone.LINEA_ATAQUE)
    set_activada(game, fuente, {
        "tipo": "accion", "accion": "subir", "n": 1, "oro": 0,
    }, programa=[{"v": "robar", "params": {"n": 1}}])
    game.aplicar(Action.habilidad(fuente.uid, seleccion=[otro.uid]))
    _resolver_todo(game)
    return game


ESCENARIOS = {
    "vigilia_talisman": esc_vigilia_talisman,
    "vigilia_aliado": esc_vigilia_aliado,
    "vigilia_arma": esc_vigilia_arma,
    "guerra_jugar_y_pasar": esc_guerra_jugar_y_pasar,
    "activada_vigilia": esc_activada_vigilia,
    "activada_guerra": esc_activada_guerra,
    "objetivos_expulsar": esc_objetivos_expulsar,
    "objetivos_pecado": esc_objetivos_pecado,
    "activada_subir": esc_activada_subir,
}


def huellas_escenarios(filtrar=None, orden_libre=False) -> dict[str, str]:
    # `esc_activada_subir` construye su partida con `test_coste_subir.nueva`,
    # que usa `construir_mazo`. Se conserva aqui el pool previo a F4 D.COSTE
    # (excluyendo «Reduce su coste») para no republicar la referencia por un
    # cambio de mazos y seguir midiendo el MOTOR.
    from tests import test_coste_subir as _TCS

    original = _TCS.construir_mazo

    def _mazo_previo(db, *args, **kw):
        kw.pop("excluir_pendientes", None)
        return original(db, *args, excluir_pendientes=True, **kw)

    _TCS.construir_mazo = _mazo_previo
    try:
        return {nombre: huella(f(), filtrar=filtrar, orden_libre=orden_libre)
                for nombre, f in ESCENARIOS.items()}
    finally:
        _TCS.construir_mazo = original


def huellas_regresion(n: int, filtrar=None, orden_libre=False) -> list[str]:
    """Partidas del arnés de `test_regresion` (bot_primera/aleatorio con
    resolución de elecciones), con la huella del log y los RNG."""
    import random

    from myl.bot import bot_aleatorio, bot_primera
    from myl.bot.deckbuilder import construir_mazo
    from myl.engine import CardDb, Game

    db = CardDb.load()
    razas = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote",
             "eterno", "bestia", "dragon", "faerie"]
    sal = []
    for seed in range(n):
        decks = []
        for i in range(2):
            r = razas[(seed + i) % len(razas)]
            decks.append(construir_mazo(db, seed=seed * 7 + i, nombre=f"p{i}",
                                        raza=r, racial=r is not None,
                                        excluir_pendientes=True))
        g = Game(decks, db, seed=seed, nombres=("A", "B"),
                 partida_id=f"paso-d-ref-{seed}")
        rng = random.Random(seed)
        while g.pendientes_mul:
            acc = g.acciones_legales()
            g.aplicar(acc[-1] if (len(acc) > 1 and rng.random() < 0.5)
                      else acc[0])
        if seed % 3:
            bot = bot_primera
        else:
            rb = random.Random(5_000 + seed)

            def bot(_st, acciones, _rb=rb):
                return _rb.choice(acciones)
        pasos = 0
        while g.st.ganador is None and pasos < 3000:
            pasos += 1
            n_el = 0
            while g.elecciones and n_el < 50:
                g.aplicar(g.acciones_legales()[0])
                n_el += 1
            g.auto_avanzar()
            if g.st.ganador is not None:
                break
            g.aplicar(bot(g.st, g.acciones_legales()))
        sal.append(f"{seed}:{huella(g, filtrar=filtrar, orden_libre=orden_libre)}")
    return sal


if __name__ == "__main__":
    import json

    n_p = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    n_r = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    print(json.dumps({
        "partidas": huellas_partidas(n_p),
        "regresion": huellas_regresion(n_r),
        "escenarios": huellas_escenarios(),
    }, indent=1))
