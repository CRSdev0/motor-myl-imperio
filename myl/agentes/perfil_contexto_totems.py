"""Contexto de elecciones LAB: datos publicos o del propio elector, no reglas."""
from myl.engine.cards import Zone as Z
from myl.engine.marcos import MarcoHabilidad, MarcoJugada

from .perfil_elecciones_laboratorio import _PUBLICAS, habilidad_contexto_publico
from .perfil_sombra import impresion

_AKARI = frozenset(("etb:akari_musashi_desterrar_rival",
                     "ataque:akari_musashi_desterrar_rival"))
_KINGSTEAD = "etb:kingstead_convierte_sin_habilidad"
_TAMALES = "fase_final:tamales_baraja_tres_cementerios"
_DANEL = "etb:danel_cada_jugador_descarta"
_LANZA = "salida:lanza_argenta_baraja_con_otras_dos"
_MODOS_TEMPILCAHUE = {"buscar": "buscar", "barajar": "barajar"}


def _instancia(g, x):
    if type(x) is int:
        return g._buscar_instancia(x)
    u = getattr(x, "uid", None)
    return x if type(u) is int and g._buscar_instancia(u) is x else None


def _fuente_objetivo(g, v, p, etiqueta, imp):
    ctx = p.contexto_paso_pendiente
    paso = p.paso_pendiente if isinstance(p.paso_pendiente, dict) else {}
    params = paso.get("params") or {}
    fuente = (_instancia(g, ctx.get("fuente")) or _instancia(g, ctx.get("fuente_uid"))
              or _instancia(g, params.get("fuente_uid")))
    if (fuente is not None and p.jugador_programa == p.jugador
            and p.parametro == "objetivo" and not p.privada
            and fuente.uid in v.por_uid and fuente.zona in _PUBLICAS
            and fuente.jugador_de_juego == p.jugador and impresion(g, fuente) == imp
            and p.clave.startswith(f"habilidad_objetivo:{p.jugador}:{etiqueta}:")):
        return v.por_uid[fuente.uid]
    return None


def _marco_habilidad(g):
    # No atribuir la eleccion a un marco contenedor si una jugada u otra
    # habilidad mas interior se encuentra abierta.
    m = g.en_curso[-1] if g.en_curso else None
    return m if isinstance(m, MarcoHabilidad) and m.en_e else None


def contexto_selector_totems(g, j, v, d):
    """Enriquece descriptores ya autorizados. No agrega acciones ni referencias."""
    if not g.elecciones or not d.menu:
        return
    p = g.elecciones[0]
    ctx = d.extra.get("eleccion")
    if (not isinstance(ctx, dict) or p.jugador != j or p.tipo.value != "cartas"
            or p.candidatos_etiquetas or any(u not in v.por_uid for u in p.candidatos)):
        return
    if p.clave.startswith(f"barajar:{j}:cementerio:") and not p.privada:
        # Un envio con el conjunto actual confirma; al llegar al limite,
        # el motor confirma en el ultimo agregado. No reinterpretar el ID.
        marcadas = set(ctx.get("seleccionadas", ()))
        for ficha in d.menu:
            if ficha.get("tipo") != "elegir_cartas":
                continue
            blancos = set(ficha.get("cartas", ()))
            if blancos == marcadas:
                ficha["paso_seleccion"] = "confirmar" if marcadas else "elegir_cero"
            elif marcadas < blancos and len(blancos - marcadas) == 1:
                ficha["paso_seleccion"] = ("agregar_y_confirmar" if len(blancos) >= p.n
                                            else "marcar")
                ficha["agregar"] = next(iter(blancos - marcadas))
        ctx["operacion"] = "barajar_en_castillo_del_dueno"
        zona = {"elegir": "un_solo_cementerio", "cualquiera": "ambos_cementerios",
                "propio": "propio", "rival": "rival"}.get(p.clave.rsplit(":", 1)[-1])
        if zona is not None:
            ctx["cementerios"] = zona
        ctx["descripcion"] = ("Marca cartas; puedes confirmar la seleccion actual. "
                              "Al alcanzar el maximo se confirma automaticamente.")
    for h in _AKARI:
        r = _fuente_objetivo(g, v, p, h, ("titanes", "4043"))
        if r is not None:
            ctx.update(fuente=r, operacion="desterrar_carta_oponente_que_no_sea_oro",
                       descripcion="Akari Musashi: declara una carta oponente que no sea Oro.")
            return
    r = _fuente_objetivo(g, v, p, _KINGSTEAD, ("dracula", "1084"))
    if r is not None:
        ctx.update(fuente=r, operacion="convertir_mismo_tipo_sin_habilidad",
                   descripcion="Cementerio de Kingstead: elige una carta para convertirla "
                               "en una del mismo tipo, sin habilidad, hasta tu proximo turno.")
        return

    m = _marco_habilidad(g)
    if m is None:
        return
    if m.clave == _DANEL and p.clave == f"descartar:{j}":
        fuente = habilidad_contexto_publico(g, v, m)
        if (fuente is not None and impresion(g, g._buscar_instancia(m.fuente))
                == ("ayd_vigilantes", "70")):
            ctx.update(fuente=fuente["fuente"], operacion="cada_jugador_descarta_una",
                       descripcion="Danel: cada jugador descarta una carta de su propia Mano.")
    elif m.clave == _TAMALES and p.clave == f"barajar:{j}:cementerio:cualquiera":
        fuente = habilidad_contexto_publico(g, v, m)
        if fuente is not None and impresion(g, g._buscar_instancia(m.fuente)) == ("dracula", "1229"):
            ctx.update(fuente=fuente["fuente"], nombre_fuente=fuente["nombre"])
    elif m.clave == _LANZA and p.clave == f"barajar:{j}:cementerio:elegir":
        # La Lanza ya pudo haberse barajado. No dar una referencia actual al
        # Castillo ni consultar su orden: acreditar la fuente en el registro publico.
        if any(e.get("tipo") == "salida_dispara" and not e.get("suprimida") and e.get("carta") == m.fuente
               and e.get("jugador") == m.controlador and e.get("turno") == g.state.turno
               and (e.get("habilidad") == _LANZA or _LANZA in e.get("habilidades", ()))
               for e in reversed(g.eventos_publicos())):
            ctx.update(nombre_fuente="Lanza Argenta")


def modo_tempilcahue_publico(g, j):
    """Modo YA declarado en el Paso A de este marco; nunca predice el efecto."""
    p = g.elecciones[0] if g.elecciones else None
    if p is None or p.tipo.value != "respuesta" or p.jugador != j:
        return None
    m = g._marco_por_id(p.marco)
    if not isinstance(m, MarcoJugada) or m.coste_pagado is None:
        return None
    c = g._buscar_instancia(m.uid)
    if (c is None or c.identidad_copia != m.identidad_copia
            or impresion(g, c) != ("libertadores", "2011")):
        return None
    modo = None
    for e in reversed(g.eventos_publicos()):
        if (e.get("carta") != m.uid or e.get("jugador") != m.controlador
                or e.get("turno") != g.state.turno):
            continue
        if e.get("tipo") == "talisman_modo_elegido":
            modo = _MODOS_TEMPILCAHUE.get(e.get("modo"))
        elif e.get("tipo") == "jugada_declarada":
            return modo
    return None
