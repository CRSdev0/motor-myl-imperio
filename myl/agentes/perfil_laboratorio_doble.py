"""Proyección adicional del laboratorio doble; no modifica reglas ni políticas."""
from myl.engine.actions import ActionType as A
from myl.engine.cards import CardType, Zone
from myl.engine.marcos import MarcoJugada, MarcoHabilidad
from .perfil_elecciones_laboratorio import habilidad_contexto_publico, objetivos_publicos_capturados
from .perfil_activaciones_laboratorio import ficha_activacion_publica
from .perfil_modos_laboratorio import modo_publico
from .perfil_sombra import impresion

_CIERRES = frozenset((
    A.MULLIGAN_QUEDARSE, A.MULLIGAN_CAMBIAR, A.MULLIGAN_CAMBIAR_GRATIS,
    A.CERRAR_VENTANA_ORO, A.CERRAR_VENTANA_FASE, A.CERRAR_VIGILIA,
    A.SALTAR_BATALLA, A.CERRAR_FASE_FINAL, A.PASAR_PRIORIDAD,
))


def contexto_respuesta_laboratorio(g, j, vista=None):
    if not g.elecciones or g.elecciones[0].tipo.value!="respuesta" or g.elecciones[0].jugador!=j:
        return None
    m=g._marco_por_id(g.elecciones[0].marco)
    if isinstance(m,MarcoHabilidad):
        return habilidad_contexto_publico(g,vista,m) if vista is not None else None
    if not isinstance(m,MarcoJugada):
        return None
    c=g._buscar_instancia(m.uid)
    if c is None or c.def_id<0 or c.identidad_copia!=m.identidad_copia:
        return None
    eventos=g.eventos_publicos()
    d=g.db.get(c.def_id)
    cabecera=next((i for i in range(len(eventos)-1,-1,-1)
                   if (e:=eventos[i]).get("tipo")=="jugada_declarada"
                   and e.get("carta")==m.uid and e.get("jugador")==m.controlador
                   and e.get("turno")==g.state.turno and e.get("nombre")==d.nombre),None)
    if cabecera is None:
        return None
    ed=g.db.ediciones.get(d.edicion_id) or {}
    ficha={"tipo":"jugada_publica","asiento":m.controlador,"nombre":d.nombre,
           "edicion":ed.get("slug"),"numero":d.numero}
    from .perfil_elecciones_laboratorio import modo_ataque_bandido_publico
    modo=modo_ataque_bandido_publico(g,m,c)
    if modo is not None:
        ficha["modo"]=modo
    if vista is not None and m.objetivos:
        evento=next((e for e in eventos[cabecera+1:] if e.get("tipo")=="objetivos_declarados"
                     and e.get("carta")==m.uid and e.get("jugador")==m.controlador
                     and e.get("clave") is None and e.get("turno")==g.state.turno),{})
        refs=objetivos_publicos_capturados(g,vista,m.objetivos,evento)
        if refs:
            ficha["objetivos_publicos"]=refs
    return ficha



_BELIAL = "activada:belial_desterrarlo_anular_talisman_1"


