"""Peaje de Fisión Nuclear (FAQ Imperio, 25-02-2026).

La protección del jugador no depende de este pago. Para afectar sus cartas,
el controlador del efecto puede desterrar UNA carta de su mano por efecto,
no una por objetivo. Las consultas no eligen ni cobran nada.
"""
from __future__ import annotations

from contextvars import ContextVar

from .cards import Zone, puede_interactuar
from .costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion
from .elecciones import EleccionPendiente, TipoEleccion


# Solo se habilita en rutas que efectivamente pueden suspenderse y cobrar.
# Los verbos sin ese punto conservan la protección sin autorizar pago implícito.
consulta_pagable: ContextVar[bool] = ContextVar("fision_consulta_pagable", default=False)


def activar(game, jugador, fuente):
    st = game.state
    # Vigencia hasta que el árbitro empiece el turno real del beneficiario.
    # Un turno extra puede adelantar o aplazar ese límite.
    cartas = frozenset(
        (c.uid, c.orden_entrada)
        for z in Zone if z.en_juego
        for c in st.jugadores[jugador].zona(z) if puede_interactuar(c)
    )
    st.protecciones_fision.append((jugador, None, cartas))
    st.log.add("fision_peaje_vigente", jugador, vence_inicio_turno_de=jugador,
               cartas=sorted(u for u, _ in cartas),
               fuente=getattr(fuente, "uid", None))
    return {"hecho": True, "vence_inicio_turno_de": jugador}


def _clave(game, objetivo, fuente, actor=None):
    st = game.state
    protegido = objetivo.controller
    if (not st.protecciones_fision or fuente is None
            or protegido not in (0, 1) or not objetivo.zona.en_juego):
        return None
    if actor is None:
        actor = game._controlador_del_efecto(fuente, "")
    if actor not in (0, 1) or actor == protegido:
        return None
    copia = (objetivo.uid, objetivo.orden_entrada)
    if not any(j == protegido and (hasta is None or st.turno < hasta) and copia in cartas
               for j, hasta, cartas in st.protecciones_fision):
        return None
    # Una utilización A–E es una sola resolución aunque contenga varias
    # instrucciones, elecciones o anidaciones del intérprete. Sin marco
    # usamos la identidad real de resolución, preservada por EleccionPendiente.
    marco = game.en_curso[-1] if game.en_curso else None
    ctx = st.log.contexto_resolucion_criterios_actual
    if marco is not None and marco.en_e and getattr(marco, "fuente", getattr(marco, "uid", None)) == fuente.uid:
        resolucion = ("marco", marco.id)
    else:
        resolucion = ("programa", ctx.referencia) if ctx else None
    return (st.turno, actor, protegido, fuente.uid, resolucion)


def _coste(uid):
    return Coste(accion="desterrar", zona=Zone.MANO, n=1, seleccion=(uid,),
                 texto="Fisión Nuclear: afectar cartas en juego")


def _pagables(game, actor):
    return tuple(c.uid for c in game.state.jugadores[actor].mano
                 if puede_interactuar(c)
                 and puede_pagar_accion(game, actor, _coste(c.uid))[0])


def bloqueada(game, objetivo, fuente, *, actor=None):
    clave = _clave(game, objetivo, fuente, actor)
    if clave is None:
        return False
    decision = game.state.decisiones_fision.get(clave)
    if decision is not None:
        return not decision
    return not (consulta_pagable.get() and _pagables(game, clave[1]))


def pausada(game, objetivos, fuente, reanudar, *, actor=None, afecta_cartas=True):
    """Suspende un lote ya validado justo antes de que afecte las cartas."""
    st = game.state
    for objetivo in objetivos:
        clave = _clave(game, objetivo, fuente, actor)
        if clave is None or clave in st.decisiones_fision:
            continue
        # Una llamada programática sin marco ni resolución no puede
        # compartir un pago (ni siquiera con otra llamada de la misma fuente).
        if clave[-1] is None:
            continue
        pagador = clave[1]
        candidatas = _pagables(game, pagador)
        if not candidatas:
            continue
        pend = EleccionPendiente(
            clave=f"fision_peaje:{fuente.uid}", jugador=pagador,
            tipo=TipoEleccion.CARTAS, candidatos=candidatas,
            prompt="Destierra una carta de tu mano para afectar las cartas "
                   "protegidas por Fisión Nuclear, o elige no pagar",
            minimo=0, maximo=1, n=1, parametro="seleccion",
            privada=True, jugador_programa=pagador, afecta_cartas=afecta_cartas,
        )

        def resolver(g):
            precio = tuple(pend.eleccion_uids)
            pagado = False
            if precio:
                try:
                    resultado = pagar_accion(g, pagador, _coste(precio[0]))
                except CosteNoPagable:
                    pass
                else:
                    pagado = resultado.cartas == list(precio)
            st.decisiones_fision[clave] = pagado
            st.log.add("fision_peaje_resuelto", pagador,
                       fuente=fuente.uid, pagado=pagado)
            if st.ganador is not None:
                return []
            return reanudar(g)

        pend.al_resolver = resolver
        game.elecciones.append(pend)
        return pend
    return None
