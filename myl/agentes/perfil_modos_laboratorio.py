"""Modos declarados, públicos, aprobados impresión por impresión."""
import re

from myl.engine.actions import ActionType as A
from myl.engine.cards import Zone
from .perfil_sombra import impresion

_ALTAR=("ayd_vigilantes","173")
_TIPOS_ALTAR={
 "ganan":("ganar_fuerza","Todos los Aliados escogidos ganan 2 de Fuerza permanentemente"),
 "pierden":("perder_fuerza","Todos los Aliados escogidos pierden 2 de Fuerza permanentemente"),
}
def modo_publico(g,j,a,v):
    if a.tipo is not A.ELEGIR_OPCION or not g.elecciones:
        return None
    e=g.elecciones[0]
    ficha=_nombre_alicia_publico(g,j,a,v,e) or _modo_ahu_publico(g,j,a,v,e) or _cantidad_belial_publica(g,j,a,v,e) or _modo_neira_publico(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=modo_reparto_previo_eresh(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=_modo_misiles(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=_modo_adivina(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=_modo_abadia(g,j,a,v,e) or _modo_carcosa(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=_modo_dracu(g,j,a,v,e)
    if ficha is not None:
        return ficha
    ficha=_modo_daikaiju(g,j,a,v,e)
    if ficha is not None:
        return ficha
    if (e.jugador!=j or e.tipo.value!="opcion" or e.parametro!="modo" or
            e.clave!=f"habilidad_modo:{j}:etb:altar_juramento_gana_o_pierde" or
            a.eleccion not in _TIPOS_ALTAR or a.eleccion not in e.opciones):
        return None
    paso=e.paso_pendiente
    if not isinstance(paso,dict) or not isinstance(paso.get("params"),dict):
        return None
    uid=paso["params"].get("fuente_uid")
    if type(uid) is not int or uid not in v.por_uid:
        return None
    c=g._buscar_instancia(uid)
    if (impresion(g,c)!=_ALTAR or c.zona is not Zone.LINEA_APOYO
            or c.jugador_de_juego!=j):
        return None
    modo,desc=_TIPOS_ALTAR[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}


_DAIKAIJU_CLAVE="dc:daikaiju_renacido_barajar_o_buscar"
_TIPOS_DAIKAIJU={
    "barajar":("barajar_carta_coste_dos","Barajar una carta en juego de coste 2 o menos"),
    "buscar":("buscar_aliado_al_hacer_dano","Buscar un Aliado en tu Castillo y ponerlo en tu Mano"),
}

def _modo_daikaiju(g,j,a,v,e):
    if (e.jugador!=j or e.tipo.value!="opcion" or e.parametro!="modo"
            or e.clave!=f"habilidad_modo:{j}:{_DAIKAIJU_CLAVE}"
            or a.eleccion not in e.opciones or a.eleccion not in _TIPOS_DAIKAIJU
            or not set(e.opciones)<=_TIPOS_DAIKAIJU.keys()):
        return None
    paso=e.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    if type(uid) is not int or uid not in v.por_uid:
        return None
    c=g._buscar_instancia(uid)
    if (impresion(g,c)!=("titanes","4038") or c.zona is not Zone.LINEA_ATAQUE
            or c.jugador_de_juego!=j):
        return None
    modo,descripcion=_TIPOS_DAIKAIJU[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":descripcion,"carta":v.por_uid[uid]}

_DRACU = ("dracula", "1190")
_TIPOS_DRACU = {
    "oro": ("buscar_oro", "Buscar un Oro"),
    "aliado": ("buscar_otro_aliado", "Buscar un Aliado que no sea Dracu"),
}
_ORIGENES_DRACU = {
    "castillo_propio": ("buscar_en_castillo_propio", "Buscar en tu Castillo"),
    "cementerio_propio": ("buscar_en_cementerio_propio", "Buscar en tu Cementerio"),
}


def _modo_dracu(g,j,a,v,e):
    # No se infiere la fuente a partir de la mesa ni se examinan candidatas.
    if e.jugador!=j or e.tipo.value!="opcion" or a.eleccion not in e.opciones:
        return None
    paso=e.paso_pendiente
    if not isinstance(paso,dict):
        return None
    if e.clave=="dracu_tipo" and e.parametro=="elige":
        if paso.get("op")!="elegir_entre" or paso.get("clave")!="dracu_tipo":
            return None
        contexto=e.contexto_paso_pendiente
        if not isinstance(contexto,dict):
            return None
        c=contexto.get("fuente")
        tabla=_TIPOS_DRACU
    elif e.clave==f"buscar_origen:{j}" and e.parametro=="origen":
        params=paso.get("params")
        if (paso.get("v")!="buscar" or not isinstance(params,dict)
                or params.get("n")!=1 or params.get("destino")!="mano"
                or e.jugador_programa!=j):
            return None
        c=params.get("fuente")
        tabla=_ORIGENES_DRACU
    else:
        return None
    if a.eleccion not in tabla or not set(e.opciones)<=tabla.keys():
        return None
    uid=getattr(c,"uid",None)
    if (type(uid) is not int or uid not in v.por_uid
            or g._buscar_instancia(uid) is not c
            or c.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)
            or c.jugador_de_juego!=j or impresion(g,c)!=_DRACU):
        return None
    modo,desc=tabla[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}


_ADIVINA=("dracula","1070")
_ADIVINA_CLAVE="etb:adivina_dos_totems"
_ADIVINA_MODOS={
    "jugar":("adivina_jugar_un_totem","Mostrar hasta dos Totems de nombre distinto; jugar uno reduciendo 1 Oro, minimo 1"),
    "mano":("adivina_ambos_a_mano","Mostrar hasta dos Totems de nombre distinto; ponerlos en Mano"),
}

def _modo_adivina(g,j,a,v,e):
    if (e.jugador!=j or e.tipo.value!="opcion" or e.parametro!="modo"
            or e.clave!=f"habilidad_modo:{j}:{_ADIVINA_CLAVE}"
            or a.eleccion not in e.opciones or not set(e.opciones)<=_ADIVINA_MODOS.keys()):
        return None
    paso=e.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in v.por_uid else None
    if (impresion(g,c)!=_ADIVINA or c.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)
            or c.jugador_de_juego!=j):
        return None
    modo,desc=_ADIVINA_MODOS[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}


def _altar_publico(g,j,c):
    uid=getattr(c,"uid",None)
    return (type(uid) is int and g._buscar_instancia(uid) is c
            and c.zona is Zone.LINEA_APOYO and c.jugador_de_juego==j
            and impresion(g,c)==_ALTAR)


def familia_modo_auditado(g,o):
    """Clasificacion host: no agrega datos al paquete ni modifica ofertas."""
    if not g.elecciones:
        return False
    e=g.elecciones[0]
    j=g.quien_decide()
    if e.jugador!=j:
        return False
    opciones=o.get("opciones") or ()
    if not opciones:
        return False
    k=e.clave
    if k==f"habilidad_objetivo:{j}:etb:altar_juramento_gana_o_pierde:aliados":
        if (e.tipo.value!="cartas" or e.parametro!="objetivo" or e.privada
                or e.jugador_programa!=j
                or not all(f.get("tipo")=="elegir_cartas" for f in opciones)):
            return False
        return _altar_publico(g,j,e.contexto_paso_pendiente.get("fuente"))
    if e.tipo.value!="opcion":
        return False
    if k==f"habilidad_modo:{j}:etb:altar_juramento_gana_o_pierde" and e.parametro=="modo":
        tabla=_TIPOS_ALTAR
    elif k==f"buscar_origen:{j}" and e.parametro=="origen" and opciones[0].get("modo") in {v[0] for v in _MISILES_ORIGENES.values()}:
        tabla=_MISILES_ORIGENES
    elif k==f"habilidad_modo:{j}:{_ADIVINA_CLAVE}" and e.parametro=="modo":
        tabla=_ADIVINA_MODOS
    elif k==f"habilidad_modo:{j}:{_DAIKAIJU_CLAVE}" and e.parametro=="modo":
        tabla=_TIPOS_DAIKAIJU
    elif k==_CLAVE_ABADIA and e.parametro=="elige":
        tabla=_TIPOS_ABADIA
    elif k==_CARCOSA_CLAVE and e.parametro=="elige":
        tabla=_CARCOSA_MODOS
    elif k=="hasta" and e.parametro=="elige":
        tabla=_BELIAL_CANTIDAD
    elif k=="bandido_neira_modo" and e.parametro=="elige":
        tabla=_NEIRA_MODOS
    elif k=="dracu_tipo" and e.parametro=="elige":
        tabla=_TIPOS_DRACU
    elif k==f"buscar_origen:{j}" and e.parametro=="origen":
        tabla=_ORIGENES_DRACU
    else:
        return False
    # La proyeccion solo emite estas fichas tras validar fuente e impresion.
    etiquetas={par[0] for par in tabla.values()}
    return all(f.get("tipo")=="elegir_modo" and f.get("modo") in etiquetas
               for f in opciones)


_CLAVE_ABADIA="abadia_carfax_baraja_o_desterrar"
_TIPOS_ABADIA={
    "barajar":("barajar_carta_de_tu_mano","Barajar una carta de tu mano"),
    "desterrar":("desterrar_carta_de_tu_mano","Desterrar una carta de tu mano"),
}


def _modo_abadia(g,j,a,v,e):
    if (e.jugador!=j or e.tipo.value!="opcion" or e.parametro!="elige"
            or e.clave!=_CLAVE_ABADIA or a.eleccion not in e.opciones
            or a.eleccion not in _TIPOS_ABADIA
            or not set(e.opciones)<=_TIPOS_ABADIA.keys()):
        return None
    paso=e.paso_pendiente
    contexto=e.contexto_paso_pendiente
    if (not isinstance(paso,dict) or paso.get("op")!="elegir_entre"
            or paso.get("clave")!=_CLAVE_ABADIA or not isinstance(contexto,dict)):
        return None
    if contexto.get("clave_disparador")!="etb:abadia_carfax_roba_y_baraja":
        return None
    uid=contexto.get("fuente_uid")
    if type(uid) is not int or uid not in v.por_uid:
        return None
    c=g._buscar_instancia(uid)
    if (c is None or c.zona is not Zone.LINEA_APOYO or c.jugador_de_juego!=j
            or impresion(g,c)!=("dracula","1048")):
        return None
    modo,desc=_TIPOS_ABADIA[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,
            "carta":v.por_uid[uid]}

_ALICIA_NOMBRE_IMP=frozenset((("ayd_vigilantes","234"),("onyria","3333")))
_AHU_CLAVE="etb:ahu_tongariki_baraja_o_roba"
_AHU_MODOS={
    "barajar":("ahu_barajar_carta_coste_dos","Barajar una carta de coste 2 o menos"),
    "robar":("ahu_robar_dos","Robar dos cartas"),
}
_MESA_NOMBRES=frozenset(("Línea de Defensa","Línea de Ataque","Línea de Apoyo",
                        "Reserva de Oro","Oro Pagado"))


def _nombre_alicia_publico(g,j,a,v,e):
    # El juego ya generó el nombre a partir de su catálogo público. Este
    # menú guiado solo trae referencias de la mesa, nunca nombres de Mano
    # ni de Castillo, ni otras familias de nombrar (Mackenna, Orbe, etc.).
    paso=e.paso_pendiente
    if (e.tipo.value!="opcion" or e.jugador!=j or e.jugador_programa!=j
            or e.parametro!="nombre" or e.privada or not isinstance(paso,dict)
            or paso.get("v")!="nombrar" or a.eleccion not in e.opciones):
        return None
    p=paso.get("params") or {}
    uid=p.get("fuente_uid")
    if (type(uid) is not int or uid not in v.por_uid or e.clave!=f"nombrar:{uid}"
            or p.get("efecto")!="silencio" or p.get("duracion")!="permanente"
            or type(p.get("excluir_fuente")) is not bool or "de_mano" in p
            or any(p.get(k) for k in ("prohibe_jugar","prohibe_jugar_ambos",
                                      "prohibe_jugar_persistente","silencio_persistente",
                                      "permitir_destierro","prohibe_activar","coste_extra"))):
        return None
    c=g._buscar_instancia(uid)
    if (c is None or c.jugador_de_juego!=j or not c.zona.en_juego
            or impresion(g,c) not in _ALICIA_NOMBRE_IMP
            or p.get("excluir_fuente") is not (impresion(g,c)==("onyria","3333"))):
        return None
    decl=str(a.eleccion).strip()
    if not decl or len(decl)>96:return None
    nombres={fila.get("nombre") for lado in v.documento["jugadores"]
             for fila in lado.get("mesa_y_zonas",()) if fila.get("zona") in _MESA_NOMBRES}
    if not any(type(n) is str and n.casefold()==decl.casefold() for n in nombres):return None
    return {"tipo":"nombrar_carta_publica","carta":v.por_uid[uid],
            "nombre_declarado":decl,"modo":"alicia_silenciar_nombre",
            "descripcion":f"Nombra {decl}: pierde su habilidad mientras Alicia siga en juego"}


def _modo_ahu_publico(g,j,a,v,e):
    if (e.jugador!=j or e.tipo.value!="opcion" or e.privada or a.eleccion not in e.opciones
            or a.eleccion not in _AHU_MODOS or not set(e.opciones)<=_AHU_MODOS.keys()):
        return None
    paso=e.paso_pendiente
    if not isinstance(paso,dict):
        return None
    if (e.parametro=="modo" and e.clave==f"habilidad_modo:{j}:{_AHU_CLAVE}"):
        params=paso.get("params")
        uid=params.get("fuente_uid") if isinstance(params,dict) else None
    elif (e.parametro=="elige" and e.clave==_AHU_CLAVE
            and paso.get("op")=="elegir_entre" and paso.get("clave")==_AHU_CLAVE):
        ctx=e.contexto_paso_pendiente or {}
        uid=ctx.get("fuente_uid")
        if type(uid) is not int:
            uid=getattr(ctx.get("fuente"),"uid",None)
    else:
        return None
    if type(uid) is not int or uid not in v.por_uid:return None
    c=g._buscar_instancia(uid)
    if (c is None or c.zona is not Zone.LINEA_APOYO or c.jugador_de_juego!=j
            or impresion(g,c)!=("libertadores","2222")):
        return None
    modo,desc=_AHU_MODOS[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}

_BELIAL_CANTIDAD={
    "0":("belial_no_desterrar","No desterrar ninguna carta; robar una"),
    "1":("belial_desterrar_una","Elegir una carta de coste 2 o menos para desterrar; robar una"),
}

def _cantidad_belial_publica(g,j,a,v,e):
    if (e.jugador!=j or e.jugador_programa not in (None,j) or e.tipo.value!="opcion"
            or e.clave!="hasta" or e.parametro!="elige" or e.privada
            or tuple(e.opciones)!=("0","1") or a.eleccion not in _BELIAL_CANTIDAD):
        return None
    paso=e.paso_pendiente
    contexto=e.contexto_paso_pendiente
    if (not isinstance(paso,dict) or type(paso.get("n")) is not int or paso["n"]!=1
            or paso.get("op")!="hasta" or paso.get("v")!="desterrar"
            or not isinstance(paso.get("params"),dict)
            or paso["params"].get("a")!="ambos" or paso["params"].get("filtro")!="coste_2_o_menos"
            or not isinstance(contexto,dict)
            or contexto.get("clave_disparador")!="etb:belial_destierra_y_roba"):
        return None
    c=paso["params"].get("fuente",contexto.get("fuente"))
    uid=getattr(c,"uid",None)
    if (type(uid) is not int or uid not in v.por_uid or g._buscar_instancia(uid) is not c
            or c.jugador_de_juego!=j or c.zona is not Zone.LINEA_DEFENSA
            or impresion(g,c)!=("ayd_vigilantes","237")):
        return None
    modo,desc=_BELIAL_CANTIDAD[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}

_NEIRA_MODOS={
    "desterrar":("neira_desterrar_hasta_dos","Desterrar hasta dos cartas de un Cementerio"),
    "oro":("neira_oro_sin_habilidad","Poner un Oro de un Cementerio en tu Oro Pagado, sin habilidad"),
}

def _modo_neira_publico(g,j,a,v,e):
    if (e.jugador!=j or e.jugador_programa not in (None,j) or e.tipo.value!="opcion"
            or e.clave!="bandido_neira_modo" or e.parametro!="elige" or e.privada
            or a.eleccion not in e.opciones or not set(e.opciones)<=_NEIRA_MODOS.keys()):
        return None
    paso=e.paso_pendiente
    contexto=e.contexto_paso_pendiente
    if (not isinstance(paso,dict) or not isinstance(contexto,dict)
            or paso.get("op")!="elegir_entre" or paso.get("clave")!="bandido_neira_modo"):
        return None
    p=paso.get("params") or {}
    if contexto.get("clave_disparador")!="dano_combate:bandido_neira_cementerio":return None
    uid_fuente=contexto.get("fuente_uid")
    c=(g._buscar_instancia(uid_fuente) if type(uid_fuente) is int else None)
    uid=getattr(c,"uid",None)
    if (type(uid) is not int or uid not in v.por_uid or g._buscar_instancia(uid) is not c
            or c.jugador_de_juego!=j or c.zona is not Zone.LINEA_ATAQUE
            or impresion(g,c)!=("libertadores","2061")):
        return None
    modo,desc=_NEIRA_MODOS[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}

_MISILES_ORIGENES={
    "castillo_propio":("misiles_castillo_propio","Buscar en tu Castillo; el Oro encontrado va a tu Reserva"),
    "castillo_rival":("misiles_castillo_rival","Buscar en Castillo rival; el Oro encontrado va a tu Reserva (el LAB no presenta cartas reservadas rivales)"),
}

def _modo_misiles(g,j,a,v,e):
    if (e.jugador!=j or e.jugador_programa!=j or e.tipo.value!="opcion"
            or e.parametro!="origen" or e.clave!=f"buscar_origen:{j}"
            or e.candidatos or a.eleccion not in e.opciones
            or not set(e.opciones)<=_MISILES_ORIGENES.keys()):
        return None
    paso=e.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    if (not isinstance(params,dict) or paso.get("v")!="buscar" or params.get("n")!=1
            or params.get("destino")!="reserva" or params.get("destinatario")!="buscador_reserva"):
        return None
    c=params.get("fuente")
    uid=getattr(c,"uid",None)
    if (type(uid) is not int or uid not in v.por_uid or g._buscar_instancia(uid) is not c
            or impresion(g,c)!=("titanes","4082")
            or not any(x.get("tipo")=="jugada_declarada" and x.get("carta")==uid
                       and x.get("jugador")==j and x.get("turno")==g.state.turno
                       for x in g.eventos_publicos())):
        return None
    modo,desc=_MISILES_ORIGENES[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid]}

_CARCOSA_CLAVE="carcosa_destierro_o_talisman"
_CARCOSA_MODOS={
    "destierro":("carcosa_desterrar_no_oro","Desterrar una carta que no sea Oro. Robar una carta es independiente."),
    "desterrar_no_oro":("carcosa_desterrar_no_oro","Desterrar una carta que no sea Oro. Robar una carta es independiente."),
    "mano":("carcosa_mirar_mano","Mirar la Mano rival y Desterrar un Talismán de ahí. Robar una carta es independiente."),
}
_CARCOSA_EVENTOS={
    "etb:carcosa_destierra_y_roba": frozenset(("desterrar_no_oro","mano")),
    "comienzo_turno:carcosa_destierra_y_roba": frozenset(("destierro","mano")),
}

def _modo_carcosa(g,j,a,v,e):
    if (e.jugador!=j or e.tipo.value!="opcion" or e.parametro!="elige" or e.privada
            or e.jugador_programa not in (None,j) or e.clave!=_CARCOSA_CLAVE
            or e.minimo!=1 or e.maximo!=1 or a.eleccion not in e.opciones):
        return None
    paso=e.paso_pendiente
    if (not isinstance(paso,dict) or paso.get("op")!="elegir_entre"
            or paso.get("clave")!=_CARCOSA_CLAVE):
        return None
    ctx=e.contexto_paso_pendiente
    tabla=_CARCOSA_EVENTOS.get(ctx.get("clave_disparador"))
    if tabla is None or not set(e.opciones)<=tabla:
        return None
    uid=ctx.get("fuente_uid")
    if type(uid) is not int or uid not in v.por_uid:
        return None
    c=g._buscar_instancia(uid)
    if (impresion(g,c)!=("libertadores","2245") or c.zona is not Zone.LINEA_APOYO
            or c.jugador_de_juego!=j):
        return None
    # La condición del motor para mirar una Mano privada solo observa su
    # tamaño y prohibiciones, nunca si contiene un Talismán.
    modo,desc=_CARCOSA_MODOS[a.eleccion]
    return {"tipo":"elegir_modo","modo":modo,"descripcion":desc,"carta":v.por_uid[uid],
            "contexto":("comienzo_turno_oponente_tras_agrupar_antes_de_poner_oro"
                        if ctx.get("clave_disparador","").startswith("comienzo_turno:")
                        else "entrada_en_juego")}


def modo_reparto_previo_eresh(g,j,a,v,p):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.clave!=f"eresh_reparto_previo:{j}" or p.parametro!="eresh_reparto_previo"
            or p.tipo.value!="opcion" or a.eleccion not in p.opciones):
        return None
    ctx=p.contexto_paso_pendiente
    if type(ctx) is not dict or set(ctx)!={"eresh_fuente","eresh_identidad"}:
        return None
    c=g._buscar_instancia(ctx["eresh_fuente"])
    if (impresion(g,c)!=("titanes","4273") or c.identidad_copia!=ctx["eresh_identidad"]
            or not c.zona.en_juego or c.jugador_de_juego!=j or c.uid not in v.por_uid):
        return None
    m=re.fullmatch(r"eresh_barajar_([0-2])_desterrar_([0-2])",a.eleccion)
    if m is None or not 1<=int(m[1])+int(m[2])<=2:
        return None
    return {"tipo":"elegir_opcion","modo":"reparto_ereshkigal","fuente":v.por_uid[c.uid],
            "barajar":int(m[1]),"desterrar":int(m[2]),"etapa":"declaracion_antes_de_D"}