def ficha_belial_paso_d(g, j, a, vista):
    """Describe la respuesta legal auditada SIN jugarla ni revelar la mano."""
    if (a.tipo is not A.ACTIVAR_HABILIDAD or not g.elecciones
            or a.uid not in vista.por_uid or a.pares or a.uids
            or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None):
        return None
    p = g.elecciones[0]
    if p.tipo.value != "respuesta" or p.jugador != j:
        return None
    m = g._marco_por_id(p.marco)
    if not isinstance(m, MarcoJugada) or m.coste_pagado is None or m.anulada:
        return None
    c = g._buscar_instancia(a.uid)
    if (impresion(g, c) != ("ayd_vigilantes", "238")
            or c.owner != j or c.zona is not Zone.CEMENTERIO):
        return None
    objetivo = g._buscar_instancia(m.uid)
    if (objetivo is None or objetivo.identidad_copia != m.identidad_copia
            or m.identidad_copia is None or not objetivo.jugandose):
        return None
    decl = next((e for e in reversed(g.eventos_publicos())
                 if e.get("tipo") == "jugada_declarada"
                 and e.get("carta") == m.uid and e.get("jugador") == m.controlador
                 and e.get("turno") == g.state.turno), None)
    if decl is None or decl.get("tipo_carta") != CardType.TALISMAN.value:
        return None
    acts = g._activadas_de(c)
    indice = 0 if a.objetivo is None else a.objetivo
    if type(indice) is not int or not 0 <= indice < len(acts):
        return None
    act = acts[indice]
    if (act.get("clave") != _BELIAL
            or (act.get("respuesta") or {}).get("categoria") != "anular"):
        return None
    d = g.db.get(objetivo.def_id)
    imp = impresion(g, objetivo)
    if imp is None or d.nombre != decl.get("nombre"):
        return None
    return {
        "tipo": "activar_habilidad", "carta": vista.por_uid[c.uid],
        "modo": "anular_talisman_coste_1",
        "coste_base_oro": 1, "coste_accion": "desterrar_esta_carta",
        "objetivo_publico": {"asiento": m.controlador, "edicion": imp[0],
                             "numero": imp[1], "nombre": d.nombre,
                             "propio": m.controlador == j},
    }


_DRAGON_DORADO = frozenset({("onyria","3383"), ("libertadores","2246"), ("titanes","4058")})


def ficha_dragon_dorado_paso_d(g, j, a, vista):
    if (a.tipo is not A.JUGAR_CARTA or not g.elecciones or a.uid not in vista.por_uid
            or a.pares or a.uids or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None):
        return None
    p=g.elecciones[0]
    if p.tipo.value!="respuesta" or p.jugador!=j:
        return None
    c=g._buscar_instancia(a.uid)
    if c is None or c.owner!=j or c.zona is not Zone.MANO or impresion(g,c) not in _DRAGON_DORADO:
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoJugada) or m.anulada or m.controlador==j
            or a.objetivo not in (None,m.uid)):
        return None
    publico=contexto_respuesta_laboratorio(g,j,vista)
    if publico is None or publico.get("tipo")!="jugada_publica":
        return None
    return {"tipo":"jugar_carta","carta":vista.por_uid[c.uid],
            "modo":"anular_carta_luego_barajar","coste_base_oro":0,
            "objetivo_publico":dict(publico)}



_ANULAR_COMPETITIVO = {
    ("onyria","3026"): ("activada:conde_dracula_anula_talisman_o_totem",
                       frozenset((Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)),
                       "desterrar","conde_desterrar_anular",
                       "Anular el Talismán o Tótem de coste 2 o menos"),
    ("dracula","1205"): ("activada:karnstein_destruir_anular",
                        frozenset((Zone.LINEA_APOYO,)),
                        "destruir","karnstein_destruir_anular",
                        "Anular la carta jugada durante tu turno"),
}

def ficha_anular_competitivo(g,j,a,vista):
    if (a.tipo is not A.ACTIVAR_HABILIDAD or not g.elecciones
            or a.uid not in vista.por_uid or a.uids or a.pares
            or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None):
        return None
    c=g._buscar_instancia(a.uid)
    regla=_ANULAR_COMPETITIVO.get(impresion(g,c))
    if regla is None or c.jugador_de_juego!=j or c.zona not in regla[1]:
        return None
    p=g.elecciones[0]
    padre=g._marco_por_id(p.marco)
    if (p.jugador!=j or p.tipo.value!="respuesta" or not isinstance(padre,MarcoJugada)
            or padre.anulada or padre.coste_pagado is None):
        return None
    i=0 if a.objetivo is None else a.objetivo
    entrada=g._activadas_de(c)
    if type(i) is not int or not 0 <= i < len(entrada):
        return None
    clave,_,accion,modo,desc=regla
    e=entrada[i]
    if (e.get("clave")!=clave or (e.get("respuesta") or {}).get("categoria")!="anular"
            or e.get("coste")!={"tipo":"accion","accion":accion,"fuente":True}):
        return None
    publico=contexto_respuesta_laboratorio(g,j,vista)
    if publico is None:
        return None
    return {"tipo":"activar_habilidad","carta":vista.por_uid[c.uid],
            "modo":modo,"coste_accion":accion+"_esta_carta",
            "descripcion":desc,"objetivo_publico":publico}

