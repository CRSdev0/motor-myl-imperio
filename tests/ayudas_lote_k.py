"""Ayudas compartidas de los tests del lote K (F4).

Cartas: #019/#038 El Gran Descenso, #042 Septimo Sello, #101 Juicio de
Metatron y #135 Despertar de Behemot. No es una suite: no contiene ningun
``test_``.

Todas las partidas se montan sobre el catalogo REAL (``plantilla_cartas``) y
resuelven las cartas por la ruta comun de juego (Paso A, pago, ventana de
respuesta y Paso E). Los fixtures de relleno se neutralizan en la partida
(``neutralizar``): su definicion impresa no se toca.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    DB,
    TP,
    Action,
    CardType,
    Zone,
    colocar,
    neutralizar,
    partida,
    relleno,
)

P0, P1 = 0, 1


def montar(seed: int, *, castillos=(6, 6), turno_de: int = P0):
    """Partida determinista en la Vigilia Libre de ``turno_de``.

    ``partida`` deja las zonas vacias; aqui se rellena el Castillo de ambos
    jugadores para que Robar/Botar no decidan la partida por Castillo vacio
    (regla 2.1) y se fija un turno avanzado (el primero no roba).
    """
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = turno_de
    g.state.inactivo = 1 - turno_de
    g.state.tp = TP.VIGILIA_LIBRE
    for jugador, n in zip((P0, P1), castillos):
        if n:
            relleno(g, jugador, Zone.CASTILLO, n)
    return g


def fixture(g, tipo, *, coste=None, excluir=()):
    """Definicion de ``tipo`` (y coste) neutralizada EN ESTA PARTIDA.

    Elige siempre la de menor ``id`` para que dos ejecuciones de la misma
    semilla usen la misma carta; la neutraliza para que su ETB, sus continuas
    o sus activadas no alteren la escena del test.
    """
    excluidas = {x if isinstance(x, int) else x.id for x in excluir}
    d = min((x for x in DB.by_type(tipo)
             if x.id not in excluidas and x.texto_flags == 0
             and (coste is None or (x.coste_oro or 0) == coste)),
            key=lambda x: x.id)
    neutralizar(g, d)
    return d


def poner(g, jugador: int, tipo, zona: Zone, *, coste=None, excluir=()):
    """Copia de un fixture neutralizado de ``tipo``/``coste`` en ``zona``."""
    d = fixture(g, tipo, coste=coste, excluir=excluir)
    return colocar(g, jugador, d.numero, zona)


def aliado(g, jugador: int, coste: int, zona: Zone = Zone.LINEA_DEFENSA):
    """Aliado de fixture de coste impreso ``coste``."""
    return poner(g, jugador, CardType.ALIADO, zona, coste=coste)


def oro(g, jugador: int, zona: Zone = Zone.RESERVA_ORO):
    """Oro de fixture (con texto o no segun el pool; se neutraliza)."""
    return poner(g, jugador, CardType.ORO, zona)


def jugar(g, carta, *, via_exhumar=False, respuestas=()):
    """Juega ``carta`` pagando con Oro VIRTUAL y contesta el Paso A.

    ``respuestas`` es la lista ORDENADA de decisiones del Paso A: una tupla de
    UIDs para una eleccion de cartas, o el texto de la opcion para una eleccion
    de modo. Se exige que cada respuesta encuentre una eleccion abierta (si
    sobra, el test esta mal escrito); despues solo se cierran las ventanas de
    respuesta (``no_responder``), nunca decisiones del Paso A.
    """
    j = carta.owner
    g.state.turno_de = g.state.activo = j
    g.state.inactivo = 1 - j
    g.state.tp = TP.VIGILIA_LIBRE
    coste = DB.get(carta.def_id).coste_oro or 0
    g.state.generar_oro_virtual(j, coste)
    g.aplicar(Action.jugar(carta.uid, via_exhumar=via_exhumar))
    for respuesta in respuestas:
        assert g.elecciones, f"no habia eleccion para {respuesta!r}"
        if isinstance(respuesta, str):
            g.aplicar(Action.elegir_opcion(respuesta))
        else:
            g.aplicar(Action.elegir_cartas(list(respuesta)))
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(Action.no_responder())
    return g


def activar(g, carta, *, respuestas=()):
    """Activa la habilidad de ``carta`` (accion legal) y contesta el Paso A."""
    accion = next(a for a in g.acciones_legales(carta.jugador_de_juego)
                  if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == carta.uid)
    g.aplicar(accion)
    for respuesta in respuestas:
        if isinstance(respuesta, str):
            g.aplicar(Action.elegir_opcion(respuesta))
        else:
            g.aplicar(Action.elegir_cartas(list(respuesta)))
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(Action.no_responder())
    return accion


def historial_jugada(g, jugador: int, inst, tipo_carta: str, coste=None):
    """Anota una jugada de este turno en el historial (D.HIST).

    Se usa para situar «por cada otro Sello que hayas jugado este turno» sin
    jugar de verdad seis Talismanes: el historial es el mismo punto que lee la
    cantidad dinamica.
    """
    g.state.registrar_historial(
        jugador, "jugada", inst=inst, tipo_carta=tipo_carta,
        coste=(DB.get(inst.def_id).coste_oro if coste is None else coste))
    return inst


def tiene(carta, flag: int) -> bool:
    """La copia tiene la palabra clave ``flag`` ahora mismo."""
    from myl.engine.cards import keywords_efectivas

    return bool(keywords_efectivas(carta) & flag)
