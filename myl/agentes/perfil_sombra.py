"""Superficie conservadora de Paso D para laboratorio: formas publicables auditadas.

La variante restringida evita convertir todo el menú, o la ausencia de sus
opciones, en una consulta remota sobre una zona privada. Extender esta tabla
requiere ejecutar las pruebas de no interferencia para el nuevo cruce.
"""
from myl.engine.actions import ActionType as A
from myl.engine.marcos import MarcoJugada
from myl.engine.cards import Zone

# Exactas por impresión; el motor conserva la totalidad de su catálogo. Esta
# lista es del canal de agente, no un filtro a las acciones de Game.
_RESPUESTA_PUBLICABLE = {("titanes", "4052"), ("titanes", "4053")}
_MARCO_PUBLICABLE = {("titanes", "4046"), ("titanes", "4052"), ("titanes", "4053")}


def impresion(g, c):
    if c is None or c.def_id < 0:
        return None
    d = g.db.get(c.def_id)
    ed = g.db.ediciones.get(d.edicion_id) or {}
    return ed.get("slug"), str(d.numero).strip().lstrip("0")


def marco_publicable(g, asiento):
    """Solo una jugada públicamente declarada y pagada de los cruces de v1."""
    if len(g.elecciones) == 0 or g.elecciones[0].tipo.value != "respuesta":
        return None
    p = g.elecciones[0]
    if p.jugador != asiento:
        return None
    m = g._marco_por_id(p.marco)
    if not isinstance(m, MarcoJugada) or m.coste_pagado is None:
        return None
    fuente = g._buscar_instancia(m.uid)
    imp = impresion(g, fuente)
    if imp not in _MARCO_PUBLICABLE or fuente.identidad_copia != m.identidad_copia:
        return None
    # El objeto puede seguir en Mano a lo largo del Paso D, pero su declaración
    # está a la vista de la mesa. Nunca buscar el nombre a partir de una Mano ajena
    # si no consta que esa copia es precisamente el objeto declarado.
    if not any(e.get("carta") == m.uid and e.get("jugador") == m.controlador
               and e.get("tipo") == "jugada_declarada"
               for e in g.eventos_publicos()):
        return None
    return {"tipo": "jugada_publica", "asiento": m.controlador,
            "nombre": g.db.get(fuente.def_id).nombre,
            "edicion": imp[0], "numero": imp[1]}


def respuesta_publicable(g, asiento, a, vista):
    if a.tipo is A.NO_RESPONDER:
        return True
    if (a.tipo is not A.JUGAR_CARTA or a.via_castillo or a.via_exhumar
            or a.via_destierro or a.objetivo is not None or a.pares
            or a.seleccion_oro_virtual is not None):
        return False
    c = g._buscar_instancia(a.uid)
    if (impresion(g, c) not in _RESPUESTA_PUBLICABLE or c.zona is not Zone.MANO
            or c.owner != asiento or c.uid not in vista.por_uid):
        return False
    for u in a.uids:
        x = g._buscar_instancia(u)
        if x is None or u not in vista.por_uid or x.zona is not Zone.MANO or x.owner != asiento:
            return False
    return True
