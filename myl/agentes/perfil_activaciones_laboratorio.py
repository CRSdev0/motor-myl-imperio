"""Presenta activaciones expuestas y auditadas; nunca decide legalidad."""
from myl.engine.actions import ActionType as A
from myl.engine.cards import CardType, Zone
from myl.engine.marcos import MarcoHabilidad
from .perfil_sombra import impresion

_ARPON = "activada:arpon_sagrado_convertir_en_arma"
_CHINIVILU = "activada:chinivilu_paga_o_destruye_oro_roba_dos"
_AZI = "activada:azi_descartar_convertir_en_oro"
_SERPIENTE = "activada:serpiente_verde_oro_aliados_3"
_EXARCA = "act:exarca_azrael_buscar_y_botar"
_FUENTES = {
    ("titanes", "4014"): (_EXARCA, frozenset((Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))),
    ("titanes", "4024"): (_EXARCA, frozenset((Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))),
    ("onyria", "3087"): (_SERPIENTE, frozenset((Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))),
    ("ayd_vigilantes", "152"): (_AZI, frozenset((Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))),
    ("libertadores", "2210"): (_ARPON, frozenset((Zone.RESERVA_ORO, Zone.ORO_PAGADO))),
    ("libertadores", "2095"): (_CHINIVILU, frozenset((Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE))),
}
_OROS_PUBLICOS = frozenset((Zone.RESERVA_ORO, Zone.ORO_PAGADO))


def ficha_martillo_sacro(g,j,a,v,c=None):
    """Solo las dos ramas autorizadas del Martillo real, no un indice libre."""
    if (a.tipo is not A.ACTIVAR_HABILIDAD or a.pares or a.uids
            or a.sin_coste or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None or g.elecciones
            or g.state.turno_de!=j or g.quien_decide()!=j
            or g.state.tp.name!="VIGILIA_LIBRE"):
        return None
    c=c if c is not None else g._buscar_instancia(a.uid)
    if (c is None or c.uid!=a.uid or c.def_id<0
            or impresion(g,c)!=("dracula","1103")
            or c.zona is not Zone.LINEA_APOYO or c.jugador_de_juego!=j
            or c.uid not in v.por_uid or g.state.tipo_efectivo(c) is not CardType.ARMA):
        return None
    host_uid=g._portador_de_arma(c)
    host=g._buscar_instancia(host_uid) if type(host_uid) is int else None
    if (host is None or host.uid not in v.por_uid or host.jugador_de_juego!=j
            or host.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)
            or g.state.tipo_efectivo(host) is not CardType.ALIADO or c.uid not in host.armas):
        return None
    entradas=g._activadas_de(c)
    i=0 if a.objetivo is None else a.objetivo
    if type(i) is not int or not 0<=i<len(entradas):
        return None
    e=entradas[i]
    tabla={
      "activada:martillo_vigilia_destierra_exhumar": (
        "desterrar", "aliado_coste_2_o_menos_con_exhumar", "martillo_desterrar_exhumar",
        "Destierra un Aliado oponente de coste 2 o menos con Exhumar."),
      "activada:martillo_vigilia_destruye_sin_exhumar":(
        "destruir","aliado_coste_2_o_menos_sin_exhumar","martillo_destruir_sin_exhumar",
        "Destruye un Aliado oponente de coste 2 o menos sin Exhumar."),
    }
    dato=tabla.get(e.get("clave"))
    if dato is None:return None
    verbo,filtro,modo,texto=dato
    if (e.get("momentos")!=["vigilia_propia"] or e.get("una_vez_por_turno") is not True
            or e.get("grupo_limite")!="martillo_vigilia" or e.get("opcion") is not None
            or e.get("coste") is not None or e.get("respuesta") is not None
            or e.get("objetivos_declaracion")!=[{"clave":"aliado","clase":"carta",
                "zonas":["en_juego"],"de":"rival","filtro":filtro,"n":1,"minimo":1}]
            or e.get("programa")!=[{"v":verbo,"params":{"carta":{"ref":"aliado"}}}]):
        return None
    # Only the actual offered branch is described, not a free choice of
    # destination for arbitrary targets. The same once-per-turn limit holds.
    # Existing public target selection handles objective choice next.
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
            "portador_publico":v.por_uid[host.uid],"modo":modo,"ventana":"activar",
            "descripcion":texto+" Una vez por turno entre ambas ramas.",
            "coste_declarado":{"oro_declarado":0}}