def ficha_laboratorio(g, j, a, vista):
    """Describe solo acciones seguras de explicar mediante identidades visibles.

    No promete cubrir todo el menú del motor. En particular no publica
    consultas de Castillo, opciones de disparos internas ni índices de
    habilidades, y no muestra el número de opciones que no pudo proyectar.
    """
    refs = vista.por_uid
    if a.tipo is A.JUGAR_CARTA:
        ficha=ficha_dragon_dorado_paso_d(g,j,a,vista)
        if ficha is not None:
            return ficha
    if a.tipo is A.ELEGIR_OPCION:
        return modo_publico(g, j, a, vista)
    if a.tipo is A.ACTIVAR_HABILIDAD:
        return (ficha_belial_paso_d(g, j, a, vista)
                or ficha_anular_competitivo(g, j, a, vista)
                or ficha_activacion_publica(g, j, a, vista))
    if a.tipo is A.NO_RESPONDER:
        if g.elecciones and g.elecciones[0].tipo.value=="respuesta" and g.elecciones[0].jugador==j:
            return {"tipo":"no_responder"}
        return None
    # El enum histórico de cerrar Vigilia vale «omitir_batalla» en logs.
    # En la vista LAB, una acción que puede entrar a Batalla jamás se
    # presenta como omitirla. El token sigue ligado a la misma Action.
    if a.tipo is A.CERRAR_VIGILIA:
        return {"tipo":"cerrar_vigilia", "descripcion":
                "Cerrar Vigilia e iniciar Batalla si se puede atacar"}
    if a.tipo is A.SALTAR_BATALLA:
        return {"tipo":"saltar_batalla", "descripcion":
                "Ir a Fase Final sin iniciar Batalla"}
    if a.tipo in _CIERRES:
        return {"tipo": a.tipo.value}
    if a.tipo in (A.ELEGIR_CARTAS, A.DESCARTAR):
        if a.tipo is A.ELEGIR_CARTAS:
            if not g.elecciones:
                return None
            p = g.elecciones[0]
            if p.jugador != j or p.tipo.value != "cartas":
                return None
            if not all(u in refs for u in (*p.candidatos, *p.eleccion_uids)):
                return None
        if not all(u in refs for u in a.uids):
            return None
        return {"tipo": a.tipo.value, "cartas": [refs[u] for u in a.uids]}
    if a.tipo not in (A.JUGAR_CARTA, A.PONER_ORO) or a.uid not in refs:
        return None
    c = g._buscar_instancia(a.uid)
    if c is None or c.owner != j or c.zona is Zone.CASTILLO or a.via_castillo:
        return None
    if a.objetivo is not None and a.objetivo not in refs:
        return None
    if a.seleccion_oro_virtual is not None or a.pares or any(u not in refs for u in a.uids):
        return None
    f = {"tipo": a.tipo.value, "carta": refs[a.uid]}
    if a.tipo is A.JUGAR_CARTA:
        f["via"] = ("exhumar" if a.via_exhumar else "destierro" if a.via_destierro
                    else "sin_coste_impreso" if a.sin_coste else "pago_normal")
        if a.objetivo is not None:
            f["objetivo"] = refs[a.objetivo]
        if a.uids:
            f["pago_cartas"] = [refs[u] for u in a.uids]
    return f
