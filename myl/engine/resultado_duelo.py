"""Resolución atómica de Botar simultáneo a ambos jugadores (FAQ 26-10-2026)."""
from __future__ import annotations


def botar_simultaneo(
    game, cantidades, *, jugador, fuente, destino, no_reducible=False,
):
    """Mueve una carta por afectado antes de comprobar la derrota de la ronda.

    Las cantidades ya incorporan prevención, modificadores y sustituciones
    del efecto. Un corte/escudo deja de mover solo cartas de ese jugador.
    Las habilidades que interesan después de Botar se despachan una sola vez
    para todo el efecto; ningún disparo interrumpe un juego ya terminado.
    """
    from .cards import CardInst
    from .zones import CRITERIO_CP091

    st = game.state
    if st.terminada:
        return []
    pendientes = {}
    botadas_por = {}
    botadas = []
    for i, n in cantidades.items():
        if n > 0 and (no_reducible or not st._consumir_escudo_dano(
                i, n, "directo")):
            pendientes[i] = n
            botadas_por[i] = []
    causante_prev = getattr(game, "_causante_efecto_activo", None)
    game._causante_efecto_activo = jugador
    try:
        while pendientes and not st.terminada:
            perdedores = []
            for i in tuple(pendientes):
                resultado = {}
                st.botar_castillo(
                    i, 1, destino=destino, es_dano=True,
                    causante=jugador, no_reducible=no_reducible,
                    _ronda_simultanea=resultado)
                cartas = list(st.ultimas_botadas)
                botadas_por[i].extend(cartas)
                botadas.extend(cartas)
                pendientes[i] -= len(cartas)
                if not st.jugadores[i].castillo:
                    perdedores.append(i)
                if not cartas or resultado.get("corte") or pendientes[i] <= 0:
                    del pendientes[i]
            st.registrar_perdidas_simultaneas(
                perdedores, "castillo_vacio_al_botar")
    finally:
        game._causante_efecto_activo = causante_prev
    st.ultimas_botadas = list(botadas)
    if st.terminada:
        return botadas
    for i, movidas in botadas_por.items():
        if i != jugador and movidas:
            st.registrar_historial(
                jugador, "dano_hecho",
                inst=fuente if isinstance(fuente, CardInst) else None,
                cantidad=len(movidas))
            if st.historial_leido("dano_hecho"):
                from .efectos import _avisar
                _avisar(game, CRITERIO_CP091, jugador)
            game.disparar_dano_de_aliado(fuente)
    if not st.terminada:
        game.despachar_botadas(botadas, causante=jugador, fuente=fuente)
    return botadas