def ficha_activacion_publica(g, asiento, a, vista):
    """Interpreta solo las impresiones/modos enumerados en esta lista blanca.

    'objetivo' es aquí el índice privado del programa, NO el objetivo de la
    jugada. La portación se decide con el siguiente token de elección.
    """
    if (a.tipo is not A.ACTIVAR_HABILIDAD
            or a.uid not in vista.por_uid or a.pares
            or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None):
        return None
    c = g._buscar_instancia(a.uid)
    if c is None:
        return None
    ficha=_ficha_lanza_argenta(g,asiento,a,vista,c)
    if ficha is not None or g.elecciones:
        return ficha
    ficha=(ficha_martillo_sacro(g,asiento,a,vista,c)
           or _ficha_fenix(g,asiento,a,vista,c)
           or _ficha_eresh(g,asiento,a,vista,c)
           or _ficha_totems(g,asiento,a,vista,c)
           or activacion_con_coste_auditada(g,asiento,a,vista,c))
    if ficha is not None:
        return ficha
    if c.jugador_de_juego != asiento:
        return None
    dato = _FUENTES.get(impresion(g, c))
    if dato is None or c.zona not in dato[1]:
        return None
    declaradas = g._activadas_de(c)
    indice = 0 if a.objetivo is None else a.objetivo
    if type(indice) is not int or not 0 <= indice < len(declaradas):
        return None
    elegida = declaradas[indice]
    if elegida.get("clave") != dato[0]:
        return None
    ficha = {"tipo": "activar_habilidad", "carta": vista.por_uid[c.uid]}
    if dato[0] == _EXARCA:
        if a.uids or elegida.get("coste") is not None or elegida.get("una_vez_por_turno") is not True:
            return None
        return {**ficha, "modo":"buscar_aliado_y_botar_por_tipos",
                "descripcion":"Busca un Aliado a Mano; tu rival Bota una por cada tipo en tu Destierro."}
    if dato[0] == _ARPON and not a.uids:
        ficha["modo"] = "convertir_en_arma"
        return ficha
    if dato[0] == _AZI:
        coste=elegida.get("coste")
        if (not isinstance(coste,dict) or coste.get("tipo")!="accion"
                or coste.get("accion")!="descartar" or coste.get("n")!=1
                or len(a.uids)!=1):
            return None
        uid=a.uids[0]
        pago=g._buscar_instancia(uid)
        if (pago is None or pago.uid!=uid or pago.zona is not Zone.MANO
                or uid not in vista.por_uid
                or not any(x is pago for x in g.state.jugadores[asiento].mano)):
            return None
        return {**ficha, "modo":"convertir_en_oro_descartando",
                "coste":"descartar_de_tu_mano", "pago_cartas":[vista.por_uid[uid]]}
    if dato[0] == _SERPIENTE:
        if a.uids or elegida.get("coste") != {
            "tipo":"accion","accion":"destruir","fuente":True,
        }:
            return None
        return {**ficha, "modo":"destruir_serpiente_para_oro_restringido",
                "coste":"destruir_esta_carta",
                "descripcion":"Genera un Oro solo para jugar un Aliado de coste 3 o más"}
    if dato[0] != _CHINIVILU:
        return None
    rama = elegida.get("opcion")
    if rama == "pagar" and not a.uids:
        ficha["modo"] = "pagar_oro"
    elif rama == "destruir" and len(a.uids) <= 1:
        ficha["modo"] = "destruir_oro"
    else:
        return None
    if a.uids:
        oro = g._buscar_instancia(a.uids[0])
        if (oro is None or oro.zona not in _OROS_PUBLICOS
                or oro.jugador_de_juego != asiento or oro.uid not in vista.por_uid
                or g.state.tipo_efectivo(oro) is not CardType.ORO):
            return None
        ficha["pago_cartas"] = [vista.por_uid[oro.uid]]
    return ficha

