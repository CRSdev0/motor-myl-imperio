"""Política táctica local del piloto, no reglas del motor."""
from __future__ import annotations

from myl.engine.actions import ActionType
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from myl.engine.cards import Zone


def autocancelacion_dominada(game, accion, *, heuristica_lanza=True) -> bool:
    """Evita autosacrificios dominados en cruces auditados.

    Solo usa el marco/continuación que el mismo actor declaró y el tamaño
    público de su Castillo (no lee qué cartas están ocultas). Ante una rama
    desconocida u otro efecto, conserva ambas elecciones en la política.
    """
    if accion.tipo is not ActionType.ACTIVAR_HABILIDAD or not game.elecciones:
        return False
    ventana = game.elecciones[0]
    if ventana.tipo.value != "respuesta":
        return False
    marco = game._marco_por_id(ventana.marco)
    quien = ventana.jugador
    if isinstance(marco, MarcoJugada):
        return _karnstein_preferir_propio_solomonari(game,accion,marco,quien)
    if heuristica_lanza and _lanza_conservar_danel_propio(game, accion, marco, quien):
        return True
    if accion.objetivo != 0:
        return False
    if (not isinstance(marco, MarcoHabilidad)
            or marco.controlador != quien
            or marco.fuente != accion.uid
            or marco.clave != "etb:rafael_baraja_o_roba"):
        return False
    # El programa del marco aún puede contener ambas ramas. La continuación
    # del Paso D conoce la que ha declarado el actor.
    pasos = [p for p in ventana.programa_restante
             if not p.get("_inyectado_paso_d")]
    if len(pasos) != 1 or pasos[0].get("v") != "robar":
        return False
    n = (pasos[0].get("params") or {}).get("n")
    if type(n) is not int or n <= 0:
        return False
    # Cuando robar agotaría el Castillo, autocancelar puede salvar la partida.
    # Tampoco comparamos un robo cuya resolución tenga una prohibición activa.
    return (len(game.state.jugadores[quien].castillo) > n
            and game.prohibicion_robar_por_efecto(quien) is None)


def _karnstein_preferir_propio_solomonari(g,a,m,j):
    """Filtro del piloto; la anulación sigue siendo una Action legal."""
    if (m.controlador!=j or g.state.turno_de!=j or m.anulada or m.sin_efecto
            or m.suprimir_etb or m.controlador_entrada not in (None,j)):
        return False
    fuente=g._buscar_instancia(a.uid)
    carta=g._buscar_instancia(m.uid)
    if (fuente is None or carta is None or fuente.zona is not Zone.LINEA_APOYO
            or fuente.jugador_de_juego!=j or carta.identidad_copia!=m.identidad_copia):
        return False
    def impresion(c,numero):
        d=g.db.get(c.def_id)
        return (str(d.numero).lstrip("0")==numero
                and (g.db.ediciones.get(d.edicion_id) or {}).get("slug")=="dracula")
    if not impresion(fuente,"1205") or not impresion(carta,"1042"):
        return False
    i=0 if a.objetivo is None else a.objetivo
    actos=g._activadas_de(fuente)
    return (type(i) is int and 0<=i<len(actos)
            and actos[i].get("clave")=="activada:karnstein_destruir_anular")


def _lanza_conservar_danel_propio(g,a,m,j):
    """Conservar el Arma y el beneficio propio; no retirar la accion legal."""
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada"
            or m.controlador!=j or g.state.turno_de!=j or m.cancelada
            or m.clave!="activada:danel_aliado_con_arma_furia_imbloqueable"):
        return False
    danel=g._buscar_instancia(m.fuente)
    arma=g._buscar_instancia(a.uid)
    if (danel is None or arma is None or danel.jugador_de_juego!=j
            or arma.jugador_de_juego!=j or arma.zona is not Zone.LINEA_APOYO):
        return False
    def es(c,numero):
        d=g.db.get(c.def_id)
        return (str(d.numero).lstrip("0")==numero
                and (g.db.ediciones.get(d.edicion_id) or {}).get("slug")=="ayd_vigilantes")
    if not es(danel,"70") or not es(arma,"235") or len(m.objetivos)!=1:
        return False
    captura=m.objetivos[0]
    portador=g._buscar_instancia(captura.get("uid"))
    if (portador is None or portador.jugador_de_juego!=j
            or portador.identidad_copia!=captura.get("identidad_copia")
            or arma.uid not in portador.armas):
        return False
    actos=g._activadas_de(arma)
    i=0 if a.objetivo is None else a.objetivo
    if type(i) is not int or not 0<=i<len(actos):
        return False
    op=actos[i]
    return (op.get("clave")=="activada:lanza_argenta_destruirla"
            and op.get("opcion")=="cancelar")


def elegir_accion_piloto(game, acciones, rng, *, heuristica_lanza=True):
    """Conserva la política histórica salvo las autocancelaciones dominadas."""
    ataques = [a for a in acciones
               if a.tipo is ActionType.DECLARAR_ATAQUE and a.uids]
    if ataques:
        return ataques[0]
    if game.pendientes_mul:
        return acciones[0]
    if any(a.tipo is ActionType.NO_RESPONDER for a in acciones):
        preferidas = [a for a in acciones
                      if not autocancelacion_dominada(game, a, heuristica_lanza=heuristica_lanza)]
        return rng.choice(preferidas)
    return rng.choice(acciones)
