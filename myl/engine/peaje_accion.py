"""Recargo por acción cobrado al resolver (#286 Angelus).

«Anular o Desterrar tus Armas y Tótem cuesta un Oro adicional». Si el objetivo
se declara en el Paso A, ``Game.recargo_por_accion`` ya lo suma al pagar. Aquí
se cobra lo que esa previsión no puede ver: cartas elegidas o alcanzadas al
resolver una jugada o una activada. Las disparadas quedan fuera, igual que en
AMB-078: no tienen un Paso B donde pagar.
"""
from __future__ import annotations

from .costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion
from .elecciones import EleccionPendiente, TipoEleccion

PAGAR, NO_PAGAR = "Pagar", "No pagar"


def _pendiente(game, verbo, objetivos, razon):
    """``(marco, pagador, recargo, alcanzadas)`` sin decidir, o ``None``."""
    marco = game.en_curso[-1] if game.en_curso else None
    if (marco is None or not marco.en_e or str(razon or "").startswith("coste_")
            or getattr(marco, "tipo", None) == "disparada"):
        return None
    pagador = marco.controlador
    fuente = game._buscar_instancia(
        getattr(marco, "fuente", getattr(marco, "uid", None)))
    if fuente is not None and game.exime_costes_adicionales(pagador, fuente):
        return None
    alcanzadas = [
        c for c in objetivos if c.zona.en_juego
        and game.recargo_accion_sobre(pagador, verbo, (c,))]
    if not alcanzadas:
        return None
    return (marco, pagador,
            game.recargo_accion_sobre(pagador, verbo, alcanzadas), alcanzadas)


def filtrar(game, verbo, objetivos, razon, reanudar):
    """Devuelve ``(objetivos permitidos, elección pendiente)``.

    El recargo se paga UNA vez por jugada o activación. Si no se paga, las
    cartas gravadas se quedan donde están y el resto del efecto sigue.
    """
    caso = _pendiente(game, verbo, objetivos, razon)
    if caso is None:
        return list(objetivos), None
    marco, pagador, recargo, alcanzadas = caso
    clave = (marco.id, verbo)
    decisiones = game.state.decisiones_recargo_accion
    libres = [c for c in objetivos if c not in alcanzadas]
    if clave in decisiones:
        return (list(objetivos) if decisiones[clave] else libres), None
    coste = Coste(oro=recargo, texto=f"recargo por {verbo}")
    if not puede_pagar_accion(game, pagador, coste)[0]:
        return libres, None
    pend = EleccionPendiente(
        clave=f"recargo_accion:{verbo}", jugador=pagador,
        tipo=TipoEleccion.OPCION, opciones=(PAGAR, NO_PAGAR),
        prompt=(f"paga {recargo} Oro adicional para {verbo} esas cartas, "
                "o déjalas donde están"),
        minimo=1, maximo=1, n=1, parametro="opcion",
        jugador_programa=pagador,
    )

    def resolver(g):
        pagado = (tuple(pend.eleccion_uids) or (NO_PAGAR,))[0] in (0, PAGAR)
        if pagado:
            try:
                pagar_accion(g, pagador, coste)
            except CosteNoPagable:
                pagado = False
        g.state.decisiones_recargo_accion[clave] = pagado
        g.state.log.add("recargo_accion_resuelto", pagador, verbo=verbo,
                        oro=recargo, pagado=pagado)
        return reanudar(g)

    pend.al_resolver = resolver
    game.elecciones.append(pend)
    return libres, pend