# LAB: no se construye una Action; cada fila debe proceder de acciones_legales,
# con impresión, clave, rol, zona y forma del coste validados por separado.
_VUDU=("dracula","1232")
_ALICIA_ORO=frozenset((("onyria","3016"),("onyria","3035")))
_ALICIA_ORO_CLAVE="activada:alicia_oro_robar_o_jugar"
_BASTON=("dracula","1221")
_ARPA=("ayd_vigilantes","253")
_VUDU_CLAVE="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"
_BASTON_REC="activada:baston_sube_aliado_o_totem"
_BASTON_GUERRA="activada:baston_guerra_cancela_o_fuerza"
_ARPA_CLAVE="activada:arpa_david_barajar"


def activacion_con_coste_auditada(g,j,a,v,c):
    imp=impresion(g,c)
    if imp not in (_VUDU,_BASTON,_ARPA) and imp not in _ALICIA_ORO:
        return None
    if imp==_VUDU:
        if c.owner!=j or c.zona is not Zone.CEMENTERIO:return None
    elif c.jugador_de_juego!=j or c.zona not in _OROS_PUBLICOS:
        return None
    indice=0 if a.objetivo is None else a.objetivo
    entradas=g._activadas_de(c)
    if type(indice) is not int or not 0<=indice<len(entradas):return None
    e=entradas[indice]
    regla,rama,cos=e.get("clave"),e.get("opcion"),e.get("coste")
    ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid]}
    if imp in _ALICIA_ORO:
        if (regla!=_ALICIA_ORO_CLAVE or not e.get("una_vez_por_turno")
                or a.uids or cos!={"tipo":"oro","n":1}
                or rama not in ("robar_barajar","jugar_arma_totem")):
            return None
        modo,desc=(
            ("alicia_robar_tres_barajar_dos","Robar tres y Barajar dos cartas de tu Mano")
            if rama=="robar_barajar" else
            ("alicia_jugar_arma_totem","Jugar un Arma o Tótem de tu Mano con descuento de un Oro"))
        return {**ficha,"modo":modo,"coste_oro":1,"descripcion":desc}
    if imp==_VUDU:
        if (regla!=_VUDU_CLAVE or a.uids
                or rama not in ("barajar_propio","barajar_rival",
                                "desterrar_propio","desterrar_rival")
                or cos!={"tipo":"accion","accion":"desterrar","fuente":True}):
            return None
        verbo,lado=rama.split("_")
        return {**ficha,"modo":"vudu_"+verbo+"_de_cementerio","cementerio":lado,
                "coste":"desterrar_esta_carta_de_tu_cementerio",
                "descripcion":verbo.capitalize()+" una carta "+
                ("de tu Cementerio" if lado=="propio" else "del Cementerio oponente")}
    if imp==_BASTON and regla==_BASTON_REC:
        if a.uids or cos!={"tipo":"oro","n":1}:return None
        return {**ficha,"modo":"baston_recuperar_aliado_o_totem","coste_oro":1,
                "descripcion":"Subir un Aliado o Tótem de tu Cementerio a tu Mano"}
    if len(a.uids)!=1:return None
    uid=a.uids[0]
    pago=g._buscar_instancia(uid)
    if pago is None or pago.uid!=uid or uid not in v.por_uid:return None
    if imp==_BASTON:
        if (regla!=_BASTON_GUERRA or rama not in ("cancelar_ataque","fuerza")
                or g.state.tp.name!="GUERRA_TALISMANES" or c.zona is not Zone.ORO_PAGADO
                or g.state.jugadores[j].reserva_oro
                or cos!={"tipo":"accion","accion":"descartar","n":1}
                or pago.zona is not Zone.MANO
                or not any(x is pago for x in g.state.jugadores[j].mano)):
            return None
        modo="baston_cancelar_ataque" if rama=="cancelar_ataque" else "baston_aumentar_fuerza"
        desc=("Cancelar el ataque de un Aliado" if rama=="cancelar_ataque"
              else "Hasta tres Aliados ganan 1 de Fuerza por el turno")
        return {**ficha,"modo":modo,"coste":"descartar_de_tu_mano",
                "pago_cartas":[v.por_uid[uid]],"descripcion":desc}
    if (regla!=_ARPA_CLAVE or rama is not None
            or g.state.tp.name!="VIGILIA_LIBRE" or g.state.turno_de!=j
            or cos!={"tipo":"accion","accion":"barajar","n":1,"solo_en_juego":True}
            or not pago.zona.en_juego or pago.jugador_de_juego!=j):
        return None
    return {**ficha,"modo":"arpa_barajar_carta_rival","coste":"barajar_una_carta_que_controlas",
            "pago_cartas":[v.por_uid[uid]],"descripcion":"Barajar una carta rival de coste 1 o menos"}

_FENIX_MODOS={
 "activada:fenix_baraja_mano_busca":("fenix_barajar_aliado_buscar","barajar",Zone.MANO,True,True),
 "activada:fenix_destierra_mano_busca":("fenix_desterrar_aliado_buscar","desterrar",Zone.MANO,True,True),
 "activada:fenix_destierra_mano_rival":("fenix_desterrar_mano_rival","desterrar",Zone.MANO,False,False),
 "activada:fenix_destierra_cem_rival":("fenix_desterrar_cementerio_rival","desterrar",Zone.CEMENTERIO,False,False),
}

def _ficha_fenix(g,j,a,v,c):
    if (impresion(g,c)!=("titanes","4066") or c.jugador_de_juego!=j
            or c.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE) ):
        return None
    i=0 if a.objetivo is None else a.objetivo
    entradas=g._activadas_de(c)
    if type(i) is not int or not 0<=i<len(entradas):return None
    e=entradas[i];k=e.get("clave")
    if k not in _FENIX_MODOS or e.get("una_vez_por_turno") is not True:return None
    modo,accion,z,aliado,busca=_FENIX_MODOS[k]
    grupo="fenix_ardiente_buscar" if busca else "fenix_ardiente_desterrar"
    esperado={"tipo":"accion","accion":accion,"n":1,"zona":"mano" if z is Zone.MANO else "cementerio"}
    if aliado:esperado["filtro"]="aliado"
    if e.get("grupo_limite")!=grupo or e.get("coste")!=esperado:return None
    pago=[]
    if z is Zone.CEMENTERIO and not a.uids:
        # La acción legal abre el coste de Cementerio como elección posterior.
        # No elegir ni revelar sus cartas desde esta rama de la proyección.
        pass
    elif len(a.uids)==1:
        u=a.uids[0];p=g._buscar_instancia(u)
        if (p is None or u not in v.por_uid or p.zona is not z or not
                any(x is p for x in g.state.jugadores[j].zona(z))):
            return None
        pago.append(v.por_uid[u])
    else:
        return None
    if busca:
        desc="Buscar un Aliado o Talismán en tu Castillo y ponerlo en Mano"
    else:
        desc="Desterrar una carta rival en juego de coste 3 o menos; elegir objetivo"
    coste=accion+("_un_aliado_de_tu_mano" if aliado else
        "_una_carta_de_tu_mano" if z is Zone.MANO else "_una_carta_de_tu_cementerio")
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"modo":modo,
            "coste":coste,"pago_cartas":pago,"descripcion":desc}

_ERESH = {
    "activada:ereshkigal_desterrar_coste1": (
        "eresh_desterrar_coste_hasta_uno",
        "Desterrar una carta en juego de coste 1 o menos."),
    "activada:ereshkigal_reparte_dos_cementerios": (
        "eresh_repartir_dos_cementerios",
        "Barajar y/o Desterrar dos cartas de los Cementerios."),
}

def _ficha_eresh(g,j,a,v,c):
    if (impresion(g,c)!=("titanes","4273") or c.jugador_de_juego!=j
            or c.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE) or a.uids):
        return None
    i=0 if a.objetivo is None else a.objetivo
    actos=g._activadas_de(c)
    if type(i) is not int or not 0 <= i < len(actos):
        return None
    acto=actos[i]
    dato=_ERESH.get(acto.get("clave"))
    if (dato is None or acto.get("coste") is not None
            or acto.get("grupo_limite")!="ereshkigal_turno"
            or acto.get("una_vez_por_turno") is not True):
        return None
    modo,descripcion=dato
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
            "modo":modo,"coste_base_oro":0,"descripcion":descripcion}

_TOTEMS_ACTIVADAS = {
    ("dracula","1212"): (
        "activada:pan_muerto_buscar_jugar", frozenset((Zone.RESERVA_ORO,)),
        {"tipo":"accion","accion":"pagar","fuente":True},
        "pan_pagar_para_buscar_y_jugar",
        "Paga este Oro. Busca en tu Castillo un Talismán o Tótem de coste 2 o más y juégalo reduciendo su coste en un Oro."),
    ("onyria","3043"): (
        "activada:watson_destierra_tope_por_fuerza_armada",
        frozenset((Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)), None,
        "watson_desterrar_segun_fuerza_armada",
        "Elige un Aliado que porte Arma. Destierra del tope del Castillo rival tantas cartas como la Fuerza de ese Aliado."),
    ("libertadores","2079"): (
        "activada:cueva_mano_fondo_y_tope", frozenset((Zone.LINEA_APOYO,)), None,
        "cueva_cambiar_cartas_de_mano",
        "Pon cualquier cantidad de cartas de tu Mano al fondo de tu Castillo y pon esa misma cantidad del tope en tu Mano."),
}

def _ficha_totems(g,j,a,v,c):
    """Solo describe activadas de la API; no vuelve a evaluar costes u objetivos."""
    dato=_TOTEMS_ACTIVADAS.get(impresion(g,c))
    if dato is None or c.jugador_de_juego!=j or c.zona not in dato[1] or a.uids:
        return None
    indice=0 if a.objetivo is None else a.objetivo
    entradas=g._activadas_de(c)
    if type(indice) is not int or not 0<=indice<len(entradas):
        return None
    clave,_,coste,modo,desc=dato
    e=entradas[indice]
    if (e.get("clave")!=clave or e.get("coste")!=coste
            or e.get("una_vez_por_turno") is not True or e.get("opcion") is not None):
        return None
    ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"modo":modo,
           "descripcion":desc}
    if coste is not None:
        ficha.update(coste_accion="pagar_este_oro",reduccion_oro=1)
    else:
        ficha["coste_base_oro"]=0
    return ficha


def _ficha_lanza_argenta(g,j,a,v,c):
    if (impresion(g,c)!=("ayd_vigilantes","235") or c.zona is not Zone.LINEA_APOYO
            or c.jugador_de_juego!=j or a.uids
            or g.state.tipo_efectivo(c) is not CardType.ARMA):
        return None
    indice=0 if a.objetivo is None else a.objetivo
    entradas=g._activadas_de(c)
    if type(indice) is not int or not 0<=indice<len(entradas):
        return None
    e=entradas[indice]
    if (e.get("clave")!="activada:lanza_argenta_destruirla"
            or e.get("coste")!={"tipo":"accion","accion":"destruir","fuente":True}):
        return None
    rama=e.get("opcion")
    if rama=="cancelar":
        p=g.elecciones[0] if g.elecciones else None
        if (p is None or p.jugador!=j or p.tipo.value!="respuesta"
                or not isinstance(g._marco_por_id(p.marco),MarcoHabilidad)
                or (e.get("respuesta") or {}).get("categoria")!="cancelar"):
            return None
        modo,desc="lanza_cancelar_habilidad","Destruye esta Arma para cancelar la habilidad en curso."
    elif rama=="robar" and not g.elecciones and not e.get("respuesta"):
        modo,desc="lanza_robar_tres","Destruye esta Arma para Robar tres cartas."
    else:
        return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"modo":modo,
            "coste_accion":"destruir_esta_arma","descripcion":desc}

