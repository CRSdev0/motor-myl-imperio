"""Superficie adicional de LAB estricto. Solo describe Actions ya autorizadas.

No publicar esta ayuda en el modo habitual: requiere arbitraje que detecte
opciones sin descriptor y pause. Nunca serializar estados, etiquetas internas,
Action.key, tokens de disparo, UID de cartas ni IDs nativos de recursos.
"""
import re
import unicodedata

from myl.engine.actions import ActionType as A
from myl.engine.vista_jugador import texto_impreso_efectivo
from myl.engine.cards import CardType, Zone as Z
from myl.engine.costes import Coste, CosteNoPagable, coste_activacion_declarado
from myl.engine.oro_virtual import (
    decodificar_asignacion_oro_virtual,
    normalizar_asignacion_oro_virtual,
    serializar_restriccion_oro,
)
from .perfil_disparos_laboratorio import _ETB, _DANO
from .perfil_laboratorio_doble import contexto_respuesta_laboratorio
from .perfil_activaciones_laboratorio import ficha_martillo_sacro
from .perfil_sombra import impresion


_PUBLICAS = frozenset((Z.RESERVA_ORO, Z.ORO_PAGADO, Z.LINEA_DEFENSA,
                        Z.LINEA_ATAQUE, Z.LINEA_APOYO, Z.CEMENTERIO, Z.DESTIERRO))
_CARTAS_COSTE = frozenset(("descartar", "barajar", "desterrar", "botar",
                         "destruir", "pagar", "mostrar", "subir",
                         "poner_en_castillo", "desterrar_castillo", "convertir_oro_sin_habilidad"))
_DISPAROS = {
    (("dracula","1071"), "etb:novias_destierra_fondo"):
        "Al entrar: elige un Castillo y Destierra una carta de su fondo.",
    (("dracula","1071"), "etb:novias_busca_dracula_y_juega"):
        "Al entrar: Busca una carta Drácula en tu Castillo y ponla en tu Mano o juega sin pagar su coste si es Las Novias de Drácula.",
    (("dracula","1205"), "entrada:karnstein_totem_destierra_roba"):
        "Opcional una vez por turno: Destierra hasta una carta no Oro en juego y Roba dos.",
    (("ayd_vigilantes","252"), "etb:babel_silencia_y_baraja_suma_4"):
        "Obligatorio al entrar: elige cartas en juego cuyos costes sumen hasta cuatro; pierden su habilidad y se Barajan.",
    **_ETB, **_DANO,
    (("titanes", "4273"), "salida_aliado:ereshkigal_botar_tres"):
        "Obligatoria, una vez por turno por copia: al llegar un Aliado al Destierro, el oponente Bota tres cartas.",
    (("titanes","4005"), "etb:mostrar_aliado_talisman"):
        "Obligatorio: muestra hasta un Aliado y un Talismán del tope de tu Castillo para ponerlos en Mano.",
    (("titanes","4304"), "entrada:avaricia_subir_cementerio"):
        "Opcional: cuando pones un Oro, subir Avaricia de tu Cementerio a tu Mano.",
    (("ayd_vigilantes","41"), "movida:vision_enoc_botada_por_dano_baraja"):
        "Al ser botada por daño, puedes barajar hasta cinco cartas de los Cementerios.",
    (("ayd_vigilantes","127"), "ataque:busca2_oro_rival"):
        "Al atacar, busca dos Oros del Castillo oponente para su Cementerio.",
    (("dracula","1084"), "etb:kingstead_convierte_sin_habilidad"):
        "Puedes convertir una carta en juego en una del mismo tipo sin habilidad hasta tu próximo turno.",
    (("ayd_vigilantes","70"), "etb:danel_cada_jugador_descarta"):
        "Cada jugador descarta una carta de su mano.",
    (("dracula","1229"), "fase_final:tamales_baraja_tres_cementerios"):
        "Puedes barajar hasta tres cartas de los Cementerios.",
    (("ayd_vigilantes","235"), "salida:lanza_argenta_baraja_con_otras_dos"):
        "Baraja Lanza Argenta y hasta otras dos cartas de un Cementerio.",
}
_ETIQUETA_TAREA = re.compile(r"P([01]) .+ UID ([0-9]+) · ([a-zA-Z0-9_:\-]+) · entrada ([0-9,]*)\Z")


def _normalizar(s):
    return " ".join(unicodedata.normalize("NFKC", s).casefold().split())


def _texto_visible(g,c):
    return g.db.get(c.def_id).habilidad[:680] if c.def_id>=0 else ""


def _zona_segura(v,c,j):
    return (c is not None and c.uid in v.por_uid
            and (c.zona in _PUBLICAS or (c.zona is Z.MANO and c.owner==j)))


def _modo_espada_ohiggins(g,c,act):
    """Manifiesto cerrado para las dos ramas impresas de una misma activación."""
    if (impresion(g,c)!=("libertadores","2012")
            or act.get("clave")!="activada:espada_ohiggins_baraja_o_busca_oro"
            or act.get("una_vez_por_turno") is not True
            or act.get("momentos")!=["vigilia_propia"]
            or act.get("respuesta") is not None or act.get("coste") is not None):
        return None
    t=act.get("texto")
    if not isinstance(t,str) or not _normalizar(t) or _normalizar(t) not in _normalizar(_texto_visible(g,c)):
        return None
    if act.get("opcion") == "barajar" and act.get("objetivos_declaracion") == [{
        "clave": "espada_barajar_no_oro", "clase": "carta",
        "zonas": ["linea_defensa", "linea_ataque", "linea_apoyo", "reserva_oro", "oro_pagado"],
        "de": "cualquiera", "filtro": "no_oro", "n": 1, "minimo": 1,
    }]:
        if act.get("programa") == [{"v": "barajar", "params": {"carta": {"ref": "espada_barajar_no_oro"}}}]:
            return "Declarar una carta no Oro en juego antes de la respuesta para Barajarla."
        return None
    if act.get("objetivos_declaracion"):
        return None
    ramas={
        "barajar": ("Barajar una carta no Oro que esté en juego.",
                    [{"v":"barajar","params":{"n":1,"objetivo":"en_juego","filtro":"no_oro"}}]),
        "buscar_oro": ("Buscar un Oro en tu Castillo y ponerlo en tu Mano.",
                       [{"v":"buscar","params":{"n":1,"castillo":"propio","destino":"mano","filtro":"oro"}}]),
    }
    rama=ramas.get(act.get("opcion"))
    return rama[0] if rama is not None and rama[1]==act.get("programa") else None


def _textos_de_juego(g,c,act):
    """La descripción declarativa solo se transmite si coincide con texto impreso."""
    imp=_texto_visible(g,c)
    t=act.get("texto")
    if isinstance(t,str) and _normalizar(t) and _normalizar(t) in _normalizar(imp):
        return t[:450]

    # F42: tres textos DSL pierden las tildes que sí están en la caja
    # impresa. Verificación literal por impresión/programa/coste, no un
    # permiso genérico para cualquier descripción ni una nueva opción.
    # C128: DR-1115 first activation, one exact corrupted character.
    if (impresion(g,c)==("dracula","1115")
            and act.get("clave")=="activada:ileana_oponente_bota_por_defensa"
            and c.zona.en_juego and c.jugador_de_juego==g.quien_decide()
            and g.state.tp.name=="GUERRA_TALISMANES"
            and not g.elecciones):
        literal=("En Guerra de Talismanes, una vez por turno, tu oponente Bota una carta "
                 "por cada Aliado en tu Línea de Defensa.")
        if (act.get("una_vez_por_turno") is True and act.get("momentos")==["guerra"]
                and act.get("coste") is None and act.get("respuesta") is None
                and act.get("opcion") is None and not act.get("objetivos_declaracion")
                and not act.get("condiciones")
                and act.get("programa")==[
                    {"v":"botar","params":{"n":{"tipo":"conteo","zona":"en_juego",
                       "a":"propio","filtro":"aliado_en_linea_defensa"},"a":"rival"}}]
                and isinstance(t,str)
                and _normalizar(t)==_normalizar(literal.replace("Línea","L?nea"))
                and _normalizar(literal) in _normalizar(imp)):
            return literal
    if impresion(g,c)==("dracula","1211") and act.get("clave")=="activada:abismo_desterrar_por_totem":
        literal=("Una vez por turno, tu oponente Destierra una carta del tope de su Castillo por cada "
                 "Tótem que controles y tú Robas dos cartas.")
        if (act.get("una_vez_por_turno") is True and act.get("coste") is None
                and act.get("respuesta") is None and act.get("opcion") is None
                and not act.get("objetivos_declaracion") and not act.get("momentos")
                and c.zona is Z.LINEA_APOYO
                and act.get("programa")==[
                    {"v":"desterrar","params":{"n":{"tipo":"conteo","zona":"en_juego","a":"propio","filtro":"totem"},
                                              "zonas":["castillo"],"a":"rival"}},
                    {"v":"robar","params":{"n":2}}]
                and isinstance(t,str)
                and _normalizar(t)==_normalizar(literal.replace("Tótem","Totem").replace("tú","tu"))
                and _normalizar(literal) in _normalizar(imp)):
            return literal
    if impresion(g,c)==("dracula","1011") and act.get("clave")=="activada:harker_baraja_arma_juega_arma":
        literal=("En tu Vigilia, una vez por turno, puedes Barajar un Arma de coste 1 o más que controles "
                 "para jugar un Arma de coste 1 o más de tu mano o Cementerio reduciendo su coste en un Oro, hasta un mínimo de 0.")
        if (act.get("una_vez_por_turno") is True and act.get("momentos")==["vigilia_propia"]
                and act.get("coste")=={"tipo":"accion","accion":"barajar","n":1,"solo_en_juego":True,"filtro":"arma_coste_1_o_mas"}
                and act.get("programa")==[{"v":"jugar","params":{"origen":["mano","cementerio"],"filtro":"arma_coste_1_o_mas","reduccion_coste":{"cantidad":1,"minimo":0}}}]
                and not act.get("objetivos_declaracion") and _normalizar(literal) in _normalizar(imp)
                and _normalizar(str(t or ""))==_normalizar(literal.replace("más","mas").replace("mínimo","minimo"))):
            return literal
    if impresion(g,c)==("dracula","1065") and act.get("clave")=="activada:harker_vigilia_arma_reduccion":
        literal=("En tu Vigilia, una vez por turno, puedes jugar un Arma desde tu mano reduciendo su coste "
                 "en un Oro, hasta un mínimo de 0.")
        if (act.get("una_vez_por_turno") is True and act.get("momentos")==["vigilia_propia"]
                and act.get("coste") is None and not act.get("objetivos_declaracion")
                and act.get("programa")==[{"v":"jugar","params":{"origen":"mano","filtro":"arma","reduccion_coste":{"cantidad":1,"minimo":0}}}]
                and _normalizar(literal) in _normalizar(imp)
                and _normalizar(str(t or ""))==_normalizar(literal.replace("mínimo","minimo"))):
            return literal
    if impresion(g,c)==("dracula","1038") and act.get("clave")=="activada:barachiel_descarta_totem_roba":
        literal="Una vez por turno, puedes Descartar un Tótem para Robar una carta."
        if (act.get("una_vez_por_turno") is True and not act.get("objetivos_declaracion")
                and act.get("coste")=={"tipo":"accion","accion":"descartar","n":1,"filtro":"totem"}
                and act.get("programa")==[{"v":"robar","params":{"n":1}}]
                and _normalizar(literal) in _normalizar(imp)
                and _normalizar(str(t or ""))==_normalizar(literal.replace("Tótem","Totem"))):
            return literal

    if (impresion(g,c)==("titanes","4139")
            and act.get("clave")=="act:leyaden_botar"
            and act.get("una_vez_por_turno") is True and act.get("coste") is None
            and act.get("programa")==[{"v":"botar_por_leyaden","params":{}}]
            and isinstance(t,str)
            and _normalizar(t) in _normalizar(imp.replace("*Leyaden*","Leyaden"))):
        return t[:450]

    if (impresion(g,c) in {("titanes","4138"),("titanes","4198"),("titanes","4010"),("titanes","4020")}
            and act.get("clave")=="act:lord_blagrot_convertir_leyaden"
            and act.get("veces_por_turno")==2 and act.get("coste") is None
            and act.get("respuesta") is None
            and act.get("objetivos_declaracion")==[{
                "clave":"blagrot_talisman_cem","clase":"carta",
                "zonas":["cementerio"],"de":"propio","filtro":"talisman",
                "n":1,"minimo":1}]
            and act.get("programa")==[{"v":"poner_en_juego","params":{
                "carta":{"ref":"blagrot_talisman_cem"}}}]):
        literal=('Hasta dos veces por turno, puedes convertir un Talismán de tu Cementerio en '
                 'un Aliado de Fuerza 1 de nombre *Leyaden* con la habilidad '
                 '"Una vez por turno, tu oponente Bota una carta" y ponlo en juego bajo tu control.')
        # Las dos impresiones tienen la misma cláusula; 4198 usa "talisman"
        # y no los asteriscos editoriales. Nunca mostrar candidatos ocultos.
        if impresion(g,c)==("titanes","4198"):
            literal=literal.replace("Talismán","talisman").replace("*Leyaden*","Leyaden")
        if (_normalizar(literal)==_normalizar(imp)
                or (impresion(g,c) in {("titanes","4010"),("titanes","4020")}
                    and c.zona.en_juego and act in g._activadas_de(c))):
            return literal+" Declara un Talismán de tu Cementerio antes de la respuesta."

    if (impresion(g,c)==("dracula","1087")
            and c.zona in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            and act.get("clave")=="activada:ajo_baraja_y_bota"
            and act.get("una_vez_por_turno") is True
            and act.get("coste") is None and act.get("respuesta") is None):
        literal=("Una vez por turno, puedes Barajar tu Castillo y Botar una carta. "
                 "Si esa carta tiene coste 1 o más, Bota tantas cartas como su coste.")
        if (isinstance(t,str) and _normalizar(t)==_normalizar(literal.replace("más","mas"))
                and _normalizar(literal) in _normalizar(imp)):
            return literal

    if impresion(g,c)==("libertadores","2248") and act.get("clave")=="activada:chakram_prohibe_carta_oponente":
        literal=("Una vez por turno, puedes mirar la mano de tu oponente y elegir una carta de ahí "
                 "que no sea Oro para que no pueda ser jugada hasta tu próximo turno y Roba una carta.")
        declarativo=literal.replace(" de ahí","").replace("próximo","proximo").replace("Roba una","Robar una")
        if (isinstance(t,str) and _normalizar(t)==_normalizar(declarativo)
                and _normalizar(literal) in _normalizar(imp)):
            return literal

    if impresion(g,c)==("libertadores","2114") and act.get("clave")=="activada:ataque_bandido_cementerio_quita_y_destruye":
        impreso="Puedes pagar un Oro y Desterrarlo de tu Cementerio para que un Arma o Tótem de coste 3 o menos pierda su habilidad y sea Destruido."
        programa=impreso.replace("Tótem","Totem")
        if isinstance(t,str) and _normalizar(t)==_normalizar(programa) and _normalizar(impreso) in _normalizar(imp):
            return impreso

    if (impresion(g,c)==("ayd_vigilantes","252")
            and act.get("clave")=="activada:babel_barajar_mano_repartir5"
            and act.get("una_vez_por_turno") is True
            and act.get("coste")=={"tipo":"accion","accion":"barajar","n":1,"zona":"mano"}):
        impreso=("Una vez por turno, puedes Barajar un carta de tu mano para "
                 "Barajar y/o Desterrar hasta cinco cartas de los Cementerios y Robar dos cartas.")
        programa=impreso.replace("un carta", "una carta", 1)
        if (isinstance(t,str) and _normalizar(t)==_normalizar(programa)
                and _normalizar(impreso) in _normalizar(imp)):
            return programa

    if (impresion(g,c) in {("libertadores","2206"),("titanes","4301")} and act.get("clave")=="activada:patria_vieja_vigilia_mira_y_oro"
            and act.get("programa")==[{"v":"mirar_patria_vieja"}] and act.get("coste") is None):
        literal=("En tu Vigilia, si no has puesto Oros en juego este turno, puedes mirar las primeras seis cartas de tu Castillo "
                 "y poner un Oro de ahí en tu Reserva. Esta habilidad no puede ser cancelada.")
        if isinstance(t,str) and _normalizar(t)==_normalizar(literal.replace("ahí","ahi")) and _normalizar(literal) in _normalizar(imp):
            return literal

    # No volcar textos de habilidades concedidas, opciones o copias de origen
    # incierto, ni usar la descripción interna del programa como autoridad.
    return None


def _detalle_coste(coste):
    if coste is None:
        return None
    if coste.acciones:
        partes=[_detalle_coste(x) for x in coste.acciones]
        return {"componentes":partes} if all(x is not None for x in partes) else None
    acc=coste.accion
    if acc is not None and acc not in _CARTAS_COSTE:
        return None
    if type(coste.oro) is not int or type(coste.n) is not int or coste.oro<0 or coste.n<0:
        return None
    f={"oro_declarado":coste.oro}
    if acc is not None:
        f.update(accion=acc,cantidad=coste.n)
        if acc=="convertir_oro_sin_habilidad":
            f["convierte_fuente"]=True
        elif coste.fuente_propia:
            f["consume_fuente"]=True
        if coste.portador:
            f["consume_portador"]=True
        if coste.otra:
            f["cartas_adicionales"]=coste.otra.n
    if coste.pagar_fuente:
        f["paga_fuente_como_oro"]=True
    if coste.pagar_coste_de:
        f["paga_ademas_impreso_del_blanco"]=True
    return f


def _planes(g,j,asignacion):
    """Copia solo cantidad/restricción/vencimiento de lotes propios sin efecto lateral."""
    if asignacion is None:
        return None
    try:
        pares=normalizar_asignacion_oro_virtual(asignacion)
    except ValueError:
        return None
    lotes={x.identificador:(i,x) for i,x in enumerate(
        (x for x in g.state.jugadores[j].creditos_oro_virtual if x.cantidad>0),1)}
    filas=[]
    for llave,n in pares:
        conocido=lotes.get(llave)
        if conocido is None:
            return None
        i,lote=conocido
        if lote.efecto_al_usar is not None or lote.carta_vinculada is not None or n>lote.cantidad:
            return None
        ref=f"cv{i}" # descriptor efímero; no es identificador interno ni seleccionable directamente.
        filas.append({"lote":ref,"cantidad":n,"uso":serializar_restriccion_oro(lote.restriccion),
                      "vence":lote.duracion})
    return filas


def _importe_pendiente(g,j,p):
    # Solo agrega un número del evento que creó esta misma ventana de pagos;
    # no copia opciones, IDs de coste, filtros, origen ni destinatarios.
    for e in reversed(g.eventos_para(j)):
        if (e.get("tipo")=="seleccion_creditos_oro_pendiente" and e.get("jugador")==j
                and e.get("turno")==g.state.turno and e.get("clave")==p.clave
                and tuple(e.get("opciones",()))==tuple(p.opciones)):
            n=e.get("importe")
            return n if type(n) is int and n>=0 else None
    return None


def _modo_reparto_previo_eresh(g,j,p,d,a):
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
            or not c.zona.en_juego or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid):
        return None
    m=re.fullmatch(r"eresh_barajar_([0-2])_desterrar_([0-2])",a.eleccion)
    if m is None or not 1<=int(m[1])+int(m[2])<=2:
        return None
    return {"tipo":"elegir_opcion","modo":"reparto_ereshkigal","fuente":d.vista.por_uid[c.uid],
            "barajar":int(m[1]),"desterrar":int(m[2]),"etapa":"declaracion_antes_de_D"}



_IGNIS_DISPARADAS={"etb:ignis_desatado_destierra_y_busca_juega",
                    "ataque:ignis_desatado_destierra_y_busca_juega"}
_IGNIS_TITANES={("titanes","4113"),("titanes","4173")}


def _modo_ignis_desatado(g,j,p,d,a):
    if (p is None or p.jugador!=p.jugador_programa or p.jugador!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo" or a.eleccion not in p.opciones
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in _IGNIS_DISPARADAS}
            or not set(p.opciones)<={"castillo","cementerio"}):
        return None
    q=p.paso_pendiente.get("params",{}) if isinstance(p.paso_pendiente,dict) else {}
    c=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (impresion(g,c) not in _IGNIS_TITANES or not c.zona.en_juego or c.jugador_de_juego!=j
            or c.uid not in d.vista.por_uid or q.get("clave") not in _IGNIS_DISPARADAS):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "busqueda":{"castillo":"Castillo propio (se busca al resolver)",
                        "cementerio":"Cementerio propio (declara la carta antes de responder)"}[a.eleccion],
            "reduccion_oro":1,"minimo_oro":0}


def _modo_rafael_entrada(g,j,p,d,a):
    """Sólo los modos impresos de Rafael #003, nunca datos del programa."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.privada
            or p.jugador_programa not in (None,j) or a.eleccion not in p.opciones
            or p.clave!=f"habilidad_modo:{j}:etb:rafael_baraja_o_roba"
            or p.parametro!="modo"):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (c is None or g._buscar_instancia(c.uid) is not c
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or c.controller!=j or impresion(g,c)!=("ayd_vigilantes","3")
            or c.uid not in d.vista.por_uid):
        return None
    modos={"barajar":"Baraja hasta una carta en juego de coste 3 o menos.",
           "robar":"Roba dos cartas."}
    if not set(p.opciones)<=modos.keys():
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":modos[a.eleccion]}

def _modo_templo_entrada(g,j,p,d,a):
    """Modos públicos de Templo Gótico #1105, sin cartas de Castillo."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.privada
            or p.jugador_programa not in (None,j) or a.eleccion not in p.opciones
            or p.clave!=f"habilidad_modo:{j}:etb:templo_baraja_o_busca"
            or p.parametro!="modo"):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (c is None or g._buscar_instancia(c.uid) is not c
            or c.zona is not Z.LINEA_APOYO
            or c.controller!=j or impresion(g,c)!=("dracula","1105")
            or c.uid not in d.vista.por_uid):
        return None
    modos={"barajar_en_juego":"Baraja hasta dos cartas en juego cuyos costes sumen 4 o menos.",
           "buscar":"Busca dos cartas en tu Castillo y ponlas en tu mano al resolver."}
    if not set(p.opciones)<=modos.keys():
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":modos[a.eleccion]}

def _modo_hawkins_c68(g,j,p,d,a):
    k="etb:hawkins_roba_o_busca"
    nombres={"robar":"Robar dos cartas y descartar una al resolver.",
             "buscar":"Buscar un Arma en tu Castillo y ponerla en tu mano al resolver."}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{k}" or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or a.eleccion not in nombres
            or not set(p.opciones).issubset(nombres)):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) else {}
    f=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (f is None or q.get("clave")!=k or paso.get("op")!="declarar_objetivos_habilidad"
            or impresion(g,f)!=("dracula","1090") or f.jugador_de_juego!=j
            or not f.zona.en_juego or f.uid not in d.vista.por_uid):
        return None
    modos=q.get("modos") or []
    esperados={"robar":[{"v":"robar","params":{"n":2}},{"v":"descartar","params":{"n":1}}],
               "buscar":[{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
                                                  "destino":"mano","filtro":"arma"}}]}
    if ({m.get("id") for m in modos}!=set(esperados)
            or any(m.get("ranuras") or m.get("programa")!=esperados.get(m.get("id")) for m in modos)):
        return None
    ref=d.vista.por_uid[f.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":nombres[a.eleccion]}


def _horla_paso_buscar(lado):
    return {"v":"buscar","params":{"n":1,"origen":"castillo_"+lado,
                                  "destino":"destierro"}}


def _horla_fuente_publica(g,m,v):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
            or m.cancelada or m.clave!="etb:horla_busca_en_castillo_y_destierra"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c) not in {("onyria","3147"),("onyria","3246")}
            or not c.zona.en_juego or c.identidad_copia!=m.identidad
            or c.uid not in v.por_uid or c.jugador_de_juego!=m.controlador):
        return None
    return c


def _horla_lado_marco(g,m):
    pasos=g._pasos_previstos(m)
    for lado in ("propio","rival"):
        if pasos==[_horla_paso_buscar(lado)]:
            return lado
    return None


def _modo_horla_castillo_a(g,j,p,d,a):
    clave="etb:horla_busca_en_castillo_y_destierra"
    etiquetas={"castillo_propio":"propio","castillo_rival":"rival"}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{clave}"
            or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not set(p.opciones)<=etiquetas.keys()):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {};c=g._buscar_instancia(q.get("fuente_uid"))
    if (c is None or impresion(g,c) not in {("onyria","3147"),("onyria","3246")}
            or not c.zona.en_juego or c.jugador_de_juego!=j
            or c.uid not in d.vista.por_uid or q.get("clave")!=clave
            or paso.get("op")!="declarar_objetivos_habilidad"):
        return None
    modos=q.get("modos") or ()
    if (not modos or {m.get("id") for m in modos}!=set(etiquetas)
            or any(m.get("ranuras") or m.get("coste") is not None
                or m.get("condicion")!={"tipo":"castillo_buscable"}
                or m.get("programa")!=[_horla_paso_buscar(etiquetas[m["id"]])]
                   for m in modos)):
        return None
    ref=d.vista.por_uid[c.uid];lado=etiquetas[a.eleccion]
    d.extra.setdefault("eleccion",{"tipo":"declarar_castillo","fuente":ref,
                                   "descripcion":"Elige el Castillo; sus cartas solo se miran al resolver."})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "castillo_asiento":j if lado=="propio" else 1-j,
            "descripcion":"Busca y Destierra una carta del Castillo "+lado+" al resolver."}


def _horla_contexto_d(g,j,p,v,m,ctx):
    c=_horla_fuente_publica(g,m,v)
    if (c is None or m.en_e or p.marco!=m.id):
        return None
    lado=_horla_lado_marco(g,m)
    if lado is None:return None
    datos=ctx or {"tipo":"habilidad_publica","fuente":v.por_uid[c.uid],
                  "impresion_fuente":impresion(g,c)[1]}
    return {**datos,"modo":"castillo_"+lado,"castillo_asiento":m.controlador if lado=="propio" else 1-m.controlador,
            "descripcion":"El Horla buscará y Desterrará una carta del Castillo declarado al resolver."}


def _horla_busqueda_e(g,j,p,d,acciones):
    if (p is None or p.tipo.value!="cartas" or not p.privada
            or p.jugador!=j or p.jugador_programa!=j or g.quien_decide()!=j
            or p.parametro!="seleccion" or p.destino!="destierro"
            or p.candidatos_etiquetas or p.orden_etiquetas or p.reparto_castillo_lab is not None
            or p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or (p.minimo,p.n,p.maximo)!=(0,1,1)
            or p.paso_pendiente is not None or p.al_resolver is None
            or d.menu or not acciones or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso):
        return False
    m=g.en_curso[-1];c=_horla_fuente_publica(g,m,d.vista)
    if c is None or not m.en_e or m.controlador!=j:return False
    lado=_horla_lado_marco(g,m)
    if lado is None:return False
    dueno=j if lado=="propio" else 1-j
    castillo=g.state.jugadores[dueno].castillo
    if (p.clave!=f"buscar:{j}:castillo_{lado}" or p.dueno_castillo!=dueno
            or len(p.origenes)!=1 or p.origenes[0] is not castillo):
        return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,dueno,castillo,prefijo="horla",
        alcance="laboratorio_estricto_horla_"+impresion(g,c)[1],
        contexto={"tipo":"buscar_castillo_horla",
                  "fuente_publica":{"edicion":"onyria","numero":impresion(g,c)[1],"nombre":"El Horla"},
                  "castillo_publico":lado,
                  "operacion":"buscar_y_desterrar",
                  "destino_indicado":"Destierro del dueño; el resto se baraja."})


def _modo_patrulla_origen_c40(g,j,p,d,a):
    claves={"etb:patrulla_busca_arma","ataque:patrulla_busca_arma"}
    nombres={"castillo_propio":"Buscar un Arma en tu Castillo al resolver.",
             "cementerio_propio":"Declarar un Arma de tu Cementerio."}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in claves}
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or a.eleccion not in nombres or not set(p.opciones).issubset(nombres)):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) else {}
    f=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (f is None or q.get("clave") not in claves or p.clave!=f"habilidad_modo:{j}:{q.get('clave')}"
            or paso.get("op")!="declarar_objetivos_habilidad"
            or impresion(g,f)!=("dracula","1110") or f.jugador_de_juego!=j
            or not f.zona.en_juego or f.uid not in d.vista.por_uid):
        return None
    ref=d.vista.por_uid[f.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":nombres[a.eleccion]}


def _modo_plaga_origen_c23(g,j,p,d,a):
    """Sólo el origen ofrecido. Las identidades del Castillo se consultan en E."""
    k="etb:plaga_busca_copia_y_juega"
    nombres={"castillo_propio":"Buscar en tu Castillo al resolver.",
             "cementerio_propio":"Elegir un Plaga de Ratas en tu Cementerio."}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{k}" or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or a.eleccion not in nombres
            or not set(p.opciones).issubset(nombres)):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) else {}
    f=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (f is None or q.get("clave")!=k or paso.get("op")!="declarar_objetivos_habilidad"
            or impresion(g,f)!=("dracula","1109") or f.jugador_de_juego!=j
            or not f.zona.en_juego or f.uid not in d.vista.por_uid):
        return None
    ref=d.vista.por_uid[f.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":nombres[a.eleccion]}


def _modo_craneo_origen_e(g,j,p,d,a):
    """Exact #1127 E origin choice, labels only; no private candidate read."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.candidatos or p.tipo.value!="opcion"
            or p.clave!="craneo_origen" or p.parametro!="elige"
            or (p.minimo,p.maximo,p.n)!=(1,1,1)
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"mano","cementerio"} or len(p.opciones)!=2
            or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre" or paso.get("clave")!=p.clave:
        return None
    opts=paso.get("opciones") or []
    if len(opts)!=2 or any(o.get("clave")!=k or o.get("pasos")!=[
            {"v":"poner_en_juego","params":{"n":1,"desde":k,"alcance":"propio",
               "filtro":"oro","conversion":{"a":"oro","sin_habilidad":True,"duracion":"proximo_turno"}}}]
            for o,k in zip(opts,("mano","cementerio"))):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="fase_final:craneo_pone_oro_sin_habilidad"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1127") or c.identidad_copia!=m.identidad
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_origen_oro_craneo",
        "fuente":ref,"minimo":1,"maximo":1})
    textos={"mano":"Pon un Oro de tu Mano en tu Reserva, sin habilidad hasta tu próximo turno.",
            "cementerio":"Pon un Oro de tu Cementerio en tu Reserva, sin habilidad hasta tu próximo turno."}
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":textos[a.eleccion]}


def _modo_vukodlak_1189_a(g,j,p,d,a):
    """Exact public branch selector, already authorized before D."""
    from myl.engine.efectos import _fuente_de_contexto
    keys={"etb:vukodlak_elige_efecto","comienzo_turno:vukodlak_elige_efecto"}
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.tipo.value!="opcion" or p.parametro!="elige" or p.clave not in keys
            or p.privada or p.candidatos or p.candidatos_etiquetas or p.orden_etiquetas
            or p.jugador!=j or p.jugador_programa not in (None,j) or g.quien_decide()!=j
            or (p.minimo,p.maximo,p.n)!=(1,1,1) or a.tipo is not A.ELEGIR_OPCION
            or not p.opciones or len(set(p.opciones))!=len(p.opciones)
            or not set(p.opciones)<={"furia","defensa"} or a.eleccion not in p.opciones
            ):
        return None
    c=_fuente_de_contexto(g,p.contexto_paso_pendiente)
    if (c is None or impresion(g,c)!=("dracula","1189")
            or g._buscar_instancia(c.uid) is not c
            or not c.zona.en_juego or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid):
        return None
    pp=p.paso_pendiente or {}
    if (pp.get("op")!="elegir_entre" or pp.get("clave")!=p.clave
            or pp.get("registrar")!="vukodlak_efecto" or pp.get("quien_elige","controlador")!="controlador"):
        return None
    expected=[{'clave': 'furia', 'condicion': {'tipo': 'opcion_elegida', 'registro': 'vukodlak_efecto', 'opcion': 'furia', 'turno': 'anterior', 'negar': True}, 'pasos': [{'v': 'modificar_fuerza', 'params': {'carta': 'fuente', 'n': 2, 'duracion': 'turno'}}, {'v': 'conceder_keyword', 'params': {'carta': 'fuente', 'keyword': 'furia', 'duracion': 'turno'}}, {'v': 'conceder_keyword', 'params': {'carta': 'fuente', 'keyword': 'imbloqueable', 'duracion': 'turno'}}, {'v': 'descartar', 'params': {'n': 1}}]}, {'clave': 'defensa', 'condicion': {'tipo': 'opcion_elegida', 'registro': 'vukodlak_efecto', 'opcion': 'defensa', 'turno': 'anterior', 'negar': True}, 'pasos': [{'v': 'modificar_fuerza', 'params': {'carta': 'fuente', 'n': 1, 'signo': 'pierde', 'duracion': 'turno'}}, {'v': 'conceder_keyword', 'params': {'carta': 'fuente', 'keyword': 'indestructible', 'duracion': 'turno'}}, {'v': 'conceder_keyword', 'params': {'carta': 'fuente', 'keyword': 'indesterrable', 'duracion': 'turno'}}]}]
    ramas=pp.get("opciones")
    if not isinstance(ramas,list) or len(ramas)!=len(expected):
        return None
    token=None
    for rama,original in zip(ramas,expected):
        if not isinstance(rama,dict):
            return None
        pasos=rama.get("pasos")
        if (not isinstance(pasos,list) or not pasos
                or {**rama,"pasos":pasos[1:]}!=original):
            return None
        d0=pasos[0]
        if d0.get("op")!="paso_d_disparada" or d0.get("_inyectado_paso_d") is not True:
            return None
        q=d0.get("params") or {}; t=q.get("d_token")
        if (type(t) is not int or q.get("d_fuente")!=c.uid
                or q.get("d_identidad")!=c.identidad_copia or q.get("d_controlador")!=j
                or q.get("d_clave")!=p.clave or (token is not None and token!=t)):
            return None
        token=t
    programa=g._programas_disparada.get(token)
    if (not isinstance(programa,tuple) or len(programa)!=1 or token in g._marcos_disparada
            or programa[0].get("clave")!=p.clave or programa[0].get("op")!="elegir_entre"
            or programa[0].get("registrar")!="vukodlak_efecto" or programa[0].get("opciones")!=expected):
        return None
    ref=d.vista.por_uid[c.uid]
    texto={"furia":"Gana 2 de Fuerza, Furia e Imbloqueable por el turno. Descarta una carta de tu Mano.",
           "defensa":"Pierde 1 de Fuerza y gana Indestructible e Indesterrable por el turno."}
    d.extra.setdefault("eleccion",{"tipo":"vukodlak_elige_en_a","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":texto[a.eleccion],"etapa":"declaracion_A"}


def _modo_orden_dragon_tipo_e(g,j,p,d,a):
    """Exact #1238 public choice in E; no inspection of either Castle."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.candidatos or p.tipo.value!="opcion"
            or p.clave!="orden_dragon_tipo" or p.parametro!="elige"
            or p.minimo!=1 or p.maximo!=1 or p.n!=1
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"arma","totem"} or len(p.opciones)!=2
            or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre" or paso.get("clave")!=p.clave:
        return None
    opciones=paso.get("opciones") or []
    if len(opciones)!=2 or any(o.get("clave")!=k or o.get("pasos")!=[
            {"v":"mostrar","params":{"n":1,"filtro":k,"destino":"mano",
              "barajar_resto":True,"motivo":"orden_dragon_"+k}}]
            for o,k in zip(opciones,("arma","totem"))):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="etb:orden_dragon_convierte_y_muestra"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1238") or c.identidad_copia!=m.identidad
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.jugador_de_juego!=j
            or c.uid not in d.vista.por_uid):
        return None
    ref=d.vista.por_uid[c.uid]
    tipo="Arma" if a.eleccion=="arma" else "Tótem"
    d.extra.setdefault("eleccion",{"tipo":"orden_dragon_nombra_tipo_en_E",
        "fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":f"Nombra {tipo}. Muestra cartas del tope de tu Castillo hasta mostrar una de ese tipo; ponla en tu Mano y Baraja el resto."}


def _modo_manuel_lib_audit(g,j,p,d,a):
    """Exact public mode from the current Manuel own-start declaration."""
    k="manuel_modo"
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or g.state.turno_de!=j
            or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{k}"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"oro","barajar"}):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    uid=q.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (paso.get("op")!="declarar_objetivos_habilidad" or q.get("clave")!=k
            or c is None or impresion(g,c) not in {("libertadores","2007"),("libertadores","2173")}
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or c.jugador_de_juego!=j):
        return None
    # Validate the exact arbiter mode ids; don't inspect any hidden zones.
    modos=q.get("modos")
    if not isinstance(modos,list) or {m.get("id") for m in modos}!={"oro","barajar"}:
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":("Genera un Oro para jugar Aliados." if a.eleccion=="oro"
                           else "Declara una carta en juego de coste 3 o menos para barajar.")}


def _modo_espada_juicio_castillo_c31(g,j,p,d,a):
    """Exact printed choice of side at declaration, without inspecting decks."""
    claves={"etb:espada_juicio_destierra_y_roba","comienzo_turno:espada_juicio_destierra_y_roba"}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in claves}
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"castillo_propio","castillo_oponente"}):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    uid=q.get("fuente_uid");clave=q.get("clave")
    if (paso.get("op")!="declarar_objetivos_habilidad" or clave not in claves
            or p.clave!=f"habilidad_modo:{j}:{clave}" or type(uid) is not int):
        return None
    c=g._buscar_instancia(uid)
    if (impresion(g,c)!=("dracula","1225") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or uid not in d.vista.por_uid
            or g.state.tipo_efectivo(c) is not CardType.ARMA):
        return None
    ref=d.vista.por_uid[uid];propio=a.eleccion=="castillo_propio"
    d.extra.setdefault("eleccion",{"tipo":"declarar_castillo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "castillo_asiento":j if propio else 1-j,
            "descripcion":"Destierra tres cartas del tope del Castillo "+("propio" if propio else "oponente")+" y Roba una carta."}


def _modo_carruaje_final_c66(g,j,p,d,a):
    k="fase_final:carruaje_oponente_bota_o_barajas"
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:{k}"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not set(p.opciones)<={"bota","baraja"} or g.state.turno_de==j):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {};uid=q.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (paso.get("op")!="declarar_objetivos_habilidad" or q.get("clave")!=k
            or impresion(g,c)!=("dracula","1013") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid
            or g.state.tipo_efectivo(c) is not CardType.ARMA):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"El rival Bota dos cartas." if a.eleccion=="bota" else "Baraja hasta dos cartas de tu Cementerio; declara cuáles."}


def _modo_lobos_etb(g,j,p,d,a):
    """Describe only the two authorized printed choices of Dracula #1050."""
    clave="etb:lobos_descarta_o_destruye"
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{clave}"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"descarta","destruye"} or len(p.opciones)!=2):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) else {}
    c=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (c is None or impresion(g,c)!=("dracula","1050") or q.get("clave")!=clave
            or paso.get("op")!="declarar_objetivos_habilidad"
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or c.jugador_de_juego!=j or g.state.tipo_efectivo(c) is not CardType.ALIADO
            or c.uid not in d.vista.por_uid):
        return None
    textos={"descarta":"Como coste, Descarta una carta de tu Mano.",
            "destruye":"Como coste, Destruye una carta que controlas."}
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":textos[a.eleccion]+" Roba dos cartas y este Aliado gana 1 de Fuerza permanentemente."}


def _modo_cochero_dano(g,j,p,d,a):
    """Only the real offered mode on public #1040 before paying its source."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.privada
            or p.jugador_programa!=j or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones
            or p.clave!=f"habilidad_modo:{j}:dano:cochero_baraja_destruye_o_juega"
            or p.parametro!="modo"):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (c is None or c.zona is not Z.LINEA_ATAQUE or c.jugador_de_juego!=j
            or impresion(g,c)!=("dracula","1040") or c.uid not in d.vista.por_uid
            or g.state.tipo_efectivo(c) is not CardType.ALIADO):
        return None
    modos={
      "destruir":"Baraja este Aliado para destruir una carta de coste 2 o menos; declara cual.",
      "jugar":"Baraja este Aliado para jugar un Aliado o Arma de coste 1 de tu Mano o Cementerio sin pagar su coste.",
    }
    if not set(p.opciones)<=modos.keys():
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":modos[a.eleccion]}


def _modo_daga_ritual(g,j,p,d,a):
    """Modos públicos de Daga Ritual #1210, sin cartas de Castillo."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.privada
            or p.jugador_programa not in (None,j) or a.eleccion not in p.opciones
            or p.clave!=f"habilidad_modo:{j}:dano:daga_ritual_oro_o_busca"
            or p.parametro!="modo"):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (c is None or g._buscar_instancia(c.uid) is not c
            or c.zona is not Z.LINEA_APOYO
            or c.controller!=j or impresion(g,c)!=("dracula","1210")
            or c.uid not in d.vista.por_uid):
        return None
    modos={"oro":"Pon un Oro del Destierro rival en tu Oro Pagado; declara cuál.",
           "buscar":"Busca un Aliado y un Arma de tu Castillo al resolver."}
    if not set(p.opciones)<=modos.keys():
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":modos[a.eleccion]}

def _modo_reciclaje_lanza(g,j,p,d,a):
    if (p is None or p.jugador!=p.jugador_programa or p.jugador!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:salida:lanza_argenta_baraja_con_otras_dos"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (c is None or c.zona is not Z.CEMENTERIO or c.owner!=j
            or uid not in d.vista.por_uid or impresion(g,c)!=("ayd_vigilantes","235")):
        return None
    tabla={"solo_lanza":"Baraja solo la Lanza.",
           "propio":"Baraja la Lanza y una o dos cartas más de tu Cementerio.",
           "rival":"Baraja la Lanza y una o dos cartas del Cementerio rival."}
    if not set(p.opciones)<=tabla.keys():
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":tabla[a.eleccion]}


def _modo_oro(g,j,p,d,a):
    if p is None or p.jugador!=j or p.tipo.value!="opcion" or p.parametro!="_seleccion_oro_virtual" or a.eleccion not in p.opciones:
        return None
    try:
        detalle=_planes(g,j,decodificar_asignacion_oro_virtual(a.eleccion))
    except ValueError:
        return None
    if detalle is None:
        return None
    importe=_importe_pendiente(g,j,p)
    if importe is None:
        return None
    virtual=sum(f["cantidad"] for f in detalle)
    if virtual>importe:
        return None
    d.extra.setdefault("eleccion",{"tipo":"asignar_pago","importe_oro":importe})
    return {"tipo":"elegir_pago","via":"plan_completo","oro_virtual":detalle,
            "oro_fisico_requerido":importe-virtual}


def _modo_escarapela_declarado(g,j,p,d,a):
    """Dos impresiones; ofrece solo modos existentes en el selector del árbitro."""
    k="escarapela_modo"
    nombres={"robar":"Robar dos cartas.",
             "buscar":"Buscar un Aliado u Oro en tu Castillo y ponerlo en tu Mano."}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{k}" or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or a.eleccion not in nombres
            or not set(p.opciones).issubset(nombres)):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) else {}
    f=g._buscar_instancia(q["fuente_uid"]) if type(q.get("fuente_uid")) is int else None
    if (f is None or q.get("clave")!=k or paso.get("op")!="declarar_objetivos_habilidad"
            or impresion(g,f) not in (("libertadores","2014"),("libertadores","2180"),("titanes","4281"))
            or f.jugador_de_juego!=j or f.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or f.uid not in d.vista.por_uid):
        return None
    modos=q.get("modos") or []
    esperados={"robar":[{"v":"robar","params":{"n":2}}],
               "buscar":[{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
                                                  "destino":"mano","filtro":"aliado_u_oro"}}]}
    if (not {m.get("id") for m in modos}<=set(esperados)
            or not set(p.opciones)<={m.get("id") for m in modos}
            or any(m.get("ranuras") or m.get("programa")!=esperados.get(m.get("id")) for m in modos)):
        return None
    ref=d.vista.por_uid[f.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":nombres[a.eleccion]}


def _escarapela_modo_publico_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.cancelada
            or m.clave!="escarapela_modo" or m.objetivos):
        return None
    f=g._buscar_instancia(m.fuente)
    if (f is None or impresion(g,f) not in (("libertadores","2014"),("libertadores","2180"),("titanes","4281"))
            or f.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or f.identidad_copia!=m.identidad or f.jugador_de_juego!=m.controlador
            or f.uid not in v.por_uid):
        return None
    # La disparada modal retiene el op modo_declarado y su token;
    # no es un verbo plano hasta E (igual que Monjes #1069).
    internos=[p for p in g._pasos_planos_habilidad(list(m.programa))
              if p.get("op")=="modo_declarado"]
    if len(internos)!=1:return None
    datos=internos[0].get("params") or {}
    modo=g._modos_decl.get(datos.get("d_decl"))
    esperados={"robar":[{"v":"robar","params":{"n":2}}],
        "buscar":[{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
        "destino":"mano","filtro":"aliado_u_oro"}}]}
    if modo not in esperados or (datos.get("modos") or {}).get(modo)!=esperados[modo]:
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Escarapela Nacional",
            "edicion":impresion(g,f)[0],"numero":impresion(g,f)[1],"fuente":v.por_uid[f.uid],
            "modo":modo,"objetivos_publicos":[],"motivo_publico":"entrada_en_juego"}


def _modo_tamaya_dinosaurio(g,j,p,d,a):
    """Solo las ramas existentes de la busqueda propia ya resuelta."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="opcion" or p.jugador!=j
            or p.parametro!="elige" or p.clave!="tamaya_dinosaurio"
            or a.eleccion not in p.opciones or p.jugador_programa not in (None,j)
            or not set(p.opciones)<={"jugar","robar"}):
        return None
    m=g.en_curso[-1] if g.en_curso else None
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="etb:tamaya_busca_aliado"):
        return None
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or fuente.uid not in d.vista.por_uid
            or impresion(g,fuente)!=("libertadores","2086")):
        return None
    paso=p.paso_pendiente
    if not isinstance(paso,dict) or paso.get("op")!="elegir_entre" or paso.get("clave")!="tamaya_dinosaurio":
        return None
    opciones={x.get("clave"):x.get("pasos") for x in paso.get("opciones") or ()}
    if opciones!={"jugar":[{"v":"jugar","params":{"origen":"mano","filtro":"nombre_dinosaurio",
            "reduccion_coste":{"cantidad":1,"minimo":0},"carta":{"paso":"tamaya_busqueda",
            "de_zona":["castillo","cementerio"],"a_zona":"mano"}}}],
            "robar":[{"v":"robar","params":{"n":1}}]}:
        return None
    ref=d.vista.por_uid[fuente.uid]
    desc={"jugar":"Jugar el mismo Dinosaurio buscado reduciendo su coste en un Oro hasta un mínimo de 0.",
          "robar":"Robar una carta."}
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":desc[a.eleccion]}


def _modo_escarapela(g,j,p,d,a):
    """La errata LTD #2014 ofrece robar o buscar tras la entrada del Oro."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.parametro!="elige"
            or p.clave!="escarapela_modo" or a.eleccion not in p.opciones
            or p.jugador_programa not in (None,j)):
        return None
    paso=p.paso_pendiente
    if not isinstance(paso,dict) or paso.get("op")!="elegir_entre" or paso.get("clave")!="escarapela_modo":
        return None
    tabla={
        "robar":([{"v":"robar","params":{"n":2}}],"Robar dos cartas."),
        "buscar":([{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
                                            "destino":"mano","filtro":"aliado_u_oro"}}],
                  "Buscar un Aliado u Oro en tu Castillo y ponerlo en tu Mano."),
    }
    if not set(p.opciones)<=tabla.keys():
        return None
    opciones=paso.get("opciones")
    if not isinstance(opciones,(list,tuple)) or any(not isinstance(o,dict) for o in opciones):
        return None
    declaradas={o.get("clave"):o.get("pasos") for o in opciones}
    if not declaradas.keys()<=tabla.keys() or any(not declaradas.get(m) for m in p.opciones):
        return None
    fuente=p.contexto_paso_pendiente.get("fuente")
    if type(fuente) is int:
        fuente=g._buscar_instancia(fuente)
    marco=g.en_curso[-1] if g.en_curso else None
    from myl.engine.marcos import MarcoHabilidad
    marco_es=(isinstance(marco,MarcoHabilidad) and marco.clave=="escarapela_modo"
              and marco.controlador==j and marco.en_e)
    if fuente is None and marco_es:
        fuente=g._buscar_instancia(marco.fuente)
    if (fuente is None or getattr(fuente,"uid",None) not in d.vista.por_uid
            or g._buscar_instancia(fuente.uid) is not fuente
            or fuente.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or fuente.jugador_de_juego!=j or impresion(g,fuente)!=("libertadores","2014")
            or (marco_es and marco.fuente!=fuente.uid)):
        return None
    def misma_rama(pasos, esperados):
        if pasos==esperados:
            return True
        # El árbitro injerta el Paso D delante del efecto impreso. No se
        # descarta otro paso ni se trasladan los parámetros internos a la vista.
        if not isinstance(pasos,list) or len(pasos)!=len(esperados)+1:
            return False
        pre=pasos[0]
        if (not isinstance(pre,dict) or pre.get("op")!="paso_d_disparada"
                or pre.get("_inyectado_paso_d") is not True):
            return False
        datos=pre.get("params")
        return (isinstance(datos,dict) and datos.get("d_fuente")==fuente.uid
                and datos.get("d_controlador")==j and datos.get("d_clave")=="escarapela_modo"
                and datos.get("d_identidad")==fuente.identidad_copia
                and pasos[1:]==esperados)
    if any(not misma_rama(pasos,tabla[k][0]) for k,pasos in declaradas.items()):
        return None
    ref=d.vista.por_uid[fuente.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":tabla[a.eleccion][1]}


def _modo_transformacion_aho_lib(g,j,p,d,a):
    """Paso A de Transformacion #4027 frente al Aho #2225 comprobado."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    q=p.paso_pendiente
    datos=q.get("params") if isinstance(q,dict) and q.get("op")=="jugar_talisman_modo_reanudar" else None
    if not isinstance(datos,dict) or datos.get("jugador")!=j:return None
    uid=datos.get("uid")
    x=g._buscar_instancia(uid) if type(uid) is int else None
    reentrada=datos.get("reentrada")
    if (impresion(g,x)!=("titanes","4027") or x.owner!=j or x.zona is not Z.MANO
            or not _zona_segura(d.vista,x,j) or p.clave!=f"talisman_modo:{j}:{uid}"
            or not isinstance(reentrada,dict) or reentrada.get("_como_respuesta") is not True):
        return None
    m=g._marco_ambito_actual()
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.controlador!=1-j or m.clave!="activada:aho_destierra_y_castillo"
            or g._marco_por_id(m.id) is not m):
        return None
    fuente=g._buscar_instancia(m.fuente)
    if (impresion(g,fuente)!=("libertadores","2225") or fuente.uid not in d.vista.por_uid
            or fuente.zona not in _PUBLICAS or fuente.identidad_copia!=m.identidad):
        return None
    pasos=g._pasos_previstos(m)
    if (len(pasos)!=2 or pasos[0].get("v")!="desterrar"
            or pasos[1]!={"v":"desterrar_tope","params":{"n":5,"a":"rival"}}):
        return None
    tabla={
        "jugador":"Previene el efecto que afecta a tu Castillo y busca un Aliado en tu Castillo para ponerlo en tu Mano.",
        "carta":"Previene el efecto que afecta a una carta que controlas y roba una carta.",
    }
    if set(p.opciones)!={"carta","jugador"}:return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":tabla[a.eleccion]}


def _modo_tempilcahue(g,j,p,d,a):
    if p is None or p.jugador!=j or p.tipo.value!="opcion" or p.parametro!="_modo_talisman":
        return None
    paso=p.paso_pendiente
    if not isinstance(paso,dict) or paso.get("op")!="jugar_talisman_modo_reanudar":
        return None
    params=paso.get("params")
    if not isinstance(params,dict) or params.get("jugador")!=j:
        return None
    c=g._buscar_instancia(params.get("uid"))
    if not _zona_segura(d.vista,c,j) or c.owner!=j or impresion(g,c) not in {("libertadores","2011"),("titanes","4279")}:
        return None
    tabla={
        "buscar":("Buscar una carta a Mano, robar una y no jugar más cartas este turno.",0),
        "barajar":("Pagar dos Oros para barajar cartas cuyos costes sumen hasta 4 y robar dos.",2),
    }
    if a.eleccion not in p.opciones or not set(p.opciones)<=tabla.keys():
        return None
    texto,coste=tabla[a.eleccion]
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":texto,"oro_declarado_del_modo":coste}


def _modo_paso_camahueto_lib(g,j,p,d,a):
    """Paso A exacto LTD 068-157 R; solo modos ofrecidos al declarante."""
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.jugador!=j or g.quien_decide()!=j or p.tipo.value!="opcion"
            or p.privada or p.parametro!="_modo_talisman" or p.jugador_programa!=j
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    datos=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    uid=datos.get("uid") if isinstance(datos,dict) and datos.get("jugador")==j else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (not _zona_segura(d.vista,c,j) or c.owner!=j or c.zona not in (Z.MANO,Z.CEMENTERIO)
            or impresion(g,c)!=("libertadores","2074") or p.clave!=f"talisman_modo:{j}:{uid}"):
        return None
    tabla={"convertir_y_ganar":"Convierte un Aliado de coste 2 o menos en un Aliado sin habilidad y gana su control.",
           "silenciar_y_desterrar":"Una carta de coste 2 o menos pierde su habilidad y es Desterrada."}
    if not p.opciones or len(set(p.opciones))!=len(p.opciones) or not set(p.opciones)<=tabla.keys():
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":tabla[a.eleccion]}


def _modo_ataque_bandido(g,j,p,d,a):
    """Paso A de #2114, solo el asiento declarante y modos del árbitro."""
    if (p is None or p.jugador!=j or p.tipo.value!="opcion"
            or p.parametro!="_modo_talisman" or p.jugador_programa!=j
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    datos=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    uid=datos.get("uid") if isinstance(datos,dict) and datos.get("jugador")==j else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (not _zona_segura(d.vista,c,j) or c.owner!=j or impresion(g,c)!=("libertadores","2114")
            or p.clave!=f"talisman_modo:{j}:{uid}"):
        return None
    tabla={"buscar_bandido":"Busca un Bandido en tu Castillo y ponlo en Mano.",
           "jugar_arma_o_totem":"Juega un Arma o Tótem de tu Cementerio o Destierro pagando su coste."}
    if not set(p.opciones)<=tabla.keys():
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":tabla[a.eleccion]}


_PRISMA_TITANES={("titanes","4149"),("titanes","4209")}
_PRISMA_CEM_CLAVE="comienzo_vigilia:escudo_prisma_subir"
_TENSHI_CEM_CLAVE="activada:tenshi_desterrarlo_pierde_habilidad"


def _prisma_ya_publicado_por_envidia(g,j,c,datos):
    """La carta jugada es pública, sin otorgar acceso a su zona física."""
    q=datos.get("reentrada")
    if (c is None or c.zona is not Z.MANO or c.owner!=1-j or not isinstance(q,dict)
            or q.get("autorizado_por_efecto") is not True
            or q.get("sin_pagar_coste_impreso") is not True
            or q.get("origen_autorizado") is not Z.MANO):
        return False
    ev=[x for x in g.eventos_publicos() if x.get("carta")==c.uid and x.get("turno")==g.state.turno]
    if (len(ev)<3 or ev[-1].get("tipo")!="anular_jugar_control" or ev[-1].get("jugador")!=j
            or ev[-1].get("controlador")!=j):
        return False
    anulacion=ev[-2]
    uid=anulacion.get("por")
    fuente=g._buscar_instancia(uid) if type(uid) is int else None
    if (anulacion.get("tipo")!="anulacion_aplicada" or anulacion.get("destino")!="jugar"
            or anulacion.get("jugador")!=j or impresion(g,fuente)!=("titanes","4308")
            or fuente.owner!=j or fuente.zona is not Z.CEMENTERIO):
        return False
    prev=next((x for x in reversed(ev[:-2]) if x.get("tipo") in {"jugada_declarada","mover"}),{})
    return (prev.get("tipo")=="jugada_declarada" and prev.get("jugador")==c.owner
            and prev.get("origen")==Z.MANO.value and prev.get("tipo_carta")=="Talismán")


def _modo_prisma_jugado(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    datos=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    uid=datos.get("uid") if isinstance(datos,dict) and datos.get("jugador")==j else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    imp=impresion(g,c)
    if imp not in _PRISMA_TITANES or p.clave!=f"talisman_modo:{j}:{uid}":
        return None
    tabla={"este_turno":"Hasta dos cartas en juego pierden su habilidad este turno; roba dos.",
           "proximo_turno":"Hasta dos cartas en juego pierden su habilidad solo el siguiente turno; roba dos."}
    if not set(p.opciones)<=tabla.keys():
        return None
    if _zona_segura(d.vista,c,j) and c.owner==j:
        ref=d.vista.por_uid[uid]
        d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref})
        fuente={"carta":ref}
    elif _prisma_ya_publicado_por_envidia(g,j,c,datos):
        legal={"edicion":imp[0],"numero":imp[1],"nombre":"Escudo Prisma Zeta"}
        d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente_publica_de_jugada":legal})
        fuente={"fuente_publica_de_jugada":legal}
    else:
        return None
    return {"tipo":"elegir_modo",**fuente,"modo":a.eleccion,
            "descripcion":tabla[a.eleccion]}


def _cantidad_descartar_golpe_solar(g,j,p,d,a):
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.tipo.value!="opcion" or p.clave!="hasta" or p.parametro!="elige"
            or a.eleccion not in p.opciones or not set(p.opciones)<={"0","1","2"}
            or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="hasta" or paso.get("v")!="descartar" or paso.get("n")!=2:
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None):
        return None
    c=g._buscar_instancia(m.uid)
    if impresion(g,c) not in {("titanes","4026"),("titanes","4293")} or c.zona is not Z.DESTIERRO:
        return None
    n=int(a.eleccion)
    d.extra.setdefault("eleccion",{"tipo":"cantidad_descartar_golpe_solar",
                             "minimo":0,"maximo":max(map(int,p.opciones))})
    return {"tipo":"elegir_opcion","operacion":"descartar_de_tu_mano","cantidad":n,
            "descripcion":f"Descarta {n} cartas; la reducción se mide con el descarte real."}


def _cantidad_descartar_blajini_exhumar_1052(g,j,p,d,a):
    """Expose only the 0/1 quantity of the authorized Exhumar E effect."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.tipo.value!="opcion" or p.clave!="hasta" or p.parametro!="elige"
            or p.privada or p.candidatos or p.opciones!=("0","1")
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if (paso.get("op")!="hasta" or paso.get("v")!="descartar" or paso.get("n")!=1
            or any(k not in {"op","v","n","params","_jugador_continuacion",
                              "_contexto_pago_disparador_inyectado"} for k in paso)):
        return None
    # Runtime continuation keys and params added by _encadenar_restante
    # may differ from the literal DSL. Anchor the exact pending operation
    # to its own live E close token before reading the current frame.
    fin=next((x for x in p.programa_restante if isinstance(x,dict)
              and x.get("op")=="disparada_fin" and x.get("_inyectado_paso_d")),None)
    token=(fin.get("params") or {}).get("d_token") if fin is not None else None
    m=g._marco_por_id(g._marcos_disparada.get(token)) if token is not None else g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m is not g.en_curso[-1] or m.tipo!="disparada"
            or m.clave!="etb:blajini_desde_cementerio_roba_descarta"
            or not (m.en_e or m.ejecutada or token in g._paso_e_disparada_en_curso)
            or m.cancelada or m.controlador!=j):
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None or impresion(g,c)!=("dracula","1052"):
        return None
    n=int(a.eleccion)
    d.extra.setdefault("eleccion",{"tipo":"cantidad_descartar_blajini_exhumar",
                             "minimo":0,"maximo":1})
    return {"tipo":"elegir_opcion","operacion":"descartar_de_tu_mano","cantidad":n,
            "descripcion":f"Descarta {n} cartas de tu Mano."}


def _cantidad_repartir_murcielago_1035(g,j,p,d,a):
    """Only the live numeric decision of the exact #1035 E continuation."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.tipo.value!="opcion" or p.parametro!="cantidad" or p.privada
            or p.jugador!=j or p.jugador_programa!=j or p.candidatos
            or p.candidatos_etiquetas or p.orden_etiquetas or p.origenes
            or p.paso_pendiente is not None or p.al_resolver is None
            or (p.minimo,p.maximo,p.n)!=(1,1,1)
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or len(p.opciones)<2 or p.opciones!=tuple(str(k) for k in range(len(p.opciones)))):
        return None
    match=re.fullmatch(r"repartir_fuerza:([0-9]+)",p.clave)
    if match is None or not g.en_curso:
        return None
    # The callback transfers the original remainder to the next numeric
    # decision (Game.transferir_continuacion). Do not infer authority from
    # an old event or any other active frame.
    fin=next((x for x in p.programa_restante if isinstance(x,dict)
              and x.get("op")=="disparada_fin"),None)
    if fin is None or not fin.get("_inyectado_paso_d"):
        return None
    token=(fin.get("params") or {}).get("d_token")
    mid=g._marcos_disparada.get(token)
    m=g._marco_por_id(mid)
    if (not isinstance(m,MarcoHabilidad) or m is not g.en_curso[-1]
            or m.tipo!="disparada" or m.clave!="etb:murcielago_pierde_y_reparte"
            or m.controlador!=j or m.cancelada or not m.ejecutada
            or not (m.en_e or token in g._paso_e_disparada_en_curso)):
        return None
    c=g._buscar_instancia(m.fuente);obj=g._buscar_instancia(int(match[1]))
    if (c is None or impresion(g,c)!=("dracula","1035") or c.identidad_copia!=m.identidad
            or c.zona not in _PUBLICAS or c.uid not in d.vista.por_uid
            or obj is None or not obj.zona.en_juego or obj.jugador_de_juego!=j
            or g.state.tipo_efectivo(obj) is not CardType.ALIADO or obj.uid not in d.vista.por_uid):
        return None
    # Check the already-captured exact printed E program, never compute
    # budget independently. The selector's actual offered numbers are authority.
    pasos=g._pasos_previstos(m)
    formula={"tipo":"conteo","zona":"en_juego","a":"propio","filtro":"aliado"}
    previstos=[x for x in pasos if x.get("v") in {"modificar_fuerza","repartir_fuerza"}]
    if (len(previstos)!=2 or previstos[0].get("v")!="modificar_fuerza"
            or previstos[0].get("params",{}).get("signo")!="pierde"
            or previstos[0].get("params",{}).get("n")!=formula
            or previstos[0].get("params",{}).get("duracion")!="permanente"
            or previstos[0].get("params",{}).get("carta",{}).get("ref")!="aliado_oponente"
            or previstos[1].get("v")!="repartir_fuerza"
            or previstos[1].get("params")!={"n":formula,"de":"propio","duracion":"permanente"}):
        return None
    ref=d.vista.por_uid[obj.uid];src=d.vista.por_uid[c.uid]
    maximo=len(p.opciones)-1
    d.extra.setdefault("eleccion",{"tipo":"repartir_fuerza_murcielago","fuente":src,
                       "aliado_publico":ref,"minimo":0,"maximo":maximo,"etapa":"resolucion_E"})
    return {"tipo":"elegir_opcion","operacion":"asignar_fuerza","fuente":src,
            "aliado_publico":ref,"cantidad":int(a.eleccion),"restante":maximo,
            "duracion":"permanente","etapa":"resolucion_E"}


def _cantidad_robar_dracula(g,j,p,d,a):
    """Muestra la cantidad de robo de una decisión autorizada, nunca el Castillo."""
    from myl.engine.marcos import MarcoHabilidad,MarcoJugada
    if (p is None or p.jugador!=j or p.tipo.value!="opcion" or p.privada or p.candidatos
            or p.clave!=f"robar_hasta:{j}" or p.parametro!="opcion"
            or a.eleccion not in p.opciones or not g.en_curso):
        return None
    m=g.en_curso[-1]
    if p.jugador_programa!=m.controlador:
        return None
    if isinstance(m,MarcoHabilidad):
        c=g._buscar_instancia(m.fuente)
        imp=impresion(g,c)
        opciones={
            ("dracula","1001"):("etb:lobo_roba_dos_y_fuerza","lobo"),
            ("dracula","1020"):("etb:lobo_roba_dos_y_fuerza","lobo"),
            ("dracula","1005"):("activada:muma_roba_dos_proteccion","muma"),
            ("dracula","1024"):("activada:muma_roba_dos_proteccion","muma"),
        }
        modo=opciones.get(imp)
        if (modo is None or m.clave!=modo[0] or not m.en_e or m.cancelada or m.controlador!=j):
            return None
        nombre=modo[1]; max_impreso=2
    elif isinstance(m,MarcoJugada):
        c=g._buscar_instancia(m.uid)
        imp=impresion(g,c)
        if (imp not in {("dracula","1031"),("dracula","1203")}
                or not m.en_e or m.anulada or m.sin_efecto or c.identidad_copia!=m.identidad_copia):
            return None
        if imp[1]=="1031" and m.controlador!=j:
            return None
        nombre,max_impreso=(("vinculo_sangre",2) if imp[1]=="1031" else ("seduccion",3))
    else:
        return None
    if p.opciones not in tuple(tuple(str(i) for i in range(k+1)) for k in range(1,max_impreso+1)):
        return None
    n=int(a.eleccion)
    d.extra.setdefault("eleccion",{"tipo":"cantidad_robar_"+nombre,"minimo":0,"maximo":int(p.opciones[-1])})
    return {"tipo":"elegir_opcion","operacion":"robar_de_tu_castillo","cantidad":n,
            "descripcion":f"Roba {n} cartas de tu Castillo."}


def _modo_golpe_solar(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    q=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    u=q.get("uid") if isinstance(q,dict) and q.get("jugador")==j else None
    c=g._buscar_instancia(u) if type(u) is int else None
    if (impresion(g,c) not in {("titanes","4026"),("titanes","4293")}
            or c.owner!=j or p.clave!=f"talisman_modo:{j}:{u}"):
        return None
    tabla={"mano":"Juega el Aliado desde tu Mano; el descarte posterior fija la reducción.",
           "cementerio":"Declara el Aliado de tu Cementerio; el descarte posterior fija la reducción."}
    if not set(p.opciones)<=tabla.keys():
        return None
    if c.zona is Z.CASTILLO:
        # El intento ya fijó y validó la copia: sólo su controlador obtiene
        # estos modos, sin hacer visible ninguna carta adicional del Castillo.
        if not g._golpe_desde_tope_ciego(c,j):
            return None
        d.extra.setdefault("eleccion",{"tipo":"declarar_modo_tope_propio","minimo":1,"maximo":1})
        return {"tipo":"elegir_modo","origen":"tope_propio","carta_autorizada":"Golpe Solar",
                "modo":a.eleccion,"descripcion":tabla[a.eleccion]}
    if c.zona is not Z.MANO or not _zona_segura(d.vista,c,j):
        return None
    ref=d.vista.por_uid[u]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":tabla[a.eleccion]}


_MODOS_TALISMAN_TITANES_S34 = {
    ("dracula","1222"):{"anular":"Anula un Talismán de coste 2 o menos.",
                        "prevenir":"Prevén que un Aliado sea afectado por un efecto oponente."},
    ("ayd_vigilantes","41"):{"anular":"Anula un Talismán de coste 2 o menos.",
                            "prevenir":"Prevén que un Aliado sea afectado por un efecto oponente."},
    ("titanes","4080"): {
        "oro_oponente": "Declara un Oro oponente; pierde su habilidad y es Desterrado. Roba dos.",
        "hasta_2_no_oro": "Declara hasta dos cartas en juego que no sean Oro; pierden su habilidad y son Desterradas. Roba dos.",
    },
    ("titanes","4090"): {
        "bestia":"Tus Aliados ganan 1 de Fuerza.",
        "dragon":"Declara una carta de tu Cementerio: entra en Oro Pagado sin habilidad.",
        "sombra":"El oponente destierra cuatro cartas del tope de su Castillo.",
        "bestia+dragon":"Aplica Bestia y declara el Oro de Dragón.",
        "bestia+sombra":"Aplica Bestia y Sombra.",
        "dragon+sombra":"Declara el Oro de Dragón y aplica Sombra.",
        "bestia+dragon+sombra":"Aplica los efectos de las tres razas; declara el Oro de Dragón.",
    },
    ("titanes","4121"): {
        "cementerio_propio": "Declara hasta dos cartas de tu Cementerio para ponerlas en tu Línea de Apoyo como Tótems.",
        "cementerio_rival": "Declara hasta dos cartas de su Cementerio para ponerlas en tu Línea de Apoyo como Tótems.",
    },
    ("titanes","4181"): {
        "cementerio_propio": "Declara hasta dos cartas de tu Cementerio para ponerlas en tu Línea de Apoyo como Tótems.",
        "cementerio_rival": "Declara hasta dos cartas de su Cementerio para ponerlas en tu Línea de Apoyo como Tótems.",
    },
    ("titanes","4294"): {
        "fuerza_permanente": "Tus Aliados ganan 1 de Fuerza y los oponentes pierden 1, permanentemente.",
        "jugar_cementerio": "Declara una carta de tu Cementerio para jugarla reduciendo su coste en un Oro, mínimo 1.",
        "ambos": "Aplica los ajustes permanentes de Fuerza y la jugada desde tu Cementerio si hay una carta legal.",
    },
    ("titanes","4295"): {
        "desterrar_3_castillo_rival": "Busca tres cartas de nombres distintos en el Castillo oponente y Destiérralas.",
        "robar_y_no_cancelar_ataque": "Roba dos cartas. El ataque de tus Aliados no puede ser cancelado este turno.",
    },
}


_MODOS_TALISMAN_TITANES_S34[("titanes","4078")] = {
    "prevenir_afectada":"Prevén el efecto oponente sobre tu carta y roba una carta.",
    "barajar_cementerio":"Declara una carta de tu Cementerio para barajarla y roba una carta.",
    "prevenir_y_barajar":"Prevén el efecto, declara una carta de tu Cementerio para barajarla y roba una sola carta.",
}


_MODOS_TALISMAN_TITANES_S34[("titanes","4085")] = {
    "castillo_propio":"Aplica el reemplazo a Talismanes y busca un Arma en tu Castillo al resolver; juega con un Oro menos.",
    "cementerio_propio":"Declara un Arma en tu Cementerio; aplica el reemplazo a Talismanes y juégala con un Oro menos si sigue vigente.",
}


# Misma superficie para modos del árbitro que no exponen cartas del Castillo.
_MODOS_TALISMAN_TITANES_S34[("dracula","1230")] = {
    "buscar_propio": "Busca hasta dos nombres distintos en tu Castillo y destiérralos.",
    "buscar_rival": "Busca hasta dos nombres distintos en el Castillo rival y destiérralos.",
    "prevenir": "Prevén una búsqueda oponente en tu Castillo.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1121")] = {
    "tope": "Destierra dos cartas del tope del Castillo oponente.",
    "fondo": "Destierra dos cartas del fondo del Castillo oponente.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1012")] = {
    "castillo_propio": "Declara tu Castillo. Mira las tres primeras y asigna sus destinos al resolver.",
    "castillo_rival": "Declara el Castillo rival. Mira las tres primeras y asigna sus destinos al resolver.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1016")] = {
    "control": "Declara un Aliado o Tótem del que seas dueño, bajo control rival. Recupera su control y descarta cartas según su coste.",
    "fuerza": "Declara un Aliado: al final del turno gana 2 de Fuerza permanentemente e Indesterrable.",
}


_HIJOS_BONUS_EN_E = {
    "solo_buscar": "Declina el efecto adicional; se conservan las cartas ya desterradas.",
    "oro_y_robar": "Tras la busqueda, si desterraste tres o menos, elige un Oro del Destierro oponente para ponerlo en Oro Pagado y roba dos.",
    "jugar": "Tras la busqueda, si desterraste tres o menos, puedes jugar una carta no Talisman del Destierro oponente con un Oro menos, minimo 0.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1203")] = {
    "robar_y_desterrar": "Cada jugador decide cuánto Robar (hasta tres); destierra dos del Castillo rival por cada carta que el rival robe así.",
    "oro_sin_habilidad": "Cada jugador puede poner su Oro en Oro Pagado; el Oro rival entra sin habilidad por el turno.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1015")] = {
    "barajar_propio": "Declara una carta de coste 2 o menos para Barajar; el efecto final destierra cartas del fondo de tu Castillo.",
    "barajar_rival": "Declara una carta de coste 2 o menos para Barajar; el efecto final destierra cartas del fondo del Castillo rival.",
    "desterrar_propio": "Declara una carta de coste 2 o menos para Desterrar; el efecto final destierra cartas del fondo de tu Castillo.",
    "desterrar_rival": "Declara una carta de coste 2 o menos para Desterrar; el efecto final destierra cartas del fondo del Castillo rival.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1098")] = {
    "habilidad": "Un Aliado pierde su habilidad y no puede atacar ni bloquear mientras este en juego.",
    "nombrar": "Nombra una carta para que no pueda ser jugada hasta tu proximo turno.",
    "no_atacar": "No se puede atacar hasta tu proximo turno.",
    "habilidad_nombrar": "Un Aliado pierde su habilidad y no puede atacar ni bloquear mientras este en juego; nombra una carta para que no pueda ser jugada hasta tu proximo turno.",
    "habilidad_no_atacar": "Un Aliado pierde su habilidad y no puede atacar ni bloquear mientras este en juego; no se puede atacar hasta tu proximo turno.",
    "nombrar_no_atacar": "Nombra una carta para que no pueda ser jugada hasta tu proximo turno; no se puede atacar hasta tu proximo turno.",
}


_MODOS_TALISMAN_TITANES_S34[("dracula","1074")] = {
    "ataque_bloqueo": "Declara uno o mas Aliados para que ataquen o bloqueen este turno si pueden.",
    "destruir": "Declara una carta de coste 2 o menos para destruirla.",
}


def _modo_talisman_titanes_s34(g,j,p,d,a):
    # Declaración privada del propio jugador. Los modos se hacen públicos
    # solo cuando el árbitro registra la jugada en Paso A.
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    q=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    uid=q.get("uid") if isinstance(q,dict) and q.get("jugador")==j else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    tabla=_MODOS_TALISMAN_TITANES_S34.get(impresion(g,c))
    if (tabla is None or c.owner!=j or c.zona not in (Z.MANO,Z.CEMENTERIO)
            or not _zona_segura(d.vista,c,j) or p.clave!=f"talisman_modo:{j}:{uid}"
            or not set(p.opciones)<=tabla.keys()):
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":tabla[a.eleccion]}


def _modo_talisman_s34_publico_en_d(g,j,v,m,previo):
    from myl.engine.marcos import MarcoJugada
    if not isinstance(m,MarcoJugada) or m.en_e or m.coste_pagado is None:
        return None
    c=g._buscar_instancia(m.uid)
    tabla=_MODOS_TALISMAN_TITANES_S34.get(impresion(g,c))
    if tabla is None or c.identidad_copia!=m.identidad_copia:
        return None
    base=previo or contexto_respuesta_laboratorio(g,j,v)
    if not base or base.get("tipo")!="jugada_publica":
        return None
    ev=[e for e in g.eventos_publicos() if e.get("carta")==m.uid
        and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno]
    ix=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"),None)
    if ix is None:
        return None
    modo=next((e.get("modo") for e in ev[ix+1:] if e.get("tipo")=="talisman_modo_elegido"),None)
    return {**base,"modo":modo} if modo in tabla else None


def _modo_tope_ciego_play(g,j,p,d,a):
    if (p is None or not p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.clave!=f"liberar_tope_ciego_decidir:{j}"
            or p.parametro!="liberar_tope_ciego" or a.eleccion not in p.opciones):
        return None
    ctx=p.contexto_paso_pendiente or {}
    cand=(ctx.get("alternativas_tope_ciego") or {}).get(a.eleccion)
    u=ctx.get("tope_ciego_uid")
    c=g._buscar_instancia(u) if type(u) is int else None
    cast=g.state.jugadores[j].castillo
    if (cand is None or cand.uid!=u or cand.tipo is not A.JUGAR_CARTA
            or c is None or not cast or cast[0] is not c or c.owner!=j
            or c.zona is not Z.CASTILLO or c.identidad_copia!=ctx.get("tope_ciego_identidad")):
        return None
    carta=g.db.get(c.def_id)
    d.extra["eleccion"]={"tipo":"elegir_como_jugar_tope","minimo":1,"maximo":1,
                          "carta_autorizada":{"nombre":carta.nombre,"edicion":impresion(g,c)[0],
                            "numero":carta.numero,"tipo":carta.tipo.value,
                            "coste_impreso":carta.coste_oro,"texto_impreso":texto_impreso_efectivo(g,carta)[:680]}}
    out=_ficha_jugada(g,j,d,cand,tope_ciego=c)
    if out is None:
        return None
    return {**out,"tipo":"elegir_como_jugar_tope","origen":"tope_propio","opcion":a.eleccion}


def _modo_senal_bestia_c47(g,j,p,d,a):
    """DRAC080-109 C #1099: la eleccion de modo exacta del arbitro en A."""
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa!=j
            or p.privada or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    q=paso.get("params") if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else None
    uid=q.get("uid") if isinstance(q,dict) and q.get("jugador")==j else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    tabla={
        "perder_fuerza_bloquear_robar":"Un Aliado pierde 3 de Fuerza, debe bloquear este turno y Robas una carta.",
        "furia_tope_castillos":"Tus Aliados ganan Furia y no se puede Botar ni Desterrar mas de diez cartas de cada Castillo este turno.",
    }
    if (c is None or impresion(g,c)!=("dracula","1099") or c.owner!=j
            or c.zona is not Z.MANO or not _zona_segura(d.vista,c,j)
            or p.clave!=f"talisman_modo:{j}:{uid}" or not p.opciones
            or len(set(p.opciones))!=len(p.opciones) or not set(p.opciones)<=tabla.keys()):
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":tabla[a.eleccion]}


def _modo_rayo_penetrante(g,j,p,d,a):
    """Solo presenta modo y Cementerio elegidos en el Paso A público."""
    if (p is None or p.jugador!=p.jugador_programa or p.jugador!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else {}
    uid=q.get("uid");c=g._buscar_instancia(uid) if type(uid) is int else None
    if (impresion(g,c) not in {("titanes","4145"),("titanes","4205")}
            or not _zona_segura(d.vista,c,j) or c.owner!=j
            or q.get("jugador")!=j or p.clave!=f"talisman_modo:{j}:{uid}"):
        return None
    tabla={
       "desterrar_c2_y_cementerio":("coste_2", "propio",
           "Destierra una carta de coste 2 o menos. Baraja y/o destierra hasta tres cartas de tu Cementerio."),
       "desterrar_c2_y_cementerio_rival":("coste_2", "rival",
           "Destierra una carta de coste 2 o menos. Baraja y/o destierra hasta tres cartas del Cementerio rival."),
       "desterrar_c3_mas_rival_roba":("coste_3", None,
           "Destierra una carta rival de coste 3 o más. El oponente roba una carta."),
    }
    if not set(p.opciones)<=tabla.keys():
        return None
    modo,lado,texto=tabla[a.eleccion]
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"modo_impreso":modo,
            **({"cementerio":lado} if lado is not None else {}),"descripcion":texto}


def _modo_aniquilar_titanes(g,j,p,d,a):
    if (p is None or p.jugador!=p.jugador_programa or p.jugador!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    q=paso.get("params",{}) if isinstance(paso,dict) and paso.get("op")=="jugar_talisman_modo_reanudar" else {}
    u=q.get("uid");c=g._buscar_instancia(u) if type(u) is int else None
    if (not g._es_aniquilar_titanes_ignis(c) or c.owner!=j or q.get("jugador")!=j
            or p.clave!=f"talisman_modo:{j}:{u}"):
        return None
    tabla={"destruir":"Destruye una carta oponente de coste 2 o menos.",
           "barajar_sin_habilidad":"Baraja una carta sin habilidad que no sea Oro."}
    if not set(p.opciones)<=tabla.keys():
        return None
    if _zona_segura(d.vista,c,j):
        desc={"carta":d.vista.por_uid[u]}
    elif (c.zona is Z.CASTILLO and q.get("reentrada",{}).get("autorizado_por_efecto") is True
            and q.get("reentrada",{}).get("permitir_objetivos_efecto") is True
            and any(ev.get("tipo")=="mostrar_carta" and ev.get("uid")==u
                    and ev.get("jugador")==j and ev.get("turno")==g.state.turno
                    and ev.get("zona_origen")==Z.CASTILLO.value and ev.get("publica") is True
                    and ev.get("motivo")=="buscar_con_filtro" for ev in g.eventos_publicos())):
        imp=impresion(g,c)
        desc={"fuente_publica_de_jugada":{"nombre":"Aniquilar Titanes","edicion":imp[0],"numero":imp[1]}}
    else:
        return None
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo",**desc,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo",**desc,"modo":a.eleccion,"descripcion":tabla[a.eleccion]}


def _indibi_pagado_en_d(g,j,v,m):
    """Proyecta el Oro que se vio pagar, nunca su posición oculta posterior."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.clave!="activada:amuleto_indibi_barajar_mas1_destierro"
            or not 1<=len(m.objetivos)<=2 or any(x.get("ref")!="aliados" for x in m.objetivos)):
        return None
    ev=list(g.eventos_publicos())
    act=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
              and ev[i].get("carta")==m.fuente and ev[i].get("jugador")==m.controlador
              and ev[i].get("clave")==m.clave and ev[i].get("turno")==g.state.turno),None)
    if act is None:
        return None
    prev=ev[:act]
    pago=next((i for i in range(len(prev)-1,-1,-1) if prev[i].get("tipo")=="coste_accion"
               and prev[i].get("accion")=="barajar" and prev[i].get("cartas")==[m.fuente]
               and prev[i].get("n")==1 and prev[i].get("jugador")==m.controlador
               and prev[i].get("turno")==g.state.turno),None)
    if pago is None or not any(e.get("tipo")=="mover" and e.get("identidad_publica") is True
                              and e.get("def_id")==60099 and e.get("carta")==m.fuente
                              and e.get("controlador_previo")==m.controlador and e.get("razon")=="coste_barajar"
                              and e.get("de") in {Z.RESERVA_ORO.value,Z.ORO_PAGADO.value}
                              and e.get("a")==Z.CASTILLO.value for e in prev[pago+1:]):
        return None
    declaracion=next((e for e in ev[act+1:] if e.get("tipo")=="objetivos_declarados"
                      and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
                      and e.get("carta")==m.fuente and e.get("clave")==m.clave),{})
    if not declaracion:
        return None
    ref=objetivos_publicos_capturados(g,v,m.objetivos,declaracion)
    return {"tipo":"habilidad_publica","nombre":"Amuleto Indibi","edicion":"titanes","numero":"4099",
            "asiento":m.controlador,"motivo_publico":"activada_de_oro_barajado_como_coste",
            "modo":"ganar_uno_y_desterrar_dano_de_combate_por_turno",
            "coste_publico_pagado":{"accion":"barajar","fuente_publica":"Amuleto Indibi","n":1,"oro":0},
            "objetivos_publicos":ref,"objetivos_publicos_vencidos":len(m.objetivos)-len(ref)}


_HUITZILIN_1129="activada:huitzilin_cancelar_habilidad"


def _huitzilin_publica_pagada_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!=_HUITZILIN_1129 or len(m.objetivos)!=1):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or c.zona is not Z.CASTILLO or c.uid in v.por_uid
            or impresion(g,c)!=("dracula","1129")):
        return None
    cap=m.objetivos[0]
    if type(cap) is not dict or cap.get("ref")!="habilidad" or type(cap.get("marco")) is not int:
        return None
    obj=g._marco_por_id(cap["marco"])
    if (not isinstance(obj,MarcoHabilidad) or obj is m or obj.en_e or obj.cancelada
            or obj.fuente!=cap.get("uid")):
        return None
    # Evidence from the public stream only, not current Castle contents.
    ev=list(g.eventos_publicos())
    acts=[i for i,e in enumerate(ev) if e.get("tipo")=="habilidad_activada"
        and e.get("carta")==m.fuente and e.get("jugador")==m.controlador
        and e.get("clave")==m.clave and e.get("turno")==g.state.turno]
    if not acts:return None
    act=acts[-1]
    pay=next((i for i in range(act-1,-1,-1) if ev[i].get("tipo")=="coste_accion"),None)
    if pay is None:return None
    b=ev[pay]
    if (b.get("accion")!="barajar" or b.get("cartas")!=[m.fuente] or b.get("n")!=1
            or b.get("jugador")!=m.controlador or b.get("turno")!=g.state.turno):
        return None
    movers=[e for e in ev[pay+1:act] if e.get("tipo")=="mover" and e.get("carta")==m.fuente
        and e.get("identidad_publica") is True and e.get("def_id")==c.def_id
        and e.get("controlador_previo")==m.controlador and e.get("turno")==g.state.turno
        and e.get("razon")=="coste_barajar" and e.get("de")==Z.RESERVA_ORO.value
        and e.get("a")==Z.CASTILLO.value]
    if len(movers)!=1:return None
    anuncio=next((e for e in ev[act+1:] if e.get("tipo")=="objetivos_declarados"
        and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
        and e.get("carta")==m.fuente and e.get("clave")==m.clave),None)
    if anuncio is None:return None
    if not any(type(q) is dict and q.get("ref")=="habilidad" and q.get("uid")==obj.fuente
               and q.get("zona")==cap.get("zona") for q in anuncio.get("objetivos",())):
        return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,anuncio)
    # A live skill can survive the disappearance of its card. Do not label
    # that skill expired or expose a substitute handle. For this audit the
    # intended parent (Templo) is public; other cases safely omit a ref.
    return {"tipo":"habilidad_publica","nombre":"HUITZILIN","edicion":"dracula",
            "numero":"1129","asiento":m.controlador,"modo":"cancelar_habilidad",
            "motivo_publico":"activada_fuente_visible_barajada_como_coste",
            "coste_publico_pagado":{"accion":"barajar","fuente_publica":"HUITZILIN","n":1,"oro":0},
            "objetivos_publicos":refs,"objetivo_tipo":"habilidad_en_curso",
            "objetivos_publicos_no_referenciables":1-len(refs),
            "descripcion":"Cancelar la habilidad elegida; esa habilidad no puede volver a utilizarse este turno."}


def _ficha_huitzilin_1129(g,j,d,a,p,c,act):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j or not g.elecciones
            or g.elecciones[0] is not p or c.zona is not Z.RESERVA_ORO
            or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid
            or a.sin_coste or a.seleccion_oro_virtual is not None or a.uids
            or act.get("clave")!=_HUITZILIN_1129 or act.get("opcion") is not None
            or act.get("coste")!={"tipo":"accion","accion":"barajar","fuente":True}
            or act.get("respuesta")!={"categoria":"cancelar"}
            or act.get("objetivos_declaracion")!=[{"clave":"habilidad","clase":"habilidad_en_curso","de":"cualquiera"}]
            or act.get("programa")!=[{"v":"cancelar","params":{"carta":{"ref":"habilidad"},"no_reutilizable":True}}]
            or act.get("condiciones")!=[{"tipo":"fuente_en_zona","zonas":["reserva_oro"]}]):
        return None
    target=g._marco_por_id(p.marco)
    if not isinstance(target,MarcoHabilidad) or target.en_e or target.cancelada:
        return None
    ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,d.vista)
    if not ctx or ctx.get("tipo")!="habilidad_publica":
        return None
    d.extra.setdefault("responde_a",ctx)
    return {"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],"ventana":"responder",
            "modo":"cancelar_habilidad","objetivo_publico":ctx,
            "coste_declarado":{"oro_declarado":0,"accion":"barajar_esta_carta"},
            "descripcion":"Baraja este Oro para cancelar una habilidad; no puede volver a utilizarse este turno."}


def _akari_publica_pagada_en_d(g,j,v,m):
    # Una fuente pública que se Baraja a sí misma sigue siendo identificable
    # para esa respuesta. No reconstruir su lugar ni otras cartas de Castillo.
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.clave!=_AKARI_ACTIVADA or len(m.objetivos)!=1
            or m.objetivos[0].get("ref") not in {"jugada","accion"}):
        return None
    eventos=list(g.eventos_publicos())
    act=next((i for i in range(len(eventos)-1,-1,-1) if eventos[i].get("tipo")=="habilidad_activada"
        and eventos[i].get("carta")==m.fuente and eventos[i].get("jugador")==m.controlador
        and eventos[i].get("clave")==m.clave and eventos[i].get("turno")==g.state.turno),None)
    if act is None:
        return None
    pago=next((i for i in range(act-1,-1,-1) if eventos[i].get("tipo")=="coste_accion"),None)
    if pago is None:
        return None
    b=eventos[pago]
    if (b.get("accion")!="barajar" or b.get("cartas")!=[m.fuente] or b.get("n")!=1
            or b.get("jugador")!=m.controlador or b.get("turno")!=g.state.turno):
        return None
    origen=next((e for e in reversed(eventos[pago+1:act]) if e.get("tipo")=="mover"
        and e.get("carta")==m.fuente and e.get("identidad_publica") is True
        and e.get("def_id") in (60013,60023) and e.get("controlador_previo")==m.controlador
        and e.get("razon")=="coste_barajar" and e.get("de")==Z.LINEA_DEFENSA.value
        and e.get("a")==Z.CASTILLO.value),None)
    if origen is None:
        return None
    c=next((e for e in eventos[act+1:] if e.get("tipo")=="objetivos_declarados"
         and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
         and e.get("carta")==m.fuente and e.get("clave")==m.clave),{})
    refs=objetivos_publicos_capturados(g,v,m.objetivos,c)
    return {"tipo":"habilidad_publica","nombre":"Almirante Akari","edicion":"titanes",
            "numero":str(origen["def_id"]-56000),"asiento":m.controlador,
            "modo":"anular" if m.objetivos[0].get("ref")=="jugada" else "prevenir",
            "motivo_publico":"activada_fuente_visible_barajada_como_coste",
            "coste_publico_pagado":{"accion":"barajar","fuente_publica":"Almirante Akari","n":1,"oro":0},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":1-len(refs)}


def _acabar_envidia_en_d(g,j,v,m):
    """Una carta revelada en la jugada no publica la otra Mano."""
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.en_e or m.tipo!="disparada"
            or m.clave!=f"al_ser_anulado:{m.fuente}"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("titanes","4031") or c.owner!=m.controlador
            or c.zona is not Z.MANO or c.identidad_copia!=m.identidad):
        return None
    ev=[e for e in g.eventos_publicos() if e.get("carta")==c.uid and e.get("turno")==g.state.turno]
    x=next((e for e in reversed(ev) if e.get("tipo") in {"jugada_anulada","jugada_declarada","mover"}),{})
    u=x.get("por")
    envidia=g._buscar_instancia(u) if type(u) is int and u in v.por_uid else None
    if (x.get("tipo")!="jugada_anulada" or x.get("destino")!="jugar" or x.get("jugador")!=m.controlador
            or x.get("origen")!=Z.MANO.value or impresion(g,envidia)!=("titanes","4308")
            or envidia.zona is not Z.CEMENTERIO or envidia.owner==m.controlador):
        return None
    previo=next((e for e in reversed(ev[:ev.index(x)]) if e.get("tipo") in {"jugada_declarada","mover"}),{})
    if (previo.get("tipo")!="jugada_declarada" or previo.get("jugador")!=m.controlador
            or previo.get("origen")!=Z.MANO.value):
        return None
    return {"tipo":"habilidad_publica","nombre":"Acabar la Esperanza","edicion":"titanes","numero":"4031",
            "asiento":m.controlador,"motivo_publico":"al_ser_anulado_por_envidia",
            "fuente_publica_de_jugada":{"edicion":"titanes","numero":"4031","nombre":"Acabar la Esperanza"},
            "envidia_publica":v.por_uid[u],"modo":"generar_un_oro_y_robar_una",
            "objetivos_publicos":[],"genera_oro":1,"roba":1}


def _prisma_modo_publico_en_d(g,j,v,m,previo):
    from myl.engine.marcos import MarcoJugada
    if not isinstance(m,MarcoJugada) or m.en_e:
        return None
    c=g._buscar_instancia(m.uid)
    if impresion(g,c) not in _PRISMA_TITANES:
        return None
    ctx=previo or contexto_respuesta_laboratorio(g,j,v)
    if not ctx:
        return None
    ev=[e for e in g.eventos_publicos() if e.get("carta")==m.uid
        and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno]
    ix=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"),None)
    if ix is None:
        return None
    modo=next((e.get("modo") for e in ev[ix+1:] if e.get("tipo")=="talisman_modo_elegido"),None)
    if modo not in {"este_turno","proximo_turno"}:
        return None
    return {**ctx,"modo":modo}


_HANTA_CEM="fase_final:hanta_destierra_cementerio_por_armas"


def _modo_fision_fase_final(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:fision_nuclear_barajar_o_robar"
            or a.eleccion not in p.opciones or not set(p.opciones)<={"barajar","robar"}
            or j==g.state.turno_de):
        return None
    op=p.paso_pendiente
    params=op.get("params") if isinstance(op,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if impresion(g,c) not in {("titanes","4269")}:
        return None
    # El nombre sólo proviene de una activación ya anunciada por un
    # Talismán público en Destierro. Nunca reconstruye posición oculta.
    if not any(e.get("tipo")=="retardado_programado" and e.get("jugador")==j
               and e.get("carta")==uid and e.get("clave")=="fision_nuclear_fase_final"
               for e in g.eventos_publicos()):
        return None
    ficha={"tipo":"elegir_modo","fuente_publica":"Fisión Nuclear","modo":a.eleccion,
           "descripcion":("Baraja una carta en juego de coste impreso 2 o menos."
                          if a.eleccion=="barajar" else "Roba dos cartas.")}
    if c.zona is Z.DESTIERRO and uid in d.vista.por_uid:
        ficha["carta"]=d.vista.por_uid[uid]
    return ficha


def _modo_hanta_cementerio(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:{_HANTA_CEM}"
            or a.eleccion not in p.opciones or not set(p.opciones)<={"propio","rival"}):
        return None
    paso=p.paso_pendiente
    params=paso.get("params") if isinstance(paso,dict) else None
    uid=params.get("fuente_uid") if isinstance(params,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (impresion(g,c)!=("titanes","4062") or not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],
            "modo":"hanta_desterrar_"+a.eleccion,
            "descripcion":"Declara el Cementerio "+a.eleccion+"; luego fija sus cartas públicas."}


def _fision_publica_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!="retardado:fision_nuclear_fase_final"):
        return None
    c=g._buscar_instancia(m.fuente)
    ed=impresion(g,c)
    if ed not in {("titanes","4269")}:
        return None
    if not any(e.get("tipo")=="retardado_programado" and e.get("jugador")==m.controlador
               and e.get("carta")==m.fuente and e.get("clave")=="fision_nuclear_fase_final"
               for e in g.eventos_publicos()):
        return None
    acciones=g._pasos_previstos(m)
    if len(acciones)!=1:
        return None
    paso=acciones[0];params=paso.get("params") or {};modo=paso.get("v")
    if modo=="barajar":
        ref=params.get("carta")
        if not isinstance(ref,dict) or ref.get("ref")!="objetivo" or len(m.objetivos)!=1:
            return None
    elif modo!="robar" or params.get("n")!=2 or m.objetivos:
        return None
    declaracion=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="objetivos_declarados"
        and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador and e.get("carta")==m.fuente
        and e.get("clave")=="fision_nuclear_barajar_o_robar"),{})
    refs=objetivos_publicos_capturados(g,v,m.objetivos,declaracion)
    ficha={"tipo":"habilidad_publica","nombre":"Fisión Nuclear","edicion":ed[0],"numero":ed[1],
           "asiento":m.controlador,"motivo_publico":"diferido_fase_final_rival","modo":modo,
           "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}
    if c.zona is Z.DESTIERRO and c.uid in v.por_uid:
        ficha["fuente"]=v.por_uid[c.uid]
    return ficha


def _hanta_cementerio_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!=_HANTA_CEM):
        return None
    c=g._buscar_instancia(m.fuente)
    if impresion(g,c)!=("titanes","4062") or c.uid not in v.por_uid or not c.zona.en_juego:
        return None
    acciones=g._pasos_previstos(m)
    paso=acciones[0] if len(acciones)==1 else {}
    ref=(paso.get("params") or {}).get("carta")
    if paso.get("v")!="desterrar" or not isinstance(ref,dict):
        return None
    ranura=ref.get("_ranura") or {}
    lado=ranura.get("de")
    if (lado not in ("propio","rival") or ref.get("ref")!=f"hanta_cementerio_{lado}"
            or any(x.get("ref")!=ref.get("ref") for x in m.objetivos)):
        return None
    evento=next((e for e in reversed(g.eventos_publicos())
                 if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
                 and e.get("jugador")==m.controlador and e.get("carta")==m.fuente
                 and e.get("clave")==m.clave),{})
    if not evento and m.objetivos:
        return None
    objetivos=objetivos_publicos_capturados(g,v,m.objetivos,evento)
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Hanta el Samurai","edicion":"titanes","numero":"4062","fuente":v.por_uid[c.uid],
            "motivo_publico":"fase_final","modo":"hanta_desterrar_"+lado,
            "objetivos_publicos":objetivos,"objetivos_publicos_vencidos":len(m.objetivos)-len(objetivos)}


# Sólo las impresiones y habilidades auditadas. Se muestra asiento, no carta del Castillo.
_DR_CASTILLOS_PUBLICOS = {
    "etb:barachiel_convierte_tope_en_oro": ("1038","barachiel_castillo","poner_en_juego","oro",None),
    "etb:blajini_un_jugador_bota_y_sube": ("1052","blajini_quien_bota","botar",None,3),
    "etb:poveglia_convierte_tope": ("1106","poveglia_castillo_etb","poner_en_juego","aliado",2),
    "salida:poveglia_convierte_tope": ("1106","poveglia_castillo_salida","poner_en_juego","aliado",2),
    "etb:craneos_vivos_dos_tipos": ("1235","craneos_vivos_castillo","mostrar",None,2),
    "activada:bistritz_convierte_tope": ("1083",None,"poner_en_juego","aliado",4),
    "activada:ransom_vigilia_aliado2": ("1236",None,"poner_en_juego","aliado",2),
}


def _dr_castillo_lado(paso, spec):
    _,_,verbo,tipo,n=spec
    if paso.get("v")!=verbo:
        return None
    p=paso.get("params") or {}
    if verbo=="poner_en_juego":
        conversion=p.get("conversion") or {}
        if p.get("desde")!="tope_castillo" or p.get("n")!=1 or conversion.get("a")!=tipo:
            return None
        if n is not None and conversion.get("fuerza")!=n:
            return None
        return p.get("alcance") if p.get("alcance") in ("propio","rival") else None
    if verbo=="botar":
        return p.get("a") if p.get("n")==n and p.get("a") in ("propio","rival") else None
    if verbo=="mostrar":
        req=p.get("requisitos")
        if not isinstance(req,list) or len(req)!=1 or req[0].get("n")!=n or req[0].get("distinto")!="tipo":
            return None
        return p.get("de") if p.get("de") in ("propio","rival") else None
    return None


def _modo_dr_castillo_disparada(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion" or p.parametro!="elige"
            or a.eleccion not in p.opciones or set(p.opciones)!={"propio","rival"}):
        return None
    candidates=[(k,q) for k,q in _DR_CASTILLOS_PUBLICOS.items() if q[1]==p.clave]
    if len(candidates)!=1:
        return None
    key,spec=candidates[0]
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre":
        return None
    ramas={x.get("clave"):x.get("pasos") for x in paso.get("opciones",()) if isinstance(x,dict)}
    if set(ramas)!={"propio","rival"}:
        return None
    uid=None
    for lado,acciones in ramas.items():
        if (not isinstance(acciones,list) or len(acciones)<2
                or acciones[0].get("op")!="paso_d_disparada"
                or _dr_castillo_lado(acciones[1],spec)!=lado):
            return None
        q=acciones[0].get("params") or {}
        c=g._buscar_instancia(q.get("d_fuente"))
        visible_salida=(key=="salida:poveglia_convierte_tope" and c is not None
                         and c.zona in (Z.CEMENTERIO,Z.DESTIERRO))
        if (c is None or q.get("d_controlador")!=j or q.get("d_clave")!=key
                or impresion(g,c)!=("dracula",spec[0])
                or (not visible_salida and (not c.zona.en_juego or c.identidad_copia!=q.get("d_identidad")))
                or c.uid not in d.vista.por_uid
                or (uid is not None and c.uid!=uid)):
            return None
        uid=c.uid
    lado=a.eleccion
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_castillo","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":"castillo_"+lado,
            "castillo_asiento":j if lado=="propio" else 1-j,
            "descripcion":f"Declara el Castillo {lado} antes de responder."}


def _modo_dr_castillo_activada(g,c,act):
    # C155: public printed modes of the actual Totem, not Estaca loans.
    # The arbiter has already offered the action, including current quota.
    if (impresion(g,c)==("dracula","1033") and c.zona is Z.LINEA_APOYO
            and c.jugador_de_juego==g.quien_decide()
            and g.state.tipo_efectivo(c) is CardType.TOTEM
            and act.get("clave")=="activada:castillo_dracula_pagar_oro_tres_modos"
            and act.get("una_vez_por_turno") is True
            and act.get("coste")=={"tipo":"oro","n":1}
            and not act.get("objetivos_declaracion")):
        modo=act.get("opcion")
        programa=act.get("programa")
        if modo=="sin_dano_combate" and programa==[{"v":"suprimir_dano","params":{"via":"combate","alcance":"controlador","vigencia":"inicio_turno_propio"}}]:
            return "Paga un Oro para no recibir dano de combate hasta tu proximo turno."
        if modo=="inmune_oponentes" and programa==[{"v":"proteger_jugador","params":{"duracion":"proximo_turno"}}]:
            return "Paga un Oro para no ser afectado por efectos oponentes hasta tu proximo turno."
        if modo=="bota_cinco" and programa==[{"v":"botar","params":{"n":5,"a":"rival"}}]:
            return "Paga un Oro para que tu oponente Bote cinco cartas."
        return None
    spec=_DR_CASTILLOS_PUBLICOS.get(act.get("clave"))
    if (spec is None or spec[1] is not None or impresion(g,c)!=("dracula",spec[0])
            or not c.zona.en_juego or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or len(act.get("programa") or ())!=1):
        return None
    lado=_dr_castillo_lado(act["programa"][0],spec)
    if lado is None or lado!=act.get("opcion"):
        return None
    return f"Declara el Castillo {lado} para convertir su primera carta al resolver, sin mirarla ahora."


def _dr_castillo_contexto_D(g,j,p,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.en_e or m.cancelada
            or not ctx or ctx.get("tipo")!="habilidad_publica"):
        return None
    spec=_DR_CASTILLOS_PUBLICOS.get(m.clave)
    c=g._buscar_instancia(m.fuente)
    visible_salida=(m.clave=="salida:poveglia_convierte_tope" and c is not None
                     and c.zona in (Z.CEMENTERIO,Z.DESTIERRO))
    if (spec is None or c is None or impresion(g,c)!=("dracula",spec[0])
            or (not visible_salida and (not c.zona.en_juego or c.identidad_copia!=m.identidad))
            or c.uid not in v.por_uid):
        return None
    pasos=g._pasos_previstos(m)
    lado=_dr_castillo_lado(pasos[0],spec) if pasos else None
    if lado is None and m.tipo=="disparada" and p.marco==m.id:
        # El marco conserva el constructor original. La rama ya escogida está
        # en la continuación del mismo D, después de su marcador de Paso E.
        resta=p.programa_restante
        if (len(resta)>=2 and resta[0].get("op")=="disparada_paso_e"
                and resta[0].get("_inyectado_paso_d") is True):
            pieza=resta[1]
            datos=pieza.get("params",{})
            if (datos.get("fuente_uid")==c.uid and datos.get("clave_disparador")==m.clave
                    and pieza.get("_jugador_continuacion")==m.controlador):
                campos={k:x for k,x in datos.items() if k not in
                        ("fuente_uid","clave_disparador","fuente","coste_disparador")}
                lado=_dr_castillo_lado({"v":pieza.get("v"),"params":campos},spec)
    if lado is None:
        return None
    return {**ctx,"modo":"castillo_"+lado,
            "castillo_asiento":m.controlador if lado=="propio" else 1-m.controlador}


_BLAJINI_CASTILLO_FOCAL = {
    "etb:blajini_un_jugador_bota_y_sube",
    "salida:blajini_un_jugador_bota_y_sube",
}


def _modo_blajini_castillo_focal(g,j,p,d,a):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in ("propio","rival")
            or a.eleccion not in p.opciones or set(p.opciones)!={"propio","rival"}):
        return None
    paso=p.paso_pendiente or {}
    datos=paso.get("params") or {}
    uid=datos.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int else None
    clave=next((k for k in _BLAJINI_CASTILLO_FOCAL
                if p.clave==f"habilidad_modo:{j}:{k}"),None)
    if (c is None or clave is None or impresion(g,c)!=("dracula","1052")
            or (not c.zona.en_juego and not (clave.startswith("salida:")
                    and c.zona in (Z.CEMENTERIO,Z.DESTIERRO)))
            or uid not in d.vista.por_uid):
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_castillo","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":"castillo_"+a.eleccion,
            "castillo_asiento":j if a.eleccion=="propio" else 1-j,
            "descripcion":"Declara que jugador Bota tres cartas."}


def _blajini_contexto_focal_D(g,j,p,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
            or m.clave not in _BLAJINI_CASTILLO_FOCAL or m.en_e or m.cancelada
            or not ctx or ctx.get("tipo")!="habilidad_publica"
            or p.marco!=m.id or g.quien_decide()!=j):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1052")
            or (not c.zona.en_juego and not (m.clave.startswith("salida:")
                 and c.zona in (Z.CEMENTERIO,Z.DESTIERRO)))
            or c.uid not in v.por_uid):
        return None
    pasos=g._pasos_previstos(m)
    if not pasos or pasos[0].get("v")!="botar":return None
    d=pasos[0].get("params") or {}
    lado=d.get("a")
    if d.get("n")!=3 or lado not in ("propio","rival"):
        return None
    return {**ctx,"modo":"castillo_"+lado,
            "castillo_asiento":m.controlador if lado=="propio" else 1-m.controlador}


def _modo_novias_castillo(g,j,p,d,a):
    """Paso A: referencia al Castillo elegido, nunca la carta del fondo."""
    claves={"etb:novias_destierra_fondo","ataque:novias_destierra_fondo"}
    if (p is not None and p.clave in {f"habilidad_modo:{j}:{k}" for k in claves}
            and p.tipo.value=="opcion" and p.jugador==j and not p.privada
            and p.parametro=="modo" and a.eleccion in p.opciones
            and set(p.opciones)=={"propio","rival"}):
        paso=p.paso_pendiente
        param=paso.get("params") or {} if isinstance(paso,dict) else {}
        uid=param.get("fuente_uid")
        c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
        if (impresion(g,c)==("dracula","1071") and c.zona.en_juego
                and c.jugador_de_juego==j):
            ref=d.vista.por_uid[uid]
            d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,
                     "contexto":"elige un Castillo sin ver la carta del fondo"})
            return {"tipo":"elegir_modo","carta":ref,"modo":"castillo_"+a.eleccion,
                    "descripcion":"Destierra una carta del fondo del Castillo "+a.eleccion+"."}
        return None
    if (p is None or p.tipo.value!="opcion" or p.jugador!=j or p.privada
            or p.clave!="novias_castillo" or p.parametro!="elige"
            or set(p.opciones)!={"propio","rival"} or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente
    if not isinstance(paso,dict) or paso.get("op")!="elegir_entre":
        return None
    opciones=paso.get("opciones") or ()
    ramas={o.get("clave"):o.get("pasos") for o in opciones if isinstance(o,dict)}
    if set(ramas)!={"propio","rival"}:
        return None
    fuente=None
    for k in ("propio","rival"):
        pasos=ramas[k]
        esperado={"v":"desterrar","params":{"n":1,"a":"controlador" if k=="propio" else "rival",
                  "zonas":["fondo_castillo"]}}
        if k=="rival":
            esperado["params"]["afecta_jugador"]=True
        if (not isinstance(pasos,list) or len(pasos)!=2
                or pasos[0].get("op")!="paso_d_disparada" or pasos[1]!=esperado):
            return None
        x=pasos[0].get("params",{})
        if x.get("d_controlador")!=j or x.get("d_clave") not in {"etb:novias_destierra_fondo","ataque:novias_destierra_fondo"}:
            return None
        c=g._buscar_instancia(x.get("d_fuente"))
        if (c is None or impresion(g,c)!=("dracula","1071") or not c.zona.en_juego
                or c.uid not in d.vista.por_uid or c.identidad_copia!=x.get("d_identidad")):
            return None
        if fuente is not None and c.uid!=fuente:
            return None
        fuente=c.uid
    ref=d.vista.por_uid[fuente]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,
          "contexto":"elige un Castillo antes de la respuesta; la carta del fondo no se mira"})
    return {"tipo":"elegir_modo","carta":ref,"modo":"castillo_"+a.eleccion,
            "descripcion":"Destierra una carta del fondo del Castillo "+a.eleccion+"."}


def _cantidad_angel2098(g,j,p,d,a):
    if (p is None or p.tipo.value!="opcion" or p.jugador!=j
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or a.eleccion not in ("0","1")):
        return None
    paso=p.paso_pendiente or {}
    x=paso.get("params") or {}
    if paso.get("op")!="jugar_destruir_reanudar" or "copia_angel" not in x:
        return None
    from myl.engine.libertadores_costes import angel
    c=g._buscar_instancia(x.get("uid"))
    if (not angel(g,c) or c.owner!=j or c.identidad_copia!=x["copia_angel"]
            or c.uid not in d.vista.por_uid or x.get("jugador")!=j):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"coste_de_jugada","fuente":ref,
        "contexto":"Elige si Destruir una carta que controlas para reducir el coste en dos Oros."})
    return {"tipo":"elegir_opcion","fuente":ref,"cantidad":int(a.eleccion),
            "operacion":"reducir_coste_destruyendo_carta",
            "nombre":"Destruir una carta" if a.eleccion=="1" else "Pagar sin Destruir"}


def _operacion_cartas(p):
    etiqueta=p.clave.split(":",1)[0]
    return {
        "habilidad_objetivo":"declarar_objetivo_habilidad",
        "talisman_objetivo":"declarar_objetivo_talisman",
        "pago_oro_fisico":"pagar_oro_fisico_en_declaracion",
        "peaje_jugar":"pagar_peaje_de_jugar_desde_mano",
        "monjas_orden_jugar":"declarar_orden_de_totems_de_monjas",
        "valva_totems_para_coste":"elegir_totems_a_destruir_como_coste",
        "angel_carta_para_coste":"elegir_carta_controlada_a_destruir_como_coste",
        "descartar":"descartar",
        "barajar":"barajar",
        "desterrar":"desterrar",
        "mostrar":"mostrar",
        "destruir":"destruir",
        "buscar":"buscar",
        "poner_en_castillo":"poner_en_castillo",
        "subir":"subir",
    }.get(etiqueta,"elegir_cartas")


def _ficha_cartas(p,v,a):
    if p is None or p.tipo.value!="cartas" or p.candidatos_etiquetas:
        return None
    if not all(x in v.por_uid for x in (*p.candidatos,*p.eleccion_uids,*a.uids)):
        return None
    rs=v.por_uid
    marcas=set(p.eleccion_uids)
    nuevo=set(a.uids)
    f={"tipo":"elegir_cartas","cartas":[rs[x] for x in a.uids]}
    if marcas==nuevo:
        f["paso_seleccion"]="confirmar" if marcas else "elegir_cero"
    elif marcas<nuevo and len(nuevo-marcas)==1:
        f["paso_seleccion"]="agregar_y_confirmar" if len(nuevo)>=p.n else "marcar"
        f["agregar"]=rs[next(iter(nuevo-marcas))]
    return f


def _disparo_lib_focal(g,j,d,p,tok,c,clave,i):
    """Solo tareas opcionales comprobadas, con la captura del selector actual.

    El coordinador APNAP entrega un testigo interno de copia/actor/ventana.
    Nunca publica tokens, etiquetas, cartas del evento ni datos privados.
    """
    imp=impresion(g,c)
    tabla={
        (("libertadores","2230"),"robo:ava_rei_pua_roba_igual"):
          ("robo","Opcional: cuando el oponente roba por efecto, roba esa misma cantidad.","robo_rival"),
        (("libertadores","2235"),"robo:tukuturi_oro_oponente"):
          ("robo","Opcional: convierte este Oro sin habilidad como coste, silencia los Oros por el turno y roba dos.","robo_rival_por_oro"),
        (("libertadores","2235"),"mano_por_oro:tukuturi_oro_oponente"):
          ("mano_por_oro","Opcional: el oponente puso una carta en su Mano por efecto de Oro; convierte este Oro sin habilidad como coste, silencia los Oros por el turno y roba dos.","entrada_mano_rival_por_oro"),
        (("libertadores","2005"),"comienzo_vigilia:millalobo_oro_y_destierro"):
          ("ventana","Opcional: genera un Oro para jugar Aliados y destierra hasta un no Oro oponente.","comienzo_vigilia_rival"),
        (("libertadores","2171"),"comienzo_vigilia:millalobo_oro_y_destierro"):
          ("ventana","Opcional: genera un Oro para jugar Aliados y destierra hasta un no Oro oponente.","comienzo_vigilia_rival"),
        (("libertadores","2125"),"carta_a_cementerio:kultrung_sube"):
          ("carta_a_cementerio","Opcional: sube esta copia de tu Cementerio a tu Mano.","kultrung_llegada_cementerio"),
        (("libertadores","2095"),"salida:chinivilu_busca_copia_y_juega"):
          ("salida","Opcional: busca una copia de Chinivilu en tu Castillo y juégala sin pagar coste.","salida_chinivilu"),
        (("libertadores","2221"),"fase_final:pintura_sagrada_cementerio"):
          ("fase_final","Opcional: elige Barajar o Desterrar una carta de un Cementerio.","fase_final_pintura"),
        (("libertadores","2055"),"salida:antu_muestra_cinco"):
          ("salida","Opcional: elige Aliado o Totem, muestra cinco del tope, pon las del tipo elegido en tu Mano y baraja el resto.","salida_antu"),
        (("libertadores","2007"),"manuel_modo"):
          ("ventana","Opcional al comienzo de tu turno: genera un Oro para jugar Aliados o baraja una carta de coste 3 o menos.","comienzo_turno_propio"),
        (("libertadores","2173"),"manuel_modo"):
          ("ventana","Opcional al comienzo de tu turno: genera un Oro para jugar Aliados o baraja una carta de coste 3 o menos.","comienzo_turno_propio"),
    }
    item=tabla.get((imp,clave))
    if item is None:return None
    verbo,texto,motivo=item
    orden=p.tipo.value=="orden"
    claves={f"{verbo}:declarar_salida:P{j}" if verbo=="salida" else f"{verbo}:declarar_entrada:P{j}"}
    if orden:claves={f"{verbo}:orden_entrada:P{j}"}
    if (p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.clave not in claves or g.quien_decide()!=j
            or not g.elecciones or g.elecciones[0] is not p
            or (not orden and (p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"))
            or (orden and (not p.orden_etiquetas or not p.parametro.startswith("orden_disparadores_")))
            or c.uid not in d.vista.por_uid or c.zona not in _PUBLICAS):
        return None
    evento=("comienzo_turno" if clave=="manuel_modo" and imp in {("libertadores","2007"),("libertadores","2173")}
            else "comienzo_vigilia" if verbo=="ventana" else verbo)
    testigo=p.disparos_lib_focal_lab.get(tok)
    if testigo!=(c.uid,c.identidad_copia,j,g.state.turno,evento,clave,c.zona.value):
        return None
    if c.identidad_copia is None:return None
    if verbo=="salida":
        if c.zona is not Z.CEMENTERIO:
            return None
        ev=g.eventos_publicos()
        mov=next((x for x in reversed(ev) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
        if (mov.get("controlador_previo")!=j or mov.get("turno")!=g.state.turno
                or mov.get("identidad_publica") is not True or mov.get("a")!=Z.CEMENTERIO.value
                or mov.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)):
            return None
    elif verbo=="ventana":
        if (c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) or c.jugador_de_juego!=j
                or g.state.turno_de!=(j if evento=="comienzo_turno" else 1-j)):
            return None
    elif verbo=="fase_final":
        if (imp!=("libertadores","2221") or clave!="fase_final:pintura_sagrada_cementerio"
                or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.jugador_de_juego!=j):
            return None
    elif verbo=="carta_a_cementerio":
        if (imp!=("libertadores","2125") or clave!="carta_a_cementerio:kultrung_sube"
                or c.zona is not Z.CEMENTERIO or c.owner!=j):
            return None
    elif imp[1]=="2230":
        if (c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) or c.jugador_de_juego!=j
                ):
            return None
    elif imp[1]=="2235":
        if (c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.jugador_de_juego!=j
                ):
            return None
    else:return None
    return {"ref":f"h{i}","fuente":d.vista.por_uid[c.uid],"efecto":texto,"motivo":motivo}


_FLINT_MOSTRADA="mostrada:capitan_flint_destierra_2"
_FLINT_IMP={("onyria","3098"),("onyria","3197")}

def _flint_publicado(g,c,actor):
    # A Mano no se convierte en zona publica: constancia de ESTA copia,
    # no buscar cartas privadas por su nombre ni reasignar referencias.
    if (c is None or impresion(g,c) not in _FLINT_IMP or c.zona is not Z.MANO
            or c.owner!=actor or c.jugandose):
        return None
    ev=list(g.eventos_publicos())
    ix=next((i for i in range(len(ev)-1,-1,-1)
             if ev[i].get("tipo")=="mostrar_carta" and ev[i].get("uid")==c.uid),None)
    if ix is None:return None
    shown=ev[ix];zona=shown.get("zona_origen")
    if (shown.get("jugador")!=actor or shown.get("turno")!=g.state.turno
            or shown.get("publica") is not True or shown.get("destinatarios")!=[0,1]
            or shown.get("nombre")!=g.state.nombre_de(c)
            or zona not in (Z.MANO.value,Z.CASTILLO.value)):
        return None
    fin=next((i for i in range(ix+1,len(ev)) if ev[i].get("tipo")=="mostrar_resuelto"
              and ev[i].get("jugador")==actor and ev[i].get("turno")==g.state.turno
              and ev[i].get("motivo")==shown.get("motivo")
              and c.uid in (ev[i].get("reveladas") or ())),None)
    if fin is None:return None
    moves=[(i,x) for i,x in enumerate(ev[ix+1:],ix+1)
           if x.get("tipo")=="mover" and x.get("carta")==c.uid]
    if zona==Z.MANO.value:
        if moves:return None
    elif shown.get("motivo")=="corsario_guerreros":
        # Same public Mostrar event on this exact already revealed Flint.
        # State.mover has no card UID for Castle->Mano (both private).
        # The publicly resolved Mostrar binds its own movidas; anonymous
        # movement events prove the two transfers, not any extra identity.
        cierre=ev[fin]
        movidas=cierre.get("movidas") or ()
        reveladas=cierre.get("reveladas") or ()
        anon=[x for x in ev[ix+1:fin] if x.get("tipo")=="mover"
              and x.get("carta_oculta") is True
              and x.get("jugador")==actor and x.get("dueno")==actor
              and x.get("razon")=="corsario_guerreros"]
        if (moves or len(movidas)!=2 or len(set(movidas))!=2 or c.uid not in movidas
                or not set(movidas)<=set(reveladas)
                or cierre.get("objetivo")!="castillo" or len(anon)!=2
                or any(x.get("de")!=Z.CASTILLO.value or x.get("a")!=Z.MANO.value
                       or x.get("carta") is not None for x in anon)):
            return None
        # Fail closed on a later unidentifiable move into/out of the owner's
        # hand or castle; never reidentify a shuffled private copy.
        if any(x.get("tipo")=="mover" and x.get("carta_oculta") is True
               and x.get("dueno")==actor and
               (x.get("de") in (Z.MANO.value,Z.CASTILLO.value)
                or x.get("a") in (Z.MANO.value,Z.CASTILLO.value))
               for x in ev[fin+1:]):
            return None
    else:
        if (len(moves)!=1 or moves[0][0]>fin
                or moves[0][1].get("de")!=Z.CASTILLO.value
                or moves[0][1].get("a")!=Z.MANO.value
                or moves[0][1].get("razon")!=shown.get("motivo")
                or c.uid not in (ev[fin].get("movidas") or ())):
            return None
    return shown,ev,fin


def _disparos(g,j,d,p):
    """Lista blanca por impresión y disparador. La etiqueta se interpreta,
    nunca se copia. Si no se pueden identificar TODOS, falla cerrado."""
    etiquetas=p.candidatos_etiquetas if p.tipo.value=="cartas" else p.orden_etiquetas
    base={}
    todos=tuple(dict.fromkeys((*p.eleccion_uids,*p.candidatos)))
    for i,tok in enumerate(todos,1):
        raw=etiquetas.get(tok)
        m=_ETIQUETA_TAREA.fullmatch(raw) if isinstance(raw,str) else None
        # El testigo formal es preferible para el ETB singular.
        testigo=p.declaracion_etb_propio or p.declaracion_dano_propio
        if isinstance(testigo,tuple) and len(testigo)==4 and testigo[0]==tok:
            _,uid,ident,clave=testigo
            c=g._buscar_instancia(uid)
            if c is None or c.identidad_copia!=ident or c.jugador_de_juego!=j:
                return None
        elif m is not None and int(m[1])==j:
            uid,clave=int(m[2]),m[3]
            c=g._buscar_instancia(uid)
        else:
            return None
        # The host captured the exact optional Oruga task in this selector;
        # expose only its live public source and printed effect, not raw labels.
        if c is not None and impresion(g,c) in {("onyria","3135"),("onyria","3234")} and clave=="oruga_recompensa":
            wi=p.disparos_ony_oruga_lab.get(tok)
            if not isinstance(wi,tuple) or len(wi)!=7:
                return None
            cu,ident,actor,turno,evento,cl,zone=wi
            orden=p.tipo.value=="orden"
            exacta=_ony_menu27_raiz(g,c,clave)
            if (exacta is None or cu!=uid or actor!=j or turno!=g.state.turno
                    or ident is None or c.identidad_copia!=ident or zone!=c.zona.value
                    or cl!=clave or evento not in ("jugada","control_ganado")
                    or c.jugador_de_juego!=j or not c.zona.en_juego or uid not in d.vista.por_uid
                    or m is None or int(m[1])!=j or int(m[2])!=uid
                    or p.jugador!=j or p.jugador_programa!=j or p.privada
                    or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
                    or p.clave!=(f"{evento}:orden_entrada:P{j}" if orden else f"{evento}:declarar_entrada:P{j}")
                    or p.parametro!=(f"orden_disparadores_{evento}" if orden else "declaracion_disparadores")
                    or (not orden and p.tipo.value!="cartas")
                    or not any(z.get("evento")==evento and z.get("opcional") is True for z in exacta[1])):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: bota tres cartas del Castillo oponente y elige desterrar una carta de un Cementerio o robar una carta.",
                       "motivo":"oruga_"+evento}
            continue
        # Exact Onyria attack sources witnessed together in a real declaration.
        ataque_ony={
            (("onyria","3365"),"ataque:caballero_espejado_destruye_y_juega"):
                (True,"Opcional al atacar: destruye una carta de coste 2 o menos y juega un Aliado de coste 1 o menos desde tu Mano o Cementerio sin pagar."),
            (("onyria","3018"),"ataque:moby_dick_aliados_mas1"):
                (False,"Obligatorio al atacar: tus Aliados ganan 1 de Fuerza por el turno."),
        }
        ficha_ataque=ataque_ony.get((impresion(g,c),clave)) if c is not None else None
        if ficha_ataque is not None:
            orden=p.tipo.value=="orden"
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.jugador!=j or p.jugador_programa!=j or p.privada
                    or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
                    or p.clave!=(f"ataque:orden_entrada:P{j}" if orden else f"ataque:declarar_entrada:P{j}")
                    or p.parametro!=("orden_disparadores_ataque" if orden else "declaracion_disparadores")
                    or (not orden and p.tipo.value!="cartas")
                    or g.state.tp.name!="INICIO_BLOQUEO" or g.state.turno_de!=j
                    or c.zona is not Z.LINEA_ATAQUE or c.jugador_de_juego!=j
                    or uid not in d.vista.por_uid or uid not in g.atacantes
                    or c.identidad_copia is None):
                return None
            programa=[r for r in (g.habilidades.get(c.def_id,{}) or {}).get("programa",())
                      if r.get("clave")==clave]
            if (len(programa)!=1 or programa[0].get("evento")!="ataque"
                    or bool(programa[0].get("opcional",False))!=ficha_ataque[0]):
                return None
            mov=next((ev for ev in reversed(g.eventos_publicos())
                      if ev.get("tipo")=="mover" and ev.get("carta")==uid),{})
            if (mov.get("turno")!=g.state.turno or mov.get("razon")!="atacante"
                    or mov.get("de")!=Z.LINEA_DEFENSA.value or mov.get("a")!=Z.LINEA_ATAQUE.value
                    or mov.get("controlador_previo")!=j or mov.get("identidad_publica") is not True):
                return None
            if not any(h.turno==g.state.turno and h.evento=="ataque" and h.uid==uid
                       and h.token==c.orden_entrada for h in g.state.jugadores[j].historial):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],"efecto":ficha_ataque[1],
                       "motivo":"ataque_publico_ony"}
            continue
        if (c is not None and (impresion(g,c)[1],clave) in {
                ("3178","dano_combate:ballesta_abismal_modal"),
                ("3179","dano_combate:baston_noche_modal")} and impresion(g,c)[0]=="onyria"):
            z=_ony_menu27_raiz(g,c,clave)
            if (z is None or m is None or int(m[1])!=j or int(m[2])!=uid
                    or p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"
                    or p.clave!=f"dano_combate:declarar_entrada:P{j}"
                    or p.jugador!=j or p.jugador_programa!=j or p.privada
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or g.state.turno_de!=j or g.state.tp.name!="REACT_DANO"
                    or c.jugador_de_juego!=j or uid not in d.vista.por_uid
                    or not c.zona.en_juego or len(todos)!=1 or (p.minimo,p.maximo,p.n)!=(0,1,1)):
                return None
            eventos={int(x) for x in m[4].split(",") if x.isdigit()}
            portadores=[x for x in (*g.state.jugadores[j].linea_ataque,*g.state.jugadores[j].linea_defensa)
                        if uid in x.armas and x.uid in d.vista.por_uid and x.jugador_de_juego==j]
            if (len(portadores)!=1 or eventos!={uid}
                    or p.declaracion_dano_propio!=(tok,uid,c.identidad_copia,clave)
                    or p.declaracion_etb_propio is not None):
                return None
            port=portadores[0]
            if not any(r.turno==g.state.turno and r.evento=="dano_hecho" and r.uid==port.uid
                       and r.token==port.orden_entrada and r.cantidad>0 for r in g.state.jugadores[j].historial):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional al hacer dano de combate: "+ " / ".join(z[0]["descripciones"].values()),
                       "motivo":"dano_combate"}
            continue
        if c is not None and impresion(g,c) in _FLINT_IMP and clave==_FLINT_MOSTRADA:
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.jugador!=p.jugador_programa or p.jugador!=j or p.privada
                    or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
                    or c.uid not in d.vista.por_uid or _flint_publicado(g,c,j) is None
                    or p.clave not in {f"carta_mostrada:declarar_entrada:P{j}",
                                       f"carta_mostrada:orden_entrada:P{j}"}
                    or not ((p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores")
                            or (p.tipo.value=="orden" and p.orden_etiquetas))):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: destierra dos cartas de un Cementerio.",
                       "motivo":"carta_mostrada"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1095")
                and clave=="jugada:valerious_destierra_y_obliga_atacar"
                and p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
                and p.clave==f"jugada:declarar_entrada:P{j}"
                and p.jugador==p.jugador_programa==j and not p.privada
                and c.jugador_de_juego==j and not c.jugandose
                and uid in d.vista.por_uid
                and (c.zona.en_juego or (c.zona is Z.MANO and c.owner==j))
                and m is not None and int(m[1])==j and int(m[2])==uid
                and m[4].isdecimal()):
            jugada=g._marco_jugada(int(m[4]))
            if jugada is None or jugada.controlador==j or jugada.anulada:
                return None
            # Menú sólo del asiento facultado. No anunciar Mano al rival
            # ni anticipar blancos de otro ticket.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: destierra esta copia para que un Aliado oponente deba atacar este turno si puede.",
                       "motivo":"valerious_jugada_oponente"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1215")
                and clave=="dano:ruthven_oro_de_la_mano"):
            # #1215 only. Formal witness is captured before the declaration;
            # the actual damage history has already been written, whereas
            # g.atacantes is cleared before the decision is observed.
            if (p.declaracion_dano_propio!=(tok,uid,c.identidad_copia,clave)
                    or p.declaracion_etb_propio is not None
                    or m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"
                    or p.clave!=f"dano_combate:declarar_entrada:P{j}"
                    or p.jugador!=j or p.jugador_programa!=j or p.privada
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or g.state.turno_de!=j or g.state.tp.name!="REACT_DANO"
                    or len(todos)!=1 or (p.minimo,p.maximo,p.n)!=(0,1,1)
                    or c.zona is not Z.LINEA_ATAQUE or c.jugador_de_juego!=j
                    or uid not in d.vista.por_uid):
                return None
            if not any(r.turno==g.state.turno and r.evento=="dano_hecho"
                       and r.uid==uid and r.token==c.orden_entrada and r.cantidad>0
                       for r in g.state.jugadores[j].historial):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional al hacer daño: puedes poner un Oro de tu Mano en tu Oro Pagado.",
                       "motivo":"dano_combate"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1063")
                and clave=="ataque:amo_cadenas_obliga_bloqueador"):
            # Exact optional declaration of this public attacking copy.
            # No hidden candidates, no change to the later target selector.
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"
                    or p.clave!=f"ataque:declarar_entrada:P{j}"
                    or p.jugador!=j or p.jugador_programa!=j or p.privada
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or g.state.turno_de!=j or g.state.tp.name!="INICIO_BLOQUEO"
                    or len(todos)!=1 or (p.minimo,p.maximo,p.n)!=(0,1,1)
                    or c.zona is not Z.LINEA_ATAQUE or c.jugador_de_juego!=j
                    or uid not in g.atacantes or uid not in d.vista.por_uid):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional al atacar: elige un Aliado oponente para que bloquee a esta copia si puede.",
                       "motivo":"ataque"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1063")
                and clave=="buscar:amo_cadenas_juega_desde_mano"
                and p.jugador==j and c.owner==j and c.zona is Z.MANO
                and uid in d.vista.por_uid and m is not None and int(m[1])==j
                and p.clave in {f"buscar:declarar_entrada:P{j}",f"buscar:orden_entrada:P{j}"}):
            # La mano del decisor es la unica zona privada que se referencia.
            # No anticipar el contenido de la busqueda mientras dispara Amo.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: juega Amo de las Cadenas desde tu Mano sin pagar su coste impreso.",
                       "motivo":"tu_busqueda_de_aliado"}
            continue
        if (c is not None and impresion(g,c)==("libertadores","2014")
                and clave=="comienzo_vigilia:escarapela_poner_en_juego"
                and p.jugador==p.jugador_programa==j and not p.privada
                and c.owner==j and c.zona is Z.MANO and uid in d.vista.por_uid
                and m is not None and int(m[1])==j and not m[4]
                and g.state.turno_de==1-j and g.state.tp.name=="PONER_ORO"
                and p.clave in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
            # Opcional de mano propia: no se anuncia al rival antes de declarar.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: pon Escarapela Nacional desde tu Mano como Oro de Vigilia. Si entra, no puedes poner Oros en juego en tu proximo turno.",
                       "motivo":"comienzo_vigilia_oponente"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1234")
                and clave=="descarte:niebla_de_muerte_jugarla"):
            if (m is None or int(m[1])!=j or int(m[2])!=uid
                    or not m[4] or any(not x.isdecimal() for x in m[4].split(","))
                    or str(uid) not in m[4].split(",") or p.privada
                    or p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"
                    or p.clave!=f"descarte:declarar_entrada:P{j}"
                    or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or len(todos)!=1 or p.minimo!=0 or p.maximo!=1
                    or c.owner!=j or c.zona is not Z.CEMENTERIO or c.jugandose
                    or uid not in d.vista.por_uid):
                return None
            # Exact public physical discard witness. No reading prior hand,
            # cost candidates, source's hidden card or future child target.
            evs=g.log.events
            ds=next((i for i in range(len(evs)-1,-1,-1)
                     if evs[i].tipo=="carta_descartada" and uid in evs[i].datos.get("cartas",())),None)
            if ds is None:
                return None
            ev=evs[ds]
            if (ev.destinatarios_privados is not None or ev.jugador!=j
                    or ev.datos.get("turno")!=g.state.turno or ev.datos.get("origen")!="efecto"
                    or ev.datos.get("fuente_controlador")!=1-j
                    or tuple(ev.datos.get("cartas",()))!=tuple(int(x) for x in m[4].split(","))):
                return None
            ms=next((i for i in range(len(evs)-1,-1,-1)
                      if evs[i].tipo=="mover" and evs[i].datos.get("carta")==uid),None)
            if ms is None or ms>=ds:
                return None
            mov=evs[ms]
            if (mov.destinatarios_privados is not None or mov.datos.get("turno")!=g.state.turno
                    or mov.datos.get("de")!=Z.MANO.value or mov.datos.get("a")!=Z.CEMENTERIO.value
                    or mov.datos.get("razon")!="descartada"):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: paga un Oro para jugar esta copia de Niebla de Muerte desde tu Cementerio sin pagar su coste impreso.",
                       "coste_oro":1,"motivo":"descartada_por_efecto_oponente"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1061")
                and clave=="movida:reina_ana_barajada_jugarla"
                and m is not None and int(m[1])==j and int(m[2])==uid
                and m[4]==str(uid)
                and p.jugador==p.jugador_programa==j and c.owner==j
                and c.zona is Z.CASTILLO and uid not in d.vista.por_uid
                and p.clave in {f"salida:declarar_salida:P{j}",f"salida:orden_entrada:P{j}"}
                and any(x.get("tipo")=="movida_dispara" and x.get("carta")==uid
                        and x.get("jugador")==j and x.get("turno")==g.state.turno
                        and x.get("origen")==Z.MANO.value and x.get("destino")==Z.CASTILLO.value
                        and x.get("motivo_movida")=="barajada" and not x.get("suprimida")
                        and "movida_carta" not in x and clave in x.get("habilidades",())
                        for x in g.eventos_para(j))):
            # The arbiter already classified the exact task as optional.
            # No physical pointer to Castle, no card candidates, not shown
            # by this path to the other seat.
            base[tok]={"ref":f"h{i}","efecto":"Opcional: juega Reina Ana, la copia que acabas de Barajar de tu Mano, reduciendo su coste en un Oro.",
                       "motivo":"reina_ana_barajada_de_mano"}
            continue
        if (tok in p.barajadas_lib_exactas_lab and p.jugador==p.jugador_programa==j
                and not g._barajada_lib_token_vigente(p,tok)):
            # The current arbiter offers decline only for this expired source.
            # No former private name or card ref is projected.
            base[tok]={"ref":f"h{i}","efecto":"Esta habilidad ya no tiene la copia capturada vigente; omitir.",
                       "motivo":"libertadores_barajada_de_mano"}
            continue
        if (c is not None and (*impresion(g,c),clave) in (('libertadores', '2057', 'movida:pincoy_barajado_jugar_pagando'), ('libertadores', '2059', 'movida:kanillu_barajado_jugar_sin_coste'), ('libertadores', '2101', 'movida:laftrache_barajado_jugar_reducido'))
                and m is not None and int(m[1])==j and int(m[2])==uid
                and m[4]==str(uid)
                and p.jugador==p.jugador_programa==j and c.owner==j
                and c.zona is Z.CASTILLO and uid not in d.vista.por_uid
                and p.clave in {f"salida:declarar_salida:P{j}",f"salida:orden_entrada:P{j}"}
                and any(x.get("tipo")=="movida_dispara" and x.get("carta")==uid
                        and x.get("jugador")==j and x.get("turno")==g.state.turno
                        and x.get("origen")==Z.MANO.value and x.get("destino")==Z.CASTILLO.value
                        and x.get("motivo_movida")=="barajada" and not x.get("suprimida")
                        and "movida_carta" not in x and clave in x.get("habilidades",())
                        for x in g.eventos_para(j))):
            # The arbiter already classified the exact task as optional.
            # No physical pointer to Castle, no card candidates, not shown
            # by this path to the other seat.
            nombre,modo={('libertadores', '2057', 'movida:pincoy_barajado_jugar_pagando'): ('Pincoy', 'pagando su coste'), ('libertadores', '2059', 'movida:kanillu_barajado_jugar_sin_coste'): ('Kanillu', 'sin pagar su coste'), ('libertadores', '2101', 'movida:laftrache_barajado_jugar_reducido'): ('Laftrache', 'reduciendo su coste en un Oro')}[(*impresion(g,c),clave)]
            base[tok]={"ref":f"h{i}","efecto":f"Opcional: juega {nombre}, la copia que acabas de Barajar de tu Mano, {modo}.",
                       "motivo":"libertadores_barajada_de_mano"}
            continue
        if (c is not None and impresion(g,c)==("dracula","1126")
                and clave==_PERUGIA_CLAVE and m is not None and int(m[1])==j
                and int(m[2])==uid and m[4]==str(uid) and p.jugador==p.jugador_programa==j
                and not p.privada and uid in d.vista.por_uid
                and p.clave in {f"salida:declarar_salida:P{j}",
                                f"salida:orden_entrada:P{j}",f"salida:orden_salida:P{j}"}):
            if not _perugia_salida_publica(g,c,j):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                "efecto":"Opcional: paga un Oro; busca un Aliado en cada Castillo, destierralos y roba una carta.",
                "motivo":"perugia_desterrado_por_aliado"}
            continue
        if (c is not None and m is not None and int(m[1])==j and int(m[2])==uid
                and m[4]==str(uid) and p.jugador==p.jugador_programa==j
                and p.clave in {f"salida:declarar_salida:P{j}",f"salida:orden_entrada:P{j}",f"salida:orden_salida:P{j}"}):
            from .perfil_elecciones_laboratorio import salida_f65_testigo
            testigo=salida_f65_testigo(g,c,clave,j)
            if testigo is not None:
                _,_,tarea=testigo
                base[tok]={"ref":f"h{i}","nombre":tarea["nombre"],
                    "efecto":("Opcional: Destierra una carta en juego de coste 3 o menos."
                              if clave.startswith("salida:")
                              else "Opcional: Baraja hasta una carta en juego de coste 3 o menos y tu oponente Bota tres."),
                    "motivo":"salida_f65_fuente_previamente_publica"}
                if c.zona in _PUBLICAS and uid in d.vista.por_uid:
                    base[tok]["fuente"]=d.vista.por_uid[uid]
                continue
        captura=p.regreso_muma_lab.get(tok)
        if captura is not None and clave=="fase_final:muma_sube_aliado_jugado":
            if (p.privada or p.jugador!=j or p.jugador_programa!=j
                    or impresion(g,c) not in {("dracula","1005"),("dracula","1024")}
                    or captura[0]!=uid or g.state.tp.name!="FASE_FINAL_LIBRE"
                    or p.clave not in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
                return None
            objetivo=g._buscar_instancia(captura[1])
            if (objetivo is None or not objetivo.zona.en_juego
                    or objetivo.identidad_copia!=captura[2]
                    or objetivo.jugador_de_juego!=j or objetivo.uid not in d.vista.por_uid):
                return None
            base[tok]={"ref":f"h{i}","objetivo_publico":d.vista.por_uid[objetivo.uid],
                       "efecto":"Opcional: sube a tu Mano el Aliado jugado por el efecto de Muma.",
                       "motivo":"retorno_diferido_en_fase_final"}
            if c.zona in _PUBLICAS and uid in d.vista.por_uid:
                base[tok]["fuente"]=d.vista.por_uid[uid]
            continue
        if c is None or c.zona not in _PUBLICAS or uid not in d.vista.por_uid:
            return None

        if (impresion(g,c)==("dracula","1043")
                and clave=="salida:strigoi_destierra_coste_3"):
            # La tarea de salida ya fue clasificada por el arbitro:
            # controlador PREVIO (no equivale al propietario), efecto rival.
            # Se presenta solo la fuente que permanece publica. No abrir el
            # Castillo, ni anunciar cartas que el arbitro no haya autorizado.
            if (m is None or int(m[1])!=j or int(m[2])!=uid
                    or m[4]!=str(uid)
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.zona not in (Z.CEMENTERIO,Z.DESTIERRO)
                    or uid not in d.vista.por_uid
                    or p.clave not in {f"salida:declarar_salida:P{j}",
                                       f"salida:orden_entrada:P{j}"}):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: declara una carta de coste 3 o menos para Desterrarla.",
                       "motivo":"salida_de_strigoi_por_efecto_oponente"}
            continue

        if (impresion(g,c)==("dracula","1042")
                and clave=="salida:solomonari_busca_totem"):
            # Solo la tarea publica de ORDEN que el arbitro ya capturo.
            # No extender a fuente en Castillo/Mano ni a otra habilidad.
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or p.tipo.value!="orden" or p.clave!=f"salida:orden_entrada:P{j}"
                    or c.zona not in (Z.DESTIERRO,Z.CEMENTERIO)
                    or uid not in d.vista.por_uid):
                return None
            ev=g.eventos_publicos()
            mi=next((i for i in range(len(ev)-1,-1,-1)
                    if ev[i].get("tipo")=="mover" and ev[i].get("carta")==uid),None)
            if mi is None:
                return None
            mov=ev[mi]
            if (mov.get("turno")!=g.state.turno or mov.get("identidad_publica") is not True
                    or mov.get("controlador_previo")!=j
                    or mov.get("de") not in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value,Z.LINEA_APOYO.value)
                    or mov.get("a")!=c.zona.value):
                return None
            tareas=[x for x in ev[mi+1:] if x.get("tipo")=="salida_dispara"
                    and x.get("carta")==uid and x.get("turno")==g.state.turno
                    and not x.get("suprimida") and x.get("controlador_previo")==j
                    and x.get("jugador") in (j,c.owner)
                    and x.get("motivo_salida")==mov.get("razon")
                    and clave in x.get("habilidades",())]
            if len(tareas)!=1 or tareas[0].get("tick",0)<=mov.get("tick",0):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Busca un Totem en tu Castillo y ponlo en tu Mano o Destierro.",
                       "motivo":"salida_solomonari_orden_publico"}
            continue

        if impresion(g,c)==("dracula","1106") and clave in {
                "etb:poveglia_convierte_tope","salida:poveglia_convierte_tope"}:
            salida=clave.startswith("salida:")
            if (p.jugador!=j or p.jugador_programa!=j or p.privada or
                    (salida and (m is None or c.zona not in (Z.CEMENTERIO,Z.DESTIERRO)
                        or p.clave not in {f"salida:declarar_salida:P{j}",f"salida:orden_salida:P{j}"}))
                    or (not salida and (not c.zona.en_juego or c.jugador_de_juego!=j
                        or p.clave not in {f"entrada:declarar_entrada:P{j}",f"entrada:orden_entrada:P{j}"}))):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: declara el Castillo cuyo tope convertirás sin mirarlo en un Aliado de Fuerza 2 sin habilidad.",
                       "motivo":"salida_de_poveglia" if salida else "entrada_de_poveglia"}
            continue

        if (impresion(g,c)==("titanes","4291")
                and clave=="comienzo_vigilia:colmillo_reparte_y_roba"):
            if (m is None or m[4] or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
                    or g.state.turno_de!=j or g.state.tp.name!="PONER_ORO"
                    or p.clave not in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: reparte hasta dos cartas de los Cementerios entre Barajar y Desterrar; roba si controlas Aliados y no quedan Oros en Reserva.",
                       "motivo":"comienzo_vigilia_propia"}
            continue

        if (impresion(g,c)==("dracula","1117")
                and clave=="fase_final:falso_infante_destierra"):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or c.jugador_de_juego!=j
                    or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                    or uid not in d.vista.por_uid
                    or g.state.turno_de!=j or g.state.tp.name!="FASE_FINAL_LIBRE"
                    or p.tipo.value!="orden" or p.parametro!="orden_disparadores_ventana"
                    or p.clave!=f"ventana:orden_entrada:P{j}"):
                return None
            # Fuentes publicas capturadas por el arbitro; sin anticipar modo,
            # Cementerio elegido ni identidad de la carta al fondo.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Obligatoria: elige el Castillo cuyo fondo desterrar y hasta una carta de un Cementerio.",
                       "motivo":"fase_final_propia"}
            continue

        if (impresion(g,c)==("dracula","1113")
                and clave=="fase_final:keshalyi_destierra_cementerio"):
            from myl.engine import continuas as C
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or c.jugador_de_juego!=j or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                    or uid not in d.vista.por_uid or g.state.tipo_efectivo(c) is not CardType.ALIADO
                    or C.silenciada(g,c) or c.jugandose
                    or g.state.turno_de!=j or g.state.tp.name!="FASE_FINAL_LIBRE"
                    or p.tipo.value!="cartas" or p.parametro!="declaracion_disparadores"
                    or p.clave!=f"ventana:declarar_entrada:P{j}"
                    or len(todos)!=1 or p.minimo!=0 or p.maximo!=1):
                return None
            # The exact current obligation is public. Targets are chosen
            # only after accepting; choosing zero in the next slot is NOT
            # the same action as declining this optional trigger.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: declara hasta tres cartas de tu Cementerio para Desterrarlas.",
                       "motivo":"fase_final_propia"}
            continue

        if (impresion(g,c)==("dracula","1144")
                and clave=="fase_final:udjat_desterrar_para_desterrar"):
            from myl.engine import continuas as C
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
                    or g.state.tipo_efectivo(c) is not CardType.ORO or C.silenciada(g,c)
                    or g.state.turno_de!=j or g.state.tp.name!="FASE_FINAL_LIBRE"
                    or not ((p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
                             and p.clave==f"ventana:declarar_entrada:P{j}")
                            or (p.tipo.value=="orden" and p.clave==f"ventana:orden_entrada:P{j}"))):
                return None
            # El arbitro ya ofrece la tarea. No elegir el coste ni los blancos,
            # ni anticipar la identidad de la carta que se pagara.
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: Destierra una carta de tu Cementerio para Desterrar hasta dos cartas del Cementerio oponente.",
                       "motivo":"fase_final_propia"}
            continue

        if (impresion(g,c) in {("titanes","4129"),("titanes","4189")}
                and clave=="fase_final:megumi_destierra_hasta_dos"):
            if (m is None or m[4] or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
                    or g.state.turno_de!=j or g.state.tp.name!="FASE_FINAL_LIBRE"
                    or p.clave not in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: declara hasta dos cartas de los Cementerios para Desterrarlas.",
                       "motivo":"fase_final_propia"}
            continue

        if (impresion(g,c)==("dracula","1093") and clave=="entrada:zana_roba_y_baraja"):
            ventanas={f"{v}:{t}:P{j}" for v in ("entrada","poner_en_juego","poner_en_oro_pagado")
                      for t in ("declarar_entrada","orden_entrada")}
            if (m is None or int(m[1])!=j or int(m[2])!=uid
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or c.jugador_de_juego!=j or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                    or uid not in d.vista.por_uid or p.clave not in ventanas
                    or not m[4] or any(not x.isdecimal() for x in m[4].split(","))):
                return None
            # Entry witnesses are public; no hand, upcoming draw or selected
            # Cemetery card is announced as a pre-existing choice.
            entradas=[g._buscar_instancia(int(x)) for x in m[4].split(",")]
            if any(x is None or not x.zona.en_juego or x.uid not in d.vista.por_uid
                   for x in entradas):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional una vez por turno al entrar esta u otra carta de coste 1 o mas: ambos jugadores Roban una carta y Barajan una carta de su Mano. Baraja hasta dos cartas de tu Cementerio.",
                       "motivo":"entrada_en_juego"}
            continue

        if (impresion(g,c)==("dracula","1110") and clave=="ataque:patrulla_busca_arma"):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or p.privada
                    or p.jugador!=j or p.jugador_programa!=j
                    or c.zona is not Z.LINEA_ATAQUE or c.jugador_de_juego!=j
                    or g.state.turno_de!=j or g.state.tp.name!="INICIO_BLOQUEO"
                    or str(uid) not in m[4].split(",") or uid not in d.vista.por_uid
                    or not ((p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
                             and p.clave==f"ataque:declarar_entrada:P{j}")
                            or (p.tipo.value=="orden" and p.clave==f"ataque:orden_entrada:P{j}"))):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: busca un Arma en tu Castillo o Cementerio y ponla en tu Mano.",
                       "motivo":"patrulla_al_atacar"}
            continue

        if (impresion(g,c)==("titanes","4244") and clave=="batalla:nugalahad_prime_armas"):
            if (m is None or p.privada or c.jugador_de_juego!=j or not c.zona.en_juego
                    or p.clave not in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional. Elige las Armas que controlas que convertirás en Aliados de Fuerza 3 con Furia e Imbloqueable por el turno.",
                       "motivo":"comienzo_batalla_propia"}
            continue

        if (impresion(g,c) in {("titanes","4142"),("titanes","4202")}
                and clave in {"salida:valquiria_kwan_bloquea_aliado_3_turnos",
                              "movida:valquiria_kwan_bloquea_aliado_3_turnos"}):
            if (m is None or p.privada or c.owner!=j or c.zona is not Z.DESTIERRO
                    or p.clave not in {f"salida:declarar_salida:P{j}",f"salida:orden_salida:P{j}"}):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional. Un Aliado oponente pierde su habilidad y no puede atacar ni bloquear durante tres turnos.",
                       "motivo":"valquiria_desterrada_por_habilidad_de_aliado"}
            continue

        if (impresion(g,c)==("dracula","1237")
                and clave=="carta_a_cementerio:escudo_vlad_desterrarla"):
            if (p.privada or p.jugador!=j or p.jugador_programa not in (None,j)
                    or not g.elecciones or g.elecciones[0] is not p
                    or g.quien_decide()!=j or m is None or int(m[1])!=j or int(m[2])!=uid
                    or not m[4].isdecimal()
                    or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
                    or not ((p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
                             and p.clave==f"carta_a_cementerio:declarar_entrada:P{j}")
                            or (p.tipo.value=="orden"
                                and p.clave==f"carta_a_cementerio:orden_entrada:P{j}"))):
                return None
            objeto=g._buscar_instancia(int(m[4]))
            if (objeto is None or objeto.zona is not Z.CEMENTERIO
                    or objeto.uid not in d.vista.por_uid):
                return None
            # Public event capture from the arbiter, including Bota which
            # writes a batch rather than individual mover. Never serialize
            # a task label or inspect a card still in a private zone.
            ev=next((e for e in reversed(g.log.events)
                     if e.tipo=="carta_a_cementerio_dispara" and e.jugador==j
                     and e.datos.get("carta")==uid and e.datos.get("entra")==objeto.uid
                     and clave in (e.datos.get("habilidades") or ())),None)
            if ev is None or ev.destinatarios_privados is not None or ev.datos.get("suprimida"):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: Destierra esta carta que acaba de llegar al Cementerio.",
                       "carta_afectada":d.vista.por_uid[objeto.uid],"limite_esta_copia_por_turno":1}
            continue

        if (impresion(g,c)==("titanes","4099") and clave=="cementerio:amuleto_indibi_barajar"):
            claves={f"carta_a_cementerio:declarar_entrada:P{j}",f"carta_a_cementerio:orden_entrada:P{j}"}
            if (p.privada or p.clave not in claves or m is None or not m[4].isdecimal()
                    or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)):
                return None
            objeto=g._buscar_instancia(int(m[4]))
            if objeto is None or objeto.zona is not Z.CEMENTERIO or objeto.uid not in d.vista.por_uid:
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Barajar esta carta que acaba de llegar al Cementerio.",
                       "carta_afectada":d.vista.por_uid[objeto.uid],"limite_esta_copia_por_turno":1}
            continue

        if (impresion(g,c)==("dracula","1132")
                and clave=="comienzo_vigilia:compendium_desterrar_otra_y_subir"):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.owner!=j or c.zona is not Z.CEMENTERIO
                    or g.state.turno_de!=j or g.state.tp.name!="PONER_ORO"
                    or uid not in d.vista.por_uid
                    or not ((p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
                             and p.clave==f"ventana:declarar_entrada:P{j}")
                            or (p.tipo.value=="orden" and p.clave==f"ventana:orden_entrada:P{j}"))):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: Destierra otra carta de tu Cementerio como coste para poner este Oro en tu Mano.",
                       "motivo":"comienzo_vigilia_propia"}
            continue

        if (impresion(g,c) in _PRISMA_TITANES and clave==_PRISMA_CEM_CLAVE
                and p.jugador==p.jugador_programa==c.owner==j and c.zona is Z.CEMENTERIO
                and m is not None and not m[4] and g.state.turno_de==j
                and g.state.tp.name=="PONER_ORO"
                and p.clave in {f"ventana:declarar_entrada:P{j}",f"ventana:orden_entrada:P{j}"}):
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: destierra como coste otra carta de tu Cementerio para poner Escudo Prisma Zeta en tu Mano.",
                       "motivo":"comienzo_vigilia_propia"}
            continue
        if (impresion(g,c) in {("dracula","1008"),("dracula","1027")}
                and clave in {"etb:van_helsing_juega_totem","bloqueo:van_helsing_juega_totem"}):
            verbo="entrada" if clave.startswith("etb:") else "bloqueo"
            familias=("entrada","poner_en_juego","poner_en_oro_pagado") if verbo=="entrada" else ("bloqueo",)
            ventanas={f"{k}:{tipo}:P{j}" for k in familias for tipo in ("declarar_entrada","orden_entrada")}
            if (p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not c.zona.en_juego or c.jugador_de_juego!=j
                    or p.clave not in ventanas):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Opcional: elige Mano o Cementerio propios para jugar un Tótem con un Oro menos, mínimo 0, no anulable.",
                       "motivo":"entrada_en_juego" if verbo=="entrada" else "bloqueo"}
            continue
        # C147: exactly the two public entry tasks of one Blajini
        # that has entered from its Cemetery. Task labels remain internal.
        if (impresion(g,c)==("dracula","1052") and clave in {
                "etb:blajini_desde_cementerio_roba_descarta",
                "etb:blajini_un_jugador_bota_y_sube"}):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or m[4]!=str(uid)
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or g.state.turno_de!=j or c.origen_entrada is not Z.CEMENTERIO
                    or c.zona is not Z.LINEA_DEFENSA or c.jugador_de_juego!=j
                    or uid not in d.vista.por_uid
                    or p.tipo.value!="orden" or p.parametro!="orden_disparadores_entrada"
                    or p.clave!=f"entrada:orden_entrada:P{j}"
                    or len(todos)!=2 or (p.minimo,p.maximo,p.n)!=(2,2,2)
                    or set(etiquetas)!=set(todos)):
                return None
            pareja=[]
            for otro_tok in todos:
                o=etiquetas.get(otro_tok)
                om=_ETIQUETA_TAREA.fullmatch(o) if isinstance(o,str) else None
                if (om is None or int(om[1])!=j or int(om[2])!=uid
                        or om[4]!=str(uid)):
                    return None
                pareja.append(om[3])
            if set(pareja)!={"etb:blajini_desde_cementerio_roba_descarta",
                             "etb:blajini_un_jugador_bota_y_sube"}:
                return None
            if clave=="etb:blajini_desde_cementerio_roba_descarta":
                efecto="Al entrar desde el Cementerio: Roba dos cartas y Descarta hasta una."
                modo="blajini_roba_descarta"
            else:
                efecto="Al entrar: un jugador Bota tres cartas y subes una carta que no sea Talismán de tu Cementerio a tu Mano."
                modo="blajini_bota_sube"
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],"efecto":efecto,
                       "motivo":"entrada_en_juego","modo":modo}
            continue
        if (impresion(g,c)==("dracula","1035") and clave in {
                "etb:murcielago_pierde_y_reparte","etb:murcielago_roba_dos"}):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or str(uid) not in m[4].split(",")
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or not g.elecciones or g.elecciones[0] is not p
                    or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE,Z.LINEA_APOYO)
                    or c.jugador_de_juego!=j or uid not in d.vista.por_uid
                    or p.tipo.value!="orden" or p.parametro!="orden_disparadores_entrada"
                    or p.clave!=f"entrada:orden_entrada:P{j}"
                    or len(todos)!=2 or p.minimo!=2 or p.maximo!=2):
                return None
            pareja=[]
            for otro_tok in todos:
                o=etiquetas.get(otro_tok)
                om=_ETIQUETA_TAREA.fullmatch(o) if isinstance(o,str) else None
                if (om is None or int(om[1])!=j or int(om[2])!=uid
                        or str(uid) not in om[4].split(",")):
                    return None
                pareja.append(om[3])
            if set(pareja)!={"etb:murcielago_pierde_y_reparte","etb:murcielago_roba_dos"}:
                return None
            if clave=="etb:murcielago_roba_dos":
                efecto="Al entrar: Roba dos cartas."
                modo="murcielago_roba_dos"
            else:
                efecto="Al entrar: un Aliado oponente pierde tanta Fuerza como Aliados controles; distribuye esa misma cantidad permanentemente entre tus Aliados."
                modo="murcielago_pierde_y_reparte"
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],"efecto":efecto,
                       "motivo":"entrada_en_juego","modo":modo}
            continue
        if (impresion(g,c)==("dracula","1183") and clave in {
                "etb:zhong_kui_recarga","etb:zhong_kui_busca"}):
            if (m is None or int(m[1])!=j or int(m[2])!=uid or str(uid) not in m[4].split(",")
                    or p.privada or p.jugador!=j or p.jugador_programa!=j
                    or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) or c.jugador_de_juego!=j
                    or uid not in d.vista.por_uid or p.tipo.value!="orden"
                    or p.parametro!="orden_disparadores_entrada" or p.clave!=f"entrada:orden_entrada:P{j}"
                    or len(todos)!=2 or p.minimo!=2 or p.maximo!=2):
                return None
            # Restrict to these exact two tasks of the same public entry. Even
            # after selecting one, both are still in the original task set.
            pareja=[]
            for otro_tok in todos:
                o=etiquetas.get(otro_tok)
                om=_ETIQUETA_TAREA.fullmatch(o) if isinstance(o,str) else None
                if (om is None or int(om[1])!=j or int(om[2])!=uid
                        or str(uid) not in om[4].split(",")):
                    return None
                pareja.append(om[3])
            if set(pareja)!={"etb:zhong_kui_recarga","etb:zhong_kui_busca"}:
                return None
            if clave=="etb:zhong_kui_busca":
                efecto="Al entrar: busca un Arma o Tótem en tu Castillo y juégalo con un Oro menos, mínimo 0."
                modo="zhong_buscar_y_jugar"
            else:
                efecto="Al entrar: hasta tu próximo turno, cuesta un Oro adicional jugar cartas gratis, de coste 0 o Talismanes."
                modo="zhong_recarga"
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],"efecto":efecto,
                       "motivo":"entrada_en_juego","modo":modo}
            continue
        if (impresion(g,c)==("libertadores","2140") and clave=="sumpall_cementerio"):
            # Exact mandatory source capture from arbiter; distinguish order
            # tokens, not hidden cards whose movement caused the task.
            witness=p.disparos_lib_focal_lab.get(tok)
            if (m is None or int(m[1])!=j or int(m[2])!=uid
                    or p.privada or p.jugador!=p.jugador_programa or p.jugador!=j
                    or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
                    or p.tipo.value!="orden" or p.parametro!="orden_disparadores_salida"
                    or p.clave!=f"salida:orden_entrada:P{j}" or not p.orden_etiquetas
                    or tok not in p.orden_etiquetas or p.minimo!=p.maximo
                    or p.minimo!=len(todos) or p.minimo<2
                    or not c.zona.en_juego or c.jugador_de_juego!=j or uid not in d.vista.por_uid
                    or witness not in [(c.uid,c.identidad_copia,j,g.state.turno,ev,clave,c.zona.value)
                                       for ev in ("movida","salida_aliado")]):
                return None
            base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],
                       "efecto":"Destierra dos cartas de un Cementerio.",
                       "motivo":"sumpall_disparo_barajar_aliado"}
            continue
        ficha_lib=_disparo_lib_focal(g,j,d,p,tok,c,clave,i)
        if ficha_lib is not None:
            base[tok]=ficha_lib
            continue
        texto=_DISPAROS.get((impresion(g,c),clave))
        if (texto is None and len(todos)==1 and p.tipo.value=="cartas"
                and testigo is p.declaracion_etb_propio and testigo is not None
                and tok==testigo[0] and p.minimo==0 and p.maximo==1):
            imp=_texto_visible(g,c)
            if imp and c.zona.en_juego:
                texto="Disparo opcional propio al entrar. Texto impreso: "+imp
        if texto is None:
            return None
        base[tok]={"ref":f"h{i}","fuente":d.vista.por_uid[uid],"efecto":texto}
    return base or None


def _ficha_disparos(p,d,a,dt):
    if a.tipo is A.ELEGIR_ORDEN and a.uid in dt:
        return {"tipo":"elegir_orden","siguiente":dt[a.uid]["ref"]}
    if a.tipo is not A.ELEGIR_CARTAS or any(t not in dt for t in a.uids):
        return None
    dic={"tipo":"elegir_disparos","disparos":[dt[t]["ref"] for t in a.uids]}
    if len(dt)==1 and p.minimo==0:
        dic["modo"]="aceptar" if a.uids else "declinar"
        detalle=next(iter(dt.values()))
        if (detalle.get("motivo") not in {"reina_ana_barajada_de_mano",
                                            "libertadores_barajada_de_mano"}
                and not (detalle.get("motivo")=="salida_f65_fuente_previamente_publica"
                         and detalle.get("nombre") in {"STRIGOI","VLAD EL EMPALADOR"}
                         and "fuente" not in detalle)):
            dic["carta"]=detalle["fuente"]
    elif set(a.uids)==set(p.eleccion_uids):
        dic["paso_seleccion"]="confirmar" if a.uids else "elegir_cero"
    else:
        dic["paso_seleccion"]="marcar"
    return dic


# Impresiones con texto y programa cotejados: la vista no autoriza acciones nuevas.
_TITANES_DRACULA = {("titanes","4056"), ("titanes","4297")}
_TITANES_SIGNO_AMARILLO = {("titanes","4057"), ("titanes","4290"), ("titanes","4298")}


def _modo_dracula_anulacion_red(g,c,act,p):
    """Vista acotada de la rama que protege del anulador ya público."""
    if (p is None or p.tipo.value!="respuesta"
            or impresion(g,c) not in _TITANES_DRACULA
            or act.get("clave")!="activada:dracula_previene_cancelacion_o_anulacion"
            or act.get("opcion")!="anulacion"
            or act.get("respuesta")!={"categoria":"prevenir","evento":"anular"}
            or _textos_de_juego(g,c,act) is None):
        return None
    m=g._marco_ambito_actual()
    r=g._buscar_instancia(getattr(m,"uid",None)) if m is not None else None
    if impresion(g,r)!=("onyria","3385"):
        return None
    return "Convierte este Drácula en Oro sin habilidad para prevenir la anulación del Aliado de coste 1."


def _contexto_dracula_anulacion_trempulca(g,j,c,act,p,v):
    """Solo declara la jugada publica de Trempulcahue DR1169 y su blanco."""
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or impresion(g,c) not in (_TITANES_DRACULA|{("libertadores","2247"),("onyria","3014"),("onyria","3015")})
            or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or act.get("clave")!="activada:dracula_previene_cancelacion_o_anulacion"
            or act.get("opcion")!="anulacion"
            or act.get("respuesta")!={"categoria":"prevenir","evento":"anular"}
            or act.get("coste",{}).get("accion")!="convertir_oro_sin_habilidad"
            or act.get("coste",{}).get("fuente") is not True
            or _textos_de_juego(g,c,act) is None):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoJugada) or m.en_e or m.anulada
            or m.controlador==j or m.coste_pagado is None or len(m.objetivos)!=1):
        return None
    anulador=g._buscar_instancia(m.uid)
    if anulador is None or impresion(g,anulador)!=("dracula","1169"):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    if ctx is None or ctx.get("tipo")!="jugada_publica":
        return None
    cap=m.objetivos[0]
    if cap.get("ref")!="jugada" or type(cap.get("marco")) is not int:
        return None
    ob=g._marco_por_id(cap["marco"])
    if (not isinstance(ob,MarcoJugada) or ob.en_e or ob.anulada or ob.coste_b1!=1
            or ob.uid!=cap.get("uid")):
        return None
    a=g._buscar_instancia(ob.uid)
    if (a is None or a.identidad_copia!=cap.get("identidad_copia")
            or not a.jugandose or g.state.tipo_efectivo(a) is not CardType.ALIADO):
        return None
    da=g.db.get(a.def_id)
    ev=g.eventos_publicos()
    inicio=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"
        and ev[i].get("carta")==m.uid and ev[i].get("jugador")==m.controlador
        and ev[i].get("turno")==g.state.turno),None)
    if inicio is None:
        return None
    # Both names must already be public declarations, never expose Mano
    # contents, Baraja cost identity, native IDs or future candidates.
    if not any(e.get("tipo")=="jugada_declarada" and e.get("carta")==ob.uid
               and e.get("jugador")==ob.controlador and e.get("nombre")==da.nombre
               and e.get("turno")==g.state.turno for e in ev[:inicio]):
        return None
    return {**ctx,"modo":"trempulcahue_anular_jugada",
            "objetivos_publicos":[{"tipo":"jugada_publica","asiento":ob.controlador,
                "nombre":da.nombre,"edicion":impresion(g,a)[0],"numero":impresion(g,a)[1],
                "coste_b1":1}]}


def _contexto_dracula_anulacion_karnstein(g,j,c,act,p,v):
    """La elección de prevenir al Karnstein sacrificado se apoya en declaraciones públicas."""
    from myl.engine.marcos import MarcoHabilidad,MarcoJugada
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or impresion(g,c) not in _TITANES_DRACULA or c.jugador_de_juego!=j
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or act.get("clave")!="activada:dracula_previene_cancelacion_o_anulacion"
            or act.get("opcion")!="anulacion"
            or act.get("respuesta")!={"categoria":"prevenir","evento":"anular"}
            or _textos_de_juego(g,c,act) is None):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="activada:karnstein_destruir_anular" or len(m.objetivos)!=1
            or len(m.programa)!=1 or m.programa[0].get("v")!="anular"):
        return None
    f=g._buscar_instancia(m.fuente)
    if (impresion(g,f)!=("dracula","1205") or f.zona is not Z.CEMENTERIO
            or f.uid not in v.por_uid):
        return None
    cap=m.objetivos[0]
    if cap.get("ref")!="carta" or type(cap.get("marco")) is not int:
        return None
    ob=g._marco_por_id(cap["marco"])
    if (not isinstance(ob,MarcoJugada) or ob.anulada or ob.en_e or ob.coste_b1!=1
            or ob.uid!=cap.get("uid")):
        return None
    a=g._buscar_instancia(ob.uid)
    # El marco raíz puede haber sido abierto antes de asignar el token coloquial;
    # la captura del objetivo sí tiene la copia congelada. Leerlo no asigna IDs.
    if (a is None or a.identidad_copia!=cap.get("identidad_copia") or not a.jugandose
            or g.state.tipo_efectivo(a).value!="Aliado"):
        return None
    ev=g.eventos_publicos()
    ult=next((e for e in reversed(ev) if e.get("tipo")=="mover" and e.get("carta")==f.uid),{})
    if (ult.get("identidad_publica") is not True or ult.get("a")!=Z.CEMENTERIO.value
            or ult.get("de")!=Z.LINEA_APOYO.value or ult.get("razon")!="coste_destruir"):
        return None
    dado=g.db.get(a.def_id)
    if not any(e.get("tipo")=="jugada_declarada" and e.get("turno")==g.state.turno
               and e.get("carta")==ob.uid and e.get("jugador")==ob.controlador and e.get("nombre")==dado.nombre
               for e in ev):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"motivo_publico":"activada",
        "fuente":v.por_uid[f.uid],"nombre":g.db.get(f.def_id).nombre,"edicion":"dracula","numero":"1205",
        "zona_fuente":Z.CEMENTERIO.value,"modo":"karnstein_destruir_anular",
        "coste_impreso_activacion":{"destruir_fuente":True,"oro":0},
        "objetivos_publicos":[{"tipo":"jugada_publica","asiento":ob.controlador,"nombre":dado.nombre,
                              "edicion":impresion(g,a)[0],"numero":impresion(g,a)[1],"coste_b1":1}]}


def _modo_monjes_exhumar(g,c,act,p):
    if (p is not None or impresion(g,c)!=("dracula","1069")
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or act.get("clave")!="activada:monjes_totem_cementerio_exhumar_robar"
            or act.get("una_vez_por_turno") is not True or act.get("coste") is not None
            or act.get("objetivos_declaracion")!=[{"clave":"totem_cementerio","clase":"carta",
              "zonas":["cementerio"],"de":"propio","filtro":"totem","n":1,"minimo":0}]
            or act.get("programa")!=[{"v":"conceder_keyword","params":{"keyword":"exhumar",
                "carta":{"ref":"totem_cementerio"},"duracion":"turno"}},{"v":"robar","params":{"n":2}}]):
        return None
    return "Declara hasta un Tótem de tu Cementerio para que gane Exhumar este turno y roba dos cartas."


def _modo_dracula_cancelacion_signo(g,j,c,act,p,v):
    """Proyección de la prevención que ya admite el árbitro contra Signo #4057."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or impresion(g,c) not in _TITANES_DRACULA or c.jugador_de_juego!=j
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or act.get("clave")!="activada:dracula_previene_cancelacion_o_anulacion"
            or act.get("opcion")!="cancelacion"
            or act.get("respuesta")!={"categoria":"prevenir","evento":"cancelar"}
            or _textos_de_juego(g,c,act) is None):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!="activada:signo_amarillo_cancelar_fuera_o_oro"):
        return None
    signo=g._buscar_instancia(m.fuente)
    if (impresion(g,signo) not in _TITANES_SIGNO_AMARILLO or signo.uid not in v.por_uid
            or signo.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or signo.identidad_copia!=m.identidad):
        return None
    return "Convierte este Drácula en Oro sin habilidad para prevenir la cancelación declarada por Signo Amarillo."


def _modo_dracula_cancelacion_huitzilin(g,j,c,act,p,v):
    """Solo ofrece la opcion ya legal, basada en recibo publico de Huitzilin."""
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or impresion(g,c) not in (_TITANES_DRACULA|{("libertadores","2247")})
            or c.jugador_de_juego!=j
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or act.get("clave")!="activada:dracula_previene_cancelacion_o_anulacion"
            or act.get("opcion")!="cancelacion"
            or act.get("respuesta")!={"categoria":"prevenir","evento":"cancelar"}
            or act.get("coste",{}).get("accion")!="convertir_oro_sin_habilidad"
            or act.get("coste",{}).get("fuente") is not True
            or _textos_de_juego(g,c,act) is None):
        return None
    m=g._marco_por_id(p.marco)
    if _huitzilin_publica_pagada_en_d(g,j,v,m) is None:
        return None
    return "Convierte este Drácula en Oro sin habilidad para prevenir la cancelación declarada por Huitzilin."


def _modo_sarcofago_impio(g,c,act,p):
    """Identifica el modo real de #1034, no crea una opcion nueva."""
    if (p is not None or impresion(g,c)!=("dracula","1034")
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or act.get("clave")!="activada:sarcofago_keyword_proximo_turno"
            or act.get("una_vez_por_turno") is not True or act.get("coste") is not None
            or act.get("respuesta") is not None
            or act.get("objetivos_declaracion")!=[{"clave":"aliado","clase":"carta",
                "zonas":["linea_defensa","linea_ataque","linea_apoyo"],"de":"cualquiera",
                "filtro":"aliado","n":1,"minimo":1}]):
        return None
    texto_base="Una vez por turno, un Aliado gana Indestructible, Indesterrable o No puede ser Barajado, hasta tu proximo turno."
    def canon(s):
        return "".join(ch for ch in unicodedata.normalize("NFKD",_normalizar(s))
            if not unicodedata.combining(ch) and ord(ch) not in {34,8220,8221})
    if canon(act.get("texto",""))!=canon(texto_base) or canon(texto_base) not in canon(_texto_visible(g,c)):
        return None
    opcion=act.get("opcion")
    params={"carta":{"ref":"aliado"},"duracion":"proximo_turno"}
    if opcion in ("indestructible","indesterrable"):
        esperado={"v":"conceder_keyword","params":{**params,"keyword":opcion}}
        texto=f"Un Aliado en juego gana {opcion.capitalize()} hasta tu proximo turno."
    elif opcion=="no_barajado":
        esperado={"v":"conceder_estado","params":{**params,"estado":"no_barajado",
                                                   "gana_habilidad":True}}
        texto="Un Aliado en juego no puede ser Barajado hasta tu proximo turno."
    else:
        return None
    return texto if act.get("programa")==[esperado] else None


def _modo_helios(g,c,act,p):
    """Describe solo las dos respuestas de #4032 que el árbitro ya ofreció."""
    if (p is None or p.tipo.value!="respuesta" or impresion(g,c)!=("titanes","4032")
            or not c.zona.en_juego or g.state.tipo_efectivo(c).value!="Arma"
            or act.get("clave")!="activada:cannon_desterrar_anular_o_prevenir"
            or act.get("requiere_tipo")!="arma"
            or act.get("coste")!={"tipo":"accion","accion":"desterrar","fuente":True}):
        return None
    respuestas={
        "anular":("talisman","jugada_en_curso","talisman","Anula el Talismán declarado."),
        "prevenir":("objeto","accion_prevenible","aliado","Declara el Aliado cuya afectación previenes."),
    }
    modo=act.get("opcion")
    if modo not in respuestas:
        return None
    ref, clase, filtro, descripcion=respuestas[modo]
    objetivos=act.get("objetivos_declaracion",())
    if (act.get("respuesta")!={"categoria":modo} or len(objetivos)!=1
            or any(objetivos[0].get(k)!=v for k,v in (
                ("clave",ref),("clase",clase),("filtro",filtro),("de","cualquiera")))
            or act.get("programa")!=[{"v":modo,"params":{"carta":{"ref":ref}}}]):
        return None
    return descripcion+" Destierra este Cañón como coste antes de abrir su respuesta."


def _contexto_signo_coste_fuera_publico(g,j,v,p,carta,activada):
    """Signo contra dos activadas cotejadas: solo su pago y blanco públicos."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados

    if (p is None or p.jugador!=j or p.tipo.value!="respuesta"
            or not g.elecciones or g.elecciones[0] is not p):
        return None
    k=activada.get("clave")
    signo=(impresion(g,carta) in _TITANES_SIGNO_AMARILLO
            and k=="activada:signo_amarillo_cancelar_fuera_o_oro"
            and carta.jugador_de_juego==j and carta.zona in (Z.RESERVA_ORO,Z.ORO_PAGADO))
    sentir=(impresion(g,carta)==("titanes","4078")
            and k=="activada:sentir_energia_prevenir_perder_habilidad"
            and carta.owner==j and carta.zona is Z.CEMENTERIO)
    rey=(impresion(g,carta)==("libertadores","2243")
         and k=="activada:rey_amarillo_cancelar" and carta.jugador_de_juego==j
         and carta.zona.en_juego)
    if not (signo or sentir or rey):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.en_e or m.cancelada or m.tipo!="activada"
            or (sentir and m.clave!="activada:red_shadow_mano_silencia")
            or (rey and m.clave not in ("activada:ataque_bandido_cementerio_quita_y_destruye",
                                        "activada:tenshi_desterrarlo_pierde_habilidad"))
            or (m.clave=="activada:tenshi_desterrarlo_pierde_habilidad" and not rey)):
        return None
    perfiles = {
        "activada:ataque_bandido_cementerio_quita_y_destruye": ("libertadores","2114",(Z.CEMENTERIO,),1),
        "activada:red_shadow_mano_silencia": ("titanes","4074",(Z.MANO,),0),
        "activada:tenshi_desterrarlo_pierde_habilidad": ("titanes","4050",(Z.CEMENTERIO,),0),
        "activada:cannon_desterrar_anular_o_prevenir": ("titanes","4032",
            (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE,Z.LINEA_APOYO),0),
    }
    ficha = perfiles.get(m.clave)
    if ficha is None:
        return None
    edicion, numero, origenes, oro = ficha
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or impresion(g,fuente)!=(edicion,numero)
            or fuente.zona is not Z.DESTIERRO or fuente.uid not in v.por_uid):
        return None
    ev=g.eventos_publicos()
    actor=m.controlador
    inicio=next((i for i in range(len(ev)-1,-1,-1) if (
        ev[i].get("tipo")=="habilidad_activada" and ev[i].get("carta")==fuente.uid
        and ev[i].get("jugador")==actor and ev[i].get("clave")==m.clave
        and ev[i].get("turno")==g.state.turno and not ev[i].get("suprimida"))),None)
    if inicio is None:
        return None
    ultimo=next((e for e in reversed(ev) if e.get("tipo")=="mover"
        and e.get("carta")==fuente.uid),{})
    if not (ultimo.get("identidad_publica") is True and ultimo.get("razon")=="coste_desterrar"
            and ultimo.get("dueno")==actor
            and ultimo.get("de") in {origen.value for origen in origenes}
            and ultimo.get("a")==Z.DESTIERRO.value and ultimo.get("turno")==g.state.turno
            and ultimo.get("tick",0)<ev[inicio].get("tick",0)):
        return None
    decl=next((e for e in ev[inicio+1:] if e.get("tipo")=="objetivos_declarados"
        and e.get("carta")==fuente.uid and e.get("jugador")==actor and e.get("clave")==m.clave
        and e.get("tipo_habilidad")=="activada" and e.get("turno")==g.state.turno),{})
    pub=objetivos_publicos_capturados(g,v,m.objetivos,decl)
    impresa=g.db.get(fuente.def_id)
    detalle={"tipo":"habilidad_publica","motivo_publico":"activada","asiento":actor,
        "fuente":v.por_uid[fuente.uid],"edicion":edicion,"numero":numero,
        "nombre":impresa.nombre,"zona_fuente":Z.DESTIERRO.value,
        "texto_impreso":texto_impreso_efectivo(g,impresa)[:680],"objetivos_publicos":pub,
        "coste_impreso_activacion":{"oro":oro,"desterrar_fuente":True}}
    if (edicion,numero)==("titanes","4032"):
        refs=[cap.get("ref") for cap in m.objetivos]
        if refs not in (["talisman"],["objeto"]):
            return None
        detalle["modo"]="helios_"+("anular" if refs==["talisman"] else "prevenir")
    return detalle


def _contexto_signo_espiritu_barajado(g,j,v,p,carta,activada):
    """Solo respuesta de Signo ante una habilidad rival anunciada y pagada públicamente."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (p is None or p.jugador!=j or p.tipo.value!="respuesta"
            or not g.elecciones or g.elecciones[0] is not p
            or impresion(g,carta) not in _TITANES_SIGNO_AMARILLO
            or carta.jugador_de_juego!=j or carta.uid not in v.por_uid
            or carta.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or activada.get("clave")!="activada:signo_amarillo_cancelar_fuera_o_oro"
            or activada.get("respuesta")!={"categoria":"cancelar"}
            or activada.get("coste",{}).get("accion")!="convertir_oro_sin_habilidad"
            or activada.get("coste",{}).get("fuente") is not True
            or activada.get("objetivos_declaracion")!=[{"clave":"habilidad","clase":"habilidad_en_curso",
                    "de":"cualquiera","zonas_fuente":"cualquiera","filtro":"fuera_del_juego_o_oro","n":1,"minimo":1}]
            or activada.get("programa")!=[{"v":"cancelar","params":{"carta":{"ref":"habilidad"}}}]):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.controlador!=1-j
            or m.clave not in ("activada:espiritu_barajarse_cancelar", "activada:bernardo_cancelar_o_desterrar")
            or len(m.objetivos)!=1):
        return None
    f=g._buscar_instancia(m.fuente)
    imp=impresion(g,f)
    impresiones=( {("libertadores","2002"),("libertadores","2168")}
                 if m.clave=="activada:bernardo_cancelar_o_desterrar"
                 else {("libertadores","2257"),("titanes","4277")} )
    # Both self-paid sources vanish into hidden Castillo. Only the already
    # announced public payment/event/objective proves which effect is pending;
    # the unchanged checks below refuse all unsupported/private provenance.
    if (f is None or imp not in impresiones
            or f.zona is not Z.CASTILLO or f.uid in v.por_uid):
        return None
    cap=m.objetivos[0]
    if type(cap) is not dict or cap.get("ref")!="habilidad" or type(cap.get("marco")) is not int:
        return None
    padre=g._marco_por_id(cap["marco"])
    if (not isinstance(padre,MarcoHabilidad) or padre is m or padre.en_e or padre.cancelada
            or padre.fuente!=cap.get("uid") or padre.controlador!=j):
        return None
    # Public stream certifies source/name paid, but not its hidden position or UID.
    ev=list(g.eventos_publicos())
    acto=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
        and ev[i].get("carta")==m.fuente and ev[i].get("jugador")==m.controlador
        and ev[i].get("clave")==m.clave and ev[i].get("turno")==g.state.turno),None)
    if acto is None:return None
    pago=next((i for i in range(acto-1,-1,-1) if ev[i].get("tipo")=="coste_accion"),None)
    if pago is None:return None
    pay=ev[pago]
    if (pay.get("accion")!="barajar" or pay.get("cartas")!=[m.fuente]
            or pay.get("n")!=1 or pay.get("jugador")!=m.controlador
            or pay.get("turno")!=g.state.turno):return None
    movimientos=[x for x in ev[pago+1:acto] if x.get("tipo")=="mover"
        and x.get("carta")==m.fuente and x.get("identidad_publica") is True
        and x.get("def_id")==f.def_id and x.get("controlador_previo")==m.controlador
        and x.get("turno")==g.state.turno and x.get("razon")=="coste_barajar"
        and x.get("de") in {Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value}
        and x.get("a")==Z.CASTILLO.value]
    if len(movimientos)!=1:return None
    anuncio=next((x for x in ev[acto+1:] if x.get("tipo")=="objetivos_declarados"
              and x.get("turno")==g.state.turno and x.get("jugador")==m.controlador
              and x.get("carta")==m.fuente and x.get("clave")==m.clave),None)
    if anuncio is None or not any(type(z) is dict and z.get("ref")=="habilidad"
            and z.get("uid")==padre.fuente and z.get("zona")==cap.get("zona")
            for z in anuncio.get("objetivos",())):return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,anuncio)
    impresa=g.db.get(f.def_id)
    return {"tipo":"habilidad_publica","nombre":impresa.nombre,"edicion":imp[0],"numero":imp[1],
            "asiento":m.controlador,"modo":"cancelar_habilidad",
            "motivo_publico":"activada_fuente_visible_barajada_como_coste",
            "coste_publico_pagado":{"accion":"barajar","fuente_publica":impresa.nombre,"n":1,"oro":0},
            "objetivos_publicos":refs,"objetivo_tipo":"habilidad_en_curso",
            "objetivos_publicos_no_referenciables":1-len(refs),
            "descripcion":"Cancela una habilidad rival; coste de barajar la fuente ya pagado."}


def _soberbia_concedida(g,c,act,j):
    if (not c.zona.en_juego or c.jugador_de_juego!=j or g.state.tipo_efectivo(c).value!="Aliado"
            or act.get("clave")!="activada:soberbia_barajar_menores"
            or act.get("momentos")!=["vigilia_propia"] or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("programa")!=[
                {"v":"barajar","params":{"objetivo":"en_juego","filtro":"aliado_fuerza_menor_que_fuente",
                                         "todas":True,"controlador":"cualquiera"}}]):
        return None
    return "En tu Vigilia, una vez por turno: Baraja todos los Aliados de menor Fuerza que este."


def _modo_titanes_declarado_s37(g,c,act):
    """Descripciones acotadas a acciones exactas ya enumeradas por el árbitro."""
    imp=impresion(g,c);k=act.get("clave");op=act.get("opcion")
    if imp in {("titanes","4136"),("titanes","4196")} and act.get("grupo_limite")=="nova_gossler_barajar":
        modo={"activada:nova_gossler_por_coste":"coste","activada:nova_gossler_por_fuerza":"fuerza"}.get(k)
        if modo:
            return ("nova_por_"+modo,
                f"Declara una carta en juego. Baraja de los Cementerios hasta su {modo} y roba la mitad de las barajadas, redondeando hacia abajo.")
    if imp in {("titanes","4128"),("titanes","4188")} and act.get("coste")=={"tipo":"oro","n":1}:
        base="activada:estela_sagrada_buscar_o_barajar"
        if op in ("buscar","barajar") and k in (base,f"{base}:{op}"):
            t=("Paga un Oro; busca una carta en tu Castillo y ponla en tu mano." if op=="buscar"
               else "Paga un Oro; declara una carta de coste 2 o menos para Barajar.")
            return ("estela_"+op,t)
    if imp==("titanes","4065") and act.get("grupo_limite")=="duvel_descarta":
        if act.get("coste")=={"tipo":"accion","accion":"descartar","n":1}:
            tabla={"activada:duvel_descarta_buscar_aliado":("duvel_buscar","Descarta una carta para buscar un Aliado en tu Castillo."),
                   "activada:duvel_descarta_destruir":("duvel_destruir","Descarta una carta para Destruir la carta no Oro que declares.")}
            return tabla.get(k)
    if imp==("titanes","4245") and act.get("una_vez_por_turno") is True:
        base="act:legendario_tenshi_modal"
        if op in ("barajar_op","robar_2") and k in (base,f"{base}:{op}"):
            return ("legendario_tenshi_"+op,
                    "Declara una carta oponente de coste 2 o menos para Barajar." if op=="barajar_op" else "Roba dos cartas.")
    return None


def _modo_libertadores_pagos_a(g,j,c,act,a,p,v):
    """Proyecta solo ramas de LIB-A verificadas. No genera acciones ni elige pagos."""
    from myl.engine.marcos import MarcoHabilidad, MarcoJugada
    from myl.engine.costes import candidatas_de_coste

    imp=impresion(g,c)
    if (imp not in {("libertadores","2002"),("libertadores","2168"),
                    ("libertadores","2003"),("libertadores","2169"),
                    ("libertadores","2013")}
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
            or c.jugador_de_juego!=j or c.uid not in v.por_uid
            or g.quien_decide()!=j or a.pares or a.sin_coste
            or a.via_castillo or a.via_exhumar or a.via_destierro
            or act.get("una_vez_por_turno") is not True):
        return None
    respuesta=p is not None and p.tipo.value=="respuesta"
    padre=g._marco_por_id(p.marco) if respuesta and p.jugador==j else None
    rama,clave,coste=act.get("opcion"),act.get("clave"),act.get("coste")
    def marco_correcto(clase):
        return (isinstance(padre,clase) and not padre.en_e
                and padre is g._marco_ambito_actual()
                and g._marco_por_id(padre.id) is padre
                and not (getattr(padre,"anulada",False) or getattr(padre,"cancelada",False)))
    def pago_barajar(solo_mano):
        # Si el arbitro abre un selector posterior, no anticipamos identidades.
        if len(a.uids)>1:return False
        if not a.uids:return True
        u=a.uids[0]
        pago=g._buscar_instancia(u)
        if pago is None or u not in v.por_uid:return False
        if pago.zona is Z.MANO:
            if pago.owner!=j or not any(x is pago for x in g.state.jugadores[j].mano):return False
        elif solo_mano or not pago.zona.en_juego or pago.jugador_de_juego!=j:return False
        try:
            elegibles=candidatas_de_coste(g,j,coste_activacion_declarado(coste),fuente=c)
        except CosteNoPagable:
            return False
        return any(x is pago for x in elegibles)
    if imp[1] in ("2003","2169"):
        if (clave!="activada:trentren_paga_bota_juega" or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                or g.state.tipo_efectivo(c) is not CardType.ALIADO or respuesta
                or g.state.turno_de!=j or a.uids or act.get("respuesta") is not None
                or act.get("momentos")!=["vigilia_propia","guerra"]
                or coste!={"tipo":"accion","accion":"botar","n":4,"oro":1}):
            return None
        if rama=="mano":
            if (act.get("objetivos_declaracion") or act.get("condiciones")!=[
                    {"tipo":"turno_propio"},{"tipo":"carta_en_zona","zona":"mano",
                     "de":"aliado","filtro":{"coste_max":4},"n":1,"jugador":"propio"}]
                    or act.get("programa")!=[{"v":"jugar","params":{"origen":["mano"],"filtro":"aliado_coste_4_o_menos","sin_coste":True}}]):
                return None
            return ("trentren_juega_mano","Paga un Oro y Bota cuatro como coste para jugar un Aliado de coste 4 o menos de tu Mano, sin pagar su coste impreso.")
        if rama=="cementerio":
            if (act.get("condiciones")!=[{"tipo":"turno_propio"}]
                    or act.get("objetivos_declaracion")!=[
                       {"clave":"aliado_cem","clase":"carta","zonas":["cementerio"],
                        "de":"propio","filtro":"aliado_coste_4_o_menos","jugable":{"sin_coste":True},"n":1,"minimo":1}]
                    or act.get("programa")!=[{"v":"jugar","params":{"carta":{"ref":"aliado_cem"},"sin_coste":True}}]):
                return None
            return ("trentren_juega_cementerio","Declara un Aliado de coste 4 o menos de tu Cementerio. Paga un Oro y Bota cuatro como coste; juega ese Aliado sin pagar su coste impreso.")
        return None
    if imp[1] in ("2002","2168"):
        if (clave!="activada:bernardo_cancelar_o_desterrar"
                or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                or g.state.tipo_efectivo(c) is not CardType.ALIADO
                or coste!={"tipo":"accion","accion":"barajar","n":1,"o_en_juego":True,"filtro":"arma_o_aliado_caballero"}
                or not pago_barajar(False)):return None
        if rama=="cancelar":
            if (not marco_correcto(MarcoHabilidad) or act.get("respuesta")!={"categoria":"cancelar"}
                    or act.get("objetivos_declaracion")!=[
                       {"clave":"habilidad","clase":"habilidad_en_curso","de":"cualquiera","zonas_fuente":"cualquiera"}]
                    or act.get("programa")!=[{"v":"cancelar","params":{"carta":{"ref":"habilidad"}}}]):return None
            return ("bernardo_cancelar","Baraja un Arma o Aliado Caballero de tu Mano o que controles como coste para cancelar la habilidad en curso.")
        if rama=="desterrar":
            if (respuesta or act.get("respuesta") is not None
                    or act.get("objetivos_declaracion")!=[
                       {"clave":"carta","clase":"carta","zonas":["en_juego"],"de":"cualquiera","filtro":"coste_3_o_menos","n":1,"minimo":1}]
                    or act.get("programa")!=[{"v":"desterrar","params":{"carta":{"ref":"carta"}}}]):return None
            return ("bernardo_desterrar","Baraja un Arma o Aliado Caballero de tu Mano o que controles como coste para desterrar la carta declarada de coste 3 o menos.")
        return None
    if (clave!="activada:cesares_anular_o_desterrar" or c.zona is not Z.LINEA_APOYO
            or g.state.tipo_efectivo(c) is not CardType.TOTEM):return None
    tabla={
        "barajar_y_anular":("anular","jugada_en_curso","coste_1_o_menos",{"tipo":"accion","accion":"barajar","n":1,"zona":"mano"},
                          "Baraja una carta de tu Mano para anular la carta de coste 1 o menos."),
        "barajar_y_desterrar":("desterrar","carta","coste_1_o_menos",{"tipo":"accion","accion":"barajar","n":1,"zona":"mano"},
                             "Baraja una carta de tu Mano para desterrar la carta declarada de coste 1 o menos."),
        "oro_y_anular":("anular","jugada_en_curso","coste_2_o_mas",{"tipo":"oro","n":1},
                       "Paga un Oro para anular la carta de coste 2 o mas."),
    }
    dato=tabla.get(rama)
    if dato is None:return None
    verbo,clase,filtro,coste_ref,texto=dato
    if coste!=coste_ref:return None
    if rama=="oro_y_anular":
        if a.uids:return None
    elif not pago_barajar(True):return None
    if verbo=="anular":
        if not marco_correcto(MarcoJugada) or act.get("respuesta")!={"categoria":"anular"}:return None
    elif respuesta or act.get("respuesta") is not None:return None
    ranura={"clave":"carta","clase":clase,"de":"cualquiera","filtro":filtro,"n":1,"minimo":1}
    if clase=="carta":ranura["zonas"]=["en_juego"]
    if (act.get("objetivos_declaracion")!=[ranura]
            or act.get("programa")!=[{"v":verbo,"params":{"carta":{"ref":"carta"}}}]):return None
    return ("ciudad_cesares_"+rama,texto)


def _modo_libertadores_pagos_bc(g,j,c,act,a,p,v):
    """Manifiestos de activaciones LIB-B/C: describe solo ofertas del arbitro."""
    from myl.engine.marcos import MarcoJugada
    from myl.engine.costes import candidatas_de_coste

    imp=impresion(g,c)
    if (imp not in {("libertadores","2142"),("libertadores","2214"),
                    ("libertadores","2207"),("libertadores","2001"),("libertadores","2167"),
                    ("libertadores","2045")}
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
            or c.jugador_de_juego!=j or c.uid not in v.por_uid
            or g.quien_decide()!=j or a.pares or a.sin_coste
            or a.via_castillo or a.via_exhumar or a.via_destierro):
        return None
    clave,modo,coste=act.get("clave"),act.get("opcion"),act.get("coste")
    programa=act.get("programa")
    respuesta=p is not None and p.tipo.value=="respuesta"

    def seleccion_propia(decl,n,mano):
        if not a.uids:
            # Si el arbitro pide elegir despues, se representa solo el coste.
            return True
        if len(a.uids)!=n or len(set(a.uids))!=n:return False
        try:
            candidatas=candidatas_de_coste(g,j,coste_activacion_declarado(decl),fuente=c)
        except CosteNoPagable:
            return False
        permitidas={x.uid for x in candidatas
                   if x.uid in v.por_uid
                   and ((x.zona is Z.MANO and x.owner==j) if mano
                        else (x.zona.en_juego and x.jugador_de_juego==j))}
        return set(a.uids)<=permitidas

    if imp[1]=="2045":
        if (not c.zona.en_juego or respuesta
                or clave!="activada:carcancho_sacrificar_para_destruir"
                or modo not in ("descartar","destruir")
                or act.get("una_vez_por_turno") is not True
                or coste!={"tipo":"accion","accion":modo,"n":1,"filtro":"aliado","deja_referencia":True}
                or programa!=[{"v":"destruir","params":{"n":1,"a":"todos","filtro":"aliado",
                    "fuerza_max":"@referencia_coste.fuerza"}}]
                or not seleccion_propia(coste,1,modo=="descartar")):
            return None
        origen="de tu Mano" if modo=="descartar" else "que controles"
        return ("carcancho_"+modo,
                f"{modo.capitalize()} un Aliado {origen} como coste; declara antes de responder un Aliado de igual o menor Fuerza que ese recurso.")

    if imp[1]=="2142":
        if (clave!="activada:pablo_pincheira_desterrar_jugar_aliado"
                or c.zona is not Z.MANO or c.owner!=j
                or g.state.tipo_efectivo(c) is not CardType.ALIADO
                or respuesta or act.get("respuesta") is not None or a.uids
                or act.get("zona")!=["mano"]
                or act.get("requiere_jugada_pagable") is not True
                or act.get("objetivos_declaracion")
                or coste!={"tipo":"accion","accion":"desterrar","fuente":True}):
            return None
        params={"origen":"mano"}
        if modo=="pincheira":
            params.update(filtro="aliado_pincheira",no_anulable=True,no_cancelable=True)
            txt="Destierra a Pablo de tu Mano como coste. Juega un Aliado Pincheira de tu Mano pagando su coste; no puede ser anulado ni sus habilidades canceladas este turno."
        elif modo=="otro":
            params["filtro"]="aliado_no_pincheira"
            txt="Destierra a Pablo de tu Mano como coste. Juega otro Aliado no Pincheira de tu Mano pagando su coste."
        else:return None
        if programa!=[{"v":"jugar","params":params}]:return None
        return ("pablo_pincheira_"+modo,txt)

    if imp[1]=="2207":
        if (clave!="activada:primer_escudo_convertir_pagar_mostrar_anular"
                or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.owner!=j
                or g.state.tipo_efectivo(c) is not CardType.ORO
                or g.state.turno_de!=j or not respuesta or p.jugador!=j or modo is not None
                or act.get("respuesta")!={"categoria":"anular","filtro":"talisman"}):
            return None
        padre=g._marco_por_id(p.marco)
        if (not isinstance(padre,MarcoJugada) or padre.en_e or padre.anulada
                or padre is not g._marco_ambito_actual()):return None
        mostrar={"tipo":"accion","accion":"mostrar","n":2,"zona":"mano","filtro":"aliado"}
        if (coste!={"tipo":"compuesto","seleccion_en":1,"acciones":[
                    {"tipo":"accion","accion":"convertir_oro_sin_habilidad","fuente":True,"oro":1},
                    mostrar],"texto":"Convierte este Oro, paga un Oro y muestra dos Aliados"}
                or act.get("condiciones")!=[
                    {"tipo":"carta_en_zona","zona":"mano","de":"aliado","jugador":"propio",
                     "n":2,"filtro":{"tipo":"aliado"}},{"tipo":"turno_propio"}]
                or act.get("objetivos_declaracion")!=[
                    {"clave":"carta","clase":"jugada_en_curso","de":"cualquiera",
                     "filtro":"talisman","n":1,"minimo":1}]
                or programa!=[{"v":"anular","params":{"carta":{"ref":"carta"}}}]
                or not seleccion_propia(mostrar,2,True)):
            return None
        return ("primer_escudo_anula_talisman",
                "En tu turno, convierte este Oro en uno sin habilidad, paga un Oro y muestra dos Aliados de tu Mano como coste para anular el Talismán en curso.")

    if (c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or g.state.tipo_efectivo(c) is not CardType.ALIADO or respuesta
            or act.get("respuesta") is not None
            or act.get("una_vez_por_turno") is not True):
        return None
    if imp[1]=="2214":
        if clave!="activada:cenuku_destierra_y_reparte" or coste is not None or a.uids:return None
        if modo=="carta_coste_3":
            params={"carta":{"ref":"carta"}}
            if act.get("objetivos_declaracion")!=[
                {"clave":"carta","clase":"carta","zonas":["en_juego"],"de":"cualquiera",
                 "filtro":"coste_3_o_menos","n":1,"minimo":1}]:return None
            txt="Declara una carta en juego de coste 3 o menos y destiérrala."
        elif modo=="mano_rival":
            params={"n":1,"zonas":["mano"],"a":"rival","al_azar":True}
            if act.get("objetivos_declaracion"):return None
            txt="Destierra una carta al azar de la Mano oponente; no se elige ni identifica previamente."
        else:return None
        esperado=[
            {"op":"registro_pasos","accion":"abrir","clave":"cenuku_desterrada"},
            {"v":"desterrar","params":params},
            {"op":"registro_pasos","accion":"cerrar","clave":"cenuku_desterrada"},
            {"op":"repartir","n":{"tipo":"resultado_paso","clave":"cenuku_desterrada","medida":"coste"},
             "zonas":["cementerio"],"verbos":[
                {"v":"barajar","params":{"n":1,"objetivo":"cementerio"}},
                {"v":"desterrar","params":{"n":1,"zonas":["cementerio"]}}]},
            {"v":"robar","params":{"n":1}}]
        if programa!=esperado:return None
        return ("cenuku_"+modo,txt+" Baraja y/o destierra hasta tantas cartas de los Cementerios como su coste y roba una carta.")

    if (clave!="mocha_dick_que_hacer" or act.get("objetivos_declaracion")
            or modo not in ("destruir_rival","descartar_propio","destruir_propio","descartar_rival")):
        return None
    verbo,lado=modo.split("_")
    if (coste!={"tipo":"accion","accion":verbo,"n":1,"filtro":"aliado","deja_referencia":True}
            or programa!=[{"v":"botar","params":{"n":"@referencia_coste.fuerza","a":lado}},
                          {"v":"robar","params":{"n":3}}]
            or not seleccion_propia(coste,1,verbo=="descartar")):
        return None
    dest="Tu" if lado=="propio" else "El jugador oponente"
    origen="de tu Mano" if verbo=="descartar" else "que controles"
    return ("mocha_dick_"+modo,
            f"{verbo.capitalize()} un Aliado {origen} como coste. {dest} Bota cartas igual a su Fuerza y tú robas tres cartas.")


def _modo_libertadores_trauco_masivo(g,j,c,act,a,p,v):
    """Exact #2009/#2175 mass mode, no declaration of individual target."""
    if (impresion(g,c) not in {("libertadores","2009"),("libertadores","2175")}
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
            or c.jugador_de_juego!=j or c.uid not in v.por_uid
            or g.quien_decide()!=j or g.state.activo!=j
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or (p is not None and p.tipo.value=="respuesta")
            or a.uids or a.pares or a.sin_coste or a.via_castillo or a.via_exhumar or a.via_destierro
            or act.get("clave")!="activada:trauco_destruye_o_destierra"
            or act.get("opcion")!="destruir" or act.get("limite")!="en_tu_turno"
            or act.get("una_vez_por_turno") is not True or act.get("coste")
            or act.get("objetivos_declaracion") or act.get("respuesta")
            or act.get("programa")!=[{"v":"destruir","params":{
                  "todas":True,"a":"rival","filtro":"coste_1_o_menos"}}]):
        return None
    return ("trauco_destruir_coste1","Destruye todas las cartas oponentes de coste 1 o menos, sin elegir un blanco individual.")


def _modo_libertadores_pagos_e2(g,j,c,act,a,p,v):
    """Dos costos de Mano comprobados sin omitir ni predecir nombres privados."""
    from myl.engine.marcos import MarcoJugada
    from myl.engine.costes import candidatas_de_coste
    imp=impresion(g,c)
    # #2220: el coste de subir una carta controlada es publico, no es
    # escoger de la Mano. Se proyecta solamente una Action del arbitro.
    if imp==("libertadores","2220"):
        if (a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
                or c.zona is not Z.LINEA_APOYO or c.jugador_de_juego!=j
                or c.uid not in v.por_uid or g.quien_decide()!=j
                or a.pares or a.sin_coste or a.via_castillo or a.via_exhumar
                or a.via_destierro or len(a.uids)>1
                or p is None or p.tipo.value!="respuesta" or p.jugador!=j
                or act.get("clave")!="activada:flechas_xoon_subir_para_anular"
                or act.get("opcion") is not None
                or act.get("respuesta")!={"categoria":"anular"}
                or act.get("coste")!={"tipo":"accion","accion":"subir","n":1}
                or act.get("objetivos_declaracion")!=[
                    {"clave":"carta","clase":"jugada_en_curso","de":"cualquiera",
                     "filtro":"talisman_o_totem_coste_2_o_menos","n":1,"minimo":1}]
                or act.get("programa")!=[{"v":"anular","params":{"carta":{"ref":"carta"}}}]):
            return None
        padre=g._marco_por_id(p.marco)
        if (not isinstance(padre,MarcoJugada) or padre.en_e or padre.anulada
                or padre is not g._marco_ambito_actual()):
            return None
        try:
            from myl.engine.costes import _candidatas_subir_coste
            cs=_candidatas_subir_coste(g,j,coste_activacion_declarado(act.get("coste")),oro_fisico_uids=())
        except CosteNoPagable:
            return None
        visibles={x.uid for x in cs if x.zona.en_juego
                   and x.jugador_de_juego==j and x.uid in v.por_uid}
        if (a.uids and not set(a.uids)<=visibles) or not visibles:
            return None
        return ("flechas_xoon_subir_para_anular",
                "Sube una carta que controlas a la Mano de su dueno como coste; anula el Talisman o Totem de coste 2 o menos en curso.")
    if (imp not in {("libertadores","2022"),("libertadores","2035")}
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
            or c.jugador_de_juego!=j or c.uid not in v.por_uid or g.quien_decide()!=j
            or a.pares or a.sin_coste or a.via_castillo or a.via_exhumar or a.via_destierro
            or act.get("una_vez_por_turno") is not True or len(a.uids)>1):
        return None
    coste=act.get("coste");clave=act.get("clave");modo=act.get("opcion")
    respuesta=p is not None and p.tipo.value=="respuesta"
    if imp[1]=="2022":
        if (clave!="activada:pincoya_baraja_para_anular_o_robar" or modo!="anular"
                or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
                or not respuesta or p.jugador!=j
                or coste!={"tipo":"accion","accion":"barajar","n":1,"zona":"mano","filtro":"aliado_o_talisman"}
                or act.get("respuesta")!={"categoria":"anular"}
                or act.get("objetivos_declaracion")!=[
                   {"clave":"carta","clase":"jugada_en_curso","de":"cualquiera","filtro":"totem_o_talisman_coste_3_o_menos"}]
                or act.get("programa")!=[{"v":"anular","params":{"carta":{"ref":"carta"}}}]):
            return None
        padre=g._marco_por_id(p.marco)
        if (not isinstance(padre,MarcoJugada) or padre.en_e or padre.anulada
                or padre is not g._marco_ambito_actual()):
            return None
        r=("pincoya_baraja_anular","Baraja un Aliado o Talismán de tu Mano como coste para anular el Tótem o Talismán de coste 3 o menos en curso.")
    else:
        if (clave!="activada:tesoro_baraja_para_nombrar" or modo is not None
                or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or respuesta
                or act.get("respuesta") is not None or act.get("objetivos_declaracion")
                or coste!={"tipo":"accion","accion":"barajar","n":1}
                or act.get("programa")!=[{"v":"nombrar","params":{
                    "efecto":"elegido","coste_extra":1,"coste_extra_ambito":"jugar",
                    "duracion":"proximo_turno_propio"}}]):
            return None
        r=("tesoro_baraja_nombrar","Baraja una carta de tu Mano como coste para nombrar una carta; esa carta cuesta un Oro adicional el próximo turno.")
    if a.uids:
        try:
            cs=candidatas_de_coste(g,j,coste_activacion_declarado(coste),fuente=c)
        except CosteNoPagable:
            return None
        candidatas={x.uid for x in cs if x.zona is Z.MANO and x.owner==j and x.uid in v.por_uid}
        if not set(a.uids)<=candidatas:return None
    return r


def _modo_titanes_pagos(g,c,act,j):
    if c.jugador_de_juego!=j:
        return None
    imp=impresion(g,c);op=act.get("opcion")
    clave=act.get("clave")
    naval={
        "activada:combate_naval_quita_habilidad_turno":("turno","naval_silencia_este_turno","este turno"),
        "activada:combate_naval_quita_habilidad_proximo":("solo_siguiente_turno","naval_silencia_siguiente_turno","durante el próximo turno"),
    }.get(clave)
    if (imp==("libertadores","2203") and c.zona is Z.CEMENTERIO and c.owner==j
            and naval is not None and act.get("zona")==["cementerio"]
            and act.get("coste")=={"tipo":"accion","accion":"desterrar","fuente":True}
            and act.get("objetivos_declaracion")==[{"clave":"carta","clase":"carta",
                "zonas":["en_juego"],"de":"cualquiera","filtro":"arma_o_totem","n":1,"minimo":1}]
            and act.get("programa")==[{"v":"perder_habilidad",
                "params":{"carta":{"ref":"carta"},"duracion":naval[0]}}]):
        return (naval[1],"Destierra Combate Naval de Iquique del Cementerio para que el Arma o Tótem declarados pierdan su habilidad "+naval[2]+".")
    if (imp==("dracula","1232") and c.zona is Z.CEMENTERIO and c.owner==j
            and clave=="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"
            and act.get("zona")=="cementerio"
            and act.get("coste")=={"tipo":"accion","accion":"desterrar","fuente":True}
            and op in {"barajar_propio","barajar_rival","desterrar_propio","desterrar_rival"}):
        verbo,de=op.split("_");ref=f"vudu_{op}_1232"
        if (act.get("objetivos_declaracion")==[
                   {"clave":ref,"clase":"carta","zonas":["cementerio"],"de":de,"n":1,"minimo":1,
                    "movimiento_cementerio":verbo,"excluir_fuente":True}]
                and act.get("programa")==[{"v":verbo,"params":{"carta":{"ref":ref}}}]):
            lado="propio" if de=="propio" else "oponente"
            return (op,f"Destierra esta carta para {verbo.capitalize()} una carta del Cementerio {lado}.")
    if (imp==("dracula","1019") and c.zona in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            and clave=="activada:caliz_fase_final_baraja_o_destierra"
            and act.get("momentos")==["fase_final_propia"]
            and act.get("una_vez_por_turno") is True and act.get("coste") is None):
        ramas={"barajar":("barajar","propio",2,0,"Baraja hasta dos cartas de tu Cementerio."),
               "desterrar_propio":("desterrar","propio",1,1,"Destierra una carta de tu Cementerio."),
               "desterrar_rival":("desterrar","rival",1,1,"Destierra una carta del Cementerio oponente.")}
        r=ramas.get(op)
        if r is not None:
            verbo,de,n,minimo,txt=r
            ref="caliz_"+op
            ranura={"clave":ref,"clase":"carta","zonas":["cementerio"],"de":de,
                    "n":n,"minimo":minimo,"movimiento_cementerio":verbo}
            if op=="barajar":
                ranura["presupuesto"]={"grupo":"caliz_barajar_cementerio","max":2}
            if (act.get("objetivos_declaracion")==[ranura]
                    and act.get("programa")==[{"v":verbo,"params":{"carta":{"ref":ref}}}]
                    and _normalizar("En tu Fase Final, puedes Barajar hasta dos cartas de tu Cementerio o Desterrar una carta de un Cementerio.") in _normalizar(_texto_visible(g,c))):
                return ("caliz_"+op,txt)
    if (imp==("titanes","4228") and c.zona is Z.LINEA_APOYO
            and clave=="activada:ciudadela_furia_baraja_y_descarta"
            and act.get("momentos")==["vigilia_propia"] and act.get("una_vez_por_turno") is True):
        return ("ciudadela_declara_aliado_o_totem",
                "En tu Vigilia declara un Aliado o Tótem oponente; baraja y descarta tantas cartas como su coste.")
    if (imp==("libertadores","2256") and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            and clave=="activada:horda_tenebris_bota_y_sube"
            and act.get("coste")=={"tipo":"accion","accion":"botar","n":3}
            and len(act.get("objetivos_declaracion") or [])==2):
        return ("horda_bota_tres_sube_dos", "Declara hasta una carta de coste hasta 2 en juego o Cementerio y hasta una que no sea Talismán de tu Cementerio. Bota tres como coste; cada blanco vuelve a su dueño.")
    if (imp==("titanes","4276") and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            and clave=="activada:horda_tenebris_bota_y_sube"
            and act.get("coste")=={"tipo":"accion","accion":"botar","n":3}):
        return ("horda_bota_tres_sube_dos", "Declara hasta una carta de coste hasta 2 en juego y hasta una que no sea Talismán de tu Cementerio. Bota tres como coste; cada blanco vuelve a su dueño.")
    if (imp in {("titanes","4003"),("titanes","4033")} and c.zona is Z.LINEA_APOYO
            and clave=="activada:fortaleza_destierra_por_totem" and op in {"propio","rival"}
            and act.get("grupo_limite")=="fortaleza_destierra_por_totem"):
        return ("fortaleza_"+op,
                f"Declara Castillo {op} para desterrar de su tope tantas cartas como Tótems controles al resolver.")
    titan_akuma={
        "activada:titan_akuma_coste3":("titan_akuma_c3",
            "Declara hasta una carta oponente de coste 3 o menos para desterrarla; el rival destierra de su Mano y robas."),
        "activada:titan_akuma_dos_coste1":("titan_akuma_dos_c1",
            "Declara dos cartas de coste 1 o menos para desterrarlas; el rival destierra de su Mano y robas."),
    }
    if imp==("titanes","4045") and c.zona.en_juego and clave in titan_akuma:
        return titan_akuma[clave]
    if (imp==("titanes","4078") and c.owner==j and c.zona is Z.CEMENTERIO
            and clave=="activada:sentir_energia_prevenir_perder_habilidad"
            and act.get("coste")=={"tipo":"accion","accion":"barajar","fuente":True}):
        return ("sentir_barajarse_prevenir_silencio","Baraja Sentir Energía para prevenir solamente que la carta declarada pierda su habilidad.")
    if (imp==("titanes","4076") and c.owner==j and c.zona is Z.CEMENTERIO
            and clave=="act:ignis_azotamundos_cementerio_poner_titan"
            and act.get("coste")=={"tipo":"accion","accion":"desterrar","fuente":True}):
        return ("azotamundos_reclutar_como_titan","Declara otro Aliado de tu Cementerio; destierra Ignis para ponerlo en juego como Titán sin habilidad.")
    if (imp in {("titanes","4158"),("titanes","4218")}
            and act.get("clave")=="activada:metropolitan_convierte_aliado_f3"
            and act.get("programa")==[{"v":"convertir","params":{"carta":"fuente","a":"aliado",
                  "fuerza":3,"sin_habilidad":False,"duracion":"fin_de_turno"}}]):
        return ("metropolitan_convertirse", "Convierte este Tótem en un Aliado de Fuerza 3 sin perder su habilidad hasta Fase Final.")
    if (imp in {("titanes","4277"),("libertadores","2257")} and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            and c.jugador_de_juego==j
            and act.get("coste")=={"tipo":"accion","accion":"barajar","fuente":True}
            and isinstance(act.get("respuesta"),dict)):
        categoria=act["respuesta"].get("categoria")
        if categoria in ("anular","cancelar") and act.get("clave")==f"activada:espiritu_barajarse_{categoria}":
            objetivo="la carta ya declarada" if categoria=="anular" else "la habilidad ya declarada"
            return ("espiritu_"+categoria,f"Baraja Espíritu para {categoria} {objetivo}.")
    if (c.zona is Z.LINEA_APOYO and g.state.tipo_efectivo(c) is CardType.TOTEM
            and act.get("clave")=="act:totem_destruccion_urbana_modal"
            and act.get("coste")=={"tipo":"accion","accion":"destruir","n":1,"fuente":True}
            and any(a.get("clave")==act.get("clave") for a in g.entrada_concedida(c).get("activadas",()))):
        tabla={"no_dano":"Destruye este Tótem para no recibir daño por el turno.",
               "robar_2":"Destruye este Tótem para robar dos cartas.",
               "barajar_c2":"Declara una carta en juego de coste 2 o menos; destruye este Tótem para barajar el blanco."}
        if op in tabla:
            return ("urbana_"+op,tabla[op])
    auditado=_modo_titanes_declarado_s37(g,c,act)
    if auditado is not None:
        return auditado
    if (imp in {("titanes","4002"),("titanes","4029"),("dracula","1209"),("ayd_vigilantes","272"),("ayd_vigilantes","290")}
            and act.get("clave")=="activada:sacrificio_solar_desterrar_o_barajar"
            and c.zona is Z.MANO
            and act.get("coste")=={"tipo":"accion","accion":"barajar","fuente":True,"oro":1}
            and op in ("desterrar","barajar")):
        return ("sacrificio_solar_"+op,
                f"Paga un Oro y Baraja Sacrificio Solar desde tu Mano para {op} una carta de coste 2 o menos y Robar una carta.")
    if (imp==("titanes","4227") and c.zona is Z.MANO
            and act.get("clave")=="activada:puno_estelar_prevenir_mano"
            and act.get("coste")=={"tipo":"accion","accion":"barajar","fuente":True}
            and act.get("respuesta")=={"categoria":"prevenir","filtro":"oro_o_coste_0"}):
        return ("puno_estelar_prevenir",
                "Baraja Puño Estelar desde tu Mano para proteger tu carta ante un Oro o carta de coste 0.")
    if (imp==("titanes","4054") and c.zona is Z.RESERVA_ORO
            and act.get("clave")=="activada:perla_sangre_buscar_aliado"
            and act.get("momentos")==["vigilia_propia"]
            and act.get("coste")=={"tipo":"accion","accion":"pagar","fuente":True}):
        opciones={
            "mano":"Paga Perla de Sangre para buscar un Aliado en tu Castillo y ponerlo en tu Mano.",
            "jugar":"Paga Perla de Sangre para buscar y jugar un Aliado de tu Castillo con reducción de 1 Oro, mínimo 1.",
        }
        if op in opciones:
            return ("perla_buscar_para_"+op,opciones[op])
    if (imp==("titanes","4251") and c.zona.en_juego
            and act.get("clave")=="activada:ojo_antiguo_prevenir_o_destruir"
            and act.get("una_vez_por_turno") is True and act.get("coste") is None):
        opciones={
            "prevenir_salida":"Prevén que otra carta salga del juego.",
            "destruir_c1_y_robar":"Destruye las cartas de coste 1 o menos y Roba una carta.",
        }
        if op in opciones:
            return ("ojo_antiguo_"+op,opciones[op])
    if (imp==("titanes","4032") and c.zona is Z.LINEA_APOYO and g.state.tipo_efectivo(c).value=="Arma"
            and act.get("clave")=="activada:cannon_desterrar_anular_o_prevenir"
            and act.get("coste")=={"tipo":"accion","accion":"desterrar","fuente":True}):
        opciones={
            "anular":"Destierra este Cañón Helios para anular el Talismán.",
            "prevenir":"Destierra este Cañón Helios para proteger a un Aliado ante el efecto oponente.",
        }
        if op in opciones and (act.get("respuesta") or {}).get("categoria")==op:
            return ("canon_helios_"+op,opciones[op])
    if imp==("titanes","4066") and c.zona.en_juego:
        opciones={
            "activada:fenix_baraja_mano_busca":("barajar","mano","aliado","fenix_ardiente_buscar",
                "Baraja un Aliado de tu Mano para buscar un Aliado o Talismán en tu Castillo."),
            "activada:fenix_destierra_mano_busca":("desterrar","mano","aliado","fenix_ardiente_buscar",
                "Destierra un Aliado de tu Mano para buscar un Aliado o Talismán en tu Castillo."),
            "activada:fenix_destierra_mano_rival":("desterrar","mano",None,"fenix_ardiente_desterrar",
                "Destierra una carta de tu Mano para desterrar una carta oponente de coste 3 o menos."),
            "activada:fenix_destierra_cem_rival":("desterrar","cementerio",None,"fenix_ardiente_desterrar",
                "Destierra una carta de tu Cementerio para desterrar una carta oponente de coste 3 o menos."),
        }
        fn=opciones.get(act.get("clave"))
        cost=act.get("coste") or {}
        if (fn is not None and cost.get("tipo")=="accion" and cost.get("n")==1
                and act.get("una_vez_por_turno") is True
                and (cost.get("accion"),cost.get("zona"),cost.get("filtro"),act.get("grupo_limite"))==fn[:4]):
            return (act["clave"].removeprefix("activada:"),fn[4])
    if (imp==("titanes","4299") and c.zona.en_juego
            and act.get("clave")=="activada:cesares_anular_o_desterrar"):
        tabla={
            "barajar_y_anular":({"tipo":"accion","accion":"barajar","n":1,"zona":"mano"},"anular",
                 "Baraja una carta de tu Mano para anular la carta de coste 1 o menos."),
            "barajar_y_desterrar":({"tipo":"accion","accion":"barajar","n":1,"zona":"mano"},None,
                 "Baraja una carta de tu Mano para desterrar una carta de coste 1 o menos."),
            "oro_y_anular":({"tipo":"oro","n":1},"anular",
                 "Paga un Oro para anular la carta de coste 2 o más."),
        }
        dado=tabla.get(op)
        if dado is not None and (act.get("coste"),(act.get("respuesta") or {}).get("categoria"))==dado[:2]:
            return ("ciudad_cesares_"+op,dado[2])
    return None


def _modo_cortar_cadenas(g,c,act):
    if (impresion(g,c) not in {("titanes","4117"),("titanes","4177")}
            or c.zona is not Z.DESTIERRO or act.get("clave")!="activada:cortar_cadenas_destierro"
            or act.get("coste")!={"tipo":"oro","n":1} or _textos_de_juego(g,c,act) is None):
        return None
    tabla={
        "robar":"Paga un Oro, baraja Cortar las Cadenas desde tu Destierro en tu Castillo y roba dos.",
        "buscar_tenshi":"Paga un Oro, baraja Cortar las Cadenas desde tu Destierro en tu Castillo y busca un Tenshi para tu Mano.",
    }
    return tabla.get(act.get("opcion"))


def _contexto_signo_kirin_pagada(g,j,v,p,carta,activada):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados

    imp=impresion(g,carta)
    cancel=("activada:signo_amarillo_cancelar_fuera_o_oro" if imp in _TITANES_SIGNO_AMARILLO
            else "activada:frankenstein_cancela_habilidad_barajando" if imp==("titanes","4268")
            else "activada:puno_estelar_prevenir_mano" if imp==("titanes","4227") else None)
    if (p is None or p.jugador!=j or p.tipo.value!="respuesta"
            or not g.elecciones or g.elecciones[0] is not p
            or cancel is None or activada.get("clave")!=cancel):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.en_e or m.cancelada or m.tipo!="activada"
            or m.clave!="activada:kirin_pagar_convertir"):
        return None
    f=g._buscar_instancia(m.fuente)
    if (impresion(g,f) not in {("titanes","4004"),("titanes","4034")}
            or f.zona is not Z.ORO_PAGADO or f.uid not in v.por_uid):
        return None
    eventos=g.eventos_publicos()
    inicio=next((i for i in range(len(eventos)-1,-1,-1) if (
        eventos[i].get("tipo")=="habilidad_activada" and eventos[i].get("carta")==f.uid
        and eventos[i].get("jugador")==m.controlador and eventos[i].get("clave")==m.clave
        and eventos[i].get("turno")==g.state.turno)),None)
    if inicio is None:
        return None
    cobros={ev.get("accion") for ev in eventos[:inicio] if ev.get("tipo")=="coste_accion"
            and ev.get("jugador")==m.controlador and ev.get("cartas")==[f.uid]
            and ev.get("turno")==g.state.turno}
    if not {"pagar","convertir_oro_sin_habilidad"}<=cobros:
        return None
    constancia=next((ev for ev in eventos[inicio+1:] if (
        ev.get("tipo")=="objetivos_declarados" and ev.get("carta")==f.uid
        and ev.get("jugador")==m.controlador and ev.get("clave")==m.clave
        and ev.get("turno")==g.state.turno)),{})
    imp=g.db.get(f.def_id)
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
        "fuente":v.por_uid[f.uid],"edicion":"titanes","numero":imp.numero,"nombre":imp.nombre,
        "zona_fuente":Z.ORO_PAGADO.value,"texto_impreso":texto_impreso_efectivo(g,imp)[:680],
        "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,constancia),
        "coste_impreso_activacion":{"paga_fuente":True,"convierte_fuente":True}}


def _modo_rafael_activada(g,c,act,p,j):
    """Distingue las dos activadas públicas que se pagan Barajando a Rafael."""
    if (impresion(g,c)!=("ayd_vigilantes","3") or c.controller!=j
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or act.get("clave")!="activada:rafael_barajarlo"
            or act.get("coste")!={"tipo":"accion","accion":"barajar","fuente":True}):
        return None
    modo=act.get("opcion")
    if (modo=="cancelar" and p is not None and p.tipo.value=="respuesta"
            and p.jugador==j and (act.get("respuesta") or {}).get("categoria")=="cancelar"
            and act.get("programa")==[{"v":"cancelar","params":{}}]):
        return "Baraja este Rafael como coste para cancelar la habilidad en curso."
    if (modo=="botar" and (p is None or p.tipo.value!="respuesta")
            and act.get("programa")==[{"v":"botar","params":{"n":4,"a":"rival"}}]):
        return "Baraja este Rafael como coste: tu oponente Bota cuatro."
    return None


_CONDE_CRUCE_IMPRESIONES={("dracula","1009"),("dracula","1028")}
_CONDE_CRUCE_CLAVE="activada:conde_dracula_una_vez_en_tu_turno"

def _conde_modal_publico(pasos, *, capturado=False):
    if len(pasos)!=2:
        return None
    a,q=pasos
    f={
        "anular":{"carta":{"ref":"jugada"}},
        "robar":{"n":2},
        "conceder_keyword":{"keyword":"furia","carta":{"ref":"aliado"},"duracion":"turno"},
    }
    v=a.get("v")
    args=a.get("params",{})
    if capturado and v in ("anular","conceder_keyword"):
        ref=f[v]["carta"]["ref"]
        captura=args.get("carta")
        if (not isinstance(captura,dict) or captura.get("ref")!=ref
                or len(captura.get("_objetivos",()))!=1
                or captura["_objetivos"][0].get("ref")!=ref):
            return None
        # Solo verificamos enlace, no se publican datos internos de captura.
        args={**args,"carta":{"ref":ref}}
    if v not in f or args!=f[v] or q.get("v")!="desterrar":
        return None
    b=q.get("params",{})
    if b=={"n":2,"a":"controlador","zonas":["fondo_castillo"]}:
        lado="propio"
    elif b=={"n":2,"a":"rival","zonas":["fondo_castillo"],"afecta_jugador":True}:
        lado="rival"
    else:
        return None
    return ("furia" if v=="conceder_keyword" else v,lado)

def _modo_conde(g,c,act):
    if (impresion(g,c) not in _CONDE_CRUCE_IMPRESIONES or not c.zona.en_juego
            or act.get("clave")!=_CONDE_CRUCE_CLAVE or act.get("coste") is not None
            or act.get("una_vez_por_turno") is not True
            or act.get("limite")!="en_tu_turno"):
        return None
    publico=_conde_modal_publico(act.get("programa",()))
    if publico is None or act.get("opcion")!="_".join(publico):
        return None
    modo,lado=publico
    efecto={"anular":"Anula el Talismán declarado", "robar":"Roba dos cartas",
            "furia":"Da Furia por el turno al Aliado declarado"}[modo]
    nombre="tu Castillo" if lado=="propio" else "el Castillo oponente"
    return f"{efecto}; destierra dos del fondo de {nombre}. La zona queda declarada antes de responder."


def _modo_alucard(g,c,act):
    """#1010: distingue dos modos y la otra activación por separado."""
    if (impresion(g,c)==("dracula","1010") and c.zona.en_juego
            and act.get("clave")=="activada:alucard_juega_destierro_rival"
            and act.get("una_vez_por_turno") is True and act.get("opcion") is None
            and act.get("coste") is None
            and act.get("objetivos_declaracion")==[{"clave":"carta","clase":"carta",
                "zonas":["destierro"],"de":"rival","filtro":"no_talisman","n":1,"minimo":1,
                "jugable":{"sin_coste":False,"reduccion_coste":{"cantidad":1,"minimo":1}}}]
            and act.get("programa")==[{"v":"jugar","params":{
                "carta":{"ref":"carta"},"reduccion_coste":{"cantidad":1,"minimo":1}}}]):
        return ("Juega una carta no Talismán del Destierro rival, pagando con descuento "
                "de 1 hasta mínimo 1. El blanco se declara antes de responder; la activación base cuesta 0.")
    if (impresion(g,c)!=("dracula","1010") or not c.zona.en_juego
            or act.get("clave")!="activada:alucard_destierra_tope_o_dos"
            or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None):
        return None
    modo=act.get("opcion")
    if (modo=="tope_rival"
            and act.get("programa")==[{"v":"desterrar","params":{"n":5,
                        "zonas":["tope_castillo"],"a":"rival","afecta_jugador":True}}]
            and not act.get("objetivos_declaracion")):
        return "Destierra cinco cartas del tope del Castillo oponente."
    if (modo=="dos_en_juego"
            and act.get("programa")==[{"v":"desterrar","params":{"carta":{"ref":"cartas"}}}]
            and len(act.get("objetivos_declaracion",()))==1):
        ob=act["objetivos_declaracion"][0]
        if (ob.get("clave")=="cartas" and ob.get("n")==2
                and ob.get("minimo")==0 and ob.get("suma_coste_max")==3):
            return ("Destierra hasta dos cartas en juego cuyos costes sumen hasta 3. "
                    "Los blancos se declaran antes de responder.")
    return None


_MURCIELAGO_CLAVE="activada:murcielago_un_jugador_bota_distintas_fuerzas"


def _murcielago_lado_pasos(pasos):
    if len(pasos)!=1 or pasos[0].get("v")!="botar":
        return None
    params=pasos[0].get("params",{})
    n={"tipo":"conteo","zona":"en_juego","a":"ambos","filtro":"aliado","distintos":"fuerza"}
    lado=params.get("a")
    if lado not in ("propio","rival") or params!={"n":n,"a":lado}:
        return None
    return lado


def _modo_white_worm(g,c,act):
    if (impresion(g,c)!=("dracula","1037") or not c.zona.en_juego
            or act.get("coste") is not None or act.get("opcion") is not None
            or act.get("una_vez_por_turno") is not True):
        return None
    k=act.get("clave")
    pasos=act.get("programa") or ()
    if (k=="activada:white_worm_convierte_en_oro" and act.get("limite")=="en_tu_turno"
            and len(pasos)==4 and pasos[1].get("v")=="convertir"
            and len(act.get("objetivos_declaracion") or ())==1
            and act["objetivos_declaracion"][0].get("filtro")=="no_oro"):
        return "En tu turno: convierte la carta declarada que no sea Oro. Si su coste previo era 3 o más, eliges el Oro que Barajas al resolver."
    if (k=="activada:white_worm_reparte_cementerios" and act.get("limite") is None
            and len(pasos)==2 and pasos[0].get("op")=="repartir" and pasos[0].get("n")==3
            and pasos[0].get("zonas")==["cementerio"] and pasos[1].get("v")=="robar"):
        return "Baraja y/o destierra hasta tres cartas de los Cementerios; Roba una carta."
    return None


def _modo_muma(g,c,act):
    if (impresion(g,c) not in {("dracula","1005"),("dracula","1024")}
            or not c.zona.en_juego or act.get("coste") is not None
            or act.get("una_vez_por_turno") is not True):
        return None
    k=act.get("clave")
    op=act.get("opcion")
    if k=="activada:muma_juega_aliado_coste_1":
        if op=="mano" and act.get("programa")==[{"v":"jugar","params":{
                "origen":"mano","filtro":"aliado_coste_1","sin_coste":True}}]:
            return "Juega un Aliado de coste 1 de tu Mano sin pagar su coste. Lo eliges durante la resolución."
        if op=="cementerio" and act.get("programa")==[{"v":"jugar","params":{
                "carta":{"ref":"aliado_de_cementerio"},"sin_coste":True}}]:
            return "Declara un Aliado de coste 1 de tu Cementerio para jugarlo sin pagar su coste."
    if (k=="activada:muma_roba_dos_proteccion" and op is None
            and act.get("programa")==[{"v":"robar","params":{"n":2,"hasta":True}},
                                      {"v":"proteger_jugador","params":{"duracion":"proximo_turno"}}]):
        return "Decide cuánto Robar (hasta dos) y no puedes ser afectado por el oponente hasta tu próximo turno."
    return None


def _modo_murcielago(g,c,act):
    if (impresion(g,c)!=("dracula","1035") or not c.zona.en_juego
            or act.get("clave")!=_MURCIELAGO_CLAVE or act.get("coste") is not None
            or act.get("una_vez_por_turno") is not True):
        return None
    lado=_murcielago_lado_pasos(act.get("programa",()))
    if lado is None or act.get("opcion")!=lado:
        return None
    quien="Tú" if lado=="propio" else "Tu oponente"
    return f"{quien} Botará tantas cartas como fuerzas distintas haya entre los Aliados en juego."


def _modo_ony_nefertiti_jabber(g,c,act):
    # Only exact offered branches. Do not publish hidden candidates or costs;
    # the existing selector exposes each public/owner-private objective.
    if (c is None or c.def_id<0 or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or c.jugador_de_juego!=g.quien_decide()
            or g.state.turno_de!=g.quien_decide()
            or g.state.tipo_efectivo(c) is not CardType.ALIADO
            or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("respuesta") is not None):
        return None
    imp=impresion(g,c);modo=act.get("opcion");prog=act.get("programa")
    if (imp==("onyria","3336") and act.get("clave")=="activada:jabberwocky_roba_descarta_o_busca"
            and act.get("limite")=="en_tu_turno" and not act.get("objetivos_declaracion")):
        if modo=="robar_descartar" and prog==[
                {"v":"robar","params":{"n":3}},{"v":"descartar","params":{"n":1}}]:
            return "Roba tres cartas y Descarta una de tu mano."
        if modo=="buscar_aliado" and prog==[
                {"v":"buscar","params":{"n":1,"castillo":"propio","destino":"mano","filtro":"aliado"}}]:
            return "Busca un Aliado en tu Castillo y ponlo en tu mano."
    if (imp==("onyria","3349") and act.get("clave")=="activada:nefertiti_baraja_o_destruye_y_baraja_tres"
            and act.get("momentos")==["vigilia_propia"] and g.state.tp.name=="VIGILIA_LIBRE"
            and modo in ("barajar","destruir")):
        clave="nefertiti_mesa_"+modo
        cem="nefertiti_cem_barajar_3349"
        if (act.get("objetivos_declaracion")==[
                {"clave":clave,"clase":"carta","zonas":["en_juego"],"de":"cualquiera",
                 "filtro":"coste_3_o_menos","n":1,"minimo":0},
                {"clave":cem,"clase":"carta","zonas":["cementerio"],"de":"cualquiera",
                 "n":3,"minimo":0,"movimiento_cementerio":"barajar"}]
                and prog==[{"v":modo,"params":{"carta":{"ref":clave}}},
                           {"v":"barajar","params":{"carta":{"ref":cem}}}]):
            return modo.capitalize()+" hasta una carta de coste 3 o menos y Baraja hasta tres cartas de los Cementerios."
    return None


def _modo_akuma_activada(g,c,act):
    if (impresion(g,c)!=("titanes","4260") or not c.zona.en_juego
            or act.get("clave")!="act:akuma_terrible_cem_o_robar"
            or act.get("una_vez_por_turno") is not True or act.get("coste") is not None):
        return None
    programa=act.get("programa")
    if (act.get("opcion")=="robar_1" and programa==[{"v":"robar","params":{"n":1}}]
            and not act.get("objetivos_declaracion")):
        return "Roba una carta."
    if (act.get("opcion")=="dest_cem"
            and programa==[{"v":"desterrar","params":{"carta":{"ref":"akuma_cementerios"}}}]
            and act.get("objetivos_declaracion")==[{"clave":"akuma_cementerios","clase":"carta",
                "zonas":["cementerio"],"de":"cualquiera","n":2,"minimo":0,"movimiento_cementerio":"desterrar"}]):
        return "Destierra hasta dos cartas de los Cementerios, incluido cero. Declara los blancos antes del Paso D."
    return None


_AKARI_ALMIRANTE=(("titanes","4013"),("titanes","4023"))
_AKARI_ACTIVADA="act:almirante_akari_barajar_anular_o_prevenir"


def _modo_almirante_akari(g,c,act):
    if (impresion(g,c) not in _AKARI_ALMIRANTE or act.get("clave")!=_AKARI_ACTIVADA
            or act.get("una_vez_por_turno") is not True
            or act.get("coste")!={"tipo":"accion","accion":"barajar","o_en_juego":True,"n":1}):
        return None
    # Se usa sólo para acciones ya enumeradas por el árbitro.
    modo=act.get("opcion")
    if modo=="anular" and act.get("respuesta")=={"categoria":"anular"}:
        return "Baraja una carta de tu Mano o que controles para anular la jugada de coste hasta 2."
    if modo=="prevenir" and act.get("respuesta")=={"categoria":"prevenir"}:
        return "Baraja una carta de tu Mano o que controles para prevenir que el efecto rival afecte a un Aliado."
    return None


def _modo_harker_anula_f62(g,c,act):
    op=act.get("opcion")
    if (impresion(g,c)!=("dracula","1011") or not c.zona.en_juego
            or act.get("clave")!="activada:harker_destruye_aliado_anula"
            or act.get("una_vez_por_turno") is not True or op not in {"arma","totem"}
            or act.get("coste")!={"tipo":"accion","accion":"destruir","n":1,"filtro":"aliado"}
            or act.get("respuesta")!={"categoria":"anular","filtro":op}
            or act.get("objetivos_declaracion")!=[
                {"clave":"jugada","clase":"jugada_en_curso","de":"cualquiera","filtro":op}]
            or act.get("programa")!=[{"v":"anular","params":{"carta":{"ref":"jugada"}}}]):
        return None
    tipo="Arma" if op=="arma" else "Tótem"
    return ("harker_anular_"+op,f"Destruye un Aliado que controlas para Anular el {tipo} que se está jugando.")


def _ficha_hy_brasil_f69(g,j,d,a,p,c,act):
    # Only descriptors for Actions already offered by the arbiter.
    from myl.engine.marcos import MarcoJugada
    v=d.vista
    if (impresion(g,c)!=("dracula","1176") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or c.uid not in v.por_uid
            or a.seleccion_oro_virtual is not None or a.sin_coste
            or act.get("una_vez_por_turno") is not True):
        return None
    k=act.get("clave"); modo=act.get("opcion")
    ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid]}
    if k=="activada:hy_brasil_bota_y_destierra":
        pasos=act.get("programa") or []
        if (p is not None or g.state.tp.name!="VIGILIA_LIBRE" or g.state.turno_de!=j
                or modo is not None or a.uids or act.get("coste") is not None
                or act.get("momentos")!=["vigilia_propia"] or len(pasos)!=2
                or pasos[0]!={"v":"botar","params":{"n":{"tipo":"conteo","zona":"en_juego","a":"ambos","filtro":"totem"},"a":"rival"}}
                or pasos[1].get("clave")!="hy_brasil_cementerio"
                or pasos[1].get("op")!="elegir_entre"):
            return None
        return {**ficha,"ventana":"activar","modo":"hy_brasil_bota_y_destierra",
                "descripcion":"Bota al rival una por cada Tótem en juego; luego destierra hasta tres cartas de un Cementerio.",
                "coste_declarado":{"oro_declarado":0}}
    if (k!="activada:hy_brasil_anular_talisman_o_totem" or modo not in ("talisman","totem")
            or p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or not g.elecciones or g.elecciones[0] is not p
            or act.get("coste")!={"tipo":"accion","accion":"desterrar","n":1,"zona":"mano"}
            or act.get("respuesta")!={"categoria":"anular","filtro":modo}
            or act.get("objetivos_declaracion")!=[{"clave":"jugada","clase":"jugada_en_curso","de":"cualquiera","filtro":modo}]
            or act.get("programa")!=[{"v":"anular","params":{"carta":{"ref":"jugada"}}}]
            or len(a.uids)!=1):
        return None
    pago=g._buscar_instancia(a.uids[0])
    # Own hand ONLY: descriptor is for the deciding player, never other seat.
    if (pago is None or pago.owner!=j or pago.zona is not Z.MANO or pago.uid not in v.por_uid
            or not any(x is pago for x in g.state.jugadores[j].mano)):
        return None
    m=g._marco_por_id(p.marco)
    if not isinstance(m,MarcoJugada) or m.en_e or m.anulada or m.coste_pagado is None:
        return None
    blanco=g._buscar_instancia(m.uid)
    tipo=CardType.TALISMAN if modo=="talisman" else CardType.TOTEM
    if (blanco is None or blanco.identidad_copia!=m.identidad_copia or not blanco.jugandose
            or g.state.tipo_efectivo(blanco) is not tipo):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    if ctx is None or ctx.get("tipo")!="jugada_publica" or ctx.get("asiento")!=m.controlador:
        return None
    d.extra.setdefault("responde_a",ctx)
    return {**ficha,"ventana":"responder","modo":"hy_brasil_anular_"+modo,
            "descripcion":"Destierra una carta de tu Mano para anular esta jugada.",
            "objetivo_publico":ctx,"pago_cartas":[v.por_uid[pago.uid]],
            "coste_declarado":{"oro_declarado":0,"accion":"desterrar","cantidad":1}}


def _modo_upir_castillo_en_e(g,j,p,d,a):
    """Solo las dos etiquetas publicas tras Bota3 en la activada de #1192."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p
            or p.privada or p.tipo.value!="opcion" or p.parametro!="elige"
            or p.clave!="upir_castillo" or p.candidatos or p.candidatos_etiquetas
            or p.minimo!=1 or p.maximo!=1 or a.tipo is not A.ELEGIR_OPCION
            or len(p.opciones)!=2 or set(p.opciones)!={"propio","rival"}
            or a.eleccion not in p.opciones or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre" or paso.get("clave")!=p.clave:
        return None
    opcs=paso.get("opciones") or []
    if len(opcs)!=2 or any(x.get("clave")!=lado or x.get("pasos")!=[
            {"v":"desterrar","params":{"n":2,"a":de,"zonas":["fondo_castillo"]}}]
            for x,lado,de in zip(opcs,("propio","rival"),("controlador","rival"))):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or not m.en_e
            or m.cancelada or m.controlador!=j or m.clave!="activada:upir_bota_tres"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1192")
            or c.identidad_copia!=m.identidad or not c.zona.en_juego
            or c.uid not in d.vista.por_uid):
        return None
    # El arbitro solo abre este selector si la rama condicional de Bota3
    # se cumplio. No inspeccionamos cartas del Castillo, ni en A ni en E.
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"upir_elegir_castillo_en_E","fuente":ref,
                                    "minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "castillo_asiento":j if a.eleccion=="propio" else 1-j,
            "descripcion":"Destierra dos cartas del fondo del Castillo "+a.eleccion+
                "; despues, Baraja hasta una carta de los Cementerios."}


def _modo_hy_brasil_cementerio_f69(g,j,p,d,a):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="elige"
            or p.clave!="hy_brasil_cementerio" or a.eleccion not in p.opciones
            or a.eleccion not in ("propio","rival") or not g.en_curso):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre" or paso.get("clave")!=p.clave:
        return None
    opcs=paso.get("opciones") or []
    if len(opcs)!=2 or any(x.get("clave")!=lado or x.get("pasos")!=[
            {"v":"desterrar","params":{"n":3,"zonas":["cementerio"],"a":de,"hasta":True}}]
            for x,lado,de in zip(opcs,("propio","rival"),("controlador","rival"))):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="activada:hy_brasil_bota_y_destierra"):
        return None
    c=g._buscar_instancia(m.fuente)
    if impresion(g,c)!=("dracula","1176") or c.identidad_copia!=m.identidad:
        return None
    # E only, once botar has resolved. No inspect or capture in A.
    fuente={"edicion":"dracula","numero":"1176","nombre":"HY BRASIL"}
    d.extra.setdefault("eleccion",{"tipo":"hy_brasil_elegir_cementerio_en_E","fuente_publica":fuente})
    return {"tipo":"elegir_modo","modo":a.eleccion,"fuente_publica":fuente,
            "cementerio_asiento":j if a.eleccion=="propio" else 1-j,
            "descripcion":"Desterrar hasta tres cartas del Cementerio "+("propio" if a.eleccion=="propio" else "rival")}


def _modo_bayou_refuerzo(g,c,act):
    """Descripcion exacta de dos modos ya tipados por el arbitro."""
    if (impresion(g,c)!=("dracula","1188")
            or act.get("clave")!="activada:bayou_descartar_o_destruir_para_refuerzo"
            or act.get("una_vez_por_turno") is not True):
        return None
    modo=act.get("opcion")
    pago={"descarta":("descartar","Descarta una carta de tu Mano"),
          "destruye":("destruir","Destruye una carta que controles")}.get(modo)
    if pago is None or act.get("coste")!={"tipo":"accion","accion":pago[0],"n":1}:
        return None
    ranura={"clave":"aliados","clase":"carta","zonas":["linea_defensa","linea_ataque"],
            "de":"cualquiera","filtro":"aliado_coste_2_o_menos","n":2,"minimo":0}
    objetivo={"ref":"aliados"}
    if (act.get("objetivos_declaracion")!=[ranura] or act.get("programa")!=[
            {"v":"modificar_fuerza","params":{"carta":objetivo,"n":1,"signo":"gana","duracion":"turno"}},
            {"v":"conceder_keyword","params":{"carta":objetivo,"keyword":"furia","duracion":"turno"}}]):
        return None
    return (pago[1] + "; hasta dos Aliados en juego de coste 2 o menos ganan 1 de Fuerza y Furia."
            + " Limite: una vez por turno entre los dos modos.")


_STRIGOI_ACT = "activada:strigoi_descarta_o_destruye_para_buscar"

def _strigoi_buscar(lado):
    return {"v":"buscar","params":{"n":2,"castillo":lado,
            "destino":"destierro","hasta":True,"filtro":"distinto_nombre_entre_ellas"}}

def _strigoi_ramas_validas(paso):
    if (not isinstance(paso,dict) or paso.get("op")!="elegir_entre"
            or paso.get("clave")!="strigoi_castillo"):
        return False
    opciones=paso.get("opciones") or ()
    return (len(opciones)==2 and all(isinstance(q,dict) for q in opciones)
            and {q.get("clave"):q.get("pasos") for q in opciones}
                =={lado:[_strigoi_buscar(lado)] for lado in ("propio","rival")})

def _modo_strigoi_act(g,c,act):
    if (impresion(g,c)!=("dracula","1043") or not c.zona.en_juego
            or act.get("clave")!=_STRIGOI_ACT
            or act.get("una_vez_por_turno") is not True
            or act.get("objetivos_declaracion")):
        return None
    modo=act.get("opcion")
    costes={"descartar":{"tipo":"accion","accion":"descartar","n":1},
            "destruir":{"tipo":"accion","accion":"destruir","n":1,"excluye_fuente":True}}
    ps=act.get("programa") or ()
    if (modo not in costes or act.get("coste")!=costes[modo]
            or len(ps)!=1 or not _strigoi_ramas_validas(ps[0])):
        return None
    return (("Descarta otra carta de tu Mano" if modo=="descartar"
             else "Destruye otra carta que controlas")
            + "; al resolver elige un Castillo y busca dos cartas de distinto nombre para Desterrarlas."
            + " Límite común una vez por turno.")

def _ficha_renfield_1012_c37(g,j,d,a,p,c,act):
    """Only the actual legal offer of the printed Cem activation."""
    v=d.vista
    k="activada:locura_renfield_pagar_desterrar_barajar_oro"
    if (impresion(g,c)!=("dracula","1012") or c.owner!=j
            or c.zona is not Z.CEMENTERIO or c.uid not in v.por_uid
            or p is not None or g.quien_decide()!=j
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or a.uids or a.sin_coste or act.get("clave")!=k
            or act.get("opcion") is not None or act.get("respuesta") is not None
            or act.get("zona")!="cementerio"
            or act.get("coste")!={"tipo":"accion","accion":"desterrar","fuente":True,"oro":1}
            or act.get("objetivos_declaracion")!=[{
                "clave":"renfield_oro_rival","clase":"carta","zonas":["reserva_oro","oro_pagado"],
                "de":"rival","filtro":"oro","n":1,"minimo":1}]
            or act.get("condiciones")!=[
                {"tipo":"historial","turno":"anterior_propio","jugador":"rival","evento":"entrada","tipo_carta":"oro","min":2},
                {"tipo":"controlas_al_menos","de":"oro","jugador":"rival","n":1,"filtro":{"tipo":"oro"}}]
            or act.get("programa")!=[{"v":"barajar","params":{"carta":{"ref":"renfield_oro_rival"}}}]):
        return None
    ref=v.por_uid[c.uid]
    f={"tipo":"activar_habilidad","carta":ref,"ventana":"activar","modo":"renfield_barajar_oro_rival",
       "descripcion":"Paga un Oro y Destierra esta carta de tu Cementerio para Barajar un Oro oponente.",
       "pago_cartas":[ref],"coste_declarado":{"oro_declarado":1,"accion":"desterrar","cantidad":1}}
    if a.seleccion_oro_virtual is not None:
        plan=_planes(g,j,a.seleccion_oro_virtual)
        if plan is None:return None
        f["oro_virtual"]=plan
    return f


def _ficha_espada_juicio_c20(g,j,d,a,p,c,act):
    """Solo ofertas existentes: los dos modos legales de la fuente en Cem."""
    v=d.vista
    mode=act.get("opcion")
    if (impresion(g,c)!=("dracula","1225") or c.owner!=j
            or c.zona is not Z.CEMENTERIO or c.uid not in v.por_uid
            or p is not None or g.quien_decide()!=j
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!="activada:espada_juicio_desterrarla_gana_o_pierde"
            or act.get("zona")!="cementerio" or mode not in ("gana","pierde")
            or act.get("respuesta") is not None
            or act.get("coste")!={"tipo":"accion","accion":"desterrar","fuente":True}
            or act.get("objetivos_declaracion")!=[{
                 "clave":"aliado","clase":"carta","zonas":["linea_defensa","linea_ataque"],
                 "de":"cualquiera","filtro":"aliado","n":1,"minimo":1}]
            or act.get("programa")!=[{"v":"modificar_fuerza","params":{
                 "carta":{"ref":"aliado"},"n":2,"signo":mode,"duracion":"permanente"}}]):
        return None
    ref=v.por_uid[c.uid]
    sentido="gane" if mode=="gana" else "pierda"
    return {"tipo":"activar_habilidad","carta":ref,"ventana":"activar","modo":mode,
            "descripcion":"Destierra esta Espada de tu Cementerio para que un Aliado "+sentido+" 2 de Fuerza permanentemente.",
            "pago_cartas":[ref],"coste_declarado":{"oro_declarado":0,"accion":"desterrar","cantidad":1}}


def _ficha_carro_sol_keyword_1136(g,j,d,a,p,c,act):
    """Only the three exact legal options of the Drac Oro, no targets yet."""
    v=d.vista
    modo=act.get("opcion")
    palabras={"furia":"Furia","indestructible":"Indestructible",
              "imbloqueable":"Imbloqueable"}
    if (impresion(g,c)!=("dracula","1136") or c.jugador_de_juego!=j
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or c.uid not in v.por_uid or g.quien_decide()!=j or p is not None
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!="activada:carro_sol_aliado_gana_keyword"
            or modo not in palabras or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("respuesta") is not None
            or act.get("objetivos_declaracion")!=[{
                "clave":"aliado","clase":"carta","zonas":["linea_defensa","linea_ataque"],
                "de":"cualquiera","filtro":"aliado_coste_2_o_menos","n":1,"minimo":1}]
            or act.get("programa")!=[{"v":"conceder_keyword","params":{
                "carta":{"ref":"aliado"},"keyword":modo,"duracion":"turno"}}]):
        return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
            "modo":modo,"descripcion":"Declara un Aliado de coste 2 o menos para que gane "+palabras[modo]+" por el turno.",
            "coste_declarado":{"oro_declarado":0},
            "importe_final":"se valida al declarar blancos y pagar; puede incluir tasas"}


def _ficha_udjat_1144(g,j,d,a,p,c,act):
    """Four arbiter offers. Hand payment is visible only to the acting seat."""
    v=d.vista
    k="activada:udjat_fuerza_o_barajar_robar"
    modo=act.get("opcion")
    textos={
        "ganan":"Dos Aliados ganan 1 de Fuerza por el turno.",
        "pierden":"Dos Aliados pierden 1 de Fuerza por el turno.",
        "gana_y_pierde":"Un Aliado gana 1 de Fuerza y otro pierde 1, por el turno.",
        "barajar_y_robar":"Baraja una carta de tu Mano como coste y Roba una carta.",
    }
    if (impresion(g,c)!=("dracula","1144") or c.uid not in v.por_uid
            or c.jugador_de_juego!=j or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or g.quien_decide()!=j or p is not None
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or act.get("clave")!=k or modo not in textos
            or not act.get("una_vez_por_turno") or a.sin_coste
            or a.seleccion_oro_virtual is not None or act.get("respuesta") is not None):
        return None
    f={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
       "modo":modo,"descripcion":textos[modo]}
    if modo=="barajar_y_robar":
        if (act.get("coste")!={"tipo":"accion","accion":"barajar","n":1}
                or act.get("programa")!=[{"v":"robar","params":{"n":1}}]
                or len(a.uids)>1):
            return None
        if a.uids:
            paga=g._buscar_instancia(a.uids[0])
            if paga is None or paga.owner!=j or paga.zona is not Z.MANO or paga.uid not in v.por_uid:
                return None
        f["coste_declarado"]={"accion":"barajar","origen":"mano_propia","cantidad":1,"oro_declarado":0}
        f["pago_cartas"]=[v.por_uid[u] for u in a.uids]
    elif act.get("coste") is not None or a.uids:
        return None
    return f


def _ficha_estaca_martillo_barajar_c26(g,j,d,a,p,c,act):
    """Solo la rama exacta ofrecida de #1032, sin crear otra acción."""
    v=d.vista
    if (impresion(g,c)!=("dracula","1032") or c.jugador_de_juego!=j
            or c.zona is not Z.LINEA_APOYO or c.uid not in v.por_uid
            or p is not None or g.quien_decide()!=j
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!="activada:estaca_martillo_baraja_o_busca"
            or act.get("opcion")!="barajar" or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("respuesta") is not None
            or act.get("objetivos_declaracion")!=[{
                "clave":"aliado","clase":"carta","zonas":["linea_defensa","linea_ataque","linea_apoyo"],
                "de":"cualquiera","filtro":"aliado_coste_2_o_menos","n":1,"minimo":1}]
            or act.get("programa")!=[{"v":"barajar","params":{"carta":{"ref":"aliado"}}}]):
        return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
            "modo":"estaca_martillo_barajar",
            "descripcion":"Declara un Aliado de coste 2 o menos para Barajarlo.",
            "coste_declarado":{"oro_declarado":0}}


def _ficha_estaca_martillo_buscar_c134(g,j,d,a,p,c,act):
    v=d.vista
    if (impresion(g,c)!=("dracula","1032") or c.jugador_de_juego!=j
            or c.zona is not Z.LINEA_APOYO or c.uid not in v.por_uid
            or p is not None or g.quien_decide()!=j
            or g.state.tp.name!="VIGILIA_LIBRE" or g.state.turno_de!=j
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!="activada:estaca_martillo_baraja_o_busca"
            or act.get("opcion")!="buscar" or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("respuesta") is not None
            or act.get("objetivos_declaracion")
            or act.get("programa")!=[{"v":"buscar","params":{"n":1,
                "origen":"castillo_propio","destino":"mano","filtro":"no_talisman"}}]):
        return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
            "modo":"estaca_martillo_buscar",
            "descripcion":"Busca una carta que no sea Talismán en tu Castillo y ponla en tu Mano.",
            "coste_declarado":{"oro_declarado":0}}


def _cementerio_maldito_tipo_paso_c36(paso):
    if (not isinstance(paso,dict) or paso.get("op")!="elegir_entre"
            or paso.get("clave")!="cementerio_maldito_tipo"):
        return False
    opciones=paso.get("opciones") or []
    return len(opciones)==3 and all(o.get("clave")==k and o.get("pasos")==[
        {"v":"conceder_keyword","params":{"keyword":"exhumar","zona":"cementerio",
         "de":"propio","filtro":k+"_coste_1_o_mas","todas":True,"duracion":"turno"}}]
        for o,k in zip(opciones,("aliado","arma","totem")))


def _ficha_cementerio_maldito_tipo_c36(g,j,d,a,p,c,act):
    v=d.vista;pasos=act.get("programa") or []
    if (impresion(g,c)!=("dracula","1017") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or c.uid not in v.por_uid
            or g.quien_decide()!=j or p is not None
            or g.state.tp.name not in ("VIGILIA_LIBRE","GUERRA_TALISMANES")
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!="activada:cementerio_maldito_tipo_exhumar"
            or act.get("una_vez_por_turno") is not True or act.get("coste") is not None
            or act.get("respuesta") is not None or act.get("opcion") is not None
            or act.get("objetivos_declaracion") or len(pasos)!=1
            or not _cementerio_maldito_tipo_paso_c36(pasos[0])):
        return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
            "modo":"cementerio_maldito_tipo_exhumar","coste_declarado":{"oro_declarado":0},
            "descripcion":"Elige Aliado, Arma o Tótem. Las cartas de ese tipo de coste 1 o más en tu Cementerio ganan Exhumar por el turno."}


def _modo_cementerio_maldito_tipo_c36(g,j,p,d,a):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.candidatos or p.tipo.value!="opcion"
            or p.parametro!="elige" or p.clave!="cementerio_maldito_tipo"
            or p.minimo!=1 or p.maximo!=1 or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or set(p.opciones)!={"aliado","arma","totem"}
            or len(p.opciones)!=3 or not g.en_curso
            or not _cementerio_maldito_tipo_paso_c36(p.paso_pendiente)):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="activada:cementerio_maldito_tipo_exhumar"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1017") or c.zona is not Z.LINEA_APOYO
            or c.identidad_copia!=m.identidad or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid):
        return None
    tipo={"aliado":"Aliado","arma":"Arma","totem":"Tótem"}[a.eleccion]
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"cementerio_maldito_elige_tipo_en_E","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":f"Elige {tipo}: las cartas de ese tipo de coste 1 o más en tu Cementerio ganan Exhumar por el turno."}


_HACHA_BUSCAR_1175 = "activada:hacha_seth_buscar_en_cada_castillo"
_HACHA_REPARTOS_1175 = {
    "propio_cementerio_rival_mano": ("propio", "rival", "mano"),
    "propio_cementerio_rival_destierro": ("propio", "rival", "destierro"),
    "rival_cementerio_propio_mano": ("rival", "propio", "mano"),
    "rival_cementerio_propio_destierro": ("rival", "propio", "destierro"),
}


def _hacha_reparto_valido_1175(paso):
    if (not isinstance(paso, dict) or paso.get("op") != "elegir_entre"
            or paso.get("clave") != "hacha_seth_reparto"):
        return False
    opciones=paso.get("opciones")
    if not isinstance(opciones,list) or len(opciones)!=4:
        return False
    vistos=set()
    for opcion in opciones:
        if not isinstance(opcion,dict):
            return False
        clave=opcion.get("clave")
        if clave not in _HACHA_REPARTOS_1175 or clave in vistos:
            return False
        vistos.add(clave)
        lado1,lado2,destino=_HACHA_REPARTOS_1175[clave]
        p1={"n":1,"origen":"castillo","castillo":lado1,"destino":"cementerio"}
        p2={"n":1,"origen":"castillo","castillo":lado2,"destino":destino}
        if lado2=="rival" and destino=="mano":
            p2["mano_de_su_dueno"]=True
        if opcion.get("pasos") != [{"v":"buscar","params":p1},{"v":"buscar","params":p2}]:
            return False
    return True


def _ficha_hacha_buscar_1175(g,j,d,a,p,c,act):
    ps=act.get("programa") or ()
    if (impresion(g,c)!=("dracula","1175") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid
            or g.quien_decide()!=j or g.state.turno_de!=j
            or g.state.tp.name!="VIGILIA_LIBRE" or p is not None
            or a.uids or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("clave")!=_HACHA_BUSCAR_1175
            or act.get("momentos")!=["vigilia_propia"]
            or act.get("una_vez_por_turno") is not True
            or act.get("coste") is not None or act.get("respuesta") is not None
            or act.get("objetivos_declaracion") or act.get("opcion") is not None
            or len(ps)!=1 or not _hacha_reparto_valido_1175(ps[0])):
        return None
    return {"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],
            "ventana":"activar","modo":"hacha_seth_buscar_en_cada_castillo",
            "descripcion":"Busca en ambos Castillos; elige el reparto al resolver.",
            "coste_declarado":{"oro_declarado":0}}


def _hacha_marco_en_e_1175(g,j,p,d):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.jugador!=j or p.jugador_programa not in (None,j)
            or g.quien_decide()!=j or not g.en_curso):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada"
            or m.clave!=_HACHA_BUSCAR_1175 or not m.en_e
            or m.cancelada or m.controlador!=j):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1175") or c.uid not in d.vista.por_uid):
        return None
    # Certificar el programa DECLARADO, no _pasos_previstos (que pronostica
    # solo el verbo comun para Colapso). Nada acerca de cartas ocultas.
    ps=g._pasos_planos_habilidad(list(m.programa))
    if len(ps)!=1 or not _hacha_reparto_valido_1175(ps[0]):
        return None
    publica={"edicion":"dracula","numero":"1175","nombre":"Hacha de Seth"}
    if (c.zona is Z.LINEA_APOYO and c.identidad_copia==m.identidad
            and c.jugador_de_juego==j):
        return {"fuente":d.vista.por_uid[c.uid],"fuente_publica":publica}
    # C36: la fuente puede salir al Cementerio y el marco sigue resolviendo.
    # Solo esta rama observada, fuente PUBLICA y acto historico PUBLICO.
    # No devolver alias de una copia actual como si fuera la copia previa.
    if (c.zona is Z.CEMENTERIO
            and any(e.get("tipo")=="habilidad_activada" and e.get("carta")==m.fuente
                    and e.get("jugador")==j and e.get("clave")==_HACHA_BUSCAR_1175
                    and e.get("turno")==g.state.turno for e in g.eventos_publicos())):
        return {"fuente_publica":publica}
    return None


def _modo_hacha_reparto_e_1175(g,j,p,d,a):
    if (p is None or p.privada or p.tipo.value!="opcion"
            or p.clave!="hacha_seth_reparto" or p.parametro!="elige"
            or not set(p.opciones)==set(_HACHA_REPARTOS_1175)
            or a.eleccion not in p.opciones
            or not _hacha_reparto_valido_1175(p.paso_pendiente or {})):
        return None
    ctx=_hacha_marco_en_e_1175(g,j,p,d)
    if ctx is None:
        return None
    lado1,lado2,destino=_HACHA_REPARTOS_1175[a.eleccion]
    d.extra.setdefault("eleccion",{"tipo":"reparto_hacha_seth_en_e",**ctx})
    return {"tipo":"elegir_modo","modo":a.eleccion,**ctx,
            "descripcion":"Busca una carta para Cementerio del Castillo "+lado1+
                          " y otra para "+destino+" del Castillo "+lado2+" (de su dueno)."}


def _busqueda_estaca_propia_c134(g,j,p,d,acciones):
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.cards import CardType
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.tipo.value!="cartas" or p.jugador!=j or p.jugador_programa!=j
            or p.clave!=f"buscar:{j}:castillo_propio" or not p.privada
            or p.parametro!="seleccion" or p.destino!="mano"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or p.dueno_castillo!=j or not p.revelar_busqueda_filtrada
            or not p.barajar_castillo_despues or (p.minimo,p.n,p.maximo)!=(0,1,1)
            or d.menu or not acciones or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or not m.en_e
            or m.cancelada or m.controlador!=j
            or m.clave!="activada:estaca_martillo_baraja_o_busca"):
        return False
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1032") or c.zona is not Z.LINEA_APOYO
            or c.jugador_de_juego!=j or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad):
        return False
    if g._pasos_previstos(m)!=[{"v":"buscar","params":{"n":1,
            "origen":"castillo_propio","destino":"mano","filtro":"no_talisman"}}]:
        return False
    castillo=g.state.jugadores[j].castillo
    if len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    for u in set(p.candidatos)|set(p.eleccion_uids):
        x=g._buscar_instancia(u)
        if (x is None or x.def_id<0 or x.owner!=j or x.zona is not Z.CASTILLO
                or not any(x is y for y in castillo)
                or g.db.get(x.def_id).tipo is CardType.TALISMAN):
            return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,j,castillo,prefijo="em",
        alcance="laboratorio_estricto_estaca_buscar_1032",
        contexto={"tipo":"buscar_estaca_martillo_castillo_propio",
                  "fuente":d.vista.por_uid[c.uid],
                  "castillo_publico":"propio","operacion":"buscar",
                  "destino_indicado":"Mano propia"})


def _busqueda_hacha_rival_1175(g,j,p,d,acciones):
    if (p is None or p.tipo.value!="cartas" or not p.privada
            or p.jugador_programa!=j or p.parametro!="seleccion"
            or p.clave!=f"buscar:{j}:castillo_rival"
            or p.destino not in ("cementerio","mano","destierro")
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or (p.minimo,p.n,p.maximo)!=(0,1,1) or d.menu or not acciones):
        return False
    ctx=_hacha_marco_en_e_1175(g,j,p,d)
    if ctx is None:
        return False
    lado=1-j
    castillo=g.state.jugadores[lado].castillo
    if p.dueno_castillo!=lado or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,lado,castillo,prefijo="hs",
        alcance="laboratorio_estricto_hacha_seth_1175",
        contexto={"tipo":"buscar_hacha_seth_castillo_rival",**ctx,
                  "castillo_publico":"rival","operacion":"buscar",
                  "destino_indicado":p.destino+" de su propietario"})


def _ficha_prestamo_estaca_c50(g,j,d,a,p,c,act):
    """Two witnessed loan actions; a already belongs to arbiter's legal list."""
    v=d.vista; zonas={Z.CEMENTERIO,Z.DESTIERRO}
    if (g.quien_decide()!=j or p is not None or a.tipo is not A.ACTIVAR_HABILIDAD
            or c.zona not in zonas or c.uid not in v.por_uid
            or c.owner not in (0,1) or c.def_id<0 or c.jugandose
            or g.db.get(c.def_id).coste_oro!=2
            or a.seleccion_oro_virtual or act.get("respuesta") is not None
            or act.get("una_vez_por_turno") is not True
            or act.get("objetivos_declaracion")):
        return None
    pe=g._permiso_activar_fuera(j,c)
    if (not isinstance(pe,dict) or not any(x is pe for x in g.state.permisos_activar_fuera)
            or pe.get("jugador")!=j or pe.get("hasta_turno")!=g.state.turno
            or pe.get("n")!=1 or pe.get("usadas")!=0 or pe.get("coste_max")!=2
            or pe.get("dueno_zonas_fuera")!="ambos" or pe.get("incluir_en_juego") is not False
            or pe.get("tipo") is not None
            or set(pe.get("zonas",()))!={z.value for z in zonas}):
        return None
    u=pe.get("fuente")
    x=g._buscar_instancia(u) if type(u) is int and u in v.por_uid else None
    if (x is None or x.owner!=j or x.zona not in zonas or x.jugandose
            or impresion(g,x)!=("dracula","1030")):
        return None
    # Public witness of this turn's grant; never serialize the event or UID.
    if not any(e.get("tipo")=="permiso_activar_fuera" and e.get("turno")==g.state.turno
               and e.get("jugador")==j and e.get("fuente")==u
               and e.get("coste_max")==2 and e.get("n")==1
               and set(e.get("zonas",()))=={z.value for z in zonas}
               for e in g.eventos_publicos()):
        return None
    imp=impresion(g,c);seleccion=tuple(a.uids)
    if (imp==("dracula","1033")
            and act.get("clave")=="activada:castillo_dracula_pagar_oro_tres_modos"
            and act.get("opcion")=="bota_cinco"
            and act.get("coste")=={"tipo":"oro","n":1}
            and act.get("programa")==[{"v":"botar","params":{"n":5,"a":"rival"}}]
            and not seleccion):
        modo="estaca_presta_castillo_bota_cinco"
        texto="Utiliza la habilidad prestada: paga un Oro para que tu oponente Bote cinco cartas."
    elif (imp==("dracula","1038")
            and act.get("clave")=="activada:barachiel_descarta_totem_roba"
            and act.get("opcion") is None
            and act.get("coste")=={"tipo":"accion","accion":"descartar","n":1,"filtro":"totem"}
            and act.get("programa")==[{"v":"robar","params":{"n":1}}]):
        # No evidence from opponent's hidden hand. Filter only the actor's
        # own visible candidates (the arbiter already supplies the Action).
        from myl.engine.costes import candidatas_de_coste
        try:
            cand=candidatas_de_coste(g,j,coste_activacion_declarado(act["coste"]),fuente=c)
        except CosteNoPagable:
            return None
        propios={q.uid for q in cand if q.owner==j and q.zona is Z.MANO
                 and q.uid in v.por_uid and q in g.state.jugadores[j].mano
                 and g.state.tipo_efectivo(q) is CardType.TOTEM}
        if seleccion:
            if len(seleccion)!=1 or seleccion[0] not in propios:
                return None
        elif len(propios)!=1:
            # Multi-choice deferred payment not exercised here; do not
            # claim a selection or disclose anything not supported.
            return None
        modo="estaca_presta_barachiel_descarta_totem"
        texto="Utiliza la habilidad prestada: descarta un Totem de tu Mano para Robar una carta."
    else:
        return None
    try:
        coste=coste_activacion_declarado(act["coste"],seleccion=seleccion or None)
        pago=_detalle_coste(coste)
    except CosteNoPagable:
        return None
    if pago is None:
        return None
    ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
           "descripcion":texto,"ventana":"activar","modo":modo,
           "coste_declarado":pago,
           "permiso_publico":{"fuente":v.por_uid[u],"modo":"estaca_activar_como_controlador"},
           "importe_final":"se valida al declarar blancos y pagar; puede incluir tasas"}
    if seleccion:
        ficha["pago_cartas"]=[v.por_uid[z] for z in seleccion]
    return ficha



def _ficha_activada_concedida_espejo_ony(g,j,d,a,p,c,act):
    """Public, active grant provenance; never infer by recipient name or key alone."""
    v=d.vista
    if (not c.zona.en_juego or c.jugador_de_juego!=j
            or g.state.tipo_efectivo(c) is not CardType.ALIADO
            or c.uid not in v.por_uid or a.uid!=c.uid or g.quien_decide()!=j
            or a.tipo is not A.ACTIVAR_HABILIDAD or (p is not None and p.tipo.value=="respuesta")
            or a.sin_coste or a.seleccion_oro_virtual is not None
            or act.get("una_vez_por_turno") is not True
            or act.get("opcion") is not None or act.get("respuesta") is not None):
        return None
    clave=act.get("clave")
    grants=g.entrada_concedida(c).get("activadas") or ()
    # Full active root, not just matching key. Printed same-key roots win in
    # Game._activadas_de; do not relabel them as granted.
    if act not in grants or any(x.get("clave")==clave for x in
            (g.habilidades.get(c.def_id,{}) or {}).get("activadas",())):
        return None
    prog=act.get("programa")
    ficha=None
    if (clave=="activada:moby_dick_destruye_carta_oponente"
            and g.state.turno_de==j and act.get("momentos")==["vigilia_propia"]
            and act.get("coste")=={"tipo":"accion","accion":"destruir","n":1,
                "zona":[Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value,Z.LINEA_APOYO.value,
                        Z.RESERVA_ORO.value,Z.ORO_PAGADO.value]}
            and act.get("objetivos_declaracion")==[{"clave":"objetivo","clase":"carta",
                "zonas":["en_juego"],"de":"rival","filtro":"coste_2_o_menos","n":1,"minimo":1}]
            and prog==[{"v":"destruir","params":{"carta":{"ref":"objetivo"}}}]):
        from myl.engine.costes import candidatas_de_coste
        seleccion=tuple(a.uids)
        if len(seleccion)>1:return None
        try:
            declared=coste_activacion_declarado(act["coste"],seleccion=seleccion or None)
            pago=_detalle_coste(declared)
            if seleccion:
                x=g._buscar_instancia(seleccion[0])
                if (x is None or x.uid not in v.por_uid or not x.zona.en_juego
                        or x.jugador_de_juego!=j or not any(y is x for y in
                            candidatas_de_coste(g,j,coste_activacion_declarado(act["coste"]),fuente=c))):
                    return None
        except CosteNoPagable:
            return None
        if pago is None:return None
        ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
               "modo":"moby_dick_concedida","coste_declarado":pago,
               "importe_final":"se valida al pagar; puede incluir tasas",
               "descripcion":"Habilidad concedida: una vez en tu Vigilia, Destruye una carta que controles como coste para Destruir una carta oponente de coste 2 o menos."}
        if seleccion:ficha["pago_cartas"]=[v.por_uid[x] for x in seleccion]
        return ficha
    if (not a.uids and act.get("coste") is None
            and clave=="activada:mocha_dick_dos_del_cementerio"
            and g.state.turno_de==j
            and act.get("objetivos_declaracion")==[{"clave":"mocha_dick_cem","clase":"carta",
                "zonas":["cementerio"],"de":"propio","filtro":"aliado","n":2,"minimo":0}]
            and prog==[{"v":"poner_en_juego","params":{"carta":{"ref":"mocha_dick_cem"}}}]):
        ficha=("mocha_dick_concedida","Habilidad concedida: una vez en tu turno, declara hasta dos Aliados de tu Cementerio para ponerlos en juego sin habilidad.")
    if (not a.uids and act.get("coste") is None
            and clave=="activada:gnoll_busca_aliado_al_cementerio"
            and not act.get("objetivos_declaracion")
            and act.get("condiciones")==[{"tipo":"cartas_en_mano","n":4,"cmp":"<="}]
            and prog==[{"v":"buscar","params":{"n":1,"origen":"castillo_propio",
                                            "destino":"cementerio","filtro":"aliado"}}]):
        ficha=("gnoll_concedida","Habilidad concedida: si tienes cuatro o menos cartas en tu Mano, una vez por turno busca un Aliado en tu Castillo y ponlo en tu Cementerio. Elige al resolver.")
    if ficha is None:return None
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"descripcion":ficha[1],
            "modo":ficha[0],"ventana":"activar","oro_base_activacion":0,
            "importe_final":"se valida al pagar; puede incluir tasas"}



def _ficha_ony_activada_p0_real(g,j,d,a,p,c,act):
    """Only a real legal Action for the three exact printed roots; no menu expansion."""
    imp=impresion(g,c)
    if (not imp or imp[0]!="onyria" or c.uid not in d.vista.por_uid
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid
            or g.quien_decide()!=j or a.sin_coste or a.seleccion_oro_virtual is not None):
        return None
    cl=act.get("clave");mode=act.get("opcion");prog=act.get("programa")
    # The source must own the printed root, not a granted same-key ability.
    roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("activadas",()) if x.get("clave")==cl]
    if len(roots)!=1:return None
    from myl.engine.game import _expandir_opciones_activada
    if act not in (_expandir_opciones_activada(roots[0]) or ()):return None
    if imp[1] in ("3005","3165") and cl=="activada:peter_pan_oro_o_buscar_aliado":
        if (not c.zona.en_juego or c.jugador_de_juego!=j or a.uids or act.get("coste") is not None
                or act.get("una_vez_por_turno") is not True or act.get("respuesta") is not None
                or (p is not None and p.tipo.value=="respuesta")):return None
        table={
            "generar_oro_aliado_2":([{"v":"generar_oro","params":{"n":1,"restriccion":{"accion":"jugar_carta","tipos":["Aliados"],"coste_impreso_min":2}}}],
                "Genera un Oro para jugar Aliados de coste 2 o mas."),
            "buscar_aliado":([{"v":"buscar","params":{"origen":"castillo","destino":"mano","n":1,"filtro":"aliado"}}],
                "Busca un Aliado en tu Castillo y ponlo en tu Mano; elige al resolver.")}
        if mode not in table or prog!=table[mode][0]:return None
        return {"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],"ventana":"activar",
                "modo":mode,"coste_declarado":{"oro_declarado":0},"descripcion":table[mode][1]}
    if imp[1] in ("3003","3163") and cl=="activada:padre_dagon_destruir_o_prevenir":
        if(not c.zona.en_juego or c.jugador_de_juego!=j or a.uids or act.get("coste") is not None
                or act.get("una_vez_por_turno") is not True):return None
        if mode=="destruir_no_oro_rival":
            if (p is not None and p.tipo.value=="respuesta") or prog!=[
                {"v":"perder_habilidad","params":{"todas":True,"de":"rival","filtro":"no_oro","duracion":"fin_de_turno"}},
                {"v":"destruir","params":{"todas":True,"a":"rival","filtro":"no_oro"}}]:return None
            desc="Las cartas oponentes que no sean Oro pierden su habilidad y son Destruidas."
            win="activar"
        elif mode=="prevenir_aliados":
            if (p is None or p.tipo.value!="respuesta" or p.jugador!=j or not g.elecciones or g.elecciones[0] is not p
                    or act.get("respuesta")!={"categoria":"prevenir","evento":"afectar_carta"}
                    or act.get("objetivos_declaracion")!=[{"clave":"aliados","clase":"accion_prevenible","evento":"afectar_carta","de":"cualquiera","origen":"oponente","filtro":"aliado","n":"todos","minimo":1}]
                    or prog!=[{"v":"prevenir","params":{"carta":{"ref":"aliados"}}}]):return None
            desc="Previene que uno o mas Aliados afectados por el efecto oponente sean afectados. Elige el subconjunto legal."
            win="respuesta"
        else:return None
        return {"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],"ventana":win,
                "modo":mode,"coste_declarado":{"oro_declarado":0},"descripcion":desc}
    if imp[1]=="3025" and cl=="activada:van_helsing_sube_del_cementerio":
        if (c.zona is not Z.CEMENTERIO or c.owner!=j or mode not in ("cementerio","mano")
                or act.get("zona")!="cementerio" or act.get("respuesta") is not None
                or prog!=[{"v":"subir","params":{"fuente_propia":True}}]
                or (p is not None and p.tipo.value=="respuesta")):return None
        ex={"tipo":"accion","accion":"desterrar","n":1,"zona":mode}
        if mode=="cementerio":ex["excluye_fuente"]=True
        if act.get("coste")!=ex:return None
        from myl.engine.costes import candidatas_de_coste
        seleccion=tuple(a.uids)
        if len(seleccion)>1:return None
        try:
            declared=coste_activacion_declarado(ex,seleccion=seleccion or None)
            pago=_detalle_coste(declared)
            if seleccion:
                x=g._buscar_instancia(seleccion[0])
                z=Z.CEMENTERIO if mode=="cementerio" else Z.MANO
                if (x is None or x.uid==c.uid or x.uid not in d.vista.por_uid or x.owner!=j or x.zona is not z
                        or not any(y is x for y in candidatas_de_coste(g,j,coste_activacion_declarado(ex),fuente=c))):return None
        except CosteNoPagable:return None
        if pago is None:return None
        f={"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],"ventana":"activar",
           "modo":mode,"coste_declarado":pago,"descripcion":"Destierra una carta de tu "+("Cementerio" if mode=="cementerio" else "Mano")+" como coste para subir este Van Helsing desde tu Cementerio a tu Mano."}
        if seleccion:f["pago_cartas"]=[d.vista.por_uid[x] for x in seleccion]
        return f
    return None


# Exact printed root snapshots, not a name/text or arbitrary response fallback.
import json as _json_panresp
_ONY_PANRESP_ROOTS=_json_panresp.loads(r"""{"3321":{"clave":"activada:malevolente_anula_o_previene_salida","texto":"Puedes Desterrarlo para Anular un Talismán de coste 2 o menos o para prevenir que una carta salga del juego.","opciones":[{"id":"anular_talisman","texto":"Anular un Talismán de coste 2 o menos.","respuesta":{"categoria":"anular"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"jugada","clase":"jugada_en_curso","de":"cualquiera","filtro":"talisman_coste_2_o_menos","n":1,"minimo":1}],"programa":[{"v":"anular","params":{"carta":{"ref":"jugada"}}}]},{"id":"prevenir_salida","texto":"Prevenir que una carta salga del juego.","respuesta":{"categoria":"prevenir","evento":"salir_del_juego"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"objeto","clase":"accion_prevenible","evento":"salir_del_juego","de":"cualquiera","origen":"cualquiera","n":1,"minimo":1}],"programa":[{"v":"prevenir","params":{"carta":{"ref":"objeto"}}}]}]},"3371":{"clave":"activada:jaculus_anula_carta_barata","texto":"Puedes Desterrarlo para Anular una carta de coste 1 o menos.","coste":{"tipo":"accion","accion":"desterrar","fuente":true},"respuesta":{"categoria":"anular"},"objetivos_declaracion":[{"clave":"jugada","clase":"jugada_en_curso","de":"cualquiera","filtro":"coste_1_o_menos","n":1,"minimo":1}],"programa":[{"v":"anular","params":{"carta":{"ref":"jugada"}}}]},"3372":{"clave":"activada:gersemi_anula_oponente_coste_1","texto":"Puedes Desterrar este Aliado para Anular una carta oponente de coste 1 o menos.","respuesta":{"categoria":"anular"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"jugada","clase":"jugada_en_curso","de":"rival","filtro":"coste_1_o_menos","n":1,"minimo":1}],"programa":[{"v":"anular","params":{"carta":{"ref":"jugada"}}}]},"3049":{"clave":"activada:angel_gadreel_previene_totem","texto":"Puedes Desterrarlo para prevenir que un Tótem sea Anulado o su habilidad cancelada.","opciones":[{"id":"anular","texto":"Prevenir que un Tótem sea Anulado.","respuesta":{"categoria":"prevenir","evento":"anular"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"objeto","clase":"accion_prevenible","evento":"anular","de":"cualquiera","origen":"cualquiera","filtro":"totem","n":1,"minimo":1}],"programa":[{"v":"prevenir","params":{"carta":{"ref":"objeto"}}}]},{"id":"cancelar","texto":"Prevenir que la habilidad de un Tótem sea cancelada.","respuesta":{"categoria":"prevenir","evento":"cancelar"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"objeto","clase":"accion_prevenible","evento":"cancelar","de":"cualquiera","origen":"cualquiera","filtro":"totem","n":1,"minimo":1}],"programa":[{"v":"prevenir","params":{"carta":{"ref":"objeto"}}}]}]},"3063":{"clave":"activada:wendy_previene_aliado","texto":"Puedes Desterrarlo para prevenir que un Aliado sea Anulado o su habilidad cancelada.","opciones":[{"id":"anular","texto":"Prevenir que un Aliado sea Anulado.","respuesta":{"categoria":"prevenir","evento":"anular"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"objeto","clase":"accion_prevenible","evento":"anular","de":"cualquiera","origen":"cualquiera","filtro":"aliado","n":1,"minimo":1}],"programa":[{"v":"prevenir","params":{"carta":{"ref":"objeto"}}}]},{"id":"cancelar","texto":"Prevenir que la habilidad de un Aliado sea cancelada.","respuesta":{"categoria":"prevenir","evento":"cancelar"},"coste":{"tipo":"accion","accion":"desterrar","fuente":true},"objetivos_declaracion":[{"clave":"objeto","clase":"accion_prevenible","evento":"cancelar","de":"cualquiera","origen":"cualquiera","filtro":"aliado","n":1,"minimo":1}],"programa":[{"v":"prevenir","params":{"carta":{"ref":"objeto"}}}]}]}}""")


def _ficha_ony_panresp(g,j,d,a,p,c,act):
    imp=impresion(g,c)
    if (not imp or imp[0]!="onyria" or imp[1] not in _ONY_PANRESP_ROOTS
            or c.uid not in d.vista.por_uid or c.jugador_de_juego!=j
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or g.state.tipo_efectivo(c) is not CardType.ALIADO
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid or a.uids or a.pares
            or a.sin_coste or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None or g.quien_decide()!=j
            or p is None or not g.elecciones or g.elecciones[0] is not p
            or p.tipo.value!="respuesta" or p.jugador!=j):return None
    n=imp[1];root=_ONY_PANRESP_ROOTS[n]
    roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("activadas",())
                                  if x.get("clave")==root.get("clave")]
    from myl.engine.game import _expandir_opciones_activada
    if roots!=[root]:return None
    # These two exact printed roots have no modal expansion. Require the
    # actual declaration to equal its snapshot, not an open fallback.
    if n in ("3371","3372"):
        if "opciones" in root or act!=root:return None
    elif act not in (_expandir_opciones_activada(root) or ()):return None
    from myl.engine.marcos import MarcoJugada
    from myl.engine import GameError
    from myl.engine.costes import candidatas_de_coste
    # Only the five reproduced options. Not alternate prevenir salida or cancelar.
    mode={"3321":"anular_talisman","3371":None,"3372":None,"3049":"anular","3063":"anular"}[n]
    if n=="3321" and act.get("opcion")=="prevenir_salida":mode="prevenir_salida"
    if act.get("opcion")!=mode or act.get("coste")!={"tipo":"accion","accion":"desterrar","fuente":True}:return None
    try:
        spec=coste_activacion_declarado(act["coste"])
        pago=_detalle_coste(spec)
        if pago is None or not any(x is c for x in candidatas_de_coste(g,j,spec,fuente=c)):return None
    except CosteNoPagable:return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoJugada) or not any(x is m for x in g.en_curso)
            or m.en_e or m.anulada or m.coste_pagado is None):return None
    ctx=contexto_respuesta_laboratorio(g,j,d.vista)
    if ctx is None or ctx.get("tipo")!="jugada_publica":return None
    target=g._buscar_instancia(m.uid)
    if target is None or target.identidad_copia!=m.identidad_copia or not target.jugandose:return None
    ctx=dict(ctx)
    desc=None
    if n=="3321" and act.get("opcion")=="prevenir_salida":
        # Reproduced #3313: public target declared in A, visible en juego.
        # No private lookup and no action generated by this projection.
        if (impresion(g,target)!=("onyria","3313")
                or act.get("respuesta")!={"categoria":"prevenir","evento":"salir_del_juego"}
                or not g.puede_prevenir_marco(m,c)[0]):return None
        pasos=g._pasos_previstos(m)
        if pasos!=[{"v":"subir","params":{"carta":{"ref":"carta"}}},
                   {"v":"robar","params":{"n":2}}]:return None
        ran=act["objetivos_declaracion"][0]
        try:
            norm=g._normalizar_ranura_prevenible(ran,0,ran["clave"],act["respuesta"])
            cand=g._candidatas_accion_prevenible(j,norm,fuente=c)
        except GameError:return None
        if not cand:return None
        caps=[q for q in m.objetivos if q.get("ref")=="carta"]
        if len(caps)!=1 or len(cand)!=1:return None
        obj=cand[0]
        if (obj.uid!=caps[0].get("uid") or caps[0].get("identidad_copia")!=obj.identidad_copia
                or obj.uid not in d.vista.por_uid or not obj.zona.en_juego):return None
        ctx["protegido_publico"]={"carta":d.vista.por_uid[obj.uid]}
        desc="Destierra este Malevolente para prevenir que la carta pública declarada salga del juego."
        outmode="prevenir_salida"
    elif n in ("3321","3371","3372"):
        if (act.get("respuesta")!={"categoria":"anular"} or type(m.coste_b1) is not int
                or not 0<=m.coste_b1<=(2 if n=="3321" else 1)
                or (n=="3321" and g.state.tipo_efectivo(target) is not CardType.TALISMAN)
                or (n=="3372" and m.controlador==j)
                or not g.puede_anular_marco(m,c)[0]):return None
        desc={"3321":"Destierra este Malevolente para Anular el Talismán de coste 2 o menos.",
              "3371":"Destierra este Jaculus para Anular la carta de coste 1 o menos.",
              "3372":"Destierra este Gersemi para Anular la carta oponente de coste 1 o menos."}[n]
        outmode="anular_talisman" if n=="3321" else "anular_carta_coste_1"
    else:
        # Nested exact annulment: the responded Talismán must itself be
        # targeting the prior still-live public jugada, not a speculative object.
        if (act.get("respuesta")!={"categoria":"prevenir","evento":"anular"}
                or not g.puede_prevenir_marco(m,c)[0]):return None
        parent=g._marco_por_id(m.responde_a)
        if (not isinstance(parent,MarcoJugada) or not any(x is parent for x in g.en_curso)
                or parent.en_e or parent.anulada):return None
        protected=g._buscar_instancia(parent.uid)
        typ=CardType.TOTEM if n=="3049" else CardType.ALIADO
        if (protected is None or not protected.jugandose
                or g.state.tipo_efectivo(protected) is not typ):return None
        # A nested annulment materializes the target identity at its A
        # (Game._captura_objetivo). The earlier jugada may have captured None.
        # Require the exact live copy captured by the public annulment,
        # additionally reject any conflicting materialized parent identity.
        caps=[cap for cap in m.objetivos
              if cap.get("marco")==parent.id and cap.get("uid")==protected.uid
              and cap.get("identidad_copia") is not None
              and cap["identidad_copia"]==protected.identidad_copia]
        if (len(caps)!=1 or (parent.identidad_copia is not None
                 and parent.identidad_copia!=protected.identidad_copia)):return None
        ran=act["objetivos_declaracion"][0]
        try:
            norm=g._normalizar_ranura_prevenible(ran,0,ran["clave"],act["respuesta"])
            cand=g._candidatas_accion_prevenible(j,norm,fuente=c)
        except GameError:return None
        if len(cand)!=1 or cand[0] is not protected:return None
        # Same public declaration that originally opened D. Never infer the
        # name of a card still hidden: no public witness => no projection.
        pd=g.db.get(protected.def_id)
        ev=next((x for x in reversed(g.eventos_publicos()) if x.get("tipo")=="jugada_declarada"
                 and x.get("carta")==parent.uid and x.get("jugador")==parent.controlador
                 and x.get("turno")==g.state.turno and x.get("nombre")==pd.nombre),None)
        pimp=impresion(g,protected)
        if ev is None or pimp is None:return None
        obj={"asiento":parent.controlador,"nombre":pd.nombre,"edicion":pimp[0],"numero":pimp[1]}
        if protected.uid in d.vista.por_uid:obj["carta"]=d.vista.por_uid[protected.uid]
        ctx["protegido_publico"]=obj
        desc="Destierra esta fuente para prevenir la Anulación del "+("Tótem" if n=="3049" else "Aliado")+" declarado públicamente."
        outmode="prevenir_anular_totem" if n=="3049" else "prevenir_anular_aliado"
    return {"tipo":"activar_habilidad","carta":d.vista.por_uid[c.uid],"ventana":"responder",
            "modo":outmode,"descripcion":desc,"coste_declarado":pago,"objetivo_publico":ctx,
            "importe_final":"se valida al pagar; puede incluir tasas"}


_XONY_DRAC_PREV_ROOTS={'amor': {'clave': 'activada:amor_dulcinea_previene_ganar_control', 'texto': 'Puedes Desterrar esta carta de tu mano para prevenir que tu oponente gane el control de una carta de la que seas dueño.', 'zona': 'mano', 'respuesta': {'categoria': 'prevenir', 'evento': 'afectar_carta'}, 'coste': {'tipo': 'accion', 'accion': 'desterrar', 'fuente': True}, 'objetivos_declaracion': [{'clave': 'objeto', 'clase': 'accion_prevenible', 'evento': 'afectar_carta', 'de': 'dueno', 'origen': 'oponente', 'verbos': ['ganar_control', 'intercambiar_control'], 'n': 1, 'minimo': 1}], 'programa': [{'v': 'prevenir', 'params': {'carta': {'ref': 'objeto'}}}]}, 'jer': {'clave': 'activada:jeremiel_destruye_totem_gana_control', 'texto': 'Una vez por turno, puedes Destruir un Totem que controles para ganar el control de una carta oponente del mismo o menor coste.', 'una_vez_por_turno': True, 'objetivos_declaracion': [{'clave': 'totem', 'clase': 'carta', 'zonas': ['linea_apoyo'], 'de': 'propio', 'filtro': 'totem', 'n': 1, 'minimo': 1}, {'clave': 'rival', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'n': 1, 'minimo': 1, 'coste_no_mayor_que': 'totem', 'control_ganable': True}], 'programa': [{'v': 'destruir', 'params': {'carta': {'ref': 'totem'}}}, {'op': 'si', 'condicion': {'tipo': 'hecho_previo', 'verbo': 'destruir', 'n': 1}, 'entonces': [{'v': 'ganar_control', 'params': {'carta': {'ref': 'rival'}}}]}]}, 'alu': {'clave': 'activada:alucard_destierra_tope_o_dos', 'texto': 'Una vez por turno, Destierra cinco cartas del tope del Castillo oponente o hasta dos cartas en juego cuyos costes sumen hasta 3.', 'una_vez_por_turno': True, 'opciones': [{'id': 'tope_rival', 'programa': [{'v': 'desterrar', 'params': {'n': 5, 'zonas': ['tope_castillo'], 'a': 'rival', 'afecta_jugador': True}}]}, {'id': 'dos_en_juego', 'objetivos_declaracion': [{'clave': 'cartas', 'clase': 'carta', 'zonas': ['linea_defensa', 'linea_ataque', 'linea_apoyo', 'reserva_oro', 'oro_pagado'], 'de': 'cualquiera', 'filtro': 'coste_3_o_menos', 'n': 2, 'minimo': 0, 'suma_coste_max': 3}], 'programa': [{'v': 'desterrar', 'params': {'carta': {'ref': 'cartas'}}}]}]}}


def _ficha_xony_drac_prevencion(g,j,d,a,p,c,act):
    """Exact two reproduced cross-edition responses. Input is native legal Action."""
    imp=impresion(g,c);v=d.vista
    if (imp not in {("onyria","3354"),("onyria","3321")} or c.uid not in v.por_uid
            or a.tipo is not A.ACTIVAR_HABILIDAD or a.uid!=c.uid or a.uids or a.pares
            or a.sin_coste or a.via_castillo or a.via_exhumar or a.via_destierro
            or a.seleccion_oro_virtual is not None or g.quien_decide()!=j or p is None
            or not g.elecciones or g.elecciones[0] is not p or p.tipo.value!="respuesta" or p.jugador!=j):
        return None
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.game import _expandir_opciones_activada
    from myl.engine import GameError
    from myl.engine.costes import candidatas_de_coste
    from myl.engine.efectos import enriquecer_refs_objetivo
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.controlador==j
            or m.en_e or m.cancelada or not any(x is m for x in g.en_curso)):return None
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or fuente.def_id<0 or not fuente.zona.en_juego or fuente.uid not in v.por_uid
            or fuente.jugador_de_juego!=m.controlador or m.identidad is None or fuente.identidad_copia!=m.identidad):return None
    pp=impresion(g,fuente)
    roots=(g.habilidades.get(c.def_id) or {}).get("activadas",[])
    if imp[1]=="3354":
        raiz=_XONY_DRAC_PREV_ROOTS["amor"]
        if (c.zona is not Z.MANO or c.owner!=j or act!=raiz or
                [x for x in roots if x.get("clave")==raiz["clave"]]!=[raiz]
                or pp not in {("dracula","1004"),("dracula","1023")}
                or m.clave!="activada:jeremiel_destruye_totem_gana_control"):return None
        root=_XONY_DRAC_PREV_ROOTS["jer"]
        targetref="rival";modo="prevenir_ganar_control"
        prog=g._jeremiel_programa_b_e(fuente,root)
        if prog!=[{"v":"ganar_control","params":{"carta":{"ref":"rival"}}}]:return None
        declaracion=root
        desc="Destierra este Talismán de tu Mano para prevenir que el oponente gane control de la carta declarada de la que eres dueño."
    else:
        raiz=_ONY_PANRESP_ROOTS["3321"]
        if (c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) or c.jugador_de_juego!=j
                or g.state.tipo_efectivo(c) is not CardType.ALIADO or act.get("opcion")!="prevenir_salida"
                or [x for x in roots if x.get("clave")==raiz["clave"]]!=[raiz]
                or act not in (_expandir_opciones_activada(raiz) or ())
                or pp!=("dracula","1010") or m.clave!="activada:alucard_destierra_tope_o_dos"):return None
        root=_XONY_DRAC_PREV_ROOTS["alu"]
        declaracion=next((x for x in _expandir_opciones_activada(root) if x.get("opcion")=="dos_en_juego"),None)
        if declaracion is None:return None
        targetref="cartas";modo="prevenir_salida"
        prog=declaracion.get("programa")
        if prog!=[{"v":"desterrar","params":{"carta":{"ref":"cartas"}}}]:return None
        desc="Destierra este Malevolente para prevenir que una de las cartas públicas afectadas por Alucard salga del juego; elige una."
    orig=[x for x in (g.habilidades.get(fuente.def_id) or {}).get("activadas",[]) if x.get("clave")==m.clave]
    if orig!=[root] or not g.puede_prevenir_marco(m,c)[0]:return None
    caps=list(m.objetivos)
    filtered=[q for q in caps if q.get("ref")==targetref]
    if not filtered:return None
    try:
        # Exact normalized refs of the actual declared effect. No stripping
        # internal metadata or substituting an arbitrary target at resolution.
        ranuras=g._ranuras_de_habilidad(declaracion,declaracion["programa"])
        bound=enriquecer_refs_objetivo(prog,{q["clave"]:q for q in ranuras},fuente.uid,capturas=caps)
        if g._pasos_previstos(m)!=g._pasos_planos_habilidad(bound):return None
        ran=act["objetivos_declaracion"][0]
        norm=g._normalizar_ranura_prevenible(ran,0,ran["clave"],act["respuesta"])
        cand=g._candidatas_accion_prevenible(j,norm,fuente=c)
    except GameError:return None
    if not cand:return None
    for obj in cand:
        hits=[q for q in filtered if q.get("uid")==obj.uid and q.get("identidad_copia")==obj.identidad_copia
              and q.get("zona")==obj.zona.value]
        if len(hits)!=1 or not obj.zona.en_juego or obj.uid not in v.por_uid:return None
        if imp[1]=="3354" and obj.owner!=j:return None
    if act.get("coste")!={"tipo":"accion","accion":"desterrar","fuente":True}:return None
    try:
        spec=coste_activacion_declarado(act["coste"])
        pago=_detalle_coste(spec)
        if pago is None or not any(x is c for x in candidatas_de_coste(g,j,spec,fuente=c)):return None
    except CosteNoPagable:return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    if (not ctx or ctx.get("tipo")!="habilidad_publica" or ctx.get("asiento")!=m.controlador
            or ctx.get("edicion")!=pp[0] or str(ctx.get("numero"))!=pp[1]):return None
    evento=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="objetivos_declarados"
                 and e.get("carta")==fuente.uid and e.get("clave")==m.clave
                 and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno),None)
    if evento is None:return None
    announced=set(objetivos_publicos_capturados(g,v,filtered,evento))
    refs=[v.por_uid[obj.uid] for obj in cand]
    if not set(refs)<=announced:return None
    # Only actual public candidates whom arbiter will allow in next selector.
    return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"responder",
            "modo":modo,"descripcion":desc,"coste_declarado":pago,
            "objetivo_publico":dict(ctx),"objetivos_prevenibles_publicos":refs,
            "importe_final":"se valida al pagar; puede incluir tasas"}


def _ficha_activada(g,j,d,a,p):
    v=d.vista
    c=g._buscar_instancia(a.uid)
    if not _zona_segura(v,c,j) or c.def_id<0:
        return None
    if a.pares or a.via_castillo or a.via_exhumar or a.via_destierro:
        return None
    if any(x not in v.por_uid for x in a.uids):
        return None
    opciones=g._activadas_de(c)
    i=0 if a.objetivo is None else a.objetivo
    if type(i) is not int or not 0<=i<len(opciones):
        return None
    act=opciones[i]
    xony_resp=_ficha_xony_drac_prevencion(g,j,d,a,p,c,act)
    if xony_resp is not None:return xony_resp
    resp_ony=_ficha_ony_panresp(g,j,d,a,p,c,act)
    if resp_ony is not None:return resp_ony
    def _fallback_ony_panoramica():
        from .perfil_ony_panorama import ficha_ony_panorama
        return ficha_ony_panorama(g,j,d,a,p,c,act,impresion,_detalle_coste)
    onyria_p0=_ficha_ony_activada_p0_real(g,j,d,a,p,c,act)
    if onyria_p0 is not None:return onyria_p0

    # Exact earned Gobogeg response: do not project copied identity/name.
    if (c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and p is not None and p.tipo.value=="respuesta" and p.jugador==j
            and not a.uids and not a.sin_coste):
        from myl.engine.efectos import _GOB_ESPEJO_RAIZ
        from myl.engine.marcos import MarcoJugada
        from myl.engine.cards import conversiones_con_habilidad
        if (act==_GOB_ESPEJO_RAIZ
                and act in (g.entrada_concedida(c).get("activadas") or ())
                and act not in ((g.habilidades.get(c.def_id) or {}).get("activadas") or ())
                and any(act in (e.datos.get("concedida",{}).get("activadas") or ())
                        and impresion(g,g._buscar_instancia(e.fuente)) in {
                            ("onyria","3149"),("onyria","3248")}
                        for e in conversiones_con_habilidad(c) if e.fuente is not None)):
            padre=g._marco_por_id(p.marco)
            if (isinstance(padre,MarcoJugada) and not padre.en_e and not padre.anulada
                    and type(padre.coste_b1) is int and 0<=padre.coste_b1<=2
                    and g.puede_anular_marco(padre,c)[0]):
                ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
                if ctx is not None and ctx.get("tipo")=="jugada_publica":
                    ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                           "ventana":"responder","modo":"concedida_gobogeg_anular",
                           "descripcion":act["texto"]+" (habilidad concedida).",
                           "coste_declarado":{"oro_declarado":1},
                           "objetivo_publico":ctx,
                           "importe_final":"se valida al declarar blancos y pagar; puede incluir tasas"}
                    if a.seleccion_oro_virtual is not None:
                        plan=_planes(g,j,a.seleccion_oro_virtual)
                        if plan is None:return None
                        ficha["oro_virtual"]=plan
                    return ficha

    if (impresion(g,c) in {("onyria","3009"),("onyria","3169")}
            and c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and a.seleccion_oro_virtual is None):
        raw=(g.habilidades.get(c.def_id) or {}).get("activadas",[])
        proyectadas=g._cthulhu_declarada(c,raw)
        modo=act.get("opcion")
        if act.get("clave")=="activada:cthulhu_destierra_y_baraja_por_aliado" and act in proyectadas and modo in {
                "castillo_propio__cem_propio","castillo_propio__cem_rival",
                "castillo_rival__cem_propio","castillo_rival__cem_rival"}:
            ca,ce=modo.split("__")
            ran=act.get("objetivos_declaracion",[])
            maximo=ran[0]["n"] if ran else 0
            return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                    "ventana":"activar","modo":modo,
                    "castillo_asiento":j if ca=="castillo_propio" else 1-j,
                    "cementerio_asiento":j if ce=="cem_propio" else 1-j,
                    "maximo_cementerio":maximo,
                    "coste_declarado":{"oro_declarado":0},
                    "descripcion":"Declara el Castillo del tope y hasta las cartas del Cementerio indicado antes de responder. La cantidad del tope se calcula al resolver.",
                    "importe_final":"se valida al declarar blancos y pagar; puede incluir tasas"}
    concedida=_ficha_activada_concedida_espejo_ony(g,j,d,a,p,c,act)
    if concedida is not None:return concedida
    # LIB #2160 exact printed activation. Only project the legal arbiter
    # action. The subsequent selector supplies an own public Ally, not an
    # invented target nor any of the enemy Castillo's hidden identities.
    if (impresion(g,c)==("libertadores","2160")
            and c.zona.en_juego and g.state.tipo_efectivo(c) is CardType.ARMA
            and c.jugador_de_juego==j and c.uid in v.por_uid
            and g.quien_decide()==j and g.state.turno_de==j
            and (p is None or p.tipo.value!="respuesta") and a.uid==c.uid
            and not a.uids and not a.sin_coste and a.seleccion_oro_virtual is None
            and act.get("clave")=="activada:sable_corto_oponente_muestra"
            and act.get("opcion") is None and act.get("coste") is None
            and act.get("una_vez_por_turno") is True and act.get("momentos")==["vigilia_propia"]
            and act.get("objetivos_declaracion")==[
                {"clave":"aliado","clase":"carta","zonas":["en_juego"],"de":"propio","filtro":"aliado","n":1,"minimo":1}]
            and act.get("programa")==[{"v":"mostrar_por_fuerza","params":{
                "carta":{"ref":"aliado"},"objetivo":"castillo","de":"rival","destino":"cementerio","motivo":"sable_corto"}}]):
        return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
                "modo":"sable_corto_muestra_por_fuerza","coste_declarado":{"oro_declarado":0},
                "descripcion":"Declara un Aliado que controles; el oponente muestra tantas cartas del Castillo como Fuerza tenga el Aliado y las pone en su Cementerio. Una vez por turno en tu Vigilia."}
    # JO-045: two exact branches, only own public sacrifice and current public frame.
    if (impresion(g,c)==("libertadores","2243")
            and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) and c.jugador_de_juego==j
            and g.quien_decide()==j and not a.sin_coste and act.get("una_vez_por_turno") is True
            and act.get("grupo_limite")=="rey_amarillo_sacrificio"
            and act.get("coste")=={"tipo":"accion","accion":"destruir","n":1,"filtro":"aliado"}):
        from myl.engine.marcos import MarcoHabilidad
        from myl.engine.costes import candidatas_de_coste
        seleccion=tuple(a.uids)
        if len(seleccion)>1:return None
        try:
            coste=coste_activacion_declarado(act["coste"],seleccion=seleccion or None)
            pago=_detalle_coste(coste)
            if seleccion:
                x=g._buscar_instancia(seleccion[0])
                if (x is None or x.uid not in v.por_uid or not x.zona.en_juego or x.controller!=j
                        or not any(y is x for y in candidatas_de_coste(g,j,coste_activacion_declarado(act["coste"]),fuente=c))):
                    return None
        except CosteNoPagable:
            return None
        if pago is None:return None
        ctx=None
        if (act.get("clave")=="activada:rey_amarillo_cancelar" and p is not None
                and p.tipo.value=="respuesta" and p.jugador==j and g.elecciones and g.elecciones[0] is p
                and act.get("respuesta")=={"categoria":"cancelar"}
                and act.get("objetivos_declaracion")==[{"clave":"habilidad","clase":"habilidad_en_curso","de":"cualquiera","zonas_fuente":"cualquiera","filtro":"coste_3_o_menos","n":1,"minimo":1}]
                and act.get("programa")==[{"v":"cancelar","params":{"carta":{"ref":"habilidad"}}}]):
            m=g._marco_por_id(p.marco)
            if (not isinstance(m,MarcoHabilidad) or m.en_e or m.cancelada or m is not g._marco_ambito_actual()):return None
            ctx=contexto_respuesta_laboratorio(g,j,v) or _contexto_signo_coste_fuera_publico(g,j,v,p,c,act)
            if ctx is None:
                f=g._buscar_instancia(m.fuente)
                # No raw identity or hidden source: a card in public play is already visible.
                if (f is None or f.uid not in v.por_uid or not f.zona.en_juego):return None
                ctx={"tipo":"habilidad_publica","motivo_publico":m.tipo,"asiento":m.controlador,
                     "fuente":v.por_uid[f.uid],"zona_fuente":f.zona.value,"nombre":g.db.get(f.def_id).nombre}
            modo="rey_amarillo_cancelar";texto="Destruye uno de tus Aliados para cancelar la habilidad en curso de una carta de coste 3 o menos."
        elif (act.get("clave")=="activada:rey_amarillo_robar_dos" and (p is None or p.tipo.value!="respuesta")
              and act.get("respuesta") is None and not act.get("objetivos_declaracion")
              and act.get("programa")==[{"v":"robar","params":{"n":2}}]):
            modo="rey_amarillo_robar_dos";texto="Destruye uno de tus Aliados para Robar dos cartas."
        else:return None
        ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"descripcion":texto,
               "ventana":"responder" if ctx is not None else "activar","modo":modo,
               "coste_declarado":pago,"importe_final":"se valida al pagar; puede incluir tasas"}
        if seleccion:ficha["pago_cartas"]=[v.por_uid[x] for x in seleccion]
        if ctx is not None:
            ficha["objetivo_publico"]=ctx;d.extra.setdefault("responde_a",ctx)
        return ficha
    # LIB #2231: segunda activación ordinaria, coste de Mano SOLO para actor.
    # El Action ya fue emitido por el árbitro, nunca inventamos selección.
    if (impresion(g,c)==("libertadores","2231")
            and act.get("clave")=="activada:ivi_atua_baraja_y_bloquea_ataque"
            and c.zona in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE) and c.jugador_de_juego==j
            and g.quien_decide()==j and p is None and not a.sin_coste
            and act.get("una_vez_por_turno") is True
            and act.get("momentos")==["vigilia_propia","guerra"]
            and act.get("coste")=={"tipo":"accion","accion":"barajar","n":1,"zona":"mano"}
            and act.get("programa")==[{"v":"limitar_atacantes","params":{
                    "n":0,"a":"rival","duracion":"proximo_turno_propio"}}]):
        seleccion=tuple(a.uids)
        if seleccion:
            if len(seleccion)!=1:return None
            pago_inst=g._buscar_instancia(seleccion[0])
            if (pago_inst is None or pago_inst.owner!=j or pago_inst.zona is not Z.MANO
                    or pago_inst not in g.state.jugadores[j].mano
                    or pago_inst.uid not in v.por_uid):
                return None
        try:
            coste=coste_activacion_declarado(act["coste"],seleccion=seleccion or None)
            pago=_detalle_coste(coste)
        except CosteNoPagable:
            return None
        if pago is None:return None
        ficha={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
               "descripcion":"Baraja una carta de tu Mano para impedir que los Aliados oponentes declaren ataque hasta tu próximo turno.",
               "ventana":"activar","modo":"ivi_impide_ataque","coste_declarado":pago,
               "importe_final":"se valida al pagar; puede incluir tasas"}
        if seleccion:ficha["pago_cartas"]=[v.por_uid[x] for x in seleccion]
        return ficha
    # LIB #2236: public source pays itself in Reservation; declare target
    # before D. No pre-choosing a card, payment or discard on behalf of actor.
    if (impresion(g,c)==("libertadores","2236")
            and act.get("clave")=="activada:cristo_mayo_pagar_convertir_barajar"
            and c.zona is Z.RESERVA_ORO and c.jugador_de_juego==j
            and g.quien_decide()==j and c.uid in v.por_uid
            and (p is None or p.tipo.value!="respuesta") and not a.sin_coste
            and not a.uids and a.seleccion_oro_virtual is None
            and act.get("coste")=={"tipo":"accion","accion":"pagar","fuente":True}
            and act.get("objetivos_declaracion")==[
                {"clave":"cristo_baraja","clase":"carta","zonas":["en_juego"],"de":"cualquiera","filtro":"no_oro","n":1,"minimo":1}]
            and act.get("programa",[])[2:3]==[{"v":"barajar","params":{"carta":{"ref":"cristo_baraja"}}}]):
        return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"ventana":"activar",
                "modo":"cristo_mayo_barajar_no_oro","coste_declarado":{"accion":"pagar_esta_carta","oro_declarado":0},
                "descripcion":"Declara carta en juego que no sea Oro; paga Cristo de Mayo y convierte segun su texto para barajar el blanco. Si ten�a coste impreso 4 o mas, descarta una carta."}
    # LIB-H2: public activation, check grant provenance rather than recipient ID.
    # The beneficiary and origin of the grant are already public. Never emit
    # hidden candidate identities or use an active ability key alone as proof.
    if (c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("una_vez_por_turno") is True):
        clave=act.get("clave");op=act.get("opcion");prog=act.get("programa")
        imp=impresion(g,c);ficha=None
        if (clave=="concedida:gran_escape_destruir_coste_2" and op is None
                and act in (g.entrada_concedida(c).get("activadas") or ())
                and act.get("objetivos_declaracion")==[{"clave":"carta","clase":"carta",
                    "zonas":["en_juego"],"de":"cualquiera","filtro":"coste_2_o_menos","n":1,"minimo":1}]
                and prog==[{"v":"destruir","params":{"carta":{"ref":"carta"}}}]):
            ficha=("gran_escape_concedida","Declara una carta de coste 2 o menos y Destruyela. Habilidad concedida por Gran Escape.")
        if (clave=="concedida:barajar_desterrar_tres_cementerios" and op is None
                and act in (g.entrada_concedida(c).get("activadas") or ())
                and g.state.turno_de==j
                and prog==[{"op":"repartir","n":3,"zonas":["cementerio"],"verbos":[
                    {"v":"barajar","params":{"n":1,"objetivo":"cementerio"}},
                    {"v":"desterrar","params":{"n":1,"zonas":["cementerio"]}}]}]):
            ficha=("rancagua_concedida","Baraja y/o Destierra hasta tres cartas de los Cementerios. Habilidad concedida por Batalla de Rancagua.")
        if clave=="activada:amaru_concedida_barajar_3" and op is None:
            from myl.engine import continuas as _CT_grant
            if (act in _CT_grant.activadas_concedidas_por_auras(g,c)
                    and act.get("momentos")==["vigilia_propia"] and g.state.turno_de==j
                    and prog==[{"v":"barajar","params":{"n":3,"objetivo":"cementerio","de":"propio","hasta":True}}]):
                ficha=("amaru_concedida","Baraja hasta tres cartas de tu Cementerio. Habilidad concedida por un Amaru activo.")
        if (imp in {("libertadores","2009"),("libertadores","2175")}
                and clave=="activada:trauco_destruye_o_destierra" and op=="desterrar"
                and act.get("limite")=="en_tu_turno" and g.state.turno_de==j
                and act.get("objetivos_declaracion")==[{"clave":"trauco_desterrar","clase":"carta",
                     "zonas":["en_juego"],"de":"rival","n":1,"minimo":1,"filtro":"no_oro"}]
                and prog==[{"v":"desterrar","params":{"carta":{"ref":"trauco_desterrar"}}}]):
            ficha=("trauco_desterrar_no_oro","Declara una carta oponente en juego que no sea Oro y Destierrala.")
        if imp==("libertadores","2021") and op is None:
            if (clave=="activada:pachamama_convierte_totem_y_control"
                    and act.get("objetivos_declaracion")==[{"clave":"pachamama_convertir","clase":"carta",
                        "zonas":["en_juego"],"de":"rival","n":1,"minimo":1,"filtro":"coste_3_o_menos"}]
                    and prog==[{"v":"convertir","params":{"carta":{"ref":"pachamama_convertir"},
                        "a":"totem","sin_habilidad":True,"duracion":"permanente","control_si_hasta":1}}]):
                ficha=("pachamama_convertir","Declara una carta oponente de coste 3 o menos; conviertela en Totem sin habilidad y gana su control.")
            if (clave=="activada:pachamama_mira_por_totems_y_roba"
                    and act.get("limite")=="en_tu_turno" and g.state.turno_de==j
                    and prog==[{"v":"mirar","params":{"n":{"tipo":"conteo","de":"ambos","filtro":"totem"},"de":"propio"}},
                               {"v":"robar","params":{"n":2}}]):
                ficha=("pachamama_mirar_robar","Mira hasta tantas cartas del tope de tu Castillo como Totems en juego; ordenalas y roba dos.")
        # LIB-2107: nueva declaracion A para ambos Cementerios publicos.
        if (imp==("libertadores","2107") and clave=="activada:javiera_vigilia_destierra_tres_y_roba"
                and op in {"propio","rival"} and act.get("momentos")==["vigilia_propia"]
                and g.state.turno_de==j and c.uid in v.por_uid):
            ref="javiera_cem_"+op
            if (act.get("objetivos_declaracion")==[{"clave":ref,"clase":"carta","zonas":["cementerio"],
                    "de":op,"n":3,"minimo":0}]
                    and prog==[{"v":"desterrar","params":{"carta":{"ref":ref}}},{"v":"robar","params":{"n":1}}]):
                ficha=("javiera_desterrar_"+op,"Declara hasta tres cartas del Cementerio "+op+" para Desterrar y Roba una.")
        if (imp==("libertadores","2107") and clave=="activada:javiera_duplica_o_triplica" and op is None
                and act.get("objetivos_declaracion")==[{"clave":"aliado","clase":"carta","zonas":["en_juego"],
                    "de":"cualquiera","n":1,"minimo":1,"filtro":"aliado"}]
                and prog==[{"v":"duplicar_o_triplicar_carrera","params":{"carta":{"ref":"aliado"},"duracion":"turno"}}]):
            ficha=("javiera_fuerza","Declara un Aliado; duplica su Fuerza por el turno o triplica si es Carrera, que no sale hasta tu proximo turno.")
        if ficha is not None:
            return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                    "descripcion":ficha[1],"modo":ficha[0],"ventana":"activar","oro_base_activacion":0}
    # #2139: activate only the correct own-turn mode already offered by arbiter.
    # No names, hand size or candidates from the future E selector are exported.
    if (impresion(g,c)==("libertadores","2139")
            and c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and g.state.turno_de==j and (p is None or p.tipo.value!="respuesta")
            and act.get("clave")=="activada:chuvino_baraja_mezcla_y_roba"
            and act.get("opcion") is None and act.get("respuesta") is None
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("una_vez_por_turno") is True and not act.get("objetivos_declaracion")
            and act.get("programa")==[
                {"v":"barajar_mezcla_mano_cementerio","params":{"n":3}},
                {"v":"robar","params":{"n":1}}]):
        return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                "descripcion":"Una vez en tu turno: Baraja hasta tres cartas en total de tu Mano y/o Cementerio; roba una. Elige las cartas al resolver.",
                "modo":"chuvino_barajar_mezcla_y_robar","ventana":"activar",
                "oro_base_activacion":0}
    # LIB-H: descriptor publico de acciones reales ya enumeradas. No publicar
    # candidatos de Mano/Castillo ni inferir una opcion que el arbitro no ofrece.
    if (impresion(g,c) in {("libertadores","2202"),("libertadores","2208")}
            and c.zona.en_juego and c.jugador_de_juego==j
            and g.quien_decide()==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("una_vez_por_turno") is True):
        clave=act.get("clave");op=act.get("opcion")
        ficha=None
        if (impresion(g,c)==("libertadores","2202")
                and clave=="activada:humberstone_juega_aliado_coste_menos"
                and op is None and act.get("limite")=="en_tu_turno"
                and g.state.turno_de==j
                and act.get("programa")==[{"v":"jugar","params":{
                    "origen":["mano","cementerio"],"filtro":"aliado",
                    "reduccion_coste":{"cantidad":1,"minimo":1}}}]):
            ficha=("humberstone_jugar_aliado","Juega un Aliado de tu Mano o Cementerio; reduce su coste en un Oro hasta un minimo de 1. Seleccion y pago en la ventana autorizada.")
        if impresion(g,c)==("libertadores","2208"):
            if (clave=="activada:xalpen_busca_o_oro"
                    and act.get("momentos")==["vigilia_propia"]
                    and g.state.turno_de==j):
                if op=="buscar" and act.get("programa")==[{"v":"buscar","params":{
                    "n":1,"origen":"castillo_propio","destino":"mano","filtro":"arma_o_totem_coste_2_o_mas"}}]:
                    ficha=("xalpen_buscar","Busca un Arma o Totem de coste 2 o mas en tu Castillo.")
                if op=="oro" and act.get("programa")==[{"v":"generar_oro","params":{
                    "n":1,"duracion":"fin_turno","restriccion":{"accion":"jugar_carta",
                    "tipos":["Armas","Tótems"],"coste_impreso_min":2}}}]:
                    ficha=("xalpen_oro","Genera un Oro por el turno para jugar Armas o Totems de coste 2 o mas.")
            if (clave=="activada:xalpen_fuerza_0_o_duplica"
                    and act.get("objetivos_declaracion")==[{"clave":"aliado","clase":"carta",
                        "zonas":["en_juego"],"de":"cualquiera","filtro":"aliado","n":1,"minimo":1}]):
                if op=="fijar_0" and act.get("programa")==[{"v":"modificar_fuerza","params":{
                    "carta":{"ref":"aliado"},"signo":"fijar","n":0,"duracion":"turno"}}]:
                    ficha=("xalpen_fijar_0","Declara un Aliado en juego; su Fuerza se fija en 0 por el turno.")
                if op=="duplicar" and act.get("programa")==[{"v":"duplicar_fuerza","params":{
                    "carta":{"ref":"aliado"},"duracion":"turno"}}]:
                    ficha=("xalpen_duplicar","Declara un Aliado en juego; duplica su Fuerza por el turno.")
        if ficha is not None:
            return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                    "descripcion":ficha[1],"modo":ficha[0],"ventana":"activar",
                    "oro_base_activacion":0}
    if (impresion(g,c)==("libertadores","2161")
            and act.get("clave")=="activada:mina_maldita_modal"
            and c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("una_vez_por_turno") is True):
        modos={
            "robar":([{"v":"robar","params":{"n":2}}],"Roba dos cartas."),
            "robar_oro_rival":([{"v":"robar_carta_mano_rival_como_oro_pagado","params":{}}],
                "Elige al azar una carta de la Mano rival, conviertela en Oro sin habilidad y ponla en tu Oro Pagado. No eliges su identidad."),
        }
        modo=act.get("opcion")
        if modo in modos and act.get("programa")==modos[modo][0]:
            return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                    "descripcion":modos[modo][1],"modo":"mina_"+modo,
                    "ventana":"activar","oro_base_activacion":0}
    if (impresion(g,c)==("libertadores","2034")
            and act.get("clave")=="activada:quicavi_exhumar_y_suprime_dano"
            and c.zona.en_juego and c.jugador_de_juego==j
            and g.quien_decide()==j and g.state.turno_de==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("limite")=="en_tu_turno"
            and act.get("una_vez_por_turno") is True
            and act.get("objetivos_declaracion")==[
                {"clave":"carta","clase":"carta","zonas":["cementerio"],
                 "de":"propio","n":1,"minimo":1}]
            and act.get("programa")==[
                {"v":"conceder_keyword","params":{"carta":{"ref":"carta"},
                 "keyword":"exhumar","duracion":"proximo_turno"}},
                {"v":"suprimir_dano","params":{"via":"combate",
                 "vigencia":"inicio_turno_propio","alcance":"controlador"}}]):
        return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                "descripcion":"Declara una carta de tu Cementerio; gana Exhumar y no recibes dano de combate hasta tu proximo turno.",
                "modo":"quicavi_exhumar_y_suprime_dano",
                "ventana":"activar","oro_base_activacion":0}
    if (impresion(g,c)==("libertadores","2225")
            and act.get("clave")=="activada:aho_destierra_y_castillo"
            and act.get("opcion") in {"castillo_rival","castillo_propio"}
            and c.zona.en_juego and c.jugador_de_juego==j and g.quien_decide()==j
            and (p is None or p.tipo.value!="respuesta")
            and not a.uids and not a.sin_coste and act.get("coste") is None
            and act.get("una_vez_por_turno") is True
            and act.get("objetivos_declaracion")==[
                {"clave":"obj","clase":"carta","zonas":["en_juego"],"de":"cualquiera",
                 "filtro":"aliado_o_totem","n":1,"minimo":1}]):
        lado=act["opcion"].split("_")[-1]
        if act.get("programa")==[
                {"v":"desterrar","params":{"carta":{"ref":"obj"}}},
                {"v":"desterrar_tope","params":{"n":5,"a":lado}}]:
            return {"tipo":"activar_habilidad","carta":v.por_uid[c.uid],
                    "descripcion":"Declara un Aliado o Totem en juego y el Castillo "+lado+". Destierra esa carta y cinco del tope del Castillo declarado.",
                    "modo":"aho_"+act["opcion"],
                    "castillo_asiento":j if lado=="propio" else 1-j,
                    "ventana":"activar","oro_base_activacion":0}
    if (impresion(g,c) in {("dracula","1033"),("dracula","1038")}
            and c.zona in {Z.CEMENTERIO,Z.DESTIERRO}):
        ficha_prestada=_ficha_prestamo_estaca_c50(g,j,d,a,p,c,act)
        if ficha_prestada is not None:
            return ficha_prestada
    if (impresion(g,c)==("dracula","1175") and act.get("clave")==_HACHA_BUSCAR_1175):
        return _ficha_hacha_buscar_1175(g,j,d,a,p,c,act)
    if (impresion(g,c)==("dracula","1032")
            and act.get("clave")=="activada:estaca_martillo_baraja_o_busca"
            and act.get("opcion")=="barajar"):
        return _ficha_estaca_martillo_barajar_c26(g,j,d,a,p,c,act)
    if (impresion(g,c)==("dracula","1032")
            and act.get("clave")=="activada:estaca_martillo_baraja_o_busca"
            and act.get("opcion")=="buscar"):
        return _ficha_estaca_martillo_buscar_c134(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1017") and act.get("clave")=="activada:cementerio_maldito_tipo_exhumar":
        return _ficha_cementerio_maldito_tipo_c36(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1012") and act.get("clave")=="activada:locura_renfield_pagar_desterrar_barajar_oro":
        return _ficha_renfield_1012_c37(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1225"):
        return _ficha_espada_juicio_c20(g,j,d,a,p,c,act)
    if (impresion(g,c)==("dracula","1136")
            and act.get("clave")=="activada:carro_sol_aliado_gana_keyword"):
        return _ficha_carro_sol_keyword_1136(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1144"):
        return _ficha_udjat_1144(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1103"):
        return ficha_martillo_sacro(g,j,a,v,c)
    if impresion(g,c)==("dracula","1129"):
        return _ficha_huitzilin_1129(g,j,d,a,p,c,act)
    if impresion(g,c)==("dracula","1176"):
        return _ficha_hy_brasil_f69(g,j,d,a,p,c,act)
    prestada=None
    prestables=(
        (impresion(g,c)==("dracula","1041")
         and act.get("clave")=="activada:abraham_aliado_fuerza_indestructible")
        or (impresion(g,c) in {("titanes","4139"),("titanes","4199")}
            and act.get("clave")=="act:leyaden_botar"
            and act.get("programa")==[{"v":"botar_por_leyaden","params":{}}]
            and act.get("coste") is None and not act.get("objetivos_declaracion"))
    )
    if (c.owner==1-j and c.zona in {Z.CEMENTERIO,Z.DESTIERRO} and prestables
            and (p is None or p.tipo.value!="respuesta") and not a.uids):
        pe=g._permiso_activar_fuera(j,c)
        u=pe.get("fuente") if isinstance(pe,dict) else None
        x=g._buscar_instancia(u) if type(u) is int and u in v.por_uid else None
        if (x is not None and x.owner==j and x.zona in {Z.CEMENTERIO,Z.DESTIERRO}
                and impresion(g,x)==("dracula","1030")):
            prestada=v.por_uid[u]
    if c.jugador_de_juego!=j and prestada is None:
        # Dos excepciones impresas de «cualquier jugador». El coste utiliza
        # solo la Mano del actor, no la del dueño del Aliado en Destierro.
        mano={x.uid for x in g.state.jugadores[j].mano}
        reconocidas = {
            ("titanes","4044"): ("act:azrael_drakmar_cualquiera_baraja_destierro","desterrar",2),
            ("titanes","4074"): ("activada:red_shadow_destierro_barajar","barajar",1),
        }
        ficha = reconocidas.get(impresion(g,c))
        if ficha is None:
            return None
        clave, pago, n = ficha
        seleccion = set(a.uids)
        if not seleccion and impresion(g,c)==("titanes","4074"):
            # Una sola candidata puede llegar sin UIDs explícitos: sólo si el
            # árbitro confirma que es la selección unívoca de la Mano propia.
            from myl.engine.costes import candidatas_de_coste
            try:
                costo = coste_activacion_declarado(act.get("coste"))
                seleccion = {c.uid for c in candidatas_de_coste(g,j,costo,fuente=c)}
            except CosteNoPagable:
                return None
        if (c.zona is not Z.DESTIERRO or act.get("clave")!=clave
                or act.get("zona")!="destierro" or act.get("operador")!="cualquiera"
                or act.get("coste")!={"tipo":"accion","accion":pago,"zona":"mano","n":n}
                or act.get("programa")!=[{"v":"barajar","params":{"carta":"fuente"}}]
                or len(seleccion)!=n or not seleccion<=mano):
            return None
    espada=_modo_espada_ohiggins(g,c,act)
    harker_anula=_modo_harker_anula_f62(g,c,act)
    ctx_karn=_contexto_dracula_anulacion_karnstein(g,j,c,act,p,v)
    ctx_trem=_contexto_dracula_anulacion_trempulca(g,j,c,act,p,v)
    dracula=_modo_dracula_anulacion_red(g,c,act,p)
    if ctx_karn is not None or ctx_trem is not None:
        dracula="Convierte este Drácula en Oro sin habilidad para prevenir la anulación del Aliado de coste 1."
    monjes=_modo_monjes_exhumar(g,c,act,p)
    dracula_canc=_modo_dracula_cancelacion_signo(g,j,c,act,p,v)
    if dracula_canc is None:
        dracula_canc=_modo_dracula_cancelacion_huitzilin(g,j,c,act,p,v)
    sarco=_modo_sarcofago_impio(g,c,act,p); helios=_modo_helios(g,c,act,p)
    rafael=_modo_rafael_activada(g,c,act,p,j)
    alucard=_modo_alucard(g,c,act)
    conde=_modo_conde(g,c,act)
    murci=_modo_murcielago(g,c,act)
    muma=_modo_muma(g,c,act)
    worm=_modo_white_worm(g,c,act)
    castillo_dr=_modo_dr_castillo_activada(g,c,act)
    ony_modal=_modo_ony_nefertiti_jabber(g,c,act)
    akuma_act=_modo_akuma_activada(g,c,act)
    akari=_modo_almirante_akari(g,c,act)
    cortar=_modo_cortar_cadenas(g,c,act)
    titanes_pagos=_modo_titanes_pagos(g,c,act,j)
    if titanes_pagos is None:
        titanes_pagos=_modo_libertadores_pagos_a(g,j,c,act,a,p,v)
    if titanes_pagos is None:
        titanes_pagos=_modo_libertadores_pagos_bc(g,j,c,act,a,p,v)
    if titanes_pagos is None:
        titanes_pagos=_modo_libertadores_pagos_e2(g,j,c,act,a,p,v)
    if titanes_pagos is None:
        titanes_pagos=_modo_libertadores_trauco_masivo(g,j,c,act,a,p,v)
    soberbia=_soberbia_concedida(g,c,act,j)
    bayou=_modo_bayou_refuerzo(g,c,act)
    strigoi=_modo_strigoi_act(g,c,act)
    jeremiel=(c.zona.en_juego and c.jugador_de_juego==j
              and g._jeremiel_programa_b_e(c,act) is not None)
    texto_jeremiel=("Destruye un Tótem que controles como coste; gana el control de una carta oponente del mismo o menor coste."
                    if jeremiel else None)
    modo=espada or dracula or dracula_canc or sarco or helios or rafael or alucard or conde or murci or muma or worm or castillo_dr or akuma_act or akari or cortar or soberbia or monjes or bayou or strigoi or texto_jeremiel or ony_modal or (
        titanes_pagos[1] if titanes_pagos is not None else None)
    if modo is None and harker_anula is not None:
        modo=harker_anula[1]
    t=modo if modo is not None else _textos_de_juego(g,c,act)
    if t is None or (act.get("opcion") is not None and modo is None):
        return _fallback_ony_panoramica()
    if any(other is not act and (_modo_espada_ohiggins(g,c,other)
                                 or _modo_alucard(g,c,other) or _modo_conde(g,c,other)
                                 or _modo_murcielago(g,c,other) or _modo_muma(g,c,other)
                                 or _modo_white_worm(g,c,other) or _modo_dr_castillo_activada(g,c,other) or _modo_akuma_activada(g,c,other)
                                 or _modo_ony_nefertiti_jabber(g,c,other)
                                 or _modo_strigoi_act(g,c,other) or _textos_de_juego(g,c,other))==t
           for other in opciones):
        return _fallback_ony_panoramica()
    en_respuesta=p is not None and p.tipo.value=="respuesta"
    if en_respuesta:
        ctx=ctx_karn or ctx_trem or d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
        if ctx is None:
            ctx=_contexto_signo_coste_fuera_publico(g,j,v,p,c,act)
        if ctx is None:
            ctx=_contexto_signo_kirin_pagada(g,j,v,p,c,act)
        if ctx is None:
            ctx=_contexto_signo_espiritu_barajado(g,j,v,p,c,act)
        if ctx is None:
            return None
        d.extra.setdefault("responde_a",ctx)
    f={"tipo":"activar_habilidad","carta":v.por_uid[c.uid],"descripcion":t,
       "ventana":"responder" if en_respuesta else "activar"}
    if espada is not None:
        f["modo"]="barajar_no_oro" if act["opcion"]=="barajar" else "buscar_oro_en_castillo_propio"
    elif dracula is not None:
        f["modo"]="convertir_dracula_prevenir_anulacion"
        if ctx_karn is not None or ctx_trem is not None:
            f["objetivo_publico"]=ctx_karn or ctx_trem
            d.extra["responde_a"]=ctx_karn or ctx_trem
    elif harker_anula is not None:
        if not en_respuesta or ctx.get("tipo")!="jugada_publica":
            return None
        f["modo"]=harker_anula[0]
        f["objetivo_publico"]=ctx
    elif dracula_canc is not None:
        f["modo"]="convertir_dracula_prevenir_cancelacion"
        f["objetivo_publico"]=ctx
    elif sarco is not None:
        f["modo"]="sarcofago_"+act["opcion"]
    elif helios is not None:
        f["modo"]="helios_"+act["opcion"]
        f["objetivo_publico"]=ctx
    elif rafael is not None:
        f["modo"]="rafael_"+act["opcion"]
        if en_respuesta:
            f["objetivo_publico"]=ctx
    elif conde is not None:
        f["modo"]="conde_"+act["opcion"]
    elif murci is not None:
        f["modo"]="murcielago_"+act["opcion"]
    elif muma is not None:
        f["modo"]=("muma_roba_protege" if "roba_dos" in act["clave"] else "muma_juega_aliado")
    elif worm is not None:
        f["modo"]=("white_worm_convertir" if "convierte" in act["clave"] else "white_worm_repartir")
    elif castillo_dr is not None:
        f["modo"]="castillo_"+act["opcion"]
        if impresion(g,c)==("dracula","1033"):
            # Only player scope, never a card of a hidden Castle.
            if act["opcion"]=="bota_cinco":
                f["castillo_asiento"]=1-j
            else:
                f["jugador_asiento"]=j
        else:
            f["castillo_asiento"]=j if act["opcion"]=="propio" else 1-j
    elif alucard is not None:
        f["modo"]="alucard_"+act.get("opcion","juega_destierro_rival")
    elif ony_modal is not None:
        f["modo"]=("jabberwocky_" if impresion(g,c)==("onyria","3336") else "nefertiti_")+act["opcion"]
    elif akuma_act is not None:
        f["modo"]="akuma_"+act["opcion"]
    elif akari is not None:
        f["modo"]="almirante_akari_"+act["opcion"]
    elif cortar is not None:
        f["modo"]="cortar_cadenas_"+act["opcion"]
    elif titanes_pagos is not None:
        f["modo"]=titanes_pagos[0]
        if en_respuesta:
            f["objetivo_publico"]=ctx
    elif bayou is not None:
        f["modo"]="bayou_refuerzo_"+act["opcion"]
    elif strigoi is not None:
        f["modo"]="strigoi_"+act["opcion"]
    elif jeremiel:
        f["modo"]="jeremiel_sacrifica_totem_y_gana_control"
    elif soberbia is not None:
        f["modo"]="soberbia_barajar_aliados_fuerza_inferior"
    try:
        decl=({"tipo":"accion","accion":"destruir","n":1,
               "zona":"linea_apoyo","filtro":"totem"} if jeremiel else act.get("coste"))
        if decl is None and not a.uids:
            costo=Coste(oro=0,n=0)
        else:
            costo=coste_activacion_declarado(decl,seleccion=a.uids or None)
    except CosteNoPagable:
        return None
    pago=_detalle_coste(costo)
    if pago is None:
        return None
    f["coste_declarado"]=pago
    if prestada is not None:
        f["permiso_publico"]={"fuente":prestada,"modo":"estaca_activar_como_controlador"}
    f["importe_final"]="se valida al declarar blancos y pagar; puede incluir tasas"
    if (impresion(g,c)==("titanes","4072")
            and act.get("clave")=="activada:kai_pendragon_cancela_y_entra"
            and c.zona is Z.MANO and c.owner==j and en_respuesta):
        f["objetivo_publico"]=ctx
        f["oro_base_activacion"]=1
        f["recargo_visible_estimado"]=g.coste_tasa_habilidad(c,j)
    if a.uids:
        f["pago_cartas"]=[v.por_uid[u] for u in a.uids]
    if a.seleccion_oro_virtual is not None:
        plan=_planes(g,j,a.seleccion_oro_virtual)
        if plan is None:
            return None
        f["oro_virtual"]=plan
    return f


def _objetivo_red_publico(g,v,padre):
    """Enumera sólo un marco pendiente de Aliado ya mostrado públicamente."""
    from myl.engine.cards import CardType
    from myl.engine.marcos import MarcoHabilidad,MarcoJugada
    if not isinstance(padre,(MarcoHabilidad,MarcoJugada)) or padre.en_e:
        return None
    if isinstance(padre,MarcoJugada):
        x=g._buscar_instancia(padre.uid)
        if (x is None or x.identidad_copia!=padre.identidad_copia or not x.jugandose
                or padre.anulada or padre.coste_pagado is None
                or g.state.tipo_efectivo(x) is not CardType.ALIADO):
            return None
        d=g.db.get(x.def_id)
        if not any(e.get("tipo")=="jugada_declarada" and e.get("turno")==g.state.turno
                   and e.get("carta")==x.uid and e.get("jugador")==padre.controlador
                   and e.get("nombre")==d.nombre for e in g.eventos_publicos()):
            return None
        imp=impresion(g,x)
        if imp is None or type(padre.coste_b1) is not int:
            return None
        return {"modo":"red_anular_jugada_aliado","objetivo_publico":{
            "tipo":"jugada_publica","asiento":padre.controlador,"nombre":d.nombre,
            "numero":imp[1],"edicion":imp[0],"coste_b1":padre.coste_b1},
            "destino_si_resuelve":"Destierro" if padre.coste_b1<=2 else "Cementerio"}
    x=g._buscar_instancia(padre.fuente)
    if x is None or g.state.tipo_efectivo(x) is not CardType.ALIADO:
        return None
    from .perfil_elecciones_laboratorio import habilidad_contexto_publico
    ctx=habilidad_contexto_publico(g,v,padre)
    if ctx is None or ctx.get("tipo")!="habilidad_publica":
        return None
    objetivo={k:ctx[k] for k in ("tipo","asiento","fuente","nombre","numero","edicion","motivo_publico") if k in ctx}
    return {"modo":"red_cancelar_habilidad_aliado","objetivo_publico":objetivo,
            "efecto_condicional":"Si el Aliado tenía coste 2 o menos, intenta desterrarlo."}


def _red_en_d(g,j,p,v,red):
    from myl.engine.marcos import MarcoJugada
    if p.jugador!=j or p.tipo.value!="respuesta" or not isinstance(red,MarcoJugada) or red.en_e:
        return None
    c=g._buscar_instancia(red.uid)
    if (impresion(g,c)!=("onyria","3385") or c.identidad_copia!=red.identidad_copia
            or red.anulada or red.coste_pagado is None or len(red.objetivos)!=1):
        return None
    cap=red.objetivos[0]
    if not isinstance(cap,dict) or cap.get("ref") not in {"j","h"}:
        return None
    padre=g._marco_por_id(cap.get("marco"))
    if padre is None or cap.get("uid")!=getattr(padre,"uid",getattr(padre,"fuente",None)):
        return None
    blanco=_objetivo_red_publico(g,v,padre)
    if blanco is None or (cap["ref"]=="j")!=(blanco["modo"]=="red_anular_jugada_aliado"):
        return None
    inicio=p.programa_restante[0] if p.programa_restante else {}
    if inicio.get("op")!="jugar_talisman_paso_e" or inicio.get("params",{}).get("uid")!=c.uid:
        return None
    base=contexto_respuesta_laboratorio(g,j,v)
    return {**base,**blanco} if base and base.get("tipo")=="jugada_publica" else None


def _ficha_jugada(g,j,d,a,*,tope_ciego=None):
    v=d.vista
    c=g._buscar_instancia(a.uid)
    if tope_ciego is None:
        if not _zona_segura(v,c,j) or a.via_castillo:
            return None
    elif c is not tope_ciego or not a.via_castillo:
        return None
    if c is None or c.owner!=j or c.def_id<0 or a.pares:
        return None
    rs=v.por_uid
    if any(x not in rs for x in a.uids) or (a.objetivo is not None and a.objetivo not in rs):
        return None
    f={"tipo":"jugar_carta","carta":("carta_autorizada_del_tope" if tope_ciego is not None
                                     else rs[c.uid]),
       "via":"exhumar" if a.via_exhumar else "destierro" if a.via_destierro
       else "sin_coste_impreso" if a.sin_coste else "pago_normal"}
    if a.objetivo is not None:
        f["objetivo"]=rs[a.objetivo]
    if a.uids:
        f["pago_cartas"]=[rs[x] for x in a.uids]
    if impresion(g,c)==("onyria","3385") and c.zona is Z.MANO:
        p=g.elecciones[0] if g.elecciones else None
        if p is not None and p.tipo.value=="respuesta" and p.jugador==j:
            ficha=_objetivo_red_publico(g,v,g._marco_por_id(p.marco))
            if ficha is not None:
                f.update(ficha)
    card=g.db.get(c.def_id)
    f["coste_impreso"]=card.coste_oro
    if a.sin_coste:
        alt=g._coste_alternativo_de(card)
        if not isinstance(alt,dict):
            return None
        det=alt.get("accion")
        if det is not None and det not in _CARTAS_COSTE:
            return None
        n=alt.get("oro",0)
        if type(n) is not int or n<0:
            return None
        f["pago_alternativo"]={"oro_declarado":n}
        if det is not None:
            cantidad=alt.get("n",1)
            if type(cantidad) is not int or cantidad<0:
                return None
            f["pago_alternativo"].update(accion=det,cantidad=cantidad)
        f["importe_final"]="omite coste impreso, no garantiza cero: pueden existir recargos"
    else:
        objetivos=(a.objetivo,) if a.objetivo is not None else ()
        f["cotizacion_oro_motor"]=g.coste_efectivo(c,jugador=j,objetivos=objetivos)
        costes=[]
        coste_carta=g._coste_jugada_declarado(c)
        extra=g._coste_extra_exhumar(c) if a.via_exhumar else None
        for coste in (coste_carta,extra):
            if coste is not None:
                det=_detalle_coste(coste)
                if det is None:
                    return None
                costes.append(det)
        if costes:
            f["otros_costes_declarados"]=costes
        f["importe_final"]="cotización previa; el pago puede depender de elecciones o del Exhumar"
    if a.seleccion_oro_virtual is not None:
        pl=_planes(g,j,a.seleccion_oro_virtual)
        if pl is None:
            return None
        f["oro_virtual"]=pl
    return f



_AKUMA=("titanes","4260")
_AKUMA_DISP="etb:akuma_terrible_modal"


_SAMAEL_CLAVE="etb:samael_destierra_lote"
_SAMAEL_MODOS={f"cem_{a}_cast_{b}": (a,b)
               for a in ("propio","rival") for b in ("propio","rival")}


def _modo_samael(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:{_SAMAEL_CLAVE}"
            or a.eleccion not in p.opciones or not set(p.opciones)<=_SAMAEL_MODOS.keys()):
        return None
    u=((p.paso_pendiente or {}).get("params") or {}).get("fuente_uid")
    c=g._buscar_instancia(u) if type(u) is int and u in d.vista.por_uid else None
    if impresion(g,c)!=("ayd_vigilantes","92") or not c.zona.en_juego or c.jugador_de_juego!=j:
        return None
    cem,cast=_SAMAEL_MODOS[a.eleccion]
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[u],"modo":"samael_"+a.eleccion,
            "descripcion":f"Hasta 1 carta en mesa C1 o menos, hasta 2 del Cementerio {cem}, "
                          f"y 2 del fondo del Castillo {cast}. No se mira el fondo."}


_MINA_CLAVES={"etb:mina_aliado_o_totem_keyword","salida:mina_aliado_o_totem_keyword"}
_MINA_KW={"indestructible","indesterrable"}


def _modo_mina(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in _MINA_CLAVES}
            or a.eleccion not in p.opciones or not set(p.opciones)<=_MINA_KW):
        return None
    u=((p.paso_pendiente or {}).get("params") or {}).get("fuente_uid")
    c=g._buscar_instancia(u) if type(u) is int and u in d.vista.por_uid else None
    if (impresion(g,c)!=("dracula","1068")
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE,Z.CEMENTERIO,Z.DESTIERRO)):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[u],
            "modo":"mina_"+a.eleccion,
            "descripcion":f"Declara un Aliado o Tótem en juego, propio o rival, para darle {a.eleccion}."}


def _carcosa_inicio_bota_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!="comienzo_turno:carcosa_oponente_bota_cuatro"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("libertadores","2245") or c.zona is not Z.LINEA_APOYO
            or c.identidad_copia!=m.identidad or c.uid not in v.por_uid
            or m.objetivos):
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1 or pasos[0].get("v")!="botar":
        return None
    p=pasos[0].get("params") or {}
    if (p.get("n"),p.get("a"))!=(4,"rival"):
        return None
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Carcosa",
            "edicion":"libertadores","numero":"2245","fuente":v.por_uid[c.uid],
            "motivo_publico":"comienzo_del_turno_propio","modo":"carcosa_bota_cuatro",
            "objetivos_publicos":[],"bota_cantidad":4,
            "castillo_asiento":g.state.rival(m.controlador)}


def _mina_contexto_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.clave not in _MINA_CLAVES:
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1068") or c.uid not in v.por_uid
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE,Z.CEMENTERIO,Z.DESTIERRO)):
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1 or pasos[0].get("v")!="conceder_keyword":
        return None
    params=pasos[0].get("params") or {}
    modo=params.get("keyword");ref=params.get("carta")
    if modo not in _MINA_KW or not isinstance(ref,dict) or ref.get("ref")!="objetivo":
        return None
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid and e.get("clave")==m.clave),{})
    if not ev:
        return None
    capturas=g._objetivos_decl.get(ref.get("_decl"),{}).get("objetivo",())
    objetivos=objetivos_publicos_capturados(g,v,capturas,ev)
    base=contexto_respuesta_laboratorio(g,j,v) or {
        "tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Mina Murray",
        "edicion":"dracula","numero":"1068","fuente":v.por_uid[c.uid],
        "motivo_publico":"salida_del_juego" if m.clave.startswith("salida:") else "entrada_en_juego"}
    return {**base,"modo":"mina_"+modo,"objetivos_publicos":objetivos,
            "objetivo_publico_vencido":bool(capturas and not objetivos)}


def _urbana_concedida_en_d(g,j,v,m):
    # La fuente era pública en Apoyo y ya pagó destruirse. No reconstruir
    # cómo era antes de convertirse ni la posición de ninguna carta oculta.
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="act:totem_destruccion_urbana_modal"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.clave!=clave or j!=g.quien_decide()):
        return None
    f=g._buscar_instancia(m.fuente)
    if f is None or f.zona is not Z.CEMENTERIO or f.uid not in v.por_uid:
        return None
    ev=list(g.eventos_publicos())
    inicio=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
        and ev[i].get("carta")==f.uid and ev[i].get("clave")==clave
        and ev[i].get("jugador")==m.controlador and ev[i].get("turno")==g.state.turno),None)
    if inicio is None:
        return None
    modo=ev[inicio].get("opcion")
    if modo not in {"no_dano","robar_2","barajar_c2"}:
        return None
    if (modo=="barajar_c2" and (len(m.objetivos)!=1 or m.objetivos[0].get("ref")!="urbana_barajar")
            or modo!="barajar_c2" and m.objetivos):
        return None
    pago=next((i for i in range(inicio-1,-1,-1) if ev[i].get("tipo")=="coste_accion"
        and ev[i].get("cartas")==[f.uid] and ev[i].get("accion")=="destruir"
        and ev[i].get("n")==1 and ev[i].get("jugador")==m.controlador
        and ev[i].get("turno")==g.state.turno),None)
    if pago is None or not any(x.get("tipo")=="mover" and x.get("carta")==f.uid
        and x.get("identidad_publica") is True and x.get("razon")=="coste_destruir"
        and x.get("de")==Z.LINEA_APOYO.value and x.get("a")==Z.CEMENTERIO.value
        and x.get("controlador_previo")==m.controlador for x in ev[pago+1:inicio]):
        return None
    traslado=next((x for x in reversed(ev) if x.get("tipo")=="mover"
                   and x.get("carta")==f.uid),{})
    if not traslado or traslado.get("tick",0)>=ev[inicio].get("tick",0):
        return None
    decl=next((x for x in ev[inicio+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==f.uid and x.get("clave")==clave
        and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno),{})
    if modo=="barajar_c2" and not decl:
        return None
    referencias=objetivos_publicos_capturados(g,v,m.objetivos,decl)
    return {"tipo":"habilidad_publica","nombre":g.state.nombre_de(f),
            "fuente":v.por_uid[f.uid],"habilidad_concedida":"Destrucción Urbana",
            "asiento":m.controlador,"motivo_publico":"activada_por_totem_destruido",
            "modo":"urbana_"+modo,"coste_publico":{"destruye_la_fuente":True},
            "objetivos_publicos":referencias,"objetivos_publicos_vencidos":len(m.objetivos)-len(referencias)}


def _flint_mostrado_objetivos_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    p=g.elecciones[0] if g.elecciones else None
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.ejecutada or m.clave!=_FLINT_MOSTRADA
            or g.quien_decide()!=j or p is None or p.tipo.value!="respuesta"
            or p.marco!=m.id or p.jugador!=j or g._marco_por_id(m.id) is not m):
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None or m.identidad!=c.identidad_copia:return None
    test=_flint_publicado(g,c,m.controlador)
    if test is None or len(m.objetivos)!=2:return None
    mostrado,ev,fin=test
    refs={x.get("ref") for x in m.objetivos}
    if refs not in ({"flint_propio_cem"},{"flint_rival_cem"}):return None
    if (len({x.get("uid") for x in m.objetivos})!=2
            or any(x.get("zona")!=Z.CEMENTERIO.value for x in m.objetivos)):
        return None
    dec=next((x for x in reversed(ev[fin+1:]) if x.get("tipo")=="objetivos_declarados"
              and x.get("carta")==m.fuente and x.get("clave")==m.clave
              and x.get("tipo_habilidad")=="disparada" and x.get("jugador")==m.controlador
              and x.get("turno")==g.state.turno),None)
    if dec is None:return None
    # Verify exact public captured UIDs, never expose native UID or hand.
    if {(x.get("ref"),x.get("uid"),x.get("zona")) for x in dec.get("objetivos",())}!={
            (x.get("ref"),x.get("uid"),x.get("zona")) for x in m.objetivos}:
        return None
    publicos=objetivos_publicos_capturados(g,v,m.objetivos,dec)
    dato=g.db.get(c.def_id)
    lado="propio" if refs=={"flint_propio_cem"} else "rival"
    return {"tipo":"habilidad_publica","motivo_publico":"carta_mostrada",
            "asiento":m.controlador,"nombre":mostrado["nombre"],"edicion":"onyria",
            "numero":str(dato.numero),"zona_fuente":Z.MANO.value,
            **({"fuente":v.por_uid[c.uid]} if c.uid in v.por_uid else {}),
            "texto_impreso":texto_impreso_efectivo(g,dato)[:680],
            "modo":lado,"objetivos_publicos":publicos,
            "objetivos_publicos_vencidos":2-len(publicos)}


def _lib_fuentes_exiliadas_objetivos_en_d(g,j,v,m):
    # These three activadas fix public targets before D and exile their own
    # source as cost. No reconstruction of hand, castle, or stale identities.
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.cancelada or g.quien_decide()!=j):
        return None
    ficha={
        "activada:ambrosio_prohibe_atacante":("2092","aliado",1,1,(Z.MANO,Z.CEMENTERIO)),
        "activada:ataque_bandido_cementerio_quita_y_destruye":("2114","carta",1,1,(Z.CEMENTERIO,)),
        "activada:dracula_cancela_ataques":("2247","atacantes",0,2,(Z.MANO,Z.CEMENTERIO)),
    }.get(m.clave)
    if ficha is None:
        return None
    numero,ref,minimo,tope,origenes=ficha
    if (not minimo<=len(m.objetivos)<=tope
            or any(x.get("ref")!=ref for x in m.objetivos)):
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None:
        return None
    imp=impresion(g,c)
    edicion="libertadores"
    if (m.clave=="activada:dracula_cancela_ataques"
            and imp in {("onyria","3014"),("onyria","3015")}):
        edicion,numero=imp
    if (imp!=(edicion,numero)
            or c.uid not in v.por_uid or c.zona is not Z.DESTIERRO
            or c.owner!=m.controlador):
        return None
    ev=g.eventos_publicos()
    idx=next((i for i in range(len(ev)-1,-1,-1)
              if ev[i].get("tipo")=="habilidad_activada"
              and ev[i].get("carta")==c.uid and ev[i].get("clave")==m.clave
              and ev[i].get("jugador")==m.controlador
              and ev[i].get("turno")==g.state.turno and not ev[i].get("suprimida")),None)
    if idx is None:
        return None
    mov=next((x for x in reversed(ev)
              if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
    if not (mov.get("identidad_publica") is True and mov.get("razon")=="coste_desterrar"
            and mov.get("de") in {o.value for o in origenes}
            and mov.get("a")==Z.DESTIERRO.value and mov.get("dueno")==m.controlador
            and mov.get("turno")==g.state.turno and mov.get("tick",0)<ev[idx].get("tick",0)):
        return None
    dec=next((x for x in ev[idx+1:]
              if x.get("tipo")=="objetivos_declarados"
              and x.get("carta")==c.uid and x.get("clave")==m.clave
              and x.get("tipo_habilidad")=="activada" and x.get("jugador")==m.controlador
              and x.get("turno")==g.state.turno),{})
    if m.objetivos and not dec:
        return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,dec)
    dato=g.db.get(c.def_id)
    return {"tipo":"habilidad_publica","motivo_publico":"activada","asiento":m.controlador,
            "fuente":v.por_uid[c.uid],"edicion":edicion,"numero":numero,
            "nombre":dato.nombre,"zona_fuente":Z.DESTIERRO.value,"texto_impreso":texto_impreso_efectivo(g,dato)[:680],
            "coste_publico":{"destierra_fuente":True},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def _mina_harker_ony_cementerio_en_d(g,j,v,m):
    """Only the validated public activation whose source was paid in B."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="activada:mina_harker_cementerio_sube_no_talisman"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.cancelada or m.clave!=clave or j!=g.quien_decide()
            or len(m.objetivos)!=1 or len(m.programa)!=1):
        return None
    c=g._buscar_instancia(m.fuente);imp=impresion(g,c)
    if (imp not in {("onyria","3102"),("onyria","3201")}
            or c.zona is not Z.DESTIERRO or c.owner!=m.controlador
            or c.uid not in v.por_uid):
        return None
    paso=m.programa[0];ref=(paso.get("params") or {}).get("carta") or {}
    r=ref.get("_ranura") or {}
    if (paso.get("v")!="subir" or ref.get("ref")!="mina_cem_no_talisman"
            or ref.get("_talisman")!=c.uid
            or list(ref.get("_objetivos") or [])!=list(m.objetivos)
            or r.get("de")!="propio" or r.get("filtro")!="no_talisman"
            or tuple(r.get("zonas",()))!=(Z.CEMENTERIO.value,)
            or r.get("excluir_fuente") is not True
            or (r.get("minimo"),r.get("n"))!=(1,1)):
        return None
    ev=list(g.eventos_publicos())
    acto=next((i for i in range(len(ev)-1,-1,-1)
        if ev[i].get("tipo")=="habilidad_activada" and ev[i].get("carta")==c.uid
        and ev[i].get("clave")==clave and ev[i].get("jugador")==m.controlador
        and ev[i].get("turno")==g.state.turno),None)
    if acto is None:return None
    mov=next((x for x in reversed(ev[:acto]) if x.get("tipo")=="mover"
        and x.get("carta")==c.uid),{})
    if not (mov.get("identidad_publica") is True and mov.get("razon")=="coste_desterrar"
            and mov.get("de")==Z.CEMENTERIO.value and mov.get("a")==Z.DESTIERRO.value):
        return None
    dec=next((x for x in ev[acto+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==clave
        and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno),{})
    if not dec:return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,dec)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Mina Harker",
            "edicion":imp[0],"numero":imp[1],"fuente":v.por_uid[c.uid],
            "modo":"mina_subir_no_talisman_cementerio",
            "coste_publico":{"destierra_la_fuente_de_cementerio":True},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def _cementerio_fuente_desterrada_en_d(g,j,v,m):
    # Activadas comprobadas con blancos públicos de Cementerio y coste de
    # desterrar su fuente. No reconstruir Mano o Castillo ni vigencias perdidas.
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada:
        return None
    ficha={
        "activada:lujuria_cem_baraja_tres":("4305","Lujuria","lujuria_cem",3,"lujuria_barajar_hasta_tres_cementerios"),
        "act:ignis_azotamundos_cementerio_poner_titan":("4076","Ignis Azotamundos","azotamundos_otro_cem",1,"azotamundos_reclutar_como_titan"),
    }.get(m.clave)
    naval={
        "activada:combate_naval_quita_habilidad_turno":("2203","Combate Naval de Iquique","carta",1,"naval_silencia_este_turno"),
        "activada:combate_naval_quita_habilidad_proximo":("2203","Combate Naval de Iquique","carta",1,"naval_silencia_siguiente_turno"),
    }.get(m.clave)
    if ficha is None:
        ficha=naval
    if ficha is None:
        return None
    num,nombre,ref,tope,modo=ficha
    edicion="libertadores" if naval is not None else "titanes"
    if naval is not None:
        duracion="turno" if modo=="naval_silencia_este_turno" else "solo_siguiente_turno"
        # The arbiter enriches declared refs with slot/source/capture metadata
        # (efectos.enriquecer_refs_objetivo); compare the live capture, not raw DSL.
        if len(m.objetivos)!=1 or len(m.programa)!=1:
            return None
        paso=m.programa[0]
        params=paso.get("params") or {}
        carta=params.get("carta") or {}
        if (paso.get("v")!="perder_habilidad" or params.get("duracion")!=duracion
                or not isinstance(carta,dict) or carta.get("ref")!="carta"
                or carta.get("_talisman")!=m.fuente
                or list(carta.get("_objetivos") or [])!=list(m.objetivos)):
            return None
    clave=m.clave
    if (j!=g.quien_decide() or len(m.objetivos)>tope
            or any(x.get("ref")!=ref for x in m.objetivos)):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=(edicion,num) or c.uid not in v.por_uid
            or c.zona is not Z.DESTIERRO or c.owner!=m.controlador):
        return None
    ev=list(g.eventos_publicos())
    acto=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
        and ev[i].get("carta")==c.uid and ev[i].get("clave")==clave
        and ev[i].get("jugador")==m.controlador and ev[i].get("turno")==g.state.turno),None)
    if acto is None:
        return None
    mov=next((x for x in reversed(ev) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
    if not (mov.get("identidad_publica") is True and mov.get("razon")=="coste_desterrar"
            and mov.get("de")==Z.CEMENTERIO.value and mov.get("a")==Z.DESTIERRO.value
            and mov.get("tick",0)<ev[acto].get("tick",0)):
        return None
    dec=next((x for x in ev[acto+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==clave and x.get("jugador")==m.controlador
        and x.get("turno")==g.state.turno),{})
    if m.objetivos and not dec:
        return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,dec)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":nombre,
            "edicion":edicion,"numero":num,"fuente":v.por_uid[c.uid],
            "modo":modo,
            "coste_publico":{"destierra_la_fuente_de_cementerio":True},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def _karl_pago_publico_en_d(g,j,v,m,previo):
    from myl.engine.marcos import MarcoHabilidad
    clave="act:karl_red_mostrar_botar_oro"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.cancelada
            or m.clave!=clave or g.quien_decide()!=j):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("titanes","4070") or not c.zona.en_juego
            or c.uid not in v.por_uid or c.identidad_copia!=m.identidad):
        return None
    ctx=previo or contexto_respuesta_laboratorio(g,j,v)
    if ctx is None:
        return None
    ev=list(g.eventos_publicos())
    actor=m.controlador
    i=next((i for i in range(len(ev)-1,-1,-1)
            if ev[i].get("tipo")=="habilidad_activada" and ev[i].get("jugador")==actor
            and ev[i].get("carta")==c.uid and ev[i].get("clave")==clave
            and ev[i].get("turno")==g.state.turno),None)
    if i is None:
        return None
    p=next((k for k in range(i-1,max(-1,i-10),-1)
            if ev[k].get("tipo")=="coste_accion" and ev[k].get("jugador")==actor
            and ev[k].get("turno")==g.state.turno),None)
    if p is None or p<1 or ev[p].get("accion")!="mostrar" or ev[p].get("n")!=1:
        return None
    cs=ev[p].get("cartas") or ()
    muestra=ev[p-1]
    if not (len(cs)==1 and muestra.get("tipo")=="mostrar_carta"
            and muestra.get("uid")==cs[0] and muestra.get("jugador")==actor
            and muestra.get("turno")==g.state.turno and muestra.get("motivo")=="coste_mostrar"
            and muestra.get("publica") is True and muestra.get("destinatarios")==[0,1]
            and muestra.get("zona_origen")==Z.MANO.value and isinstance(muestra.get("nombre"),str)):
        return None
    # Solo el nombre revelado como coste. No adscribir a la carta privada un
    # identificador del adversario ni volver a inspeccionar su Mano.
    return {**ctx,"coste_publico":{"mostrar_desde_mano":muestra["nombre"]}}


def _ira_cementerio_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="activada:ira_cementerio_f1_no_cancelar"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.clave!=clave or j!=g.quien_decide() or len(m.objetivos)!=1
            or m.objetivos[0].get("ref")!="aliado"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("titanes","4306") or c.uid not in v.por_uid
            or c.zona is not Z.DESTIERRO or c.owner!=m.controlador):
        return None
    ev=list(g.eventos_publicos())
    acto=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
        and ev[i].get("carta")==c.uid and ev[i].get("clave")==clave
        and ev[i].get("jugador")==m.controlador and ev[i].get("turno")==g.state.turno),None)
    if acto is None:
        return None
    mov=next((x for x in reversed(ev) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
    if not (mov.get("identidad_publica") is True and mov.get("razon")=="coste_desterrar"
            and mov.get("de")==Z.CEMENTERIO.value and mov.get("a")==Z.DESTIERRO.value
            and mov.get("tick",0)<ev[acto].get("tick",0)):
        return None
    dec=next((x for x in ev[acto+1:] if x.get("tipo")=="objetivos_declarados"
        and x.get("carta")==c.uid and x.get("clave")==clave and x.get("jugador")==m.controlador
        and x.get("turno")==g.state.turno),{})
    if not dec:
        return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,dec)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Ira",
            "edicion":"titanes","numero":"4306","fuente":v.por_uid[c.uid],
            "modo":"ira_cementerio_fuerza_y_ataque_no_cancelable",
            "coste_publico":{"destierra_la_fuente_de_cementerio":True},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def _misiles_cementerio_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="activada:misiles_rastreo_cementerio"
    if not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or m.clave!=clave:
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("titanes","4082") or c.uid not in v.por_uid
            or c.owner!=m.controlador or c.zona is not Z.DESTIERRO):
        return None
    ev=list(g.eventos_publicos())
    inicio=next((n for n in range(len(ev)-1,-1,-1)
        if ev[n].get("tipo")=="habilidad_activada" and ev[n].get("carta")==c.uid
        and ev[n].get("clave")==clave and ev[n].get("jugador")==m.controlador
        and ev[n].get("turno")==g.state.turno),None)
    if inicio is None:
        return None
    traslado=next((x for x in reversed(ev) if x.get("tipo")=="mover"
                   and x.get("carta")==c.uid),{})
    if not (traslado.get("identidad_publica") is True and traslado.get("razon")=="coste_desterrar"
            and traslado.get("de")==Z.CEMENTERIO.value and traslado.get("a")==Z.DESTIERRO.value
            and traslado.get("tick",0)<ev[inicio].get("tick",0)):
        return None
    a=next((x for x in ev[inicio+1:] if x.get("tipo")=="objetivos_declarados"
            and x.get("carta")==c.uid and x.get("clave")==clave
            and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno),{})
    refs=objetivos_publicos_capturados(g,v,m.objetivos,a)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":"Misiles de Rastreo",
            "edicion":"titanes","numero":"4082","fuente":v.por_uid[c.uid],
            "motivo_publico":"activada","modo":"misiles_barajar_cementerios_y_robar",
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs),
            "coste_publico":{"destierra_la_fuente_de_cementerio":True},
            "robo_independiente":2}


def _tenshi_prisma_cementerio_en_d(g,j,v,m):
    """Contexto de estas dos fuentes previamente públicas, no inferir de ocultas."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if not isinstance(m,MarcoHabilidad) or m.en_e or m.clave not in {_TENSHI_CEM_CLAVE,_PRISMA_CEM_CLAVE}:
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None or c.uid not in v.por_uid or c.owner!=m.controlador:
        return None
    imp=impresion(g,c)
    publico=list(g.eventos_publicos())
    ev=[e for e in publico if e.get("turno")==g.state.turno and e.get("jugador")==m.controlador]
    def ultimo(tipo,pred):
        return next((i for i in range(len(ev)-1,-1,-1)
                     if ev[i].get("tipo")==tipo and pred(ev[i])),None)
    def traslado(e,uid):
        return (e.get("tipo")=="mover" and e.get("carta")==uid and e.get("identidad_publica") is True
                and e.get("razon")=="coste_desterrar" and e.get("de")==Z.CEMENTERIO.value
                and e.get("a")==Z.DESTIERRO.value and e.get("dueno")==m.controlador)
    if m.clave==_TENSHI_CEM_CLAVE:
        if m.tipo!="activada" or imp!=("titanes","4050") or c.zona is not Z.DESTIERRO:
            return None
        inicio=ultimo("habilidad_activada",lambda x:x.get("carta")==c.uid and x.get("clave")==m.clave)
        pago=ultimo("coste_accion",lambda x:x.get("accion")=="desterrar" and x.get("cartas")==[c.uid])
        movimiento=next((x for x in reversed(publico) if x.get("tipo")=="mover" and x.get("carta")==c.uid),{})
        if (inicio is None or pago is None or not pago<inicio or not traslado(movimiento,c.uid)
                or movimiento not in ev[pago+1:inicio]):
            return None
        constancia=next((x for x in ev[inicio+1:] if x.get("tipo")=="objetivos_declarados"
                          and x.get("carta")==c.uid and x.get("clave")==m.clave),{})
        if not constancia:
            return None
        refs=objetivos_publicos_capturados(g,v,m.objetivos,constancia)
        modo="tenshi_silencia_durante_el_turno"
        motivo="activada_desde_cementerio"
        pagada=c
    else:
        if (m.tipo!="disparada" or imp not in _PRISMA_TITANES or c.zona is not Z.CEMENTERIO
                or c.identidad_copia!=m.identidad or m.objetivos):
            return None
        inicio=ultimo("comienzo_vigilia_dispara",lambda x:x.get("carta")==c.uid
                      and m.clave in x.get("habilidades",()) and not x.get("suprimida"))
        # La constancia del programa específico precede al pago de esta misma copia.
        hace=ultimo("comienzo_vigilia_efecto",lambda x:x.get("carta")==c.uid and x.get("clave")==m.clave
                    and any(y.get("pago_coste_disparador")=="pendiente_descartar" for y in x.get("hechos",())))
        if inicio is None or hace is None or not inicio<hace or hace+2>=len(ev):
            return None
        pago=hace+1
        x=ev[pago]; cartas=x.get("cartas",())
        if (x.get("tipo")!="coste_accion" or x.get("accion")!="desterrar" or len(cartas)!=1
                or cartas[0]==c.uid or not traslado(ev[pago+1],cartas[0])):
            return None
        pagada=g._buscar_instancia(cartas[0])
        if pagada is None or pagada.zona is not Z.DESTIERRO or pagada.uid not in v.por_uid:
            return None
        refs=[]
        modo="prisma_recuperar_fuente_a_mano"
        motivo="comienzo_vigilia_propia"
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":g.db.get(c.def_id).nombre,
            "edicion":imp[0],"numero":imp[1],"fuente":v.por_uid[c.uid],"motivo_publico":motivo,
            "modo":modo,"objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs),
            "coste_publico_pagado":{"accion":"desterrar","cartas":[v.por_uid[pagada.uid]],"oro":0}}


def _samael_contexto_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.clave!=_SAMAEL_CLAVE:
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("ayd_vigilantes","92") or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad or not c.zona.en_juego):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    pasos=g._pasos_previstos(m)
    if not ctx or len(pasos)!=3 or any(p.get("v")!="desterrar" for p in pasos):
        return None
    campos=[p.get("params") or {} for p in pasos]
    refs=[p.get("carta") for p in campos[:2]]
    fin=campos[2]
    if not all(isinstance(x,dict) for x in refs) or fin.get("zonas") not in (["fondo_castillo"],("fondo_castillo",)) or fin.get("n")!=2:
        return None
    cm={"samael_cem_propio":"propio","samael_cem_rival":"rival"}.get(refs[1].get("ref"))
    cs={"controlador":"propio","rival":"rival"}.get(fin.get("a"))
    if refs[0].get("ref")!="samael_mesa" or cm is None or cs is None:
        return None
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid and e.get("clave")==m.clave),{})
    caps=[o for ref in refs for o in g._objetivos_decl.get(ref.get('_decl'),{}).get(ref['ref'],())]
    publicados=objetivos_publicos_capturados(g,v,caps,ev)
    return {**ctx,"modo":"samael_desterrar_lote","objetivos_publicos":publicados,
            "objetivos_publicos_vencidos":len(caps)-len(publicados),
            "cementerio_asiento":m.controlador if cm=="propio" else g.state.rival(m.controlador),
            "castillo_asiento":m.controlador if cs=="propio" else g.state.rival(m.controlador),
            "cantidad_fondo":2}


_SUMI_ETB="etb:sumi_terrible_juega_o_roba"
_SUMI_MODOS={"jugar_cementerio":"Declara un Aliado de coste 2 o menos de tu Cementerio para jugarlo sin pagar su coste.",
             "robar_tres":"Roba tres cartas."}


_DUO_TITANES_S42 = {
    "etb:daisuke_tokugawa_destruir_o_buscar": ("4042", "destruir", "daisuke_carta",
        "Declara una carta en juego de coste 2 o menos para destruirla.",
        "Busca una carta que no sea Talismán en tu Castillo."),
    "etb:sombrerero_loco_baraja_o_busca": ("4272", "barajar", "sombrerero_aliado",
        "Declara un Aliado en juego de Fuerza 3 o menos para barajarlo.",
        "Busca una carta en tu Castillo y ponla en tu Mano."),
}


def _modo_duo_titanes_s42(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or a.eleccion not in p.opciones):
        return None
    pref=f"habilidad_modo:{j}:"
    if not p.clave.startswith(pref):
        return None
    regla=_DUO_TITANES_S42.get(p.clave.removeprefix(pref))
    if regla is None:
        return None
    num,verbo,ref,blanco,busqueda=regla
    paso=p.paso_pendiente; q=paso.get("params") if isinstance(paso,dict) else None
    uid=q.get("fuente_uid") if isinstance(q,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (impresion(g,c)!=("titanes",num) or not c.zona.en_juego or c.jugador_de_juego!=j
            or not set(p.opciones)<={verbo,"buscar"}):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":a.eleccion,
            "descripcion":busqueda if a.eleccion=="buscar" else blanco}


def _duo_titanes_s42_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    if not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.cancelada:
        return None
    regla=_DUO_TITANES_S42.get(m.clave)
    if regla is None or impresion(g,g._buscar_instancia(m.fuente))!=("titanes",regla[0]):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    efectivos=g._pasos_previstos(m)
    if ctx is None or len(efectivos)!=1:
        return None
    paso=efectivos[0];q=paso.get("params") or {};ref=q.get("carta")
    if paso.get("v")=="buscar" and q.get("origen")=="castillo_propio":
        return {**ctx,"modo":"buscar"}
    if paso.get("v")==regla[1] and isinstance(ref,dict) and ref.get("ref")==regla[2]:
        return {**ctx,"modo":regla[1]}
    return None


_MODOS_DR_CEM_F26 = {
    "vigilia:romualdito_destierra": ("1187","romualdito_carta_cem",1),
    "fase_final:carro_szgany_destierra_y_mira":
        ("1088", "carro_szgany_carta_cem", 2),
    "fase_final:falso_infante_destierra":
        ("1117", "infante_carta_cementerio", 1),
    "afectado:bathory_destierra_bloqueador_y_fondo":
        ("1194", "bathory_bloqueador_historico", 2),
}


def _monjes_1069_modo_A(g,j,p,d,a):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:etb:monjes_ortodoxos_totem_u_oro"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"usar_totem","oro_totem"}):
        return None
    datos=(p.paso_pendiente or {}).get("params") or {}
    u=datos.get("fuente_uid")
    c=g._buscar_instancia(u) if type(u) is int and u in d.vista.por_uid else None
    if (c is None or impresion(g,c)!=("dracula","1069")
            or not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[u],"modo":a.eleccion,
            "descripcion":("Declara el Tótem que permite el árbitro para utilizar su entrada."
                           if a.eleccion=="usar_totem" else "Genera un Oro para jugar Tótem por el turno.")}


def _monjes_1069_contexto_D(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!="etb:monjes_ortodoxos_totem_u_oro"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1069") or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad or not c.zona.en_juego):
        return None
    internos=[p for p in g._pasos_planos_habilidad(list(m.programa))
              if p.get("op")=="modo_declarado"]
    if len(internos)!=1:
        return None
    datos=internos[0].get("params") or {};modo=g._modos_decl.get(datos.get("d_decl"))
    if modo not in ("usar_totem","oro_totem"):
        return None
    if (modo=="oro_totem" and m.objetivos
            or modo=="usar_totem" and (len(m.objetivos)!=1
                    or m.objetivos[0].get("ref")!="totem")):
        return None
    objetivos=[]
    if modo=="usar_totem":
        evento=next((e for e in reversed(g.eventos_publicos())
            if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
            and e.get("jugador")==m.controlador and e.get("carta")==m.fuente
            and e.get("clave")==m.clave),{})
        if not evento:
            return None
        objetivos=objetivos_publicos_capturados(g,v,m.objetivos,evento)
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Monjes Ortodoxos","edicion":"dracula","numero":"1069",
            "fuente":v.por_uid[c.uid],"motivo_publico":"entrada",
            "modo":modo,"objetivos_publicos":objetivos,
            "objetivos_publicos_vencidos":len(m.objetivos)-len(objetivos)}


def _craneo_1127_modo_A(g,j,p,d,a):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:fase_final:craneo_pone_oro_sin_habilidad"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!={"mano","cementerio"}):
        return None
    datos=(p.paso_pendiente or {}).get("params") or {}
    u=datos.get("fuente_uid")
    c=g._buscar_instancia(u) if type(u) is int and u in d.vista.por_uid else None
    if (c is None or impresion(g,c)!=("dracula","1127")
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.jugador_de_juego!=j):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[u],"modo":a.eleccion,
            "descripcion":("Declara un Oro de tu Cementerio." if a.eleccion=="cementerio"
                           else "Declara Mano; el Oro se elige al resolver.")}


def _craneo_1127_contexto_D(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!="fase_final:craneo_pone_oro_sin_habilidad"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1127") or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)):
        return None
    candidatos=[p for p in g._pasos_planos_habilidad(list(m.programa))
                 if p.get("op")=="modo_declarado"]
    if len(candidatos)!=1:
        return None
    datos=candidatos[0].get("params") or {}
    modo=g._modos_decl.get(datos.get("d_decl"))
    if modo not in ("mano","cementerio"):
        return None
    if (modo=="mano" and m.objetivos
            or modo=="cementerio" and (len(m.objetivos)!=1
                    or m.objetivos[0].get("ref")!="craneo_1127_oro")):
        return None
    objetivos=[]
    if modo=="cementerio":
        evento=next((e for e in reversed(g.eventos_publicos())
            if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
            and e.get("jugador")==m.controlador and e.get("carta")==m.fuente
            and e.get("clave")==m.clave),{})
        if not evento:
            return None
        objetivos=objetivos_publicos_capturados(g,v,m.objetivos,evento)
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Craneo de Cristal","edicion":"dracula","numero":"1127",
            "fuente":v.por_uid[c.uid],"motivo_publico":"fase_final_propia",
            "modo":modo,"origen_declarado":modo,"objetivos_publicos":objetivos,
            "objetivos_publicos_vencidos":len(m.objetivos)-len(objetivos)}

def _hidromiel_1148_modo(g,j,p,d,a):
    modos={"cementerio_propio","cementerio_rival"}
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:etb:hidromiel_baraja_tres_roba_dos"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not set(p.opciones)<=modos):
        return None
    parametros=(p.paso_pendiente or {}).get("params") or {}
    uid=parametros.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (c is None or impresion(g,c)!=("dracula","1148")
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO) or c.jugador_de_juego!=j):
        return None
    lado=a.eleccion.removeprefix("cementerio_")
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":a.eleccion,
            "cementerio_asiento":j if lado=="propio" else 1-j,
            "descripcion":"Declara hasta tres cartas del Cementerio "+lado+
                "; Roba dos al resolver la habilidad."}


def _hidromiel_1148_contexto_D(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!="etb:hidromiel_baraja_tres_roba_dos"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1148") or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad
            or c.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)):
        return None
    pasos=g._pasos_previstos(m)
    if (len(pasos)!=2 or pasos[0].get("v")!="barajar"
            or pasos[1]!={"v":"robar","params":{"n":2}}):
        return None
    ref=((pasos[0].get("params") or {}).get("carta") or {}).get("ref")
    if ref not in {"hidromiel_1148_propio","hidromiel_1148_rival"}:
        return None
    if len(m.objetivos)>3 or any(o.get("ref")!=ref for o in m.objetivos):
        return None
    evento=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="objetivos_declarados"
                 and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
                 and e.get("carta")==m.fuente and e.get("clave")==m.clave),{})
    if m.objetivos and not evento:
        return None
    objetivos=objetivos_publicos_capturados(g,v,m.objetivos,evento) if m.objetivos else []
    lado=ref.removeprefix("hidromiel_1148_")
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Hidromiel","edicion":"dracula","numero":"1148",
            "fuente":v.por_uid[c.uid],"motivo_publico":"entrada_en_juego",
            "modo":"cementerio_"+lado,
            "cementerio_asiento":m.controlador if lado=="propio" else 1-m.controlador,
            "objetivos_publicos":objetivos,
            "objetivos_publicos_vencidos":len(m.objetivos)-len(objetivos),
            "roba_dos_al_resolver":True}


def _modo_lib_shoki_cementerio_A(g,j,p,d,a):
    """Eleccion de zona publica previamente enumerada: no proyecta cartas ni crea opciones."""
    clave="fase_final:shoki_destierra_dos_roba"
    if (p is None or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{clave}" or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or not set(p.opciones)<={"propio","rival"}
            or g.state.turno_de!=j):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {};uid=q.get("fuente_uid")
    if paso.get("op")!="declarar_objetivos_habilidad" or q.get("clave")!=clave or type(uid) is not int:
        return None
    c=g._buscar_instancia(uid)
    if (c is None or impresion(g,c)!=("libertadores","2241") or not c.zona.en_juego
            or c.jugador_de_juego!=j or uid not in d.vista.por_uid):
        return None
    lado=a.eleccion
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":"cementerio_"+lado,
            "asiento_elegido":j if lado=="propio" else 1-j,
            "descripcion":"Declara el Cementerio "+lado+" para Desterrar dos cartas y luego Robar una, segun resolucion."}


def _modo_dr_cem_f26(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or a.eleccion not in p.opciones
            or not set(p.opciones)<={"propio","rival"}):
        return None
    clave=next((k for k in _MODOS_DR_CEM_F26 if p.clave==f"habilidad_modo:{j}:{k}"),None)
    if clave is None:
        return None
    numero,_,n=_MODOS_DR_CEM_F26[clave]
    paso=p.paso_pendiente or {}
    datos=paso.get("params") or {}
    uid=datos.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if c is None or impresion(g,c)!=("dracula",numero):
        return None
    if numero!="1194" and (not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    if numero=="1194" and not (c.zona.en_juego or c.zona in {Z.CEMENTERIO,Z.DESTIERRO}):
        return None
    lado=a.eleccion
    if numero=="1088":
        descripcion=f"Declara hasta {n} del Cementerio {lado}; miras tu Castillo al resolver."
        id_modo="cementerio_"+lado
    elif numero=="1117":
        descripcion=f"Declara el fondo del Castillo {lado} y hasta una carta de cualquier Cementerio."
        id_modo="castillo_"+lado
    elif numero=="1187":
        descripcion=f"Declara el tope del Castillo {lado} y hasta una carta de cualquier Cementerio."
        id_modo="castillo_"+lado
    else:
        descripcion=f"Declara el fondo del Castillo {lado} para Desterrar dos después de la respuesta."
        id_modo="castillo_"+lado
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":id_modo,
            "asiento_elegido":j if lado=="propio" else 1-j,"descripcion":descripcion}


def _dr_cem_f26_contexto_D(g,j,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.en_e or m.cancelada
            or not ctx or ctx.get("tipo")!="habilidad_publica"
            or m.clave not in _MODOS_DR_CEM_F26):
        return None
    numero,ref,_=_MODOS_DR_CEM_F26[m.clave]
    fuente=g._buscar_instancia(m.fuente)
    if (impresion(g,fuente)!=("dracula",numero)
            or (numero!="1194" and fuente.identidad_copia!=m.identidad)
            or fuente.uid not in v.por_uid):
        return None
    if any(o.get("ref")!=ref for o in m.objetivos):
        return None
    pasos=g._pasos_previstos(m)
    if numero=="1117" and pasos:
        z=pasos[0].get("params") or {}
        lado=z.get("a")
        if pasos[0].get("v")!="desterrar" or z.get("zonas")!=["fondo_castillo"] or lado not in ("controlador","rival"):
            return None
        return {**ctx,"modo":"falso_infante","castillo_fondo_asiento":
                m.controlador if lado=="controlador" else 1-m.controlador}
    if numero=="1088":
        return {**ctx,"modo":"carro_szgany","mira_castillo_de_su_controlador":True}
    if numero=="1187" and pasos:
        z=pasos[0].get("params") or {}
        lado=z.get("a")
        if (pasos[0].get("v")!="desterrar" or z.get("zonas")!=["tope_castillo"]
                or z.get("n")!=2 or lado not in ("controlador","rival")):
            return None
        return {**ctx,"modo":"romualdito","castillo_tope_asiento":
                m.controlador if lado=="controlador" else 1-m.controlador}
    if (numero=="1194" and len(pasos)==2
            and pasos[0].get("v")=="desterrar"
            and ((pasos[0].get("params") or {}).get("carta") or {}).get("ref")==ref):
        q=pasos[1].get("params") or {}
        if pasos[1].get("v")=="desterrar" and q.get("zonas")==["fondo_castillo"] and q.get("a") in ("controlador","rival"):
            return {**ctx,"modo":"bathory","castillo_fondo_asiento":
                    m.controlador if q["a"]=="controlador" else 1-m.controlador}
    return None


def _modo_sumi(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:{_SUMI_ETB}"
            or a.eleccion not in p.opciones or not set(p.opciones)<=_SUMI_MODOS.keys()):
        return None
    paso=p.paso_pendiente
    datos=paso.get("params") if isinstance(paso,dict) else None
    uid=datos.get("fuente_uid") if isinstance(datos,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if impresion(g,c)!=("titanes","4060") or not c.zona.en_juego or c.jugador_de_juego!=j:
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":a.eleccion,
            "descripcion":_SUMI_MODOS[a.eleccion]}


def _sumi_contexto_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!=_SUMI_ETB
            or impresion(g,g._buscar_instancia(m.fuente))!=("titanes","4060")):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    if ctx is None:
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1:
        return None
    paso=pasos[0];q=paso.get("params") or {}
    if paso.get("v")=="robar" and q.get("n")==3:
        return {**ctx,"modo":"robar_tres"}
    ref=q.get("carta")
    if (paso.get("v")=="jugar" and q.get("sin_coste") is True
            and isinstance(ref,dict) and ref.get("ref")=="sumi_aliado"):
        return {**ctx,"modo":"jugar_cementerio"}
    return None


_VAN_HELSING_F41_CLAVES=frozenset({
    "etb:van_helsing_juega_totem","bloqueo:van_helsing_juega_totem",
})
_VAN_HELSING_F41_IMPRESIONES=frozenset({("dracula","1008"),("dracula","1027")})
_VAN_HELSING_F41_MODOS={
    "mano":"Declara tu Mano; tras responder puedes elegir y jugar un Tótem propio con un Oro menos, mínimo 0, no anulable.",
    "cementerio":"Declara hasta un Tótem de tu Cementerio para jugarlo al resolver con un Oro menos, mínimo 0, no anulable.",
}

def _peacemaker_fuente(g,c):
    if c is None or impresion(g,c) not in {("onyria","3154"),("onyria","3253")}:
        return False
    raices=[r for r in (g.habilidades.get(c.def_id) or {}).get("programa",())
            if r.get("clave")=="etb:peacemaker_busca_tres_armas"]
    return (len(raices)==1 and raices[0].get("evento")=="etb"
            and raices[0].get("opcional") is True and raices[0].get("v")=="buscar"
            and raices[0].get("params")=={"n":3,
                "origenes":["castillo_propio","cementerio_propio"],
                "destino":"mano","filtro":"arma_distinto_nombre_entre_ellas"})


def _modo_peacemaker_ony(g,j,p,d,a):
    clave="etb:peacemaker_busca_tres_armas"
    nombres={"castillo_propio":"Declara tu Castillo; elige hasta tres Armas de distinto nombre al resolver, dentro del cupo. La identidad es privada.",
             "cementerio_propio":"Declara Armas de distinto nombre de tu Cementerio antes de las respuestas, dentro del cupo."}
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa!=j
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{clave}" or p.candidatos or p.origenes
            or (p.minimo,p.maximo,p.n)!=(1,1,1)
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or set(p.opciones)!=set(nombres) or len(p.opciones)!=2):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    uid=q.get("fuente_uid");tok=q.get("d_decl")
    c=g._buscar_instancia(uid) if type(uid) is int else None
    if (not _peacemaker_fuente(g,c) or c.jugador_de_juego!=j or not c.zona.en_juego
            or uid not in d.vista.por_uid or q.get("clave")!=clave
            or paso.get("op")!="declarar_objetivos_habilidad" or type(tok) is not int
            or q.get("ranuras") or tok in g._modos_decl):
        return None
    modos=q.get("modos") or []
    if len(modos)!=2 or {m.get("id") for m in modos}!=set(nombres):return None
    for m in modos:
        ran=m.get("ranuras") or [];prog=m.get("programa") or [];mid=m["id"]
        if len(prog)!=1 or m.get("coste") or prog[0].get("v")!="buscar":return None
        pp=prog[0].get("params") or {};n=pp.get("n")
        if type(n) is not int or n not in (1,2,3):return None
        expected={"n":n,"origen":mid,"destino":"mano","filtro":"arma_distinto_nombre_entre_ellas"}
        if mid=="cementerio_propio":
            expected["carta"]={"ref":"peacemaker_cem"}
            if len(ran)!=1:return None
            r=ran[0]
            if (r.get("clave")!="peacemaker_cem" or r.get("clase")!="carta"
                    or r.get("de")!="propio" or tuple(r.get("zonas",()))!=(Z.CEMENTERIO,)
                    or r.get("filtro")!="arma" or (r.get("n"),r.get("minimo"))!=(n,n)):
                return None
        elif ran:return None
        if pp!=expected:return None
    # The mode must belong to the pending continuation of THIS source copy.
    # The normal D marker carries captured identity. In the no-response fast
    # path the runtime continuation carries the source context instead.
    def walk(xs):
        for x in xs:
            if not isinstance(x,dict):continue
            yield x
            yield from walk(x.get("pasos") or ())
    steps=list(walk(p.programa_restante))
    continuaciones=[x for x in steps if x.get("op")=="modo_declarado"
                     and (x.get("params") or {}).get("d_decl")==tok]
    if len(continuaciones)!=1:return None
    pc=continuaciones[0].get("params") or {}
    if set(pc.get("modos") or {})!=set(nombres):return None
    ds=[x.get("params") or {} for x in steps if x.get("op")=="paso_d_disparada"
        and x.get("_inyectado_paso_d") is True
        and (x.get("params") or {}).get("d_clave")==clave
        and (x.get("params") or {}).get("d_fuente")==uid]
    if ds:
        if (len(ds)!=1 or ds[0].get("d_controlador")!=j
                or ds[0].get("d_identidad")!=c.identidad_copia):return None
    elif (pc.get("fuente_uid")!=uid or pc.get("clave_disparador")!=clave
            or type(pc.get("identidad_copia_fuente")) is not int
            or pc["identidad_copia_fuente"]!=c.identidad_copia):
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":nombres[a.eleccion]}


def _peacemaker_contexto_D(g,j,p,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="etb:peacemaker_busca_tres_armas"
    if (p is None or not g.elecciones or g.elecciones[0] is not p or p.marco!=getattr(m,"id",None)
            or g.quien_decide()!=j or p.jugador!=j or p.tipo.value!="respuesta"
            or not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
            or m.clave!=clave or m.en_e or m.cancelada or not ctx
            or ctx.get("tipo")!="habilidad_publica"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (not _peacemaker_fuente(g,c) or not c.zona.en_juego
            or c.identidad_copia!=m.identidad or c.jugador_de_juego!=m.controlador
            or c.uid not in v.por_uid or ctx.get("asiento")!=m.controlador):
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1 or pasos[0].get("v")!="buscar":return None
    pp=pasos[0].get("params") or {};n=pp.get("n");lado=pp.get("origen")
    if (type(n) is not int or n not in (1,2,3) or lado not in ("castillo_propio","cementerio_propio")
            or pp.get("destino")!="mano" or pp.get("filtro")!="arma_distinto_nombre_entre_ellas"):
        return None
    if lado=="castillo_propio":
        if m.objetivos or pp.get("carta") is not None:return None
        return {**ctx,"modo":lado,"castillo_asiento":m.controlador,"cantidad_buscar":n,"objetivos_publicos":[]}
    rr=pp.get("carta")
    if not isinstance(rr,dict) or rr.get("ref")!="peacemaker_cem" or len(m.objetivos)!=n:return None
    if any(o.get("ref")!="peacemaker_cem" or o.get("zona")!=Z.CEMENTERIO.value for o in m.objetivos):return None
    decl=next((e for e in reversed(list(g.eventos_publicos())) if e.get("tipo")=="objetivos_declarados"
               and e.get("carta")==c.uid and e.get("clave")==clave
               and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno),None)
    if decl is None:return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,decl)
    return {**ctx,"modo":lado,"cementerio_asiento":m.controlador,"cantidad_buscar":n,
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":n-len(refs)}


def _modo_calficura_2062(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:etb:calfucura_busca_dos_costes_distintos"
            or a.eleccion not in p.opciones):return None
    def descr(m):
        if m=="castillo":return "Busca hasta dos Aliados de distinto coste en tu Castillo; puedes fallar la busqueda privada."
        if m=="cementerio":return "Declara Aliados de distinto coste de tu Cementerio antes de responder; no reemplaza blancos vencidos."
        if m.startswith("mixto_coste_") and m.removeprefix("mixto_coste_").isascii() and m.removeprefix("mixto_coste_").isdecimal():
            return "Declara un Aliado de coste "+m.removeprefix("mixto_coste_")+" de tu Cementerio; tras responder busca uno de distinto coste en tu Castillo."
        return None
    if any(descr(m) is None for m in p.opciones):return None
    paso=p.paso_pendiente;q=paso.get("params") if isinstance(paso,dict) else None
    uid=q.get("fuente_uid") if isinstance(q,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if impresion(g,c)!=("libertadores","2062") or c is None or not c.zona.en_juego or c.jugador_de_juego!=j:return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,"contexto":"origenes de la busqueda Calfucura"})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":descr(a.eleccion)}


def _modo_van_helsing_f41(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in _VAN_HELSING_F41_CLAVES}
            or a.eleccion not in p.opciones
            or not set(p.opciones)<=_VAN_HELSING_F41_MODOS.keys()):
        return None
    paso=p.paso_pendiente
    q=paso.get("params") if isinstance(paso,dict) else None
    uid=q.get("fuente_uid") if isinstance(q,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (impresion(g,c) not in _VAN_HELSING_F41_IMPRESIONES
            or c is None or not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_modo","fuente":ref,
                                    "contexto":"elige el origen del Tótem propio"})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":_VAN_HELSING_F41_MODOS[a.eleccion]}

def _van_helsing_f41_en_d(g,j,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
            or m.en_e or m.cancelada or m.clave not in _VAN_HELSING_F41_CLAVES):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c) not in _VAN_HELSING_F41_IMPRESIONES or c is None
            or not c.zona.en_juego or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad or c.jugador_de_juego!=m.controlador):
        return None
    if ctx is None or ctx.get("tipo")!="habilidad_publica":
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1 or pasos[0].get("v")!="jugar":
        return None
    q=pasos[0].get("params") or {}
    if q.get("reduccion_coste")!={"cantidad":1,"minimo":0} or q.get("no_anulable") is not True:
        return None
    if (q.get("origen")=="mano" and q.get("filtro")=="totem"
            and q.get("opcional") is True and not m.objetivos):
        # Ninguna carta de la Mano es referencia pública en este Paso D.
        return {**ctx,"modo":"van_helsing_mano","origen_declarado":"Mano"}
    ref=q.get("carta")
    if (isinstance(ref,dict) and ref.get("ref")=="totem"
            and all(o.get("ref")=="totem" for o in m.objetivos)):
        return {**ctx,"modo":"van_helsing_cementerio","origen_declarado":"Cementerio"}
    return None

def _modo_akuma(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or p.clave!=f"habilidad_modo:{j}:{_AKUMA_DISP}"
            or a.eleccion not in p.opciones):
        return None
    tabla={
        "dest_coste_2": "Destierra una carta en juego de coste 2 o menos. Declara el blanco antes de responder.",
        "buscar_propio": "Busca dos cartas en tu Castillo y destiérralas. Aún no se mira el Castillo.",
        "buscar_rival": "Busca dos cartas en el Castillo rival y destiérralas. Aún no se mira el Castillo.",
    }
    if not set(p.opciones)<=tabla.keys():
        return None
    paso=p.paso_pendiente
    q=paso.get("params") if isinstance(paso,dict) else None
    uid=q.get("fuente_uid") if isinstance(q,dict) else None
    c=g._buscar_instancia(uid) if type(uid) is int and uid in d.vista.por_uid else None
    if (impresion(g,c)!=_AKUMA or not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[uid],"modo":"akuma_"+a.eleccion,
            "descripcion":tabla[a.eleccion]}


_RENFIELD={"etb:renfield_busca_dracula","dano:renfield_busca_dracula"}


def _modo_renfield(g,j,p,d,a):
    if (p is None or p.jugador!=j or p.privada or p.tipo.value!="opcion"
            or p.parametro!="modo" or a.eleccion not in p.opciones
            or p.clave not in {f"habilidad_modo:{j}:{k}" for k in _RENFIELD}
            or not set(p.opciones)<={"castillo_propio","cementerio_propio"}):
        return None
    u=((p.paso_pendiente or {}).get("params") or {}).get("fuente_uid")
    c=g._buscar_instancia(u) if type(u) is int and u in d.vista.por_uid else None
    if impresion(g,c)!=("dracula","1072") or not c.zona.en_juego or c.jugador_de_juego!=j:
        return None
    return {"tipo":"elegir_modo","carta":d.vista.por_uid[u],"modo":"renfield_"+a.eleccion,
            "descripcion":("Busca una carta Drácula en tu Castillo y ponla en Mano."
                if a.eleccion=="castillo_propio" else
                "Declara una carta Drácula de tu Cementerio para llevar a Mano.")}


def _renfield_contexto_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    if not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.clave not in _RENFIELD:
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1072") or c.uid not in v.por_uid
            or c.identidad_copia!=m.identidad or not c.zona.en_juego):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    pasos=g._pasos_previstos(m)
    if not ctx or len(pasos)!=1 or pasos[0].get("v")!="buscar":
        return None
    p=pasos[0].get("params") or {}
    if p.get("origen")=="castillo_propio" and not m.objetivos:
        return {**ctx,"modo":"renfield_castillo_propio","objetivos_publicos":[]}
    cap=p.get("carta")
    if p.get("origen")!="cementerio_propio" or not isinstance(cap,dict) or cap.get("ref")!="renfield_dracula":
        return None
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    caps=g._objetivos_decl.get(cap.get("_decl"),{}).get("renfield_dracula",())
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid and e.get("clave")==m.clave),{})
    refs=objetivos_publicos_capturados(g,v,caps,ev)
    return {**ctx,"modo":"renfield_cementerio_propio","objetivos_publicos":refs,
            "objetivo_publico_vencido":bool(caps and not refs)}


def _ahu_contexto_en_d(g,j,v,m):
    """El modo de #2222 y los objetivos capturados del Paso A son públicos."""
    from myl.engine.marcos import MarcoHabilidad
    clave="etb:ahu_tongariki_baraja_o_roba"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!=clave):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("libertadores","2222") or c.uid not in v.por_uid
            or c.zona is not Z.LINEA_APOYO or c.identidad_copia!=m.identidad):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    pasos=g._pasos_previstos(m)
    if ctx is None or len(pasos)!=1:
        return None
    s=pasos[0]
    p=s.get("params") or {}
    if s.get("v")=="robar" and p.get("n")==2 and not m.objetivos:
        return {**ctx,"modo":"ahu_robar_dos","objetivos_publicos":[]}
    cap=p.get("carta")
    if s.get("v")!="barajar" or not isinstance(cap,dict) or cap.get("ref")!="ahu_barajar_carta":
        return None
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    caps=g._objetivos_decl.get(cap.get("_decl"),{}).get("ahu_barajar_carta",())
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid
        and e.get("clave")==clave and e.get("tipo_habilidad")=="disparada"),{})
    refs=objetivos_publicos_capturados(g,v,caps,ev)
    return {**ctx,"modo":"ahu_barajar_carta_coste_dos","objetivos_publicos":refs,"objetivo_publico_vencido":bool(caps and not refs)}


def _akuma_contexto_en_d(g,j,p,v,m):
    """Solo fuente, modo/ubicación y blancos YA públicos."""
    from myl.engine.marcos import MarcoHabilidad
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!=_AKUMA_DISP or len(m.programa)!=1):
        return None
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=_AKUMA or c.uid not in v.por_uid or not c.zona.en_juego
            or c.identidad_copia!=m.identidad):
        return None
    ctx=contexto_respuesta_laboratorio(g,j,v)
    if ctx is None:
        return None
    efectivos=g._pasos_previstos(m)
    if len(efectivos)!=1:
        return None
    paso=efectivos[0]
    q=paso.get("params") or {}
    if paso.get("v")=="buscar" and q.get("n")==2 and q.get("destino")=="destierro":
        origen=q.get("origen")
        if origen in {"castillo_propio","castillo_rival"} and not m.objetivos:
            return {**ctx,"modo":"akuma_buscar_"+origen.removeprefix("castillo_"),
                    "castillo_publico":origen.removeprefix("castillo_")}
    ranura=q.get("carta")
    if paso.get("v")=="desterrar" and isinstance(ranura,dict) and ranura.get("ref")=="carta_akuma":
        from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
        token=ranura.get("_decl")
        caps=g._objetivos_decl.get(token,{}).get("carta_akuma",())
        ev=next((e for e in reversed(g.eventos_publicos())
            if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
            and e.get("jugador")==m.controlador and e.get("carta")==c.uid
            and e.get("clave")==m.clave and e.get("tipo_habilidad")=="disparada"),{})
        refs=objetivos_publicos_capturados(g,v,caps,ev)
        return {**ctx,"modo":"akuma_dest_coste_2","objetivos_publicos":refs}
    return None


_PERUGIA_CLAVE = "salida:perugia_desterrado_por_aliado"

def _perugia_salida_publica(g,c,j):
    # Identidad pública previa y salida real que originó esta tarea.
    # El motor ya filtró fuente_tipo=aliado al construir el disparo;
    # no adivinar tipo ni revelar la fuente de otra zona.
    if (c is None or impresion(g,c)!=("dracula","1126")
            or c.zona is not Z.DESTIERRO):
        return False
    ev=g.eventos_publicos()
    ix=next((i for i in range(len(ev)-1,-1,-1)
             if ev[i].get("tipo")=="mover" and ev[i].get("carta")==c.uid),None)
    if ix is None:return False
    mov=ev[ix]
    if (mov.get("turno")!=g.state.turno or mov.get("identidad_publica") is not True
            or mov.get("controlador_previo")!=j or mov.get("de")!=Z.LINEA_APOYO.value
            or mov.get("a")!=Z.DESTIERRO.value):
        return False
    ds=[x for x in ev[ix+1:] if x.get("tipo")=="salida_dispara"
        and x.get("carta")==c.uid and x.get("turno")==g.state.turno
        and not x.get("suprimida") and _PERUGIA_CLAVE in x.get("habilidades",())
        and x.get("jugador") in (j,c.owner) and x.get("controlador_previo")==j
        and x.get("motivo_salida")==mov.get("razon")
        and x.get("tick",0)>mov.get("tick",0)]
    return len(ds)==1

def _busqueda_perugia_rival(g,j,p,d,acciones):
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.cards import CardType
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.tipo.value!="cartas" or p.jugador!=j or p.jugador_programa!=j
            or p.clave!=f"buscar:{j}:castillo_rival" or not p.privada
            or p.parametro!="seleccion" or p.destino!="destierro"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or p.dueno_castillo!=1-j or not p.revelar_busqueda_filtrada
            or not p.barajar_castillo_despues or p.minimo!=0 or p.n!=1 or p.maximo!=1
            or d.menu or not acciones or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
            or not m.en_e or m.cancelada or m.controlador!=j or m.clave!=_PERUGIA_CLAVE):
        return False
    c=g._buscar_instancia(m.fuente)
    if (not _perugia_salida_publica(g,c,j) or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad):
        return False
    pasos=g._pasos_previstos(m)
    # Marcos efectivos pueden conservar la cabecera de pago o haberla
    # materializado; no se permiten otros pasos ni otra búsqueda.
    if pasos and pasos[0]=={"op":"pagar_coste_disparador"}:
        pasos=pasos[1:]
    esperados=[{"v":"buscar","params":{"n":1,"origen":lado,"destino":"destierro","filtro":"aliado"}}
        for lado in ("castillo_propio","castillo_rival")]
    esperados.append({"v":"robar","params":{"n":1}})
    if pasos!=esperados:
        return False
    castillo=g.state.jugadores[1-j].castillo
    if len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    # Validate domain type before rendering even though reusable helper
    # validates membership/ownership/zones. Do not iterate over deck order.
    for u in set(p.candidatos)|set(p.eleccion_uids):
        x=g._buscar_instancia(u)
        if (x is None or x.def_id<0 or x.owner!=1-j or x.zona is not Z.CASTILLO
                or not any(x is y for y in castillo)
                or g.db.get(x.def_id).tipo is not CardType.ALIADO):
            return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,1-j,castillo,prefijo="pe",
        alcance="laboratorio_estricto_perugia_1126",
        contexto={"tipo":"buscar_perugia_aliado_castillo_rival",
            "fuente":d.vista.por_uid[c.uid],
            "castillo_publico":"rival","modo":"desterrar_aliado_buscado"})


def _busqueda_akuma(g,j,p,d,acciones):
    """La búsqueda autoriza las candidatas, nunca el orden ni otra zona."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.tipo.value!="cartas" or not p.privada
            or p.jugador_programa!=j or p.parametro!="seleccion" or p.destino!="destierro"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or p.minimo!=0 or not 1<=p.n==p.maximo<=2 or d.menu or not acciones or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada or m.clave!=_AKUMA_DISP
            or m.controlador!=j or m.tipo!="disparada" or len(m.programa)!=1):
        return False
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=_AKUMA or c.uid not in d.vista.por_uid
            or not c.zona.en_juego or c.identidad_copia!=m.identidad):
        return False
    efectivos=g._pasos_previstos(m)
    if len(efectivos)!=1:
        return False
    paso=efectivos[0]
    q=paso.get("params") or {}
    origen=q.get("origen")
    if (paso.get("v")!="buscar" or q.get("n")!=2 or q.get("destino")!="destierro"
            or origen not in ("castillo_propio","castillo_rival") or p.clave!=f"buscar:{j}:{origen}"):
        return False
    lado=j if origen=="castillo_propio" else 1-j
    castillo=g.state.jugadores[lado].castillo
    if p.dueno_castillo!=lado or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,
        prefijo="ak", alcance="laboratorio_estricto_akuma_4260",
        contexto={"tipo":"buscar_akuma_castillo","fuente":d.vista.por_uid[c.uid],
                  "castillo_publico":origen.removeprefix("castillo_"),
                  "modo":"desterrar_cartas_buscadas"})


def _busqueda_saltar_defensa(g,j,p,d,acciones):
    """La lectura del Castillo rival se habilita solo para la búsqueda #4295."""
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa!=j or not p.privada
            or p.tipo.value!="cartas" or p.parametro!="seleccion" or p.destino!="destierro"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or not p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or p.minimo!=0 or not 1<=p.n==p.maximo<=3 or d.menu or not acciones
            or not g.en_curso or p.clave!=f"buscar:{j}:castillo_rival"):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None):
        return False
    c=g._buscar_instancia(m.uid)
    if impresion(g,c)!=("titanes","4295") or c.identidad_copia!=m.identidad_copia:
        return False
    pasos=g._pasos_previstos(m)
    if not any(paso.get("v")=="buscar" and (paso.get("params") or {})=={
            "n":3,"origen":"castillo_rival","destino":"destierro",
            "filtro":"distinto_nombre_entre_ellas"} for paso in pasos):
        return False
    lado=1-j
    castillo=g.state.jugadores[lado].castillo
    if p.dueno_castillo!=lado or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,
        prefijo="sd", alcance="laboratorio_estricto_saltar_4295",
        contexto={"tipo":"buscar_saltar_defensa_castillo",
                  "fuente_publica":{"edicion":"titanes","numero":"4295","nombre":"Saltar la Defensa"},
                  "castillo_publico":"rival","modo":"desterrar_3_castillo_rival",
                  "nombres_distintos":True})


def _marco_strigoi_act(g,j,p,d):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j
            or p.jugador_programa not in (None,j) or not g.en_curso):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada"
            or not m.en_e or m.cancelada or m.controlador!=j
            or m.clave!=_STRIGOI_ACT):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1043")
            or c.uid not in d.vista.por_uid or not c.zona.en_juego
            or c.identidad_copia!=m.identidad or c.jugador_de_juego!=j):
        return None
    pasos=g._pasos_previstos(m)
    if len(pasos)!=1 or not _strigoi_ramas_validas(pasos[0]):
        return None
    return c

def _modo_strigoi_castillo_e(g,j,p,d,a):
    if (p is None or p.privada or p.tipo.value!="opcion"
            or p.parametro!="elige" or p.clave!="strigoi_castillo"
            or set(p.opciones)!={"propio","rival"}
            or a.eleccion not in p.opciones
            or not _strigoi_ramas_validas(p.paso_pendiente or {})):
        return None
    c=_marco_strigoi_act(g,j,p,d)
    if c is None:
        return None
    ref=d.vista.por_uid[c.uid];lado=a.eleccion
    d.extra.setdefault("eleccion",{"tipo":"elige_castillo_strigoi_en_e","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":"strigoi_castillo_"+lado,
            "castillo_asiento":j if lado=="propio" else 1-j,
            "descripcion":"Busca y Destierra dos cartas de distinto nombre del Castillo "+lado+"."}

def _busqueda_strigoi_e(g,j,p,d,acciones):
    if (p is None or p.tipo.value!="cartas" or not p.privada
            or p.jugador_programa!=j or p.parametro!="seleccion"
            or p.destino!="destierro" or p.candidatos_etiquetas
            or p.reparto_castillo_lab is not None
            or not p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or p.minimo!=0 or not 1<=p.n==p.maximo<=2
            or p.clave!=f"buscar:{j}:castillo_rival" or d.menu or not acciones):
        return False
    c=_marco_strigoi_act(g,j,p,d)
    if c is None:
        return False
    castillo=g.state.jugadores[1-j].castillo
    if p.dueno_castillo!=1-j or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,1-j,castillo,prefijo="st",
        alcance="laboratorio_estricto_strigoi_1043",
        contexto={"tipo":"buscar_strigoi_castillo_rival",
                  "fuente":d.vista.por_uid[c.uid],"castillo_publico":"rival",
                  "nombres_distintos":True})

def _modo_hijos_en_e(g,j,p,d,a):
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.privada or p.tipo.value!="opcion" or p.parametro!="elige"
            or p.clave!="hijos_bonus_al_resolver" or not g.en_curso
            or a.eleccion not in p.opciones or a.eleccion not in _HIJOS_BONUS_EN_E):
        return None
    paso=p.paso_pendiente or {}
    if paso.get("op")!="elegir_entre" or paso.get("durante_resolucion") is not True:
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None):
        return None
    c=g._buscar_instancia(m.uid)
    if (impresion(g,c)!=("dracula","1029") or c.identidad_copia!=m.identidad_copia):
        return None
    publica={"edicion":"dracula","numero":"1029","nombre":"Hijos de la Noche"}
    d.extra.setdefault("eleccion",{"tipo":"elige_bonus_hijos_noche","fuente_publica":publica})
    return {"tipo":"elegir_modo","modo":a.eleccion,"fuente_publica":publica,
            "descripcion":_HIJOS_BONUS_EN_E[a.eleccion]}


def _busqueda_hijos_noche(g,j,p,d,acciones):
    """Solo el buscador de #1029 en E ve el Castillo rival, no su orden."""
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa!=j or not p.privada
            or p.tipo.value!="cartas" or p.parametro!="seleccion" or p.destino!="destierro"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or not p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or p.minimo!=0 or not 1<=p.n==p.maximo<=5 or d.menu or not acciones
            or not g.en_curso or p.clave!=f"buscar:{j}:castillo_rival"):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None):
        return False
    c=g._buscar_instancia(m.uid)
    if impresion(g,c)!=("dracula","1029") or c.identidad_copia!=m.identidad_copia:
        return False
    if not any(paso.get("v")=="buscar" and (paso.get("params") or {})=={
            "n":5,"hasta":True,"castillo":"rival","destino":"destierro",
            "filtro":"distinto_tipo_entre_ellas"} for paso in g._pasos_previstos(m)):
        return False
    lado=1-j
    castillo=g.state.jugadores[lado].castillo
    if p.dueno_castillo!=lado or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,
        prefijo="hn", alcance="laboratorio_estricto_hijos_noche_1029",
        contexto={"tipo":"buscar_hijos_noche_castillo",
                  "fuente_publica":{"edicion":"dracula","numero":"1029","nombre":"Hijos de la Noche"},
                  "castillo_publico":"rival","tipos_distintos":True})


def _nombrar_paladin_harker_c68(g,j,p,d,acciones):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="opcion" or p.parametro!="nombre" or p.privada
            or p.jugador!=j or p.jugador_programa!=j or d.menu or not acciones
            or not g.elecciones or g.elecciones[0] is not p):
        return False
    pp=p.paso_pendiente or {};pars=pp.get("params") or {}
    indice=pars.get("indice")
    if type(indice) is not int or not 0<=indice<3:
        return False
    if indice==0:
        if not g.en_curso:return False
        m=g.en_curso[-1]
        if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
                or not (m.en_e or m.ejecutada) or m.cancelada or m.controlador!=j
                or m.clave not in {"etb:paladin_harker_nombra","ataque:paladin_harker_nombra"}):
            return False
        uid,copia=m.fuente,m.identidad
    else:
        t=p.harker_nombrar_lab
        if not isinstance(t,tuple) or len(t)!=10:return False
        mid,k,uid,copia,actor,turno,fase,total,ordinal,inicio=t
        if (actor!=j or ordinal!=indice or type(total) is not int or not 1<=indice<total<=3
                or k not in {"etb:paladin_harker_nombra","ataque:paladin_harker_nombra"}
                or turno!=g.state.turno or fase!=g.state.tp.name
                or type(inicio) is not int or not 0<=inicio<=len(g.state.log.events)):
            return False
        m=g._marco_por_id(mid)
        if m is not None and (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada"
                or m.cancelada or not (m.en_e or m.ejecutada) or (m.fuente,m.identidad,m.clave,m.controlador)!=(uid,copia,k,j)):
            return False
        # Internal slice starts at series expansion, not another trigger earlier
        # in same turn. Only count completed names, no name contents returned.
        previos=[e for e in g.state.log.events[inicio:] if e.tipo=="nombrar"
                 and e.jugador==j and e.datos.get("fuente")==uid and e.datos.get("efecto")=="elegido"
                 and e.datos.get("turno")==turno]
        if len(previos)!=indice:return False
    c=g._buscar_instancia(uid)
    imp=impresion(g,c) if c is not None else None
    if (imp not in (("dracula","1002"),("dracula","1021"))
            or not c.zona.en_juego or c.uid not in d.vista.por_uid
            or c.identidad_copia!=copia or p.clave!=f"nombrar:{c.uid}"):
        return False
    if (pp.get("v")!="nombrar" or pars.get("fuente_uid")!=c.uid
            or type(indice) is not int or not 0<=indice<3
            or pars.get("efecto")!="elegido" or pars.get("de_mano") is not None
            or pars.get("excluir_tipo") is not None or pars.get("coste_max") is not None
            or pars.get("excluir_fuente") or not pars.get("prohibe_jugar")
            or not pars.get("prohibe_jugar_ambos") or not pars.get("prohibe_jugar_persistente")
            or pars.get("prohibe_activar") or pars.get("silencio_persistente")
            or pars.get("coste_extra")!=0 or pars.get("duracion")!="proximo_turno_propio"):
        return False
    forma={"op":"por_cada","de":{"cantidad":{"tipo":"conteo","zona":"en_juego",
             "a":"propio","filtro":"arma","tope":3}},"entonces":[{"v":"nombrar",
             "params":{"efecto":"elegido","prohibe_jugar":True,
             "duracion":"proximo_turno_propio","prohibe_jugar_ambos":True,
             "prohibe_jugar_persistente":True}}]}
    if indice==0 and not any(x==forma for x in g._pasos_previstos(m)):
        return False
    nombres={f.nombre for f in g.db.all()}
    if (set(p.opciones)!=nombres or len(acciones)!=len(nombres)
            or {a.eleccion for a in acciones}!=nombres
            or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_catalogo",
        "fuente":d.vista.por_uid[c.uid],"impresion_fuente":imp[1],
        "ordinal":indice+1,"cantidad_opciones":len(nombres),
        "descripcion":"Nombra una carta del catalogo. Ningun jugador podra jugarla hasta tu proximo turno.",
        "privacidad":"Solo catalogo, independiente de manos y Castillos."}
    for a in acciones:
        d.menu.append(d.emitir(a,{"tipo":"elegir_opcion","nombre":a.eleccion,
                                 "modo":"nombrar_carta_catalogo","ordinal":indice+1}))
    d.alcance="laboratorio_estricto_paladin_harker_"+imp[1]
    return True


def _nombrar_zapatillas_3344(g,j,p,d,acciones):
    """ETB exactamente de Zapatillas: catálogo público de coste <=3, no Mano."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="opcion" or p.parametro!="nombre" or p.privada
            or p.jugador!=j or p.jugador_programa!=j or d.menu or not acciones
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j
            or m.clave!="etb:zapatillas_rojas_nombrar_robar"):
        return False
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("onyria","3344") or not c.zona.en_juego
            or c.uid not in d.vista.por_uid or c.identidad_copia!=m.identidad
            or p.clave!=f"nombrar:{c.uid}"):
        return False
    pp=p.paso_pendiente or {};pars=pp.get("params") or {}
    if (pp.get("v")!="nombrar" or pars.get("fuente_uid")!=c.uid
            or pars.get("efecto")!="elegido" or pars.get("de_mano") is not None
            or pars.get("coste_max")!=3 or pars.get("excluir_tipo") is not None
            or pars.get("excluir_fuente") or pars.get("prohibe_jugar")
            or pars.get("prohibe_jugar_ambos") or pars.get("prohibe_activar")
            or pars.get("prohibe_jugar_persistente") or pars.get("silencio_persistente")
            or pars.get("coste_extra")!=0 or pars.get("duracion")!="permanente"):
        return False
    if g._pasos_previstos(m)!=[{"v":"nombrar","params":{"efecto":"elegido","coste_max":3}},
                              {"v":"robar","params":{"n":1}}]:
        return False
    nombres={f.nombre for f in g.db.all() if f.coste_oro is not None and f.coste_oro<=3}
    if (set(p.opciones)!=nombres or len(acciones)!=len(nombres)
            or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)
            or {a.eleccion for a in acciones}!=nombres):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_catalogo","fuente":d.vista.por_uid[c.uid],
        "impresion_fuente":"3344","cantidad_opciones":len(nombres),
        "descripcion":"Nombra una carta de coste 3 o menos; luego Roba una carta. Mientras Zapatillas esté en Reserva, se paga un Oro para usar habilidades del nombre.",
        "privacidad":"Solo catálogo público, sin depender de Mano ni Castillo."}
    for a in sorted(acciones,key=lambda a:a.eleccion.casefold()):
        d.menu.append(d.emitir(a,{"tipo":"elegir_opcion","nombre":a.eleccion,
                                 "modo":"nombrar_carta_catalogo_coste_hasta_3"}))
    d.alcance="laboratorio_estricto_zapatillas_rojas_3344"
    return True


def _poe_3330_cantidad_A(g,j,p,d,a):
    # Sólo decisión viva del pagador, impresión exacta, contrato de modo A.
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or p.candidatos or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or not p.opciones
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p):
        return None
    paso=p.paso_pendiente or {}; pp=paso.get("params") or {}
    c=g._buscar_instancia(pp.get("uid"))
    if (c is None or impresion(g,c)!=("onyria","3330") or c.uid not in d.vista.por_uid
            or c.owner!=j or not g._es_poe_oro_impresion(c)
            or p.clave!=f"talisman_modo:{j}:{c.uid}"
            or paso.get("op")!="jugar_talisman_modo_reanudar" or pp.get("jugador")!=j
            or (pp.get("reentrada") or {}).get("modo_talisman") is not None):
        return None
    data=g.habilidades.get(c.def_id,{}).get("resolucion_talisman",{})
    programa=data.get("programa") or ()
    if (len(programa)!=4 or programa[1]!={"v":"desterrar_tope","params":{"n":2,"a":"rival"}}
            or any(x.get("v")=="pagar_hasta" for x in programa)):
        return None
    if any(type(x) is not str or not re.fullmatch(r"0|[1-9][0-9]*",x)
           for x in p.opciones):
        return None
    nums=tuple(int(x) for x in p.opciones)
    if nums!=tuple(sorted(set(nums))) or nums[0]!=0:
        return None
    n=int(a.eleccion); ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_oro_voluntario",
          "fuente":ref,"minimo":min(nums),"maximo":max(nums),
          "cantidades":list(nums),"etapa":"declaracion_antes_de_D"})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "oro_voluntario":n,"destierra_tope":n+2,
            "descripcion":f"Declara {n} Oro(s) voluntario(s) ahora; se pagan antes de responder. Si resuelve, destierra {n+2} cartas del tope rival y roba por Talismán o Tótem desterrado. Las tasas ajenas se cobran aparte."}


def _talpub_castillo_ony_modo_A(g,j,p,d,a):
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not set(p.opciones)<={"castillo_propio","castillo_rival"}
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p):
        return None
    paso=p.paso_pendiente or {}; pp=paso.get("params") or {}
    c=g._buscar_instancia(pp.get("uid"))
    if (c is None or impresion(g,c) not in {("onyria","3177"),("onyria","3314")}
            or c.uid not in d.vista.por_uid or c.owner!=j
            or p.clave!=f"talisman_modo:{j}:{c.uid}"
            or paso.get("op")!="jugar_talisman_modo_reanudar" or pp.get("jugador")!=j):
        return None
    modos=g.habilidades.get(c.def_id,{}).get("resolucion_talisman",{}).get("modos_declaracion") or []
    if ({x.get("id") for x in modos}!={"castillo_propio","castillo_rival"}
            or any(not x.get("programa") or x["programa"][0].get("v")!="buscar"
                or x["programa"][0].get("params",{}).get("origen")!=x.get("id") for x in modos)):
        return None
    lado=a.eleccion; ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"declarar_castillo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":lado,
            "castillo_asiento":j if lado=="castillo_propio" else 1-j,
            "descripcion":"Declara el Castillo que buscaras al resolver; no revela sus cartas."}


def _talpub_lado_ony_marco(g,m):
    from myl.engine.marcos import MarcoJugada
    if not isinstance(m,MarcoJugada) or m.coste_pagado is None or m.anulada or m.sin_efecto:
        return None
    c=g._buscar_instancia(m.uid)
    if (c is None or c.identidad_copia!=m.identidad_copia
            or impresion(g,c) not in {("onyria","3177"),("onyria","3314")}):
        return None
    ev=[x for x in g.eventos_publicos() if x.get("carta")==m.uid
        and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno]
    ix=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"),None)
    if ix is None:return None
    lado=next((x.get("modo") for x in ev[ix+1:] if x.get("tipo")=="talisman_modo_elegido"),None)
    if lado not in {"castillo_propio","castillo_rival"}:return None
    pasos=g._pasos_previstos(m)
    n=impresion(g,c)[1]; pp=pasos[0].get("params") if pasos and pasos[0].get("v")=="buscar" else None
    if not isinstance(pp,dict) or pp.get("origen")!=lado:
        return None
    if n=="3177":
        if (len(pasos)!=2 or pasos[1]!={"v":"descartar","params":{"n":1,"a":"rival"}}
                or pp.get("n")!=2 or pp.get("destino")!="destierro"
                or pp.get("filtro")!="distinto_nombre_entre_ellas"):
            return None
    elif (len(pasos)!=1 or pp.get("n")!=1 or pp.get("destino")!="jugar"
            or pp.get("reduccion_coste")!={"cantidad":2,"minimo":0} or pp.get("no_anulable") is not True
            or pp.get("controlador_entrada")!="propio" or pp.get("autorizar_jugar_desde_origen") is not True
            or not isinstance(pp.get("nombre_de_objetivo"),dict)
            or pp["nombre_de_objetivo"].get("ref")!="disfraz_aliado_"+lado.removeprefix("castillo_")):
        return None
    return c,lado,m.controlador if lado=="castillo_propio" else 1-m.controlador,n


def _talpub_contexto_D(g,j,v,m,previo):
    datos=_talpub_lado_ony_marco(g,m)
    if datos is None or m.en_e:return None
    c,lado,dueno,n=datos
    base=contexto_respuesta_laboratorio(g,j,v)
    if not base or base.get("tipo")!="jugada_publica":return None
    return {**(previo or {}),**base,"modo":lado,"castillo_asiento":dueno}


def _talpub_busqueda_E(g,j,p,d,acciones):
    if (p is None or not p.privada or p.tipo.value!="cartas" or p.jugador!=j or p.jugador_programa!=j
            or p.parametro!="seleccion" or p.minimo!=0 or p.candidatos_etiquetas or p.orden_etiquetas
            or p.reparto_castillo_lab is not None or not p.barajar_castillo_despues
            or p.paso_pendiente is not None or p.al_resolver is None or d.menu or not acciones
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p or not g.en_curso):
        return False
    m=g.en_curso[-1];datos=_talpub_lado_ony_marco(g,m)
    if datos is None or not m.en_e or m.controlador!=j:return False
    c,lado,dueno,n=datos; castillo=g.state.jugadores[dueno].castillo
    if (p.clave!=f"buscar:{j}:{lado}" or p.dueno_castillo!=dueno or len(p.origenes)!=1
            or p.origenes[0] is not castillo or p.destino!=("destierro" if n=="3177" else "jugar")
            or not 1<=p.maximo<=(2 if n=="3177" else 1)):
        return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,dueno,castillo,prefijo="talpub",
        alcance="laboratorio_estricto_ony_talpub_"+n,
        contexto={"tipo":"buscar_castillo_declarado","fuente_publica":{"edicion":"onyria","numero":n,"nombre":g.db.get(c.def_id).nombre},
             "castillo_publico":lado,"operacion":"buscar_y_desterrar" if n=="3177" else "buscar_y_jugar_copia",
             "destino_indicado":"Destierro del dueno" if n=="3177" else "Jugar bajo tu control con reduccion de 2; no anulable"})


def _talpub_espejo_keyword_E(g,j,p,d,a):
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.privada or p.tipo.value!="opcion" or p.clave!="espejo_elegir_keyword"
            or p.parametro!="elige" or p.jugador!=j or p.jugador_programa not in (None,j)
            or set(p.opciones)!={"furia","imbloqueable"} or a.eleccion not in p.opciones
            or g.quien_decide()!=j or not g.en_curso or not g.elecciones or g.elecciones[0] is not p):
        return None
    m=g.en_curso[-1]
    if not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto or m.controlador!=j:return None
    c=g._buscar_instancia(m.uid)
    if (c is None or impresion(g,c) not in {("onyria","3149"),("onyria","3248")}
            or c.identidad_copia!=m.identidad_copia or c.uid not in d.vista.por_uid):return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_habilidad","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":"Elige Furia o Imbloqueable para un Aliado en juego."}



def _modo_ony_dhampir_A(g,j,p,d,a):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="modo"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not set(p.opciones)<={"desterrar","robar"}):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {};uid=q.get("fuente_uid");clave=q.get("clave")
    claves={e+":dhampir_muestra_aliado_destierra_o_roba" for e in ("ataque","etb","salida")}
    if (paso.get("op")!="declarar_objetivos_habilidad" or clave not in claves
            or p.clave!=f"habilidad_modo:{j}:{clave}" or type(uid) is not int
            or uid not in d.vista.por_uid):
        return None
    c=g._buscar_instancia(uid)
    if c is None or impresion(g,c) not in {("onyria","3006"),("onyria","3166")}:
        return None
    if clave.startswith("salida:"):
        if c.zona not in (Z.CEMENTERIO,Z.DESTIERRO) and not c.zona.en_juego:return None
    elif not c.zona.en_juego or c.jugador_de_juego!=j:
        return None
    roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("programa",())
           if x.get("clave")==clave and x.get("evento")==clave.split(":")[0]]
    if len(roots)!=1 or q.get("modos")!=g._modos_de_disparada(roots[0]):return None
    cost={"accion":"mostrar","filtro":"aliado","n":1,"tipo":"accion","zona":"mano"}
    target={"clave":"dhampir_mesa","clase":"carta","zonas":["en_juego"],"de":"cualquiera","filtro":"coste_3_o_menos","n":1,"minimo":0}
    expected=[
        {"id":"desterrar","coste":cost,"objetivos_declaracion":[target],"pasos":[{"v":"desterrar","params":{"carta":{"ref":"dhampir_mesa"}}}]},
        {"id":"robar","coste":cost,"pasos":[{"v":"robar","params":{"n":2}}]}]
    if roots[0].get("modos_declaracion")!=expected:return None
    ref=d.vista.por_uid[uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    desc=("Declara hasta una carta de coste 3 o menos para Desterrarla; luego Muestra un Aliado de tu Mano como coste."
          if a.eleccion=="desterrar" else "Muestra un Aliado de tu Mano como coste; Roba dos cartas al resolver.")
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":desc}


def _modo_ony_menu23(g,j,p,d,a):
    """Eight exact printed missing public mode choices measured MENUHIST C27."""
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or g.quien_decide()!=j
            or not g.elecciones or g.elecciones[0] is not p
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or p.candidatos or (p.minimo,p.maximo)!=(1,1)):
        return None
    table={'3148': {'tipo': 'talisman', 'clave': None, 'modos': [{'id': 'barajar_robar', 'objetivos_declaracion': [{'clave': 'usher_cementerio', 'clase': 'carta', 'zonas': ['cementerio'], 'de': 'propio', 'n': 3, 'minimo': 0, 'presupuesto': {'grupo': 'usher_cementerio', 'max': 3}, 'movimiento_cementerio': 'barajar'}], 'programa': [{'v': 'barajar', 'params': {'carta': {'ref': 'usher_cementerio'}}}, {'v': 'robar', 'params': {'n': 2}}]}, {'id': 'no_dano', 'objetivos_declaracion': [{'clave': 'aliados', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'aliado', 'n': 3, 'minimo': 0}], 'programa': [{'v': 'modificar_dano_combate', 'params': {'carta': {'ref': 'aliados'}, 'modo': 'anula', 'duracion': 'turno'}}]}], 'descripciones': {'barajar_robar': 'Declara hasta tres cartas de tu Cementerio para Barajarlas y Roba dos cartas.', 'no_dano': 'Declara hasta tres Aliados: no haran dano de combate este turno.'}}, '3247': {'tipo': 'talisman', 'clave': None, 'modos': [{'id': 'barajar_robar', 'objetivos_declaracion': [{'clave': 'usher_cementerio', 'clase': 'carta', 'zonas': ['cementerio'], 'de': 'propio', 'n': 3, 'minimo': 0, 'presupuesto': {'grupo': 'usher_cementerio', 'max': 3}, 'movimiento_cementerio': 'barajar'}], 'programa': [{'v': 'barajar', 'params': {'carta': {'ref': 'usher_cementerio'}}}, {'v': 'robar', 'params': {'n': 2}}]}, {'id': 'no_dano', 'objetivos_declaracion': [{'clave': 'aliados', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'aliado', 'n': 3, 'minimo': 0}], 'programa': [{'v': 'modificar_dano_combate', 'params': {'carta': {'ref': 'aliados'}, 'modo': 'anula', 'duracion': 'turno'}}]}], 'descripciones': {'barajar_robar': 'Declara hasta tres cartas de tu Cementerio para Barajarlas y Roba dos cartas.', 'no_dano': 'Declara hasta tres Aliados: no haran dano de combate este turno.'}}, '3152': {'tipo': 'talisman', 'clave': None, 'modos': [{'id': 'destruir', 'objetivos_declaracion': [{'clave': 'carta_destruir', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'filtro': 'no_oro', 'n': 1, 'minimo': 1}], 'programa': [{'op': 'registro_pasos', 'accion': 'abrir', 'clave': 'jauria_accion'}, {'v': 'destruir', 'params': {'carta': {'ref': 'carta_destruir'}}}, {'op': 'registro_pasos', 'accion': 'cerrar', 'clave': 'jauria_accion'}, {'op': 'si', 'condicion': {'tipo': 'resultado_paso', 'clave': 'jauria_accion', 'a_zona': 'cementerio', 'filtro': 'coste_3_o_mas', 'cmp': '>=', 'n': 1}, 'entonces': [{'v': 'barajar', 'params': {'n': 1, 'objetivo': 'mano'}}]}]}, {'id': 'desterrar', 'objetivos_declaracion': [{'clave': 'carta_desterrar', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'filtro': 'no_oro', 'n': 1, 'minimo': 1}], 'programa': [{'op': 'registro_pasos', 'accion': 'abrir', 'clave': 'jauria_accion'}, {'v': 'desterrar', 'params': {'carta': {'ref': 'carta_desterrar'}}}, {'op': 'registro_pasos', 'accion': 'cerrar', 'clave': 'jauria_accion'}, {'op': 'si', 'condicion': {'tipo': 'resultado_paso', 'clave': 'jauria_accion', 'a_zona': 'destierro', 'filtro': 'coste_3_o_mas', 'cmp': '>=', 'n': 1}, 'entonces': [{'v': 'barajar', 'params': {'n': 1, 'objetivo': 'mano'}}]}]}], 'descripciones': {'desterrar': 'Declara una carta oponente que no sea Oro para Desterrarla. Si el efecto destierra una de coste 3 o mas, Baraja una carta de tu Mano.', 'destruir': 'Declara una carta oponente que no sea Oro para Destruirla. Si el efecto destruye una de coste 3 o mas, Baraja una carta de tu Mano.'}}, '3251': {'tipo': 'talisman', 'clave': None, 'modos': [{'id': 'destruir', 'objetivos_declaracion': [{'clave': 'carta_destruir', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'filtro': 'no_oro', 'n': 1, 'minimo': 1}], 'programa': [{'op': 'registro_pasos', 'accion': 'abrir', 'clave': 'jauria_accion'}, {'v': 'destruir', 'params': {'carta': {'ref': 'carta_destruir'}}}, {'op': 'registro_pasos', 'accion': 'cerrar', 'clave': 'jauria_accion'}, {'op': 'si', 'condicion': {'tipo': 'resultado_paso', 'clave': 'jauria_accion', 'a_zona': 'cementerio', 'filtro': 'coste_3_o_mas', 'cmp': '>=', 'n': 1}, 'entonces': [{'v': 'barajar', 'params': {'n': 1, 'objetivo': 'mano'}}]}]}, {'id': 'desterrar', 'objetivos_declaracion': [{'clave': 'carta_desterrar', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'filtro': 'no_oro', 'n': 1, 'minimo': 1}], 'programa': [{'op': 'registro_pasos', 'accion': 'abrir', 'clave': 'jauria_accion'}, {'v': 'desterrar', 'params': {'carta': {'ref': 'carta_desterrar'}}}, {'op': 'registro_pasos', 'accion': 'cerrar', 'clave': 'jauria_accion'}, {'op': 'si', 'condicion': {'tipo': 'resultado_paso', 'clave': 'jauria_accion', 'a_zona': 'destierro', 'filtro': 'coste_3_o_mas', 'cmp': '>=', 'n': 1}, 'entonces': [{'v': 'barajar', 'params': {'n': 1, 'objetivo': 'mano'}}]}]}], 'descripciones': {'desterrar': 'Declara una carta oponente que no sea Oro para Desterrarla. Si el efecto destierra una de coste 3 o mas, Baraja una carta de tu Mano.', 'destruir': 'Declara una carta oponente que no sea Oro para Destruirla. Si el efecto destruye una de coste 3 o mas, Baraja una carta de tu Mano.'}}, '3363': {'tipo': 'habilidad', 'clave': 'etb:dulcinea_roba_y_baraja', 'modos': [{'id': 'coste_1', 'objetivos_declaracion': [{'clave': 'dulcinea_coste1', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'coste_1', 'n': 2, 'minimo': 0}], 'pasos': [{'v': 'robar', 'params': {'n': 1}}, {'v': 'barajar', 'params': {'carta': {'ref': 'dulcinea_coste1'}}}]}, {'id': 'coste_2_rival', 'objetivos_declaracion': [{'clave': 'dulcinea_coste2', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'rival', 'filtro': 'coste_2', 'n': 1, 'minimo': 0}], 'pasos': [{'v': 'robar', 'params': {'n': 1}}, {'v': 'barajar', 'params': {'carta': {'ref': 'dulcinea_coste2'}}}]}], 'descripciones': {'coste_2_rival': 'Roba una carta y declara hasta una carta oponente en juego de coste 2 para Barajarla.', 'coste_1': 'Roba una carta y declara hasta dos cartas en juego de coste 1 para Barajarlas.'}}, '3370': {'tipo': 'habilidad', 'clave': 'etb:trofeo_cazador_modal', 'modos': [{'id': 'buscar_oro', 'pasos': [{'v': 'buscar', 'params': {'origen': 'castillo', 'destino': 'mano', 'n': 1, 'filtro': 'oro'}}]}, {'id': 'mostrar_mano', 'pasos': [{'v': 'mostrar', 'params': {'objetivo': 'mano', 'todas': True}}, {'op': 'si', 'condicion': {'tipo': 'cartas_en_mano', 'de': 'propio', 'tipo_carta': 'talisman', 'cmp': '<=', 'n': 1}, 'entonces': [{'v': 'limitar_jugadas_por_tipo', 'params': {'n': 1, 'de': 'rival', 'tipo_carta': 'talisman', 'duracion': 'esta_vigilia'}}]}]}], 'descripciones': {'mostrar_mano': 'Muestra tu Mano al resolver. Si no tienes mas de un Talisman, el oponente solo puede jugar un Talisman en esta Vigilia.', 'buscar_oro': 'Busca un Oro en tu Castillo para ponerlo en tu Mano.'}}, '3309': {'tipo': 'habilidad', 'clave': 'etb:hidromiel_baraja_tres_roba_dos', 'modos': [{'id': 'cementerio_propio', 'objetivos_declaracion': [{'clave': 'hidromiel_1148_propio', 'clase': 'carta', 'zonas': ['cementerio'], 'de': 'propio', 'n': 3, 'minimo': 0, 'movimiento_cementerio': 'barajar', 'presupuesto': {'grupo': 'hidromiel_1148_propio', 'max': 3}}], 'pasos': [{'v': 'barajar', 'params': {'carta': {'ref': 'hidromiel_1148_propio'}}}, {'v': 'robar', 'params': {'n': 2}}]}, {'id': 'cementerio_rival', 'objetivos_declaracion': [{'clave': 'hidromiel_1148_rival', 'clase': 'carta', 'zonas': ['cementerio'], 'de': 'rival', 'n': 3, 'minimo': 0, 'movimiento_cementerio': 'barajar', 'presupuesto': {'grupo': 'hidromiel_1148_rival', 'max': 3}}], 'pasos': [{'v': 'barajar', 'params': {'carta': {'ref': 'hidromiel_1148_rival'}}}, {'v': 'robar', 'params': {'n': 2}}]}], 'descripciones': {'cementerio_rival': 'Declara hasta tres cartas del Cementerio oponente para Barajar y Roba dos cartas.', 'cementerio_propio': 'Declara hasta tres cartas de tu Cementerio para Barajar y Roba dos cartas.'}}, '3022': {'tipo': 'habilidad', 'clave': 'etb:sombrerero_loco_baraja_o_busca', 'modos': [{'id': 'barajar', 'objetivos_declaracion': [{'clave': 'sombrerero_aliado', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'aliado_fuerza_3_o_menos', 'n': 1, 'minimo': 1}], 'pasos': [{'v': 'barajar', 'params': {'carta': {'ref': 'sombrerero_aliado'}}}]}, {'id': 'buscar', 'condicion': {'tipo': 'castillo_buscable'}, 'pasos': [{'v': 'buscar', 'params': {'n': 1, 'origen': 'castillo_propio', 'destino': 'mano'}}]}], 'descripciones': {'buscar': 'Busca una carta en tu Castillo para ponerla en tu Mano.', 'barajar': 'Declara un Aliado de Fuerza 3 o menos para Barajarlo.'}}}
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    if p.parametro=="modo" and paso.get("op")=="declarar_objetivos_habilidad":
        c=g._buscar_instancia(q.get("fuente_uid"))
        if (c is None or c.def_id<0 or c.uid not in d.vista.por_uid or not c.zona.en_juego
                or c.jugador_de_juego!=j or p.clave!=f"habilidad_modo:{j}:{q.get('clave')}"):
            return None
        imp=impresion(g,c)
        row=table.get(imp[1]) if imp[0]=="onyria" else None
        if row is None or row["tipo"]!="habilidad" or q.get("clave")!=row["clave"]:return None
        roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("programa",()) if x.get("clave")==row["clave"]]
        if len(roots)!=1 or roots[0].get("modos_declaracion")!=row["modos"]:return None
        if q.get("modos")!=g._modos_de_disparada(roots[0]):return None
    elif p.parametro=="_modo_talisman" and paso.get("op")=="jugar_talisman_modo_reanudar":
        c=g._buscar_instancia(q.get("uid"))
        if (c is None or c.def_id<0 or c.uid not in d.vista.por_uid or c.zona is not Z.MANO
                or c.owner!=j or q.get("jugador")!=j or p.clave!=f"talisman_modo:{j}:{c.uid}"):
            return None
        imp=impresion(g,c)
        row=table.get(imp[1]) if imp[0]=="onyria" else None
        if row is None or row["tipo"]!="talisman":return None
        root=(g.habilidades.get(c.def_id,{}) or {}).get("resolucion_talisman",{})
        if root.get("modos_declaracion")!=row["modos"]:return None
    else:return None
    descriptions=row["descripciones"]
    if not set(p.opciones)<=set(descriptions):return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":descriptions[a.eleccion]}


def _ony_menu27x_contexto_D(g,j,p,v,m,previo):
    """Exact mode already publicly declared and paid in current Paso D."""
    from myl.engine.marcos import MarcoJugada
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoJugada) or m.en_e or m.anulada or m.coste_pagado is None
            or p is None or p.marco!=m.id or p.jugador!=j or g.quien_decide()!=j
            or p.tipo.value!="respuesta" or not g.elecciones or g.elecciones[0] is not p):
        return None
    c=g._buscar_instancia(m.uid)
    if c is None or c.def_id<0 or not c.jugandose:return None
    imp=impresion(g,c)
    tabla={
        ("onyria","3327"):{k:("perder_habilidad","barajar_todas") for k in ("aliado","totem","arma","talisman")},
        ("onyria","3354"):{"barajar":("barajar",),"prevenir_salida":("prevenir",),"prevenir_y_barajar":("prevenir","barajar")},
        ("onyria","3382"):{"anular":("anular",),"cancelar":("cancelar",)},
    }.get(imp)
    if tabla is None:return None
    base=previo or contexto_respuesta_laboratorio(g,j,v)
    if (not base or base.get("tipo")!="jugada_publica" or base.get("asiento")!=m.controlador
            or base.get("edicion")!=imp[0] or str(base.get("numero"))!=imp[1]):
        return None
    # The source may acquire an identity token after declaration; a non-
    # materialized parent is allowed only with exact current public event.
    if m.identidad_copia is not None and c.identidad_copia!=m.identidad_copia:return None
    ev=[e for e in g.eventos_publicos() if e.get("carta")==m.uid
            and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno]
    ix=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="jugada_declarada"),None)
    if ix is None:return None
    modos=[e.get("modo") for e in ev[ix+1:] if e.get("tipo")=="talisman_modo_elegido"]
    if len(modos)!=1 or modos[0] not in tabla:return None
    modo=modos[0]
    if tuple(x.get("v") for x in m.programa)!=tabla[modo]:return None
    # Retain any already authorized context; augment public targets only
    # from the exact declared public event.
    result={**base,"modo":modo}
    if imp==("onyria","3382") and modo=="cancelar" and len(m.objetivos)==1:
        cap=m.objetivos[0]
        if cap.get("ref")=="h" and type(cap.get("marco")) is int:
            anuncio=next((e for e in ev[ix+1:] if e.get("tipo")=="objetivos_declarados"
                and any(q.get("uid")==cap.get("uid") and q.get("ref")=="h" for q in e.get("objetivos",()) if isinstance(q,dict))),None)
            if anuncio is not None:
                refs=objetivos_publicos_capturados(g,v,m.objetivos,anuncio)
                if refs:
                    result.update(objetivos_publicos=refs,objetivo_tipo="habilidad_en_curso")
    return result


_ONY_MENU27_ROOTS = {('3002', 'ataque:sherlock_holmes_convierte_roba_protege'): {'descripciones': {'en_juego': 'Declara hasta '
                                                                                           'dos cartas en '
                                                                                           'juego que no '
                                                                                           'sean Oro; '
                                                                                           'conviértelas en '
                                                                                           'Aliados Fuerza 3 '
                                                                                           'sin habilidad y '
                                                                                           'gana control. '
                                                                                           'Roba dos y '
                                                                                           'protege tus '
                                                                                           'Aliados hasta tu '
                                                                                           'próximo turno.',
                                                                               'tope_propio_1': 'Convierte 1 '
                                                                                                'carta(s) '
                                                                                                'del tope '
                                                                                                'del '
                                                                                                'Castillo '
                                                                                                'propio en '
                                                                                                'Aliados '
                                                                                                'Fuerza 3 '
                                                                                                'sin '
                                                                                                'habilidad '
                                                                                                'bajo tu '
                                                                                                'control. '
                                                                                                'Roba dos y '
                                                                                                'protege tus '
                                                                                                'Aliados '
                                                                                                'hasta tu '
                                                                                                'próximo '
                                                                                                'turno.',
                                                                               'tope_propio_2': 'Convierte 2 '
                                                                                                'carta(s) '
                                                                                                'del tope '
                                                                                                'del '
                                                                                                'Castillo '
                                                                                                'propio en '
                                                                                                'Aliados '
                                                                                                'Fuerza 3 '
                                                                                                'sin '
                                                                                                'habilidad '
                                                                                                'bajo tu '
                                                                                                'control. '
                                                                                                'Roba dos y '
                                                                                                'protege tus '
                                                                                                'Aliados '
                                                                                                'hasta tu '
                                                                                                'próximo '
                                                                                                'turno.',
                                                                               'tope_rival_1': 'Convierte 1 '
                                                                                               'carta(s) del '
                                                                                               'tope del '
                                                                                               'Castillo '
                                                                                               'rival en '
                                                                                               'Aliados '
                                                                                               'Fuerza 3 sin '
                                                                                               'habilidad '
                                                                                               'bajo tu '
                                                                                               'control. '
                                                                                               'Roba dos y '
                                                                                               'protege tus '
                                                                                               'Aliados '
                                                                                               'hasta tu '
                                                                                               'próximo '
                                                                                               'turno.',
                                                                               'tope_rival_2': 'Convierte 2 '
                                                                                               'carta(s) del '
                                                                                               'tope del '
                                                                                               'Castillo '
                                                                                               'rival en '
                                                                                               'Aliados '
                                                                                               'Fuerza 3 sin '
                                                                                               'habilidad '
                                                                                               'bajo tu '
                                                                                               'control. '
                                                                                               'Roba dos y '
                                                                                               'protege tus '
                                                                                               'Aliados '
                                                                                               'hasta tu '
                                                                                               'próximo '
                                                                                               'turno.'},
                                                             'eventos': ('ataque',),
                                                             'modos': [{'id': 'en_juego',
                                                                        'objetivos_declaracion': [{'clase': 'carta',
                                                                                                   'clave': 'sherlock_mesa',
                                                                                                   'de': 'cualquiera',
                                                                                                   'filtro': 'no_oro',
                                                                                                   'minimo': 0,
                                                                                                   'n': 2,
                                                                                                   'zonas': ['en_juego']}],
                                                                        'pasos': [{'params': {'a': 'aliado',
                                                                                              'carta': {'ref': 'sherlock_mesa'},
                                                                                              'fuerza': 3,
                                                                                              'ganar_control': True,
                                                                                              'sin_habilidad': True},
                                                                                   'v': 'convertir'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_propio_2',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_propio',
                                                                                              'n': 2},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_propio_1',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_propio',
                                                                                              'n': 1},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_rival_2',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_rival',
                                                                                              'n': 2},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_rival_1',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_rival',
                                                                                              'n': 1},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]}]},
 ('3002', 'etb:sherlock_holmes_convierte_roba_protege'): {'descripciones': {'en_juego': 'Declara hasta dos '
                                                                                        'cartas en juego que '
                                                                                        'no sean Oro; '
                                                                                        'conviértelas en '
                                                                                        'Aliados Fuerza 3 '
                                                                                        'sin habilidad y '
                                                                                        'gana control. Roba '
                                                                                        'dos y protege tus '
                                                                                        'Aliados hasta tu '
                                                                                        'próximo turno.',
                                                                            'tope_propio_1': 'Convierte 1 '
                                                                                             'carta(s) del '
                                                                                             'tope del '
                                                                                             'Castillo '
                                                                                             'propio en '
                                                                                             'Aliados Fuerza '
                                                                                             '3 sin '
                                                                                             'habilidad bajo '
                                                                                             'tu control. '
                                                                                             'Roba dos y '
                                                                                             'protege tus '
                                                                                             'Aliados hasta '
                                                                                             'tu próximo '
                                                                                             'turno.',
                                                                            'tope_propio_2': 'Convierte 2 '
                                                                                             'carta(s) del '
                                                                                             'tope del '
                                                                                             'Castillo '
                                                                                             'propio en '
                                                                                             'Aliados Fuerza '
                                                                                             '3 sin '
                                                                                             'habilidad bajo '
                                                                                             'tu control. '
                                                                                             'Roba dos y '
                                                                                             'protege tus '
                                                                                             'Aliados hasta '
                                                                                             'tu próximo '
                                                                                             'turno.',
                                                                            'tope_rival_1': 'Convierte 1 '
                                                                                            'carta(s) del '
                                                                                            'tope del '
                                                                                            'Castillo rival '
                                                                                            'en Aliados '
                                                                                            'Fuerza 3 sin '
                                                                                            'habilidad bajo '
                                                                                            'tu control. '
                                                                                            'Roba dos y '
                                                                                            'protege tus '
                                                                                            'Aliados hasta '
                                                                                            'tu próximo '
                                                                                            'turno.',
                                                                            'tope_rival_2': 'Convierte 2 '
                                                                                            'carta(s) del '
                                                                                            'tope del '
                                                                                            'Castillo rival '
                                                                                            'en Aliados '
                                                                                            'Fuerza 3 sin '
                                                                                            'habilidad bajo '
                                                                                            'tu control. '
                                                                                            'Roba dos y '
                                                                                            'protege tus '
                                                                                            'Aliados hasta '
                                                                                            'tu próximo '
                                                                                            'turno.'},
                                                          'eventos': ('etb',),
                                                          'modos': [{'id': 'en_juego',
                                                                     'objetivos_declaracion': [{'clase': 'carta',
                                                                                                'clave': 'sherlock_mesa',
                                                                                                'de': 'cualquiera',
                                                                                                'filtro': 'no_oro',
                                                                                                'minimo': 0,
                                                                                                'n': 2,
                                                                                                'zonas': ['en_juego']}],
                                                                     'pasos': [{'params': {'a': 'aliado',
                                                                                           'carta': {'ref': 'sherlock_mesa'},
                                                                                           'fuerza': 3,
                                                                                           'ganar_control': True,
                                                                                           'sin_habilidad': True},
                                                                                'v': 'convertir'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_propio_2',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_propio',
                                                                                           'n': 2},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_propio_1',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_propio',
                                                                                           'n': 1},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_rival_2',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_rival',
                                                                                           'n': 2},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_rival_1',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_rival',
                                                                                           'n': 1},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]}]},
 ('3005', 'etb:peter_pan_roba_y_protege'): {'descripciones': {'robar_0': 'Roba 0 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.',
                                                              'robar_1': 'Roba 1 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.',
                                                              'robar_2': 'Roba 2 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.'},
                                            'eventos': ('etb',),
                                            'modos': [{'id': 'robar_0',
                                                       'pasos': [{'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]},
                                                      {'id': 'robar_1',
                                                       'pasos': [{'params': {'n': 1}, 'v': 'robar'},
                                                                 {'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]},
                                                      {'id': 'robar_2',
                                                       'pasos': [{'params': {'n': 2}, 'v': 'robar'},
                                                                 {'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]}]},
 ('3113', 'etb:lanza_sacra_arma_destierro'): {'descripciones': {'jugar_arma': 'Declara un Arma jugable de tu '
                                                                              'Destierro; juégala reduciendo '
                                                                              'un Oro (mínimo uno).',
                                                                'subir_arma': 'Declara un Arma de tu '
                                                                              'Destierro y súbela a tu '
                                                                              'Mano.'},
                                              'eventos': ('etb',),
                                              'modos': [{'id': 'jugar_arma',
                                                         'objetivos_declaracion': [{'clase': 'carta',
                                                                                    'clave': 'lanza_sacra_juega',
                                                                                    'de': 'propio',
                                                                                    'filtro': 'arma',
                                                                                    'jugable': {'reduccion_coste': {'cantidad': 1,
                                                                                                                    'minimo': 1},
                                                                                                'sin_coste': False},
                                                                                    'minimo': 1,
                                                                                    'n': 1,
                                                                                    'zonas': ['destierro']}],
                                                         'pasos': [{'params': {'carta': {'ref': 'lanza_sacra_juega'},
                                                                               'reduccion_coste': {'cantidad': 1,
                                                                                                   'minimo': 1}},
                                                                    'v': 'jugar'}]},
                                                        {'id': 'subir_arma',
                                                         'objetivos_declaracion': [{'clase': 'carta',
                                                                                    'clave': 'lanza_sacra_sube',
                                                                                    'de': 'propio',
                                                                                    'filtro': 'arma',
                                                                                    'minimo': 1,
                                                                                    'n': 1,
                                                                                    'zonas': ['destierro']}],
                                                         'pasos': [{'params': {'carta': {'ref': 'lanza_sacra_sube'}},
                                                                    'v': 'subir'}]}]},
 ('3135', 'oruga_recompensa'): {'descripciones': {'desterrar': 'Bota tres cartas del Castillo oponente y '
                                                               'declara hasta una carta de un Cementerio '
                                                               'para Desterrarla.',
                                                  'robar': 'Bota tres cartas del Castillo oponente y Roba '
                                                           'una carta.'},
                                'eventos': ('jugada', 'control_ganado'),
                                'modos': [{'id': 'desterrar',
                                           'objetivos_declaracion': [{'clase': 'carta',
                                                                      'clave': 'oruga_cem',
                                                                      'de': 'cualquiera',
                                                                      'minimo': 0,
                                                                      'n': 1,
                                                                      'zonas': ['cementerio']}],
                                           'pasos': [{'params': {'a': 'rival', 'n': 3}, 'v': 'botar'},
                                                     {'params': {'carta': {'ref': 'oruga_cem'},
                                                                 'zonas': ['cementerio']},
                                                      'v': 'desterrar'}]},
                                          {'id': 'robar',
                                           'pasos': [{'params': {'a': 'rival', 'n': 3}, 'v': 'botar'},
                                                     {'params': {'n': 1}, 'v': 'robar'}]}]},
 ('3162', 'ataque:sherlock_holmes_convierte_roba_protege'): {'descripciones': {'en_juego': 'Declara hasta '
                                                                                           'dos cartas en '
                                                                                           'juego que no '
                                                                                           'sean Oro; '
                                                                                           'conviértelas en '
                                                                                           'Aliados Fuerza 3 '
                                                                                           'sin habilidad y '
                                                                                           'gana control. '
                                                                                           'Roba dos y '
                                                                                           'protege tus '
                                                                                           'Aliados hasta tu '
                                                                                           'próximo turno.',
                                                                               'tope_propio_1': 'Convierte 1 '
                                                                                                'carta(s) '
                                                                                                'del tope '
                                                                                                'del '
                                                                                                'Castillo '
                                                                                                'propio en '
                                                                                                'Aliados '
                                                                                                'Fuerza 3 '
                                                                                                'sin '
                                                                                                'habilidad '
                                                                                                'bajo tu '
                                                                                                'control. '
                                                                                                'Roba dos y '
                                                                                                'protege tus '
                                                                                                'Aliados '
                                                                                                'hasta tu '
                                                                                                'próximo '
                                                                                                'turno.',
                                                                               'tope_propio_2': 'Convierte 2 '
                                                                                                'carta(s) '
                                                                                                'del tope '
                                                                                                'del '
                                                                                                'Castillo '
                                                                                                'propio en '
                                                                                                'Aliados '
                                                                                                'Fuerza 3 '
                                                                                                'sin '
                                                                                                'habilidad '
                                                                                                'bajo tu '
                                                                                                'control. '
                                                                                                'Roba dos y '
                                                                                                'protege tus '
                                                                                                'Aliados '
                                                                                                'hasta tu '
                                                                                                'próximo '
                                                                                                'turno.',
                                                                               'tope_rival_1': 'Convierte 1 '
                                                                                               'carta(s) del '
                                                                                               'tope del '
                                                                                               'Castillo '
                                                                                               'rival en '
                                                                                               'Aliados '
                                                                                               'Fuerza 3 sin '
                                                                                               'habilidad '
                                                                                               'bajo tu '
                                                                                               'control. '
                                                                                               'Roba dos y '
                                                                                               'protege tus '
                                                                                               'Aliados '
                                                                                               'hasta tu '
                                                                                               'próximo '
                                                                                               'turno.',
                                                                               'tope_rival_2': 'Convierte 2 '
                                                                                               'carta(s) del '
                                                                                               'tope del '
                                                                                               'Castillo '
                                                                                               'rival en '
                                                                                               'Aliados '
                                                                                               'Fuerza 3 sin '
                                                                                               'habilidad '
                                                                                               'bajo tu '
                                                                                               'control. '
                                                                                               'Roba dos y '
                                                                                               'protege tus '
                                                                                               'Aliados '
                                                                                               'hasta tu '
                                                                                               'próximo '
                                                                                               'turno.'},
                                                             'eventos': ('ataque',),
                                                             'modos': [{'id': 'en_juego',
                                                                        'objetivos_declaracion': [{'clase': 'carta',
                                                                                                   'clave': 'sherlock_mesa',
                                                                                                   'de': 'cualquiera',
                                                                                                   'filtro': 'no_oro',
                                                                                                   'minimo': 0,
                                                                                                   'n': 2,
                                                                                                   'zonas': ['en_juego']}],
                                                                        'pasos': [{'params': {'a': 'aliado',
                                                                                              'carta': {'ref': 'sherlock_mesa'},
                                                                                              'fuerza': 3,
                                                                                              'ganar_control': True,
                                                                                              'sin_habilidad': True},
                                                                                   'v': 'convertir'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_propio_2',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_propio',
                                                                                              'n': 2},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_propio_1',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_propio',
                                                                                              'n': 1},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_rival_2',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_rival',
                                                                                              'n': 2},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]},
                                                                       {'id': 'tope_rival_1',
                                                                        'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                             'fuerza': 3,
                                                                                                             'sin_habilidad': True},
                                                                                              'desde': 'tope_castillo_rival',
                                                                                              'n': 1},
                                                                                   'v': 'poner_en_juego'},
                                                                                  {'params': {'n': 2},
                                                                                   'v': 'robar'},
                                                                                  {'params': {'de': 'propio',
                                                                                              'duracion': 'proximo_turno',
                                                                                              'estado': 'no_sale',
                                                                                              'filtro': 'aliado',
                                                                                              'todas': True},
                                                                                   'v': 'conceder_estado'}]}]},
 ('3162', 'etb:sherlock_holmes_convierte_roba_protege'): {'descripciones': {'en_juego': 'Declara hasta dos '
                                                                                        'cartas en juego que '
                                                                                        'no sean Oro; '
                                                                                        'conviértelas en '
                                                                                        'Aliados Fuerza 3 '
                                                                                        'sin habilidad y '
                                                                                        'gana control. Roba '
                                                                                        'dos y protege tus '
                                                                                        'Aliados hasta tu '
                                                                                        'próximo turno.',
                                                                            'tope_propio_1': 'Convierte 1 '
                                                                                             'carta(s) del '
                                                                                             'tope del '
                                                                                             'Castillo '
                                                                                             'propio en '
                                                                                             'Aliados Fuerza '
                                                                                             '3 sin '
                                                                                             'habilidad bajo '
                                                                                             'tu control. '
                                                                                             'Roba dos y '
                                                                                             'protege tus '
                                                                                             'Aliados hasta '
                                                                                             'tu próximo '
                                                                                             'turno.',
                                                                            'tope_propio_2': 'Convierte 2 '
                                                                                             'carta(s) del '
                                                                                             'tope del '
                                                                                             'Castillo '
                                                                                             'propio en '
                                                                                             'Aliados Fuerza '
                                                                                             '3 sin '
                                                                                             'habilidad bajo '
                                                                                             'tu control. '
                                                                                             'Roba dos y '
                                                                                             'protege tus '
                                                                                             'Aliados hasta '
                                                                                             'tu próximo '
                                                                                             'turno.',
                                                                            'tope_rival_1': 'Convierte 1 '
                                                                                            'carta(s) del '
                                                                                            'tope del '
                                                                                            'Castillo rival '
                                                                                            'en Aliados '
                                                                                            'Fuerza 3 sin '
                                                                                            'habilidad bajo '
                                                                                            'tu control. '
                                                                                            'Roba dos y '
                                                                                            'protege tus '
                                                                                            'Aliados hasta '
                                                                                            'tu próximo '
                                                                                            'turno.',
                                                                            'tope_rival_2': 'Convierte 2 '
                                                                                            'carta(s) del '
                                                                                            'tope del '
                                                                                            'Castillo rival '
                                                                                            'en Aliados '
                                                                                            'Fuerza 3 sin '
                                                                                            'habilidad bajo '
                                                                                            'tu control. '
                                                                                            'Roba dos y '
                                                                                            'protege tus '
                                                                                            'Aliados hasta '
                                                                                            'tu próximo '
                                                                                            'turno.'},
                                                          'eventos': ('etb',),
                                                          'modos': [{'id': 'en_juego',
                                                                     'objetivos_declaracion': [{'clase': 'carta',
                                                                                                'clave': 'sherlock_mesa',
                                                                                                'de': 'cualquiera',
                                                                                                'filtro': 'no_oro',
                                                                                                'minimo': 0,
                                                                                                'n': 2,
                                                                                                'zonas': ['en_juego']}],
                                                                     'pasos': [{'params': {'a': 'aliado',
                                                                                           'carta': {'ref': 'sherlock_mesa'},
                                                                                           'fuerza': 3,
                                                                                           'ganar_control': True,
                                                                                           'sin_habilidad': True},
                                                                                'v': 'convertir'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_propio_2',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_propio',
                                                                                           'n': 2},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_propio_1',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_propio',
                                                                                           'n': 1},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_rival_2',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_rival',
                                                                                           'n': 2},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]},
                                                                    {'id': 'tope_rival_1',
                                                                     'pasos': [{'params': {'conversion': {'a': 'aliado',
                                                                                                          'fuerza': 3,
                                                                                                          'sin_habilidad': True},
                                                                                           'desde': 'tope_castillo_rival',
                                                                                           'n': 1},
                                                                                'v': 'poner_en_juego'},
                                                                               {'params': {'n': 2},
                                                                                'v': 'robar'},
                                                                               {'params': {'de': 'propio',
                                                                                           'duracion': 'proximo_turno',
                                                                                           'estado': 'no_sale',
                                                                                           'filtro': 'aliado',
                                                                                           'todas': True},
                                                                                'v': 'conceder_estado'}]}]},
 ('3165', 'etb:peter_pan_roba_y_protege'): {'descripciones': {'robar_0': 'Roba 0 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.',
                                                              'robar_1': 'Roba 1 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.',
                                                              'robar_2': 'Roba 2 carta(s) y aplica la '
                                                                         'protección del jugador hasta tu '
                                                                         'próximo turno.'},
                                            'eventos': ('etb',),
                                            'modos': [{'id': 'robar_0',
                                                       'pasos': [{'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]},
                                                      {'id': 'robar_1',
                                                       'pasos': [{'params': {'n': 1}, 'v': 'robar'},
                                                                 {'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]},
                                                      {'id': 'robar_2',
                                                       'pasos': [{'params': {'n': 2}, 'v': 'robar'},
                                                                 {'params': {'duracion': 'proximo_turno'},
                                                                  'v': 'proteger_jugador'}]}]},
 ('3212', 'etb:lanza_sacra_arma_destierro'): {'descripciones': {'jugar_arma': 'Declara un Arma jugable de tu '
                                                                              'Destierro; juégala reduciendo '
                                                                              'un Oro (mínimo uno).',
                                                                'subir_arma': 'Declara un Arma de tu '
                                                                              'Destierro y súbela a tu '
                                                                              'Mano.'},
                                              'eventos': ('etb',),
                                              'modos': [{'id': 'jugar_arma',
                                                         'objetivos_declaracion': [{'clase': 'carta',
                                                                                    'clave': 'lanza_sacra_juega',
                                                                                    'de': 'propio',
                                                                                    'filtro': 'arma',
                                                                                    'jugable': {'reduccion_coste': {'cantidad': 1,
                                                                                                                    'minimo': 1},
                                                                                                'sin_coste': False},
                                                                                    'minimo': 1,
                                                                                    'n': 1,
                                                                                    'zonas': ['destierro']}],
                                                         'pasos': [{'params': {'carta': {'ref': 'lanza_sacra_juega'},
                                                                               'reduccion_coste': {'cantidad': 1,
                                                                                                   'minimo': 1}},
                                                                    'v': 'jugar'}]},
                                                        {'id': 'subir_arma',
                                                         'objetivos_declaracion': [{'clase': 'carta',
                                                                                    'clave': 'lanza_sacra_sube',
                                                                                    'de': 'propio',
                                                                                    'filtro': 'arma',
                                                                                    'minimo': 1,
                                                                                    'n': 1,
                                                                                    'zonas': ['destierro']}],
                                                         'pasos': [{'params': {'carta': {'ref': 'lanza_sacra_sube'}},
                                                                    'v': 'subir'}]}]},
 ('3234', 'oruga_recompensa'): {'descripciones': {'desterrar': 'Bota tres cartas del Castillo oponente y '
                                                               'declara hasta una carta de un Cementerio '
                                                               'para Desterrarla.',
                                                  'robar': 'Bota tres cartas del Castillo oponente y Roba '
                                                           'una carta.'},
                                'eventos': ('jugada', 'control_ganado'),
                                'modos': [{'id': 'desterrar',
                                           'objetivos_declaracion': [{'clase': 'carta',
                                                                      'clave': 'oruga_cem',
                                                                      'de': 'cualquiera',
                                                                      'minimo': 0,
                                                                      'n': 1,
                                                                      'zonas': ['cementerio']}],
                                           'pasos': [{'params': {'a': 'rival', 'n': 3}, 'v': 'botar'},
                                                     {'params': {'carta': {'ref': 'oruga_cem'},
                                                                 'zonas': ['cementerio']},
                                                      'v': 'desterrar'}]},
                                          {'id': 'robar',
                                           'pasos': [{'params': {'a': 'rival', 'n': 3}, 'v': 'botar'},
                                                     {'params': {'n': 1}, 'v': 'robar'}]}]}}


_ONY_MENU27_ROOTS.update({
    ("3178","dano_combate:ballesta_abismal_modal"): {
        "eventos":["dano_combate"],
        "modos":[{"id":"buscar_castillo","pasos":[{"v":"buscar","params":{"n":3,"destino":"destierro","origenes":["castillo_propio","castillo_rival"]}}]},
                 {"id":"desterrar_coste_3","objetivos_declaracion":[{"clave":"orb_ballesta_mesa","clase":"carta","zonas":["en_juego"],"de":"cualquiera","filtro":"coste_3_o_menos","n":1,"minimo":1}],
                  "pasos":[{"v":"desterrar","params":{"carta":{"ref":"orb_ballesta_mesa"}}}]}],
        "descripciones":{"buscar_castillo":"Busca tres cartas de un Castillo para Desterrarlas al resolver.",
                         "desterrar_coste_3":"Declara una carta en juego de coste 3 o menos para Desterrarla."}},
    ("3179","dano_combate:baston_noche_modal"): {
        "eventos":["dano_combate"],
        "modos":[{"id":"poner_aliado","objetivos_declaracion":[{"clave":"orb_baston_cem","clase":"carta","zonas":["cementerio"],"de":"propio","filtro":"aliado_coste_2_o_menos","n":1,"minimo":1}],
                  "pasos":[{"v":"poner_en_juego","params":{"carta":{"ref":"orb_baston_cem"},"desde":"cementerio"}}]},
                 {"id":"robar_dos","pasos":[{"v":"robar","params":{"n":2}}]}],
        "descripciones":{"poner_aliado":"Declara un Aliado de coste 2 o menos de tu Cementerio para ponerlo en juego.",
                         "robar_dos":"Roba dos cartas al resolver."}},
})
_ONY_MENU27_ROOTS.update({('3006', 'etb:dhampir_muestra_aliado_destierra_o_roba'): {'eventos': ('etb',), 'modos': [{'id': 'desterrar', 'coste': {'accion': 'mostrar', 'filtro': 'aliado', 'n': 1, 'tipo': 'accion', 'zona': 'mano'}, 'objetivos_declaracion': [{'clave': 'dhampir_mesa', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'coste_3_o_menos', 'n': 1, 'minimo': 0}], 'pasos': [{'v': 'desterrar', 'params': {'carta': {'ref': 'dhampir_mesa'}}}]}, {'id': 'robar', 'coste': {'accion': 'mostrar', 'filtro': 'aliado', 'n': 1, 'tipo': 'accion', 'zona': 'mano'}, 'pasos': [{'v': 'robar', 'params': {'n': 2}}]}], 'descripciones': {'desterrar': 'Declara hasta una carta en juego de coste 3 o menos y Muestra un Aliado propio como coste.', 'robar': 'Muestra un Aliado propio como coste; Roba dos cartas al resolver.'}}, ('3166', 'etb:dhampir_muestra_aliado_destierra_o_roba'): {'eventos': ('etb',), 'modos': [{'id': 'desterrar', 'coste': {'accion': 'mostrar', 'filtro': 'aliado', 'n': 1, 'tipo': 'accion', 'zona': 'mano'}, 'objetivos_declaracion': [{'clave': 'dhampir_mesa', 'clase': 'carta', 'zonas': ['en_juego'], 'de': 'cualquiera', 'filtro': 'coste_3_o_menos', 'n': 1, 'minimo': 0}], 'pasos': [{'v': 'desterrar', 'params': {'carta': {'ref': 'dhampir_mesa'}}}]}, {'id': 'robar', 'coste': {'accion': 'mostrar', 'filtro': 'aliado', 'n': 1, 'tipo': 'accion', 'zona': 'mano'}, 'pasos': [{'v': 'robar', 'params': {'n': 2}}]}], 'descripciones': {'desterrar': 'Declara hasta una carta en juego de coste 3 o menos y Muestra un Aliado propio como coste.', 'robar': 'Muestra un Aliado propio como coste; Roba dos cartas al resolver.'}}})


def _ony_menu27_raiz(g,c,clave):
    if c is None or c.def_id<0 or not c.zona.en_juego:return None
    imp=impresion(g,c)
    row=_ONY_MENU27_ROOTS.get((imp[1],clave)) if imp[0]=="onyria" else None
    if row is None:return None
    roots=[r for r in (g.habilidades.get(c.def_id,{}) or {}).get("programa",()) if r.get("clave")==clave]
    if (len(roots)!=len(row["eventos"]) or set(x.get("evento") for x in roots)!=set(row["eventos"])
            or not all(x.get("modos_declaracion")==row["modos"] for x in roots)):return None
    return row,roots


def _modo_ony_menu27_A(g,j,p,d,a):
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or p.parametro!="modo" or g.quien_decide()!=j
            or not g.elecciones or g.elecciones[0] is not p
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    if paso.get("op")!="declarar_objetivos_habilidad":return None
    clave=q.get("clave");uid=q.get("fuente_uid")
    c=g._buscar_instancia(uid) if type(uid) is int else None
    z=_ony_menu27_raiz(g,c,clave)
    if (z is None or c.uid not in d.vista.por_uid or c.jugador_de_juego!=j
            or p.clave!=f"habilidad_modo:{j}:{clave}"):return None
    row,roots=z
    if not any(q.get("modos")==g._modos_de_disparada(r) for r in roots):return None
    descriptions=row["descripciones"]
    if not set(p.opciones)<=set(descriptions):return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":descriptions[a.eleccion]}


def _ony_menu27_contexto_D(g,j,p,v,m,ctx):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e or m.cancelada
            or p is None or p.marco!=m.id or p.jugador!=j or p.tipo.value!="respuesta"
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p):
        return None
    c=g._buscar_instancia(m.fuente);z=_ony_menu27_raiz(g,c,m.clave)
    if (z is None or c.uid not in v.por_uid or c.jugador_de_juego!=m.controlador
            or (m.identidad is not None and c.identidad_copia!=m.identidad)):
        return None
    imp=impresion(g,c)
    if not ctx and imp in {("onyria","3135"),("onyria","3234")} and m.clave=="oruga_recompensa":
        # Generic public header has no mapping for these two trigger events.
        # Keep exact live, visible source and the publicly announced trigger.
        if m.identidad is None or m.identidad!=c.identidad_copia:return None
        nombre=g.db.get(c.def_id).nombre
        eventos=list(g.eventos_publicos())
        ix=next((i for i in range(len(eventos)-1,-1,-1) if
                 (e:=eventos[i]).get("carta")==c.uid and e.get("jugador")==m.controlador
                 and e.get("turno")==g.state.turno and not e.get("suprimida")
                 and e.get("nombre")==nombre
                 and e.get("tipo") in {"jugada_dispara","control_ganado_dispara"}),None)
        if ix is None:return None
        ev=eventos[ix]
        if ev.get("tipo")=="jugada_dispara":
            # Game._contexto_disparadores_jugada provides this historical
            # header without habilidad/es. Match exact trigger root and
            # the preceding public play for this source, not hidden cards.
            own=[r for r in z[1] if r.get("evento")=="jugada"]
            if (len(own)!=1 or own[0].get("cuando")!={"jugador":"propio","tipos":["talisman"]}
                    or ev.get("tipo_jugada")!="talisman" or type(ev.get("jugada")) is not int
                    or not any(e.get("tipo")=="jugada_declarada" and e.get("carta")==ev["jugada"]
                        and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno
                        and e.get("tipo_carta")==CardType.TALISMAN.value for e in eventos[:ix])):return None
        elif not (ev.get("habilidad")==m.clave or m.clave in ev.get("habilidades",())):return None
        ctx={"tipo":"habilidad_publica","asiento":m.controlador,"nombre":nombre,
             "edicion":imp[0],"numero":imp[1],"motivo_publico":ev["tipo"].removesuffix("_dispara")}
    if (not ctx or ctx.get("tipo")!="habilidad_publica" or ctx.get("asiento")!=m.controlador
            or ctx.get("edicion")!=imp[0] or str(ctx.get("numero"))!=imp[1]):return None
    row,roots=z
    # Get the declared mode from live frame's mode token AND verify the
    # exact unfolded branch. Never infer from a peek at hidden deck cards.
    planes=[x for x in g._pasos_planos_habilidad(list(m.programa)) if x.get("op")=="modo_declarado"]
    if len(planes)!=1:return None
    mp=planes[0].get("params") or {};elegido=g._modos_decl.get(mp.get("d_decl"))
    matches=[x for x in row["modos"] if x["id"]==elegido]
    if len(matches)!=1:return None
    decl=matches[0];actual=g._pasos_previstos(m)
    if imp in {("onyria","3006"),("onyria","3166")} and m.clave=="etb:dhampir_muestra_aliado_destierra_o_roba":
        # For this exact costed mode, Marco.programa retains B even though
        # D has opened after payment. Verify its exact native signature.
        token=mp.get("d_decl")
        if type(token) is not int:return None
        coste={"accion":"mostrar","filtro":"aliado","n":1,"tipo":"accion","zona":"mano"}
        b={"op":"pagar_coste_disparador","params":{"d_decl":token,
                  "coste_por_modo":{"desterrar":coste,"robar":coste},
                  "fuente_uid":c.uid,"clave_disparador":m.clave}}
        if not actual or actual[0]!=b:return None
        # Public header and matching already-performed B receipt. No reads
        # of hand contents, no identity of the shown card is returned.
        ev=list(g.eventos_publicos())
        ix=next((i for i in range(len(ev)-1,-1,-1) if
                 (e:=ev[i]).get("tipo")=="etb_dispara" and e.get("carta")==c.uid
                 and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno
                 and not e.get("suprimida") and (e.get("habilidad")==m.clave or m.clave in e.get("habilidades",()))),None)
        if ix is None:return None
        muestra=next((e for e in reversed(ev[ix+1:]) if e.get("tipo")=="mostrar_carta"
                    and e.get("motivo")=="coste_mostrar" and e.get("jugador")==m.controlador
                    and e.get("turno")==g.state.turno and e.get("publica") is True
                    and e.get("zona_origen")==Z.MANO.value and e.get("destinatarios")==[0,1]),None)
        if muestra is None:return None
        if not any(e.get("tipo")=="coste_accion" and e.get("accion")=="mostrar"
                   and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno
                   and e.get("n")==1 and e.get("cartas")==[muestra.get("uid")] for e in ev[ix+1:]):return None
        actual=actual[1:]   # compare only the E body, never mutate Marco.
    previsto=g._pasos_planos_habilidad(decl["pasos"])
    ranuras=decl.get("objetivos_declaracion",[])
    caps=list(m.objetivos)
    if actual!=previsto:
        # No permissive strip of _decl/_ranura. Rebuild exactly the native
        # binding, using the same fully matched DSL root and live frame token.
        # Only known print families with previously red public refs.
        if (imp[1],m.clave) not in {
            ("3002","etb:sherlock_holmes_convierte_roba_protege"),
            ("3002","ataque:sherlock_holmes_convierte_roba_protege"),
            ("3162","etb:sherlock_holmes_convierte_roba_protege"),
            ("3162","ataque:sherlock_holmes_convierte_roba_protege"),
            ("3113","etb:lanza_sacra_arma_destierro"),
            ("3212","etb:lanza_sacra_arma_destierro"),
            ("3135","oruga_recompensa"),("3234","oruga_recompensa"),
            ("3178","dano_combate:ballesta_abismal_modal"),
            ("3179","dano_combate:baston_noche_modal"),
            ("3006","etb:dhampir_muestra_aliado_destierra_o_roba"),
            ("3166","etb:dhampir_muestra_aliado_destierra_o_roba")} or not ranuras:return None
        from myl.engine.efectos import enriquecer_refs_objetivo
        from myl.engine import GameError
        token=mp.get("d_decl")
        if type(token) is not int:return None
        try:
            normal=[next((r for r in g._modos_de_disparada(root) if r["id"]==elegido),None)
                    for root in roots]
        except GameError:return None
        if not normal or normal[0] is None or any(x!=normal[0] for x in normal):return None
        norm=normal[0]
        if norm["programa"]!=decl["pasos"]:return None
        bound=enriquecer_refs_objetivo(norm["programa"],{r["clave"]:r for r in norm["ranuras"]},
                                      c.uid,token=token)
        if actual!=g._pasos_planos_habilidad(bound):return None
        # Exact captured list for the selected declaration (including zero).
        por_ref=g._objetivos_decl.get(token) or {}
        if any([q for q in caps if q.get("ref")==r["clave"]]!=list(por_ref.get(r["clave"],()))
               for r in norm["ranuras"]):return None
    if not ranuras:
        if caps:return None
        return {**ctx,"modo":elegido,"objetivos_publicos":[]}
    if len(ranuras)!=1:return None
    rr=ranuras[0]
    if any(q.get("ref")!=rr["clave"] for q in caps):return None
    anuncio=next((e for e in reversed(list(g.eventos_publicos())) if e.get("tipo")=="objetivos_declarados"
              and e.get("carta")==c.uid and e.get("clave")==m.clave
              and e.get("jugador")==m.controlador and e.get("turno")==g.state.turno),None)
    if caps and anuncio is None:return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,anuncio) if anuncio is not None else []
    return {**ctx,"modo":elegido,"objetivos_publicos":refs,"objetivos_publicos_vencidos":len(caps)-len(refs)}


_ONY_MENUHIST_RESTO_A={'3313': {'desc': {'destruir_dos': 'Destruye hasta dos cartas de coste 1 o menos y Roba dos cartas.',
                   'subir_rival': 'Sube una carta oponente de coste 2 o menos a la Mano y Roba dos cartas.'},
          'modos': [{'id': 'subir_rival',
                     'objetivos_declaracion': [{'clase': 'carta',
                                                'clave': 'carta',
                                                'de': 'rival',
                                                'filtro': 'coste_2_o_menos',
                                                'minimo': 1,
                                                'n': 1,
                                                'zonas': ['en_juego']}],
                     'programa': [{'params': {'carta': {'ref': 'carta'}}, 'v': 'subir'},
                                  {'params': {'n': 2}, 'v': 'robar'}]},
                    {'id': 'destruir_dos',
                     'objetivos_declaracion': [{'clase': 'carta',
                                                'clave': 'cartas',
                                                'de': 'cualquiera',
                                                'filtro': 'coste_1_o_menos',
                                                'minimo': 0,
                                                'n': 2,
                                                'zonas': ['en_juego']}],
                     'programa': [{'params': {'carta': {'ref': 'cartas'}}, 'v': 'destruir'},
                                  {'params': {'n': 2}, 'v': 'robar'}]}]},
 '3357': {'desc': {'propio': 'Si pagaste Oros, Roba dos; convierte dos cartas del tope del Castillo propio en Aliados '
                             'Fuerza 2 sin habilidad bajo tu control, protegidos hasta tu próximo turno.',
                   'rival': 'Si pagaste Oros, Roba dos; convierte dos cartas del tope del Castillo rival en Aliados '
                            'Fuerza 2 sin habilidad bajo tu control, protegidos hasta tu próximo turno.'},
          'modos': [{'id': 'propio',
                     'programa': [{'condicion': {'n': 1, 'tipo': 'pago_coste_min'},
                                   'entonces': [{'params': {'n': 2}, 'v': 'robar'}],
                                   'op': 'si'},
                                  {'accion': 'abrir', 'clave': 'leon', 'op': 'registro_pasos'},
                                  {'params': {'conversion': {'a': 'aliado', 'fuerza': 2, 'sin_habilidad': True},
                                              'desde': 'tope_castillo_propio',
                                              'n': 2},
                                   'v': 'poner_en_juego'},
                                  {'accion': 'cerrar', 'clave': 'leon', 'op': 'registro_pasos'},
                                  {'de': {'clave': 'leon'},
                                   'entonces': [{'params': {'carta': '@carta',
                                                            'duracion': 'proximo_turno',
                                                            'estado': 'no_sale'},
                                                 'v': 'conceder_estado'},
                                                {'params': {'carta': '@carta',
                                                            'duracion': 'proximo_turno',
                                                            'estado': 'no_cambia_control'},
                                                 'v': 'conceder_estado'}],
                                   'op': 'por_cada_elegida',
                                   'todas': True}]},
                    {'id': 'rival',
                     'programa': [{'condicion': {'n': 1, 'tipo': 'pago_coste_min'},
                                   'entonces': [{'params': {'n': 2}, 'v': 'robar'}],
                                   'op': 'si'},
                                  {'accion': 'abrir', 'clave': 'leon', 'op': 'registro_pasos'},
                                  {'params': {'conversion': {'a': 'aliado', 'fuerza': 2, 'sin_habilidad': True},
                                              'desde': 'tope_castillo_rival',
                                              'n': 2},
                                   'v': 'poner_en_juego'},
                                  {'accion': 'cerrar', 'clave': 'leon', 'op': 'registro_pasos'},
                                  {'de': {'clave': 'leon'},
                                   'entonces': [{'params': {'carta': '@carta',
                                                            'duracion': 'proximo_turno',
                                                            'estado': 'no_sale'},
                                                 'v': 'conceder_estado'},
                                                {'params': {'carta': '@carta',
                                                            'duracion': 'proximo_turno',
                                                            'estado': 'no_cambia_control'},
                                                 'v': 'conceder_estado'}],
                                   'op': 'por_cada_elegida',
                                   'todas': True}]}]}}

def _modo_ony_menuhist_resto_A(g,j,p,d,a):
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    uid=q.get("uid");c=g._buscar_instancia(uid) if type(uid) is int else None
    if (paso.get("op")!="jugar_talisman_modo_reanudar" or q.get("jugador")!=j
            or c is None or c.def_id<0 or c.owner!=j or c.uid not in d.vista.por_uid
            or p.clave!=f"talisman_modo:{j}:{uid}"):return None
    imp=impresion(g,c)
    table=_ONY_MENUHIST_RESTO_A.get(imp[1]) if imp[0]=="onyria" else None
    if table is None:return None
    # Cruzar has a printed CEM-independent permission from Destierro;
    # both origins are public to the acting owner by this existing pending A.
    if c.zona not in ((Z.MANO,Z.DESTIERRO) if imp[1]=="3313" else (Z.MANO,)):return None
    root=(g.habilidades.get(c.def_id,{}) or {}).get("resolucion_talisman",{})
    if root.get("modos_declaracion")!=table["modos"] or not set(p.opciones)<=set(table["desc"]):return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,"descripcion":table["desc"][a.eleccion]}


def _modo_ony_nominal_A(g,j,p,d,a):
    """Public exact mode from a printed ability/jugada; no private identities."""
    if (p is None or p.privada or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="opcion" or g.quien_decide()!=j
            or not g.elecciones or g.elecciones[0] is not p
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params") or {}
    if p.parametro=="modo" and paso.get("op")=="declarar_objetivos_habilidad":
        c=g._buscar_instancia(q.get("fuente_uid"))
        if (c is None or c.def_id<0 or c.uid not in d.vista.por_uid
                or not c.zona.en_juego or c.jugador_de_juego!=j
                or p.clave!=f"habilidad_modo:{j}:{q.get('clave')}"):
            return None
        imp=impresion(g,c);clave=q.get("clave")
        table={
            (("onyria","3031"),"ataque:garfio_genera_oro_o_roba"):(
                {"oro":"Genera un Oro al resolver.","robar":"Roba una carta al resolver."},
                {"oro":[{"v":"generar_oro","params":{"n":1}}],"robar":[{"v":"robar","params":{"n":1}}]}),
            (("onyria","3054"),"etb:cheshire_juega_talisman"):(
                {"mano":"Juega un Talismán elegible de tu Mano sin pagar su coste y Destiérralo.",
                 "cementerio":"Declara un Talismán elegible de tu Cementerio; juégalo sin pagar su coste y Destiérralo."},
                {"mano":[{"v":"jugar","params":{"origen":"mano","filtro":"talisman_coste_2_o_menos","sin_coste":True,"opcional":True,"destino_final":"destierro"}}],
                 "cementerio":[{"v":"jugar","params":{"carta":{"ref":"talisman"},"sin_coste":True,"destino_final":"destierro"}}]}),
        }
        roderick=(
            {"cambiar_portador":"Declara un Arma que controlas para cambiar de portador.",
             "subir_cementerio":"Declara un Aliado o Arma de tu Cementerio para subirlo a tu Mano."},
            {"cambiar_portador":[{"v":"cambiar_portador","params":{"carta":{"ref":"arma"}}}],
             "subir_cementerio":[{"v":"subir","params":{"carta":{"ref":"carta_cementerio"}}}]})
        for num in ("3126","3225"):
            table[(("onyria",num),"etb:roderick_usher_arma_o_subir")]=roderick
        item=table.get((imp,clave))
        if item is None:return None
        descriptions,programas=item
        roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("programa",())
               if x.get("clave")==clave]
        if len(roots)!=1:return None
        ms=roots[0].get("modos_declaracion") or []
        if ({m.get("id") for m in ms}!=set(descriptions)
                or any(m.get("pasos")!=programas[m["id"]] for m in ms)):
            return None
        # Same validated declaration that created the public pending selector.
        if q.get("modos")!=g._modos_de_disparada(roots[0]):
            return None
    elif p.parametro=="_modo_talisman" and paso.get("op")=="jugar_talisman_modo_reanudar":
        c=g._buscar_instancia(q.get("uid"))
        if (c is None or c.def_id<0 or c.uid not in d.vista.por_uid
                or c.zona is not Z.MANO or c.owner!=j or q.get("jugador")!=j
                or p.clave!=f"talisman_modo:{j}:{c.uid}"):
            return None
        imp=impresion(g,c)
        ms=(g.habilidades.get(c.def_id,{}) or {}).get("resolucion_talisman",{}).get("modos_declaracion") or []
        if imp==("onyria","3327"):
            names={"aliado":"Aliado","totem":"Tótem","arma":"Arma","talisman":"Talismán"}
            descriptions={k:"Declara "+v+": perder habilidad y Barajar según el efecto." for k,v in names.items()}
            if {m.get("id") for m in ms}!=set(names):return None
            for md in ms:
                k=md["id"]
                if md.get("programa")!=[
                    {"v":"perder_habilidad","params":{"todas":True,"de":"cualquiera","filtro":k,"duracion":"fin_de_turno"}},
                    {"v":"barajar_todas","params":{"filtro":k,"de":"ambos"}}]:return None
        elif imp==("onyria","3318"):
            names={"aliado":"Aliado","arma":"Arma","totem":"Tótem","talisman":"Talismán","oro":"Oro"}
            descriptions={k:"Declara el tipo "+v+"; ambas manos se muestran al resolver." for k,v in names.items()}
            if {m.get("id") for m in ms}!=set(names):return None
            for m in ms:
                prog=m.get("programa") or []
                if (len(prog)!=3 or [x.get("v") for x in prog[:2]]!=["mostrar","mostrar"]
                        or prog[2].get("condicion")!={"tipo":"mano_tipo_compara","de":"rival","tipo_carta":m["id"],"cmp":">"}):
                    return None
        elif imp==("onyria","3332"):
            descriptions={"mano":"Juega un Aliado de coste 2 o menos de tu Mano sin pagar su coste.",
                          "cementerio":"Declara un Aliado de coste 2 o menos de tu Cementerio; juégalo sin pagar su coste."}
            expected={"mano":[{"v":"jugar","params":{"origen":"mano","filtro":"aliado_coste_2_o_menos","sin_coste":True}}],
                      "cementerio":[{"v":"jugar","params":{"carta":{"ref":"aliado"},"sin_coste":True}}]}
            if ({m.get("id") for m in ms}!=set(expected)
                    or any(m.get("programa")!=expected[m["id"]] for m in ms)):return None
        elif imp==("onyria","3354"):
            descriptions={"barajar":"Declara una carta de coste 2 o menos para Barajarla.",
                          "prevenir_salida":"Prevén la salida del juego de una carta.",
                          "prevenir_y_barajar":"Prevén la salida del juego de una carta y declara una de coste 2 o menos para Barajarla."}
            prev={"v":"prevenir","params":{"carta":{"ref":"objeto"}}}
            bar={"v":"barajar","params":{"carta":{"ref":"carta"}}}
            expected={"barajar":[bar],"prevenir_salida":[prev],"prevenir_y_barajar":[prev,bar]}
            if ({m.get("id") for m in ms}!=set(expected)
                    or any(m.get("programa")!=expected[m["id"]] for m in ms)):return None
        else:return None
    else:return None
    # Only the actual offered subset; never invent alternatives or enumerate
    # the private hand/Deck candidate cards when describing a public mode.
    if not set(p.opciones)<=set(descriptions):return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":descriptions[a.eleccion]}


def _modo_flechero_3347(g,j,p,d,a):
    descripciones={
        "sin_efecto":"El siguiente Talismán oponente de este turno se resuelve sin efecto.",
        "nombrar":"Nombra una carta con el selector público capturado; el rival no puede jugarla en su próximo turno y generas un Oro por el turno."}
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="_modo_talisman"
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not p.opciones or not set(p.opciones)<=descripciones.keys()):
        return None
    paso=p.paso_pendiente or {};pp=paso.get("params") or {}
    c=g._buscar_instancia(pp.get("uid"))
    ret=pp.get("reentrada") or {};cap=ret.get("_flechero_mano_a")
    if (c is None or impresion(g,c)!=("onyria","3347") or c.uid not in d.vista.por_uid
            or p.clave!=f"talisman_modo:{j}:{c.uid}"
            or paso.get("op")!="jugar_talisman_modo_reanudar" or pp.get("jugador")!=j
            or not isinstance(cap,(list,tuple)) or len(cap)!=5
            or tuple(cap[:4])!=(c.uid,c.identidad_copia,j,g.state.turno)):
        return None
    data=g.habilidades.get(c.def_id,{}).get("resolucion_talisman",{})
    modos=data.get("modos_declaracion") or []
    if {m.get("id") for m in modos}!=set(descripciones):
        return None
    if any(x.get("v")=="mostrar" for m in modos for x in m.get("programa",[])):
        return None  # Evitar un descriptor que afirme condición A sin parche.
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,
            "descripcion":"La condición Mostrar ya se cumplió en la declaración; elige el efecto."})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":descripciones[a.eleccion]}


def _nombrar_flechero_3347(g,j,p,d,acciones):
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.tipo.value!="opcion" or p.parametro!="nombre"
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso or d.menu or not acciones):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or not isinstance(getattr(m,"flechero_nombres_a",None),tuple)):
        return False
    c=g._buscar_instancia(m.uid)
    if (c is None or impresion(g,c)!=("onyria","3347") or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad_copia or p.clave!=f"nombrar:{c.uid}"):
        return False
    pp=p.paso_pendiente or {};q=pp.get("params") or {}
    if (pp.get("v")!="nombrar" or q.get("fuente_uid")!=c.uid
            or q.get("efecto")!="elegido" or q.get("de_mano")!="rival"
            or q.get("duracion")!="flechero_proximo_turno_rival"
            or q.get("prohibe_jugar") is not True or q.get("prohibe_jugar_persistente") is not True
            or q.get("excluir_tipo") is not None or q.get("coste_max") is not None
            or q.get("excluir_fuente") or q.get("prohibe_activar")
            or q.get("prohibe_jugar_ambos") or q.get("silencio_persistente")
            or q.get("coste_extra")!=0):
        return False
    esperados=[{"v":"nombrar","params":{"efecto":"elegido","de_mano":"rival",
        "prohibe_jugar":True,"duracion":"flechero_proximo_turno_rival","prohibe_jugar_persistente":True}},
        {"v":"generar_oro","params":{"n":1}}]
    if g._pasos_previstos(m)!=esperados:return False
    nombres=set(m.flechero_nombres_a) & {x.nombre for x in g.db.all()}
    if (not nombres or set(p.opciones)!=nombres or len(acciones)!=len(nombres)
            or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)
            or {a.eleccion for a in acciones}!=nombres):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_mostrada","fuente":d.vista.por_uid[c.uid],
        "impresion_fuente":"3347","cantidad_opciones":len(nombres),
        "descripcion":"Selecciona un nombre públicamente capturado al declarar Flechero; el rival no puede jugarlo en su próximo turno.",
        "privacidad":"No se vuelve a consultar ni mostrar la Mano rival durante la resolución."}
    for a in sorted(acciones,key=lambda a:a.eleccion.casefold()):
        d.menu.append(d.emitir(a,{"tipo":"elegir_opcion","nombre":a.eleccion,"modo":"nombrar_carta_publica_flechero"}))
    d.alcance="laboratorio_estricto_flechero_3347"
    return True


def _nombrar_lady_mina_c48(g,j,p,d,acciones):
    """Nombrar no hace objetivo y el dominio es el catalogo no-Oro."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="opcion" or p.parametro!="nombre" or p.privada
            or p.jugador!=j or p.jugador_programa!=j or d.menu or not acciones
            or not g.elecciones or g.elecciones[0] is not p or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j
            or m.clave!="ataque_declarado:mina_harker_nombra"):
        return False
    c=g._buscar_instancia(m.fuente)
    imp=impresion(g,c) if c is not None else None
    if (imp not in (("dracula","1007"),("dracula","1026")) or not c.zona.en_juego
            or c.uid not in d.vista.por_uid or c.identidad_copia!=m.identidad
            or p.clave!=f"nombrar:{c.uid}"):
        return False
    pp=p.paso_pendiente or {}
    pars=pp.get("params") or {}
    if (pp.get("v")!="nombrar" or pars.get("fuente_uid")!=c.uid
            or pars.get("efecto")!="elegido" or pars.get("de_mano") is not None
            or pars.get("excluir_tipo")!="oro" or pars.get("coste_max") is not None
            or pars.get("excluir_fuente") or pars.get("prohibe_jugar")
            or pars.get("prohibe_jugar_ambos") or pars.get("prohibe_activar")
            or pars.get("prohibe_jugar_persistente") or pars.get("silencio_persistente")
            or pars.get("coste_extra")!=1 or pars.get("coste_extra_ambito")!="ambos"
            or pars.get("duracion")!="proximo_turno_propio"):
        return False
    pasos=g._pasos_previstos(m)
    if pasos!=[{"v":"nombrar","params":{"efecto":"elegido","excluir_tipo":"oro",
               "coste_extra":1,"coste_extra_ambito":"ambos","duracion":"proximo_turno_propio"}}]:
        return False
    nombres={f.nombre for f in g.db.all() if f.tipo is not CardType.ORO}
    if (set(p.opciones)!=nombres or len(acciones)!=len(nombres)
            or {a.eleccion for a in acciones}!=nombres
            or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_catalogo","fuente":d.vista.por_uid[c.uid],
        "impresion_fuente":imp[1],"cantidad_opciones":len(nombres),
        "descripcion":"Nombra una carta no Oro; jugarla o usar sus habilidades cuesta un Oro adicional hasta tu proximo turno.",
        "privacidad":"Solo catalogo, independiente de manos y Castillos."}
    for a in acciones:
        d.menu.append(d.emitir(a,{"tipo":"elegir_opcion","nombre":a.eleccion,
                                 "modo":"nombrar_carta_catalogo_no_oro"}))
    d.alcance="laboratorio_estricto_lady_mina_"+imp[1]
    return True


def _marco_carmilla_vista(g,j,p,d):
    """Solo la continuacion vigente del programa exacto ya validado por C105."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or g.quien_decide()!=j or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso):
        return None
    m=g.en_curso[-1]
    if not isinstance(m,MarcoHabilidad) or m.controlador!=j:
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or c.uid not in d.vista.por_uid or not c.zona.en_juego
            or g._marco_carmilla_nombre_e(c) is not m):
        return None
    return c


def _nombrar_carmilla_1200(g,j,p,d,acciones):
    from myl.engine.efectos import _norm_tipo
    c=_marco_carmilla_vista(g,j,p,d)
    if (c is None or p.privada or p.tipo.value!="opcion" or p.parametro!="nombre"
            or p.clave!=f"nombrar:{c.uid}" or d.menu or not acciones):
        return False
    paso=p.paso_pendiente or {};pars=paso.get("params") or {}
    if (paso.get("v")!="nombrar" or pars.get("fuente_uid")!=c.uid
            or pars.get("efecto")!="elegido" or _norm_tipo(pars.get("excluir_tipo"))!="oro"
            or pars.get("de_mano") is not None or pars.get("coste_max") is not None
            or pars.get("excluir_fuente") or pars.get("prohibe_jugar")
            or pars.get("prohibe_jugar_ambos") or pars.get("prohibe_activar")
            or pars.get("prohibe_jugar_persistente") or pars.get("silencio_persistente")
            or pars.get("coste_extra")!=0 or g.nombres_nombrados(c)):
        return False
    nombres={f.nombre for f in g.db.all() if f.tipo is not CardType.ORO}
    if (set(p.opciones)!=nombres or len(acciones)!=len(nombres)
            or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)
            or {a.eleccion for a in acciones}!=nombres):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_catalogo","fuente":d.vista.por_uid[c.uid],
        "impresion_fuente":"1200","cantidad_opciones":len(nombres),
        "descripcion":"Nombra una carta no Oro del catalogo.",
        "privacidad":"Solo catalogo, independiente de las zonas ocultas."}
    for a in acciones:
        d.menu.append(d.emitir(a,{"tipo":"elegir_opcion","nombre":a.eleccion,
                                 "modo":"nombrar_carta_catalogo_no_oro"}))
    d.alcance="laboratorio_estricto_carmilla_1200"
    return True


def _modo_carmilla_origen_e(g,j,p,d,a):
    c=_marco_carmilla_vista(g,j,p,d)
    if (c is None or p.privada or p.tipo.value!="opcion" or p.parametro!="elige"
            or p.clave!="carmilla_zona" or set(p.opciones)!={"mano","castillo"}
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or len(g.nombres_nombrados(c))!=1):
        return None
    paso=p.paso_pendiente or {};esperado=g._pasos_previstos(g.en_curso[-1])[1]
    # efectos._encadenar_restante -> _anotar_contexto_paso_continuacion
    # attaches a params dict with runtime context, including CardInst
    # source. This descriptor NEVER reads or emits any of those values.
    # Exact canonical op/key/text/options and nested branches still required;
    # the resolver has already certified source, active frame and actor.
    if (paso.get("_jugador_continuacion",j)!=j
            or not isinstance(paso.get("params",{}),dict)
            or {k:v for k,v in paso.items() if k not in ("_jugador_continuacion","params")}!=esperado):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elige_origen_carmilla_en_e","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"Busca una copia de la carta nombrada en el origen rival elegido."}


def _selector_carmilla_1200(g,j,p,d,acciones):
    from myl.engine.filtros import clave_nombre
    c=_marco_carmilla_vista(g,j,p,d)
    if (c is None or p.tipo.value!="cartas" or not p.privada or p.parametro!="seleccion"
            or p.destino!="destierro" or p.candidatos_etiquetas or p.orden_etiquetas
            or p.reparto_castillo_lab is not None or p.eleccion_uids
            or p.maximo!=1 or p.n!=1 or d.menu or not acciones or len(p.origenes)!=1):
        return False
    nombres=g.nombres_nombrados(c)
    if len(nombres)!=1:return False
    nombre=clave_nombre(nombres[0])
    rival=g.state.jugadores[1-j]
    mano=p.clave==f"desterrar:{j}" and p.origenes[0] is rival.mano
    cast=p.clave==f"buscar:{j}:castillo_rival" and p.origenes[0] is rival.castillo
    if not mano and not cast:return False
    cand=set(p.candidatos)
    if not cand or len(cand)!=len(p.candidatos):return False
    for u in cand:
        x=g._buscar_instancia(u)
        if (x is None or x.owner!=1-j or x.def_id<0
                or x.zona is not (Z.MANO if mano else Z.CASTILLO)
                or not any(x is y for y in p.origenes[0])
                or clave_nombre(g.db.get(x.def_id).nombre)!=nombre):
            return False
    if cast:
        if (p.minimo!=0 or p.dueno_castillo!=1-j or not p.revelar_busqueda_filtrada
                or not p.barajar_castillo_despues or p.al_resolver is None):
            return False
        return _emitir_busqueda_castillo_privada(
            g,p,d,acciones,1-j,rival.castillo,prefijo="cmc",
            alcance="laboratorio_estricto_carmilla_1200_castillo",
            contexto={"tipo":"buscar_copia_carmilla_castillo_rival",
                      "fuente":d.vista.por_uid[c.uid],"castillo_publico":"rival",
                      "operacion":"buscar_y_desterrar"})
    if p.minimo!=1 or p.al_resolver is None:return False
    # Current actual Mirar receipt, after the resolved name of THIS activation.
    # Use only legal matching candidates, never copy the complete looked-at hand.
    eventos=g.log.events
    i=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="mirar_resuelto"),None)
    if i is None:return False
    e=eventos[i];turno=g.state.turno
    if (e.jugador!=j or e.destinatarios_privados!=(j,) or e.datos.get("turno")!=turno
            or e.datos.get("zona")!="mano" or e.datos.get("dueno_zona")!=1-j):
        return False
    uids=tuple(e.datos.get("uids",()))
    if (not uids or len(set(uids))!=len(uids) or len(uids)!=e.datos.get("cantidad")
            or i<len(uids) or not cand<=set(uids)):
        return False
    if any(ev.tipo in {"mirar_carta","mirar_resuelto","habilidad_activada","mover","descarte"}
           for ev in eventos[i+1:]):
        return False
    previo=next((n for n in range(i-len(uids)-1,-1,-1)
                 if eventos[n].tipo=="nombrar" and eventos[n].jugador==j
                 and eventos[n].datos.get("fuente")==c.uid
                 and eventos[n].datos.get("nombre")==nombres[0]),None)
    if previo is None:return False
    if any(ev.tipo in {"mirar_carta","mirar_resuelto","habilidad_activada","jugada_declarada"}
           for ev in eventos[previo+1:i-len(uids)]):return False
    registros={}
    for u,ev in zip(uids,eventos[i-len(uids):i]):
        if (ev.tipo!="mirar_carta" or ev.jugador!=j or ev.destinatarios_privados!=(j,)
                or ev.datos.get("turno")!=turno or ev.datos.get("uid")!=u
                or ev.datos.get("zona_origen")!=Z.MANO.value
                or ev.datos.get("dueno_zona")!=1-j):return False
        if u in cand:registros[u]=ev.datos
    jugadas={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
                or a.uids[0] not in cand or a.uids[0] in jugadas):return False
        u=a.uids[0];rr=registros[u];x=g._buscar_instancia(u)
        if (x.def_id!=rr.get("def_id") or type(rr.get("nombre")) is not str
                or type(rr.get("numero")) is not str):return False
        jugadas[u]=a
    if set(jugadas)!=cand:return False
    fichas=[]
    for n,u in enumerate(sorted(jugadas,key=lambda u:(
            registros[u]["nombre"].casefold(),registros[u]["numero"],u)),1):
        rr=registros[u];ref=f"cmm{n}"
        fichas.append({"ref":ref,"nombre":rr["nombre"][:115],"tipo":rr["tipo_carta"],
                       "numero":rr["numero"][:12],"coste_impreso":rr["coste_oro"]})
        d.menu.append(d.emitir(jugadas[u],{"tipo":"elegir_cartas","cartas":[ref]}))
    d.extra["eleccion"]={"tipo":"carmilla_desterrar_copia_mirada",
        "fuente":d.vista.por_uid[c.uid],"minimo":1,"maximo":1,
        "operacion":"desterrar_copia_nombrada","candidatas":fichas}
    d.alcance="laboratorio_estricto_carmilla_1200_mano"
    return True


def _nombrar_tripulacion(g,j,p,d,acciones):
    """Los nombres son del catálogo, nunca una lista inferida de zonas ocultas."""
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.tipo.value!="opcion" or p.parametro!="nombre"
            or p.jugador!=j or p.jugador_programa!=j or d.menu or not g.en_curso):
        return False
    marco=g.en_curso[-1]
    if (not isinstance(marco,MarcoJugada) or marco.controlador!=j
            or not marco.en_e or marco.anulada):
        return False
    c=g._buscar_instancia(marco.uid)
    imp=impresion(g,c)
    if (imp not in (("dracula","1076"),("dracula","1098")) or p.clave!=f"nombrar:{c.uid}"
            or c.identidad_copia!=marco.identidad_copia):
        return False
    pp=p.paso_pendiente or {}
    pars=pp.get("params") or {}
    if (pp.get("v")!="nombrar" or pars.get("fuente_uid")!=c.uid
            or pars.get("efecto")!="elegido" or pars.get("de_mano") is not None
            or pars.get("excluir_tipo") is not None or pars.get("coste_max") is not None
            or pars.get("excluir_fuente")):
        return False
    if imp==("dracula","1098") and (
            p.privada or pars.get("prohibe_jugar") is not True
            or pars.get("duracion")!="proximo_turno_propio"
            or pars.get("prohibe_activar")):
        return False
    nombre_publico={f.nombre for f in g.db.all()}
    if (set(p.opciones)!=nombre_publico or len(acciones)!=len(nombre_publico)
            or any(a.tipo is not A.ELEGIR_OPCION or a.eleccion not in nombre_publico
                   for a in acciones)):
        return False
    d.extra["eleccion"]={"tipo":"nombrar_carta_catalogo","impresion_fuente":imp[1],
         "cantidad_opciones":len(acciones),"privacidad":"Sólo catálogo, ninguna mano ni Castillo."}
    for accion in acciones:
        d.menu.append(d.emitir(accion,{"tipo":"elegir_opcion","nombre":accion.eleccion,
                                       "modo":"nombrar_carta_catalogo"}))
    d.alcance=("laboratorio_estricto_toque_helado_1098" if imp==("dracula","1098")
               else "laboratorio_estricto_tripulacion_1076")
    return True


def _buscar_cupo_ruthven(g,j,p,d,acciones):
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.jugador!=j or p.jugador_programa!=j or not p.privada
            or p.tipo.value!="cartas" or p.parametro!="seleccion"
            or p.destino!="destierro" or p.candidatos_etiquetas or d.menu or not acciones
            or p.reparto_castillo_lab!=("cupo_ruthven","destierro",2,False,True)
            or (p.minimo,p.n,p.maximo)!=(1,1,1) or len(p.candidatos)!=2
            or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="activada:ruthven_dos_tipos_en_cada_castillo"):
        return False
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("dracula","1215") or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad):
        return False
    lados={f"buscar_cupo_ruthven:{j}:castillo_propio":j,
           f"buscar_cupo_ruthven:{j}:castillo_rival":1-j}
    lado=lados.get(p.clave)
    if (lado is None or p.dueno_castillo!=lado or len(p.origenes)!=1
            or p.origenes[0] is not g.state.jugadores[lado].castillo):
        return False
    if any(not any(x.uid==uid for x in p.origenes[0]) for uid in p.candidatos):
        return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,lado,g.state.jugadores[lado].castillo,
        prefijo="rhcp",alcance="laboratorio_estricto_lord_ruthven_1215_cupo",
        contexto={"tipo":"cupo_destierro_ruthven",
                  "fuente_publica":{"edicion":"dracula","numero":"1215","nombre":"Lord Ruthven"},
                  "castillo_publico":"propio" if lado==j else "rival",
                  "operacion":"elegir_subconjunto",
                  "destino_indicado":"Elige la carta que cabe en el cupo; la otra permanece en el Castillo"},
        es_reparto=True)


def _busqueda_reparto_ruthven(g,j,p,d,acciones):
    """Solo el buscador #1215 y únicamente durante uno de sus dos Castillos."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa!=j
            or not p.privada or p.tipo.value!="cartas" or p.parametro!="seleccion"
            or p.destino!="cementerio" or p.candidatos_etiquetas or d.menu or not acciones
            or p.reparto_castillo_lab!=("cementerio","destierro",2,False,True)
            or p.minimo!=0 or not 1<=p.n==p.maximo<=2 or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="activada:ruthven_dos_tipos_en_cada_castillo"):
        return False
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("dracula","1215") or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad):
        return False
    reparto=p.clave==f"buscar_reparto:{j}:cementerio"
    lados={f"buscar:{j}:castillo_propio":j,f"buscar:{j}:castillo_rival":1-j}
    if reparto:
        cartas=[g._buscar_instancia(u) for u in p.candidatos]
        if (not cartas or any(x is None or x.zona is not Z.CASTILLO for x in cartas)
                or len({x.owner for x in cartas})!=1):
            return False
        lado=cartas[0].owner
    else:
        lado=lados.get(p.clave)
        if (lado is None or p.dueno_castillo!=lado or not p.revelar_busqueda_filtrada
                or not p.barajar_castillo_despues or len(p.origenes)!=1
                or p.origenes[0] is not g.state.jugadores[lado].castillo):
            return False
    return _emitir_busqueda_castillo_privada(
        g,p,d,acciones,lado,g.state.jugadores[lado].castillo,
        prefijo="rh",alcance="laboratorio_estricto_lord_ruthven_1215",
        contexto={"tipo":"reparto_destinos_ruthven" if reparto else "busqueda_ruthven",
                  "fuente_publica":{"edicion":"dracula","numero":"1215","nombre":"Lord Ruthven"},
                  "castillo_publico":"propio" if lado==j else "rival",
                  "operacion":"repartir" if reparto else "buscar",
                  "destino_indicado":"Las marcadas al Cementerio y el resto al Destierro de su dueño"
                     if reparto else "Hasta dos de tipo distinto; elige su destino después"},
        es_reparto=reparto)


def _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,*,prefijo,alcance,contexto,
                                     es_reparto=False):
    # Cada llamador certifica por su fuente el derecho de inspección.
    actuales=frozenset(p.eleccion_uids)
    candidatas=set(p.candidatos)
    if len(candidatas)!=len(p.candidatos) or not actuales<=candidatas:
        return False
    datos={}
    for a in acciones:
        uids=frozenset(a.uids)
        if (a.tipo is not A.ELEGIR_CARTAS or not actuales<=uids<=candidatas
                or len(a.uids)!=len(uids) or not 0<=len(uids)-len(actuales)<=1):
            return False
        for u in uids-datos.keys():
            x=g._buscar_instancia(u)
            if (x is None or x.owner!=lado or x.zona is not Z.CASTILLO or x.def_id<0
                    or not any(x is y for y in castillo)):
                return False
            ficha=g.db.get(x.def_id)
            datos[u]={"nombre":ficha.nombre,"tipo":ficha.tipo.value,"numero":ficha.numero,
                      "edicion":g.db.ediciones.get(ficha.edicion_id,{}).get("slug"),
                      "coste_impreso":ficha.coste_oro,"texto_impreso":texto_impreso_efectivo(g,ficha)[:680]}
    orden=sorted(datos,key=lambda u:(datos[u]["nombre"].casefold(),str(datos[u]["edicion"]),
                                     str(datos[u]["numero"]),u))
    refs={u:f"{prefijo}{n}" for n,u in enumerate(orden,1)}
    filas=[]
    for a in acciones:
        nuevas=set(a.uids)-actuales
        detalle={"tipo":"elegir_cartas","cartas":[refs[u] for u in orden if u in a.uids]}
        if nuevas:
            u=next(iter(nuevas))
            detalle.update(agregar=refs[u],
                           paso_seleccion="agregar_y_confirmar" if len(a.uids)==p.maximo else "marcar")
            rank=orden.index(u)+1
        else:
            detalle["paso_seleccion"]="confirmar" if actuales or es_reparto else "fallar_busqueda"
            rank=0
        filas.append((rank,a,detalle))
    d.extra["eleccion"]={**contexto,
        "minimo":p.minimo,"maximo":p.maximo,
        "operacion":contexto.get("operacion","buscar_y_desterrar"),
        "destino_indicado":contexto.get("destino_indicado","Destierro de su propietario"),
        "candidatas":[{"ref":refs[u],**datos[u]} for u in orden],
        "seleccionadas":[refs[u] for u in orden if u in actuales],
        "alcance_inspeccion":"Cartas seleccionables sin el orden del Castillo."}
    for _,a,detalle in sorted(filas,key=lambda fila:fila[0]):
        d.menu.append(d.emitir(a,detalle))
    d.alcance=alcance
    return True


def _busqueda_egipcio(g,j,p,d,acciones):
    """Solo LAB estricto: inspección temporal que autoriza Egipcio #0127."""
    from myl.engine.cards import CardType
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.tipo.value!="cartas" or p.clave!=f"buscar:{j}:castillo_rival"
            or not p.privada or p.jugador_programa!=j or p.parametro!="seleccion"
            or p.candidatos_etiquetas or p.reparto_castillo_lab is not None
            or p.dueno_castillo!=1-j or p.destino!="cementerio" or p.minimo!=0
            or not 1<=p.n==p.maximo<=2 or not p.revelar_busqueda_filtrada
            or not p.barajar_castillo_despues or d.menu or not g.en_curso):
        return False
    marco=g.en_curso[-1]
    eventos={"etb:busca2_oro_rival":"etb","ataque:busca2_oro_rival":"ataque"}
    if (not isinstance(marco,MarcoHabilidad) or not marco.en_e or marco.controlador!=j
            or marco.clave not in eventos or len(marco.programa)!=1):
        return False
    fuente=g._buscar_instancia(marco.fuente)
    if (fuente is None or fuente.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or fuente.uid not in d.vista.por_uid or fuente.jugador_de_juego!=j
            or marco.identidad!=fuente.identidad_copia or impresion(g,fuente)!=("ayd_vigilantes","127")):
        return False
    prog=marco.programa[0]
    efecto={"v":"buscar","params":{"n":2,"destino":"cementerio","filtro":"oro","castillo":"rival"}}
    if (prog.get("clave")!=marco.clave or prog.get("evento")!=eventos[marco.clave]
            or prog.get("op")!="secuencia" or prog.get("pasos")!=[efecto]):
        return False
    castillo=g.state.jugadores[1-j].castillo
    if len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    actuales=frozenset(p.eleccion_uids)
    candidatas=set(p.candidatos)
    if len(candidatas)!=len(p.candidatos) or not actuales<=candidatas or not acciones:
        return False
    datos={}
    for a in acciones:
        uids=frozenset(a.uids)
        if (a.tipo is not A.ELEGIR_CARTAS or not actuales<=uids<=candidatas
                or len(a.uids)!=len(uids) or not 0<=len(uids)-len(actuales)<=1):
            return False
        for u in uids-datos.keys():
            c=g._buscar_instancia(u)
            if (c is None or c.owner!=1-j or c.zona is not Z.CASTILLO or c.def_id<0
                    or not any(c is x for x in castillo)):
                return False
            ficha=g.db.get(c.def_id)
            if ficha.tipo is not CardType.ORO:
                return False
            ed=g.db.ediciones.get(ficha.edicion_id) or {}
            datos[u]={"nombre":ficha.nombre,"edicion":ed.get("slug"),"numero":ficha.numero,
                      "tipo":"Oro","texto_impreso":texto_impreso_efectivo(g,ficha)[:680]}
    # Alfabético, no por posición en el Castillo. Las copias de la misma
    # impresión reciben refs distintas y sin vínculo con la vista general.
    orden=sorted(datos,key=lambda u:(datos[u]["nombre"].casefold(),
                str(datos[u]["edicion"]),str(datos[u]["numero"]),u))
    refs={u:f"b{i}" for i,u in enumerate(orden,1)}
    filas=[]
    for a in acciones:
        nueva=set(a.uids)-actuales
        f={"tipo":"elegir_oro_busqueda_egipcio","cartas":[refs[u] for u in orden if u in a.uids]}
        if not nueva:
            f.update(paso_seleccion="confirmar" if actuales else "fallar_busqueda")
            rank=0
        else:
            u=next(iter(nueva))
            rank=orden.index(u)+1
            f.update(agregar=refs[u],paso_seleccion="agregar_y_confirmar" if len(a.uids)==p.maximo else "marcar")
        filas.append((rank,a,f))
    d.extra["eleccion"]={
        "tipo":"buscar_oros_egipcio_castillo_oponente","fuente":d.vista.por_uid[fuente.uid],
        "momento":"entrada" if marco.clave.startswith("etb") else "ataque",
        "minimo":p.minimo,"maximo":p.maximo,"destino_indicado":"Cementerio del propietario",
        "candidatas":[{"ref":refs[u],**datos[u]} for u in orden],
        "seleccionadas":[refs[u] for u in orden if u in actuales],
        "alcance_inspeccion":"Solo Oros seleccionables; sin orden del Castillo."}
    d.menu.extend(d.emitir(a,f) for _,a,f in sorted(filas,key=lambda fila:fila[0]))
    d.alcance="laboratorio_estricto_busqueda_egipcio"
    return True


def _selector_peaje_carfax(g,j,p,d,acciones):
    """Proyecta coste público y pagar/declinar, jamás contenido de la zona."""
    from myl.engine.marcos import MarcoHabilidad, MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa!=j or d.menu
            or not g.elecciones or g.elecciones[0] is not p or not g.en_curso
            or p.privada or not acciones):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,(MarcoHabilidad,MarcoJugada)) or not m.en_e
            or m.controlador!=j or getattr(m,"anulada",False) or getattr(m,"cancelada",False)):
        return False
    if p.parametro=="pago_carfax" and p.tipo.value=="opcion" and p.minimo==p.maximo==1:
        zonas=[z for z in ("mano","castillo") if p.clave==f"carfax_peaje:{j}:{z}:{1-j}"]
        if len(zonas)!=1 or tuple(p.opciones)!=("pagar","no_pagar"):
            return False
        zona=zonas[0]
        n=g.coste_adicional_mirar(j,1-j,zona)
        if (not n or p.contexto_paso_pendiente.get("carfax_coste")!=n
                or len(acciones)!=2 or {a.eleccion for a in acciones}!={"pagar","no_pagar"}
                or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)):
            return False
        d.extra["eleccion"]={"tipo":"peaje_mirar_carfax","zona":zona,
                             "importe_oro":n,"etapa":"resolucion"}
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_pago_de_mirada",
                       "decision":a.eleccion,"importe_oro":n if a.eleccion=="pagar" else 0}))
        d.alcance="laboratorio_estricto_peaje_mirar_carfax"
        return True
    if p.parametro=="oros_para_carfax" and p.tipo.value=="cartas":
        zonas=[z for z in ("mano","castillo") if p.clave==f"carfax_oros:{j}:{z}:{1-j}"]
        if (len(zonas)!=1 or not g.coste_adicional_mirar(j,1-j,zonas[0])
                or not 1<=p.minimo<=p.maximo or p.candidatos_etiquetas):
            return False
        v=d.vista
        candidatas={c.uid for c in g.state.jugadores[j].reserva_oro
                    if c.uid in v.por_uid and g.state.tipo_efectivo(c).value=="Oro"}
        if not (set(p.eleccion_uids)<=set(p.candidatos)<=candidatas):
            return False
        descr=[_ficha_cartas(p,v,a) if a.tipo is A.ELEGIR_CARTAS else None for a in acciones]
        if any(q is None for q in descr):
            return False
        d.extra["eleccion"]={"tipo":"pagar_peaje_mirar_carfax","zona":zonas[0],
            "candidatas":[v.por_uid[u] for u in p.candidatos],
            "seleccionadas":[v.por_uid[u] for u in p.eleccion_uids],"minimo":p.minimo,"maximo":p.maximo}
        for a,q in zip(acciones,descr):
            d.menu.append(d.emitir(a,q))
        d.alcance="laboratorio_estricto_peaje_mirar_carfax"
        return True
    return False


def _selector_escudo_vlad_mostradas(g,j,p,d,acciones):
    """Solo cartas ya mostradas en el E de Escudo #1237; nunca la cola."""
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.cards import CardType, puede_interactuar
    if (p is None or p.jugador!=j or p.jugador_programa!=j or p.privada
            or p.minimo!=1 or p.maximo!=1 or p.eleccion_uids
            or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso or d.menu or not acciones):
        return False
    if p.clave==f"mostrar:escoger_grupos:escudo_vlad:{j}":
        motivo, numero, clave, modo="escudo_vlad","1237","etb:escudo_vlad_muestra_aliado_y_oro",False
    elif p.clave==f"mostrar:escoger_grupos:nocturlabio:{j}":
        motivo, numero, clave, modo="nocturlabio","1128","etb:nocturlabio_tres_tipos",False
    elif p.clave==f"mostrar:como_llevar:nocturlabio:{j}":
        motivo, numero, clave, modo="nocturlabio","1128","etb:nocturlabio_tres_tipos",True
    else:
        return False
    if (modo and (p.tipo.value!="opcion" or p.parametro!="modo_mostradas"
                  or set(p.opciones)!={"una","todas"})) or (
        not modo and (p.tipo.value!="cartas" or p.parametro!="carta_mostrada")):
        return False
    m=g.en_curso[-1]
    f=g._buscar_instancia(m.fuente) if isinstance(m,MarcoHabilidad) else None
    if (f is None or impresion(g,f)!=("dracula",numero) or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!=clave):
        return False
    meta=p.contexto_paso_pendiente.get("mostrar_escoger_grupos") if p.contexto_paso_pendiente else None
    if (not isinstance(meta,dict) or meta.get("motivo")!=motivo
            or (not modo and set(meta.get("identidades",{}))!=set(p.candidatos))
            or not set(meta.get("identidades",{}))<=set(meta.get("reveladas",()))):
        return False
    candidatos={}
    for u in meta["identidades"]:
        c=g._buscar_instancia(u)
        if (c is None or not puede_interactuar(c) or c.zona is not Z.CASTILLO or c.owner!=j
                or c.identidad_copia!=meta["identidades"][u]
                or not any(e.tipo=="mostrar_carta" and e.jugador==j and e.datos.get("turno")==g.state.turno
                    and e.datos.get("uid")==u and e.datos.get("motivo")==motivo
                    and e.datos.get("zona_origen")==Z.CASTILLO.value and e.datos.get("publica") is True
                    for e in g.log.events)):
            return False
        candidatos[u]=c
    tipos={g.state.tipo_efectivo(c) for c in candidatos.values()}
    esperados={CardType.ALIADO,CardType.ORO}
    if motivo=="nocturlabio":
        esperados.add(CardType.TOTEM)
    if (not tipos<=esperados or len(tipos)!=len(candidatos) or len(tipos)<2
            or ((modo or motivo=="escudo_vlad") and tipos!=esperados)):
        return False
    if modo:
        if (len(acciones)!=2 or {a.eleccion for a in acciones}!={"una","todas"}
                or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)):
            return False
        fichas=[]
        for c in candidatos.values():
            imp=impresion(g,c)
            fichas.append({"nombre":g.db.get(c.def_id).nombre,"edicion":imp[0],
                           "numero":imp[1],"tipo":g.state.tipo_efectivo(c).value})
        d.extra["eleccion"]={"tipo":"modo_nocturlabio_mostradas",
                            "mostradas_publicas":fichas}
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_modo","modo":a.eleccion,
             "oro":1 if a.eleccion=="todas" else 0,"cantidad":3 if a.eleccion=="todas" else 1}))
        d.alcance="laboratorio_estricto_nocturlabio_mostradas"
        return True
    if any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in candidatos for a in acciones):
        return False
    filas={a.uids[0]:a for a in acciones}
    if set(filas)!=set(candidatos) or len(filas)!=len(acciones):
        return False
    fichas=[]
    for i,u in enumerate((x for x in meta["reveladas"] if x in filas),1):
        c=candidatos[u]
        imp=impresion(g,c)
        ficha={"ref":f"ev{i}","nombre":g.db.get(c.def_id).nombre,"edicion":imp[0],"numero":imp[1],
               "tipo":g.state.tipo_efectivo(c).value}
        fichas.append(ficha)
        d.menu.append(d.emitir(filas[u],{"tipo":(f'elegir_mostrada_{motivo}'),"carta":ficha["ref"]}))
    d.extra["eleccion"]={"tipo":(f'elegir_mostrada_{motivo}'),"minimo":1,"maximo":1,"candidatas":fichas}
    d.alcance=(f'laboratorio_estricto_{motivo}_mostradas')
    return True


def _mirada_carro_szgany(g,j,p,d,acciones):
    """Carro #1088: materializa solo el orden privado que ya autoriza el árbitro."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or d.menu or not acciones
            or p.tipo.value!="orden" or p.clave!=f"mirar_orden:{j}:{j}"
            or p.parametro!="orden_mirado" or p.candidatos_etiquetas
            or p.orden_etiquetas or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j
            or m.clave!="fase_final:carro_szgany_destierra_y_mira"):
        return False
    f=g._buscar_instancia(m.fuente)
    if (f is None or impresion(g,f)!=("dracula","1088") or f.identidad_copia!=m.identidad
            or f.jugador_de_juego!=j or f.uid not in d.vista.por_uid):
        return False
    listado=tuple(p.candidatos)
    seleccion=tuple(p.eleccion_uids)
    cantidad=len(listado)
    if (cantidad<2 or len(set(listado))!=cantidad or len(set(seleccion))!=len(seleccion)
            or p.minimo!=cantidad or p.maximo!=cantidad or not set(seleccion)<=set(listado)):
        return False
    vistos=next((e for e in reversed(g.log.events)
                 if e.tipo=="mirar_orden_pendiente" and e.jugador==j),None)
    if (vistos is None or vistos.destinatarios_privados!=(j,)
            or vistos.datos.get("dueno_castillo")!=j
            or tuple(vistos.datos.get("candidatos") or ())!=listado):
        return False
    cartas=tuple(c for c in g.state.jugadores[j].castillo if puede_interactuar(c))[:cantidad]
    if tuple(c.uid for c in cartas)!=listado or any(c.owner!=j or c.zona is not Z.CASTILLO for c in cartas):
        return False
    resto=set(listado)-set(seleccion)
    if (len(acciones)!=len(resto) or any(a.tipo is not A.ELEGIR_ORDEN for a in acciones)
            or {a.uid for a in acciones}!=resto):
        return False
    filas={a.uid:a for a in acciones}
    refs={u:f"cs{i}" for i,u in enumerate(listado,1)}
    fichas=[]
    for c in cartas:
        ficha=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":ficha.nombre,"tipo":ficha.tipo.value,
                      "numero":ficha.numero,"edicion":g.db.ediciones.get(ficha.edicion_id,{}).get("slug"),
                      "texto_impreso":texto_impreso_efectivo(g,ficha)[:680],"seleccionable":c.uid in resto})
    d.extra["eleccion"]={"tipo":"mirada_carro_szgany","fuente":d.vista.por_uid[f.uid],
        "cartas_miradas":fichas,"seleccionadas":[refs[u] for u in seleccion],
        "minimo":cantidad,"maximo":cantidad,"orden_mirado":"de arriba abajo",
        "orden_devolucion":"la primera sera la siguiente en robar"}
    for u in listado:
        if u in filas:
            d.menu.append(d.emitir(filas[u],{"tipo":"ordenar_mirada_carro_szgany",
                                           "siguiente":refs[u]}))
    d.alcance="laboratorio_estricto_mirada_carro_szgany"
    return True



def _mirada_pachamama_lib_2021(g,j,p,d,acciones):
    """Pachamama #2021: materializa solo el orden privado que ya autoriza el árbitro."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or d.menu or not acciones
            or p.tipo.value!="orden" or p.clave!=f"mirar_orden:{j}:{j}"
            or p.parametro!="orden_mirado" or p.candidatos_etiquetas
            or p.orden_etiquetas or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or not m.en_e
            or m.cancelada or m.controlador!=j
            or m.clave!="activada:pachamama_mira_por_totems_y_roba"):
        return False
    f=g._buscar_instancia(m.fuente)
    if (f is None or impresion(g,f)!=("libertadores","2021") or f.identidad_copia!=m.identidad
            or f.jugador_de_juego!=j or f.uid not in d.vista.por_uid):
        return False
    # Marco exacto de modo activado: no extender la autorización a las
    # otras activaciones, ni a una observación anterior.
    if (g.state.turno_de!=j or not any(
            a.get("clave")==m.clave
            and a.get("limite")=="en_tu_turno"
            and a.get("programa")==[
                {"v":"mirar","params":{"n":{"tipo":"conteo","de":"ambos","filtro":"totem"},"de":"propio"}},
                {"v":"robar","params":{"n":2}}]
            for a in g._activadas_de(f))):
        return False
    listado=tuple(p.candidatos)
    seleccion=tuple(p.eleccion_uids)
    cantidad=len(listado)
    if (cantidad<2 or len(set(listado))!=cantidad or len(set(seleccion))!=len(seleccion)
            or p.minimo!=cantidad or p.maximo!=cantidad or not set(seleccion)<=set(listado)):
        return False
    vistos=next((e for e in reversed(g.log.events)
                 if e.tipo=="mirar_orden_pendiente" and e.jugador==j),None)
    if (vistos is None or vistos.destinatarios_privados!=(j,)
            or vistos.datos.get("dueno_castillo")!=j
            or tuple(vistos.datos.get("candidatos") or ())!=listado):
        return False
    cartas=tuple(c for c in g.state.jugadores[j].castillo if puede_interactuar(c))[:cantidad]
    if tuple(c.uid for c in cartas)!=listado or any(c.owner!=j or c.zona is not Z.CASTILLO for c in cartas):
        return False
    resto=set(listado)-set(seleccion)
    if (len(acciones)!=len(resto) or any(a.tipo is not A.ELEGIR_ORDEN for a in acciones)
            or {a.uid for a in acciones}!=resto):
        return False
    filas={a.uid:a for a in acciones}
    refs={u:f"pm{i}" for i,u in enumerate(listado,1)}
    fichas=[]
    for c in cartas:
        ficha=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":ficha.nombre,"tipo":ficha.tipo.value,
                      "numero":ficha.numero,"edicion":g.db.ediciones.get(ficha.edicion_id,{}).get("slug"),
                      "texto_impreso":texto_impreso_efectivo(g,ficha)[:680],"seleccionable":c.uid in resto})
    d.extra["eleccion"]={"tipo":"mirada_pachamama_lib_2021","fuente":d.vista.por_uid[f.uid],
        "cartas_miradas":fichas,"seleccionadas":[refs[u] for u in seleccion],
        "minimo":cantidad,"maximo":cantidad,"orden_mirado":"de arriba abajo",
        "orden_devolucion":"la primera sera la siguiente en robar"}
    for u in listado:
        if u in filas:
            d.menu.append(d.emitir(filas[u],{"tipo":"ordenar_mirada_pachamama_lib_2021",
                                           "siguiente":refs[u]}))
    d.alcance="laboratorio_estricto_mirada_pachamama_lib_2021"
    return True



def _mirada_tesoro_lib_2035(g,j,p,d,acciones):
    """Solo selector privado de dos cartas de la mirada ETB Tesoro #2035."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
            or not p.privada or d.menu or not acciones or not g.en_curso
            or p.candidatos_etiquetas or p.orden_etiquetas
            or p.tipo.value!="cartas" or p.clave!=f"mirar_a_mano:{j}:{j}"
            or p.parametro!="mirar_a_mano" or (p.minimo,p.maximo,p.n)!=(2,2,2)):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j or m.clave!="etb:tesoro_mira_pon_dos"
            or len(m.programa)!=1):
        return False
    f=g._buscar_instancia(m.fuente)
    if (impresion(g,f)!=("libertadores","2035") or f.uid not in d.vista.por_uid
            or f.identidad_copia!=m.identidad or f.jugador_de_juego!=j
            or f.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)):
        return False
    esperado={"v":"mirar","params":{"n":{"tipo":"conteo","filtro":"oro","alcance":"propio"},
              "zona":"castillo","de":"propio","reparto_tope_fondo":True,"a_mano":2}}
    prog=m.programa[0]
    if (prog.get("clave")!=m.clave or prog.get("evento")!="etb"
            or prog.get("op")!="secuencia" or prog.get("pasos")!=[esperado]):
        return False
    visto=next((e for e in reversed(g.log.events)
                if e.tipo=="mirar_resuelto" and e.jugador==j),None)
    if (visto is None or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids") or ())
    cand=tuple(p.candidatos);sel=tuple(p.eleccion_uids)
    if (len(uids)<=2 or len(set(uids))!=len(uids)
            or visto.datos.get("cantidad")!=len(uids) or cand!=uids
            or len(set(sel))!=len(sel) or not set(sel)<=set(cand)):
        return False
    miradas=tuple(c for c in g.state.jugadores[j].castillo if puede_interactuar(c))[:len(uids)]
    if (tuple(c.uid for c in miradas)!=uids
            or any(c.owner!=j or c.zona is not Z.CASTILLO or c.def_id<0 for c in miradas)):
        return False
    if any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)>2 or len(set(a.uids))!=len(a.uids)
           or not set(a.uids)<=set(cand) for a in acciones):
        return False
    refs={u:f"tm{i}" for i,u in enumerate(uids,1)}
    fichas=[]
    for c in miradas:
        imp=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":imp.nombre,"tipo":imp.tipo.value,
                       "edicion":g.db.ediciones.get(imp.edicion_id,{}).get("slug"),
                       "numero":imp.numero,"texto_impreso":texto_impreso_efectivo(g,imp)[:680],
                       "coste_impreso":imp.coste_oro,"fuerza_impresa":imp.fuerza})
    descriptores=[]
    for a in acciones:
        nuevas=set(a.uids);viejas=set(sel)
        desc={"tipo":"elegir_cartas","cartas":[refs[u] for u in a.uids]}
        if nuevas==viejas:
            desc["paso_seleccion"]="confirmar" if nuevas else "elegir_cero"
        elif viejas<nuevas and len(nuevas-viejas)==1:
            desc["paso_seleccion"]="agregar_y_confirmar" if len(nuevas)>=p.n else "marcar"
            desc["agregar"]=refs[next(iter(nuevas-viejas))]
        descriptores.append((a,desc))
    d.extra["eleccion"]={"tipo":"mirada_tesoro_lib_2035","fuente":d.vista.por_uid[f.uid],
        "destino":"Mano propia","minimo":2,"maximo":2,"cartas_miradas":fichas,
        "seleccionadas":[refs[u] for u in sel],"sentido_tope":"la primera es la carta del tope"}
    for a,desc in descriptores:d.menu.append(d.emitir(a,desc))
    d.alcance="laboratorio_estricto_mirada_tesoro_lib_2035"
    return True


def _mirada_patria_vieja(g,j,p,d,acciones):
    """Oro/orden propios, solo si el árbitro autorizó esta mirada #2206."""
    from myl.engine.cards import CardType, puede_interactuar
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa!=j or not p.privada
            or not g.elecciones or g.elecciones[0] is not p or d.menu or not acciones
            or p.candidatos_etiquetas or p.orden_etiquetas or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or not m.en_e or m.cancelada
            or m.controlador!=j or m.clave!="activada:patria_vieja_vigilia_mira_y_oro"
            or tuple(m.programa)!=({"v":"mirar_patria_vieja"},)):
        return False
    f=g._buscar_instancia(m.fuente)
    if (f is None or impresion(g,f) not in {("libertadores","2206"),("titanes","4301")} or f.identidad_copia!=m.identidad
            or f.jugador_de_juego!=j or f.uid not in d.vista.por_uid):
        return False
    ctx=p.contexto_paso_pendiente
    visto=next((e for e in reversed(g.log.events) if e.tipo=="mirar_resuelto" and e.jugador==j),None)
    if (not isinstance(ctx,dict) or set(ctx)!={"patria_fuente","patria_cartas_miradas","patria_oro_elegido"}
            or ctx["patria_fuente"]!=f.uid or visto is None or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids") or ())
    miradas=tuple(c for c in g.state.jugadores[j].castillo if puede_interactuar(c))[:6]
    if (not 1<=len(uids)<=6 or tuple(ctx["patria_cartas_miradas"])!=uids or len(set(uids))!=len(uids)
            or tuple(c.uid for c in miradas)!=uids or any(c.owner!=j or c.zona is not Z.CASTILLO for c in miradas)):
        return False
    cand=set(p.candidatos); sel=set(p.eleccion_uids); resta=cand-sel
    if not cand or len(cand)!=len(p.candidatos) or not sel<=cand<=set(uids):
        return False
    oro=ctx["patria_oro_elegido"]
    if p.tipo.value=="orden" and p.clave==f"patria_mirar_orden:{j}" and p.parametro=="orden_mirado":
        if cand!=set(uids)-({oro} if oro is not None else set()) or p.minimo!=p.maximo or p.maximo!=len(cand):
            return False
        if any(a.tipo is not A.ELEGIR_ORDEN or a.uid not in resta for a in acciones):
            return False
        filas={a.uid:a for a in acciones}; destino="tope"
    elif p.tipo.value=="cartas" and p.clave==f"patria_mirar_oro:{j}" and p.parametro=="patria_mirar_oro":
        if (oro is not None or p.minimo!=1 or p.maximo!=1 or sel
                or any(g.state.tipo_efectivo(c) is not CardType.ORO for c in miradas if c.uid in cand)
                or any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in resta for a in acciones)):
            return False
        filas={a.uids[0]:a for a in acciones}; destino="Reserva de Oro"
    else:
        return False
    if set(filas)!=resta or len(filas)!=len(acciones):
        return False
    refs={u:f"pv{i}" for i,u in enumerate(uids,1)}
    fichas=[]
    for c in miradas:
        carta=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":carta.nombre,"tipo":carta.tipo.value,
           "numero":carta.numero,"edicion":g.db.ediciones.get(carta.edicion_id,{}).get("slug"),
           "selectable":c.uid in resta})
    d.extra["eleccion"]={"tipo":"mirada_patria_vieja","fuente":d.vista.por_uid[f.uid],
         "destino":destino,"cartas_miradas":fichas,
         "seleccionadas":[refs[u] for u in p.eleccion_uids],"oro_elegido":refs.get(oro),
         "minimo":p.minimo,"maximo":p.maximo,"orden_mirado":"de arriba abajo",
         "orden_devolucion":"la primera será la siguiente en robar"}
    for u in uids:
        if u in filas:
            d.menu.append(d.emitir(filas[u],{
                "tipo":"ordenar_mirada_patria" if destino=="tope" else "elegir_oro_mirado_patria",
                "carta_mirada":refs[u],"destino":destino}))
    d.alcance="laboratorio_estricto_mirada_patria_vieja"
    return True


def _mirada_piedra_iglesia_lib_2162(g,j,p,d,acciones):
    """Piedra #2162: castillo publico y vistazo estrictamente autorizado en E."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
            or not acciones or not g.en_curso or d.menu
            or p.candidatos_etiquetas or p.orden_etiquetas):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j or m.clave!="comienzo_vigilia:piedra_iglesia_mira_tres"):
        return False
    f=g._buscar_instancia(m.fuente)
    if (f is None or impresion(g,f)!=("libertadores","2162") or f.identidad_copia!=m.identidad
            or f.jugador_de_juego!=j or f.uid not in d.vista.por_uid):
        return False
    # Direct verb from a triggered program retains the event, root key and
    # turn declaration (unlike a flattened sequence containing just the verb).
    if g._pasos_previstos(m)!=[{"evento":"comienzo_vigilia","turno":"ambos",
            "clave":"comienzo_vigilia:piedra_iglesia_mira_tres",
            "v":"mirar","params":{"n":3,"de":"elegir","destinos":["cementerio"]}}]:
        return False
    if (p.tipo.value=="opcion" and p.parametro=="de_castillo"
            and set(p.opciones)<={"propio","rival"} and p.opciones
            and len(acciones)==len(p.opciones)
            and all(a.tipo is A.ELEGIR_OPCION and a.eleccion in p.opciones for a in acciones)):
        d.extra["eleccion"]={"tipo":"piedra_castillo_publico","fuente":d.vista.por_uid[f.uid]}
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_castillo_piedra","destino":a.eleccion}))
        d.alcance="laboratorio_estricto_piedra_castillo"
        return True
    eventos=g.log.events
    pos=next((i for i in range(len(eventos)-1,-1,-1) if eventos[i].tipo=="mirar_resuelto"),None)
    if pos is None:return False
    visto=eventos[pos]
    if (visto.jugador!=j or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo"):
        return False
    dueno=visto.datos.get("dueno_zona")
    if dueno not in (j,1-j):return False
    listado=tuple(visto.datos.get("uids",()))
    if not 1<=len(listado)<=3 or len(set(listado))!=len(listado) or len(listado)!=visto.datos.get("cantidad"):
        return False
    cartas=tuple(c for c in g.state.jugadores[dueno].castillo if puede_interactuar(c))[:len(listado)]
    if tuple(c.uid for c in cartas)!=listado or any(c.zona is not Z.CASTILLO or c.owner!=dueno or c.def_id<0 for c in cartas):
        return False
    refs={u:f"pi{i}" for i,u in enumerate(listado,1)}
    cs=set(p.candidatos)
    selec=tuple(p.eleccion_uids)
    if p.tipo.value=="cartas":
        if (not p.privada or p.parametro!="mirar_cementerio" or p.clave!=f"mirar_destino:{j}:0:cementerio"
                or (p.minimo,p.maximo,p.n)!=(1,1,1) or selec or cs!=set(listado)
                or len(acciones)!=len(cs) or any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in cs for a in acciones)):
            return False
        descriptor="seleccion_mirada_piedra"
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_carta_mirada_piedra","carta_mirada":refs[a.uids[0]],"destino":"Cementerio de su dueño"}))
    elif p.tipo.value=="orden":
        if (p.parametro!="orden_mirado" or p.clave!=f"mirar_orden_resto:{j}:{dueno}"
                or len(cs)!=len(listado)-1 or not cs<=set(listado)
                or p.minimo!=len(cs) or p.maximo!=len(cs) or p.n!=len(cs)
                or len(set(selec))!=len(selec) or not set(selec)<=cs):
            return False
        asignadas=set(listado)-cs
        previo=next((e for e in reversed(eventos[pos+1:]) if e.tipo=="eleccion_resuelta"
                     and e.jugador==j and e.datos.get("clave")==f"mirar_destino:{j}:0:cementerio"),None)
        if (previo is None or previo.destinatarios_privados!=(j,) or set(previo.datos.get("eleccion",()))!=asignadas):
            return False
        resto=cs-set(selec)
        if len(acciones)!=len(resto) or any(a.tipo is not A.ELEGIR_ORDEN for a in acciones) or {a.uid for a in acciones}!=resto:
            return False
        descriptor="orden_mirada_piedra"
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"ordenar_mirada_piedra","siguiente":refs[a.uid]}))
    else:return False
    fichas=[]
    for c in cartas:
        imp=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":imp.nombre,"tipo":imp.tipo.value,"numero":imp.numero,
             "edicion":g.db.ediciones.get(imp.edicion_id,{}).get("slug"),"texto_impreso":imp.habilidad[:680],
             "seleccionable":c.uid in cs and c.uid not in selec})
    d.extra["eleccion"]={"tipo":descriptor,"fuente":d.vista.por_uid[f.uid],"castillo_publico":dueno,
        "cartas_miradas":fichas,"seleccionadas":[refs[u] for u in selec],
        "minimo":p.minimo,"maximo":p.maximo}
    d.alcance="laboratorio_estricto_piedra_2162"
    return True


def _mirada_destinos_renfield(g,j,p,d,acciones):
    """Locura #1012: solo el actor de E, hasta tres cartas y su destino privado."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or not p.privada or p.minimo!=1 or p.maximo!=1
            or d.menu or not acciones or not g.en_curso
            or p.candidatos_etiquetas or p.orden_etiquetas or p.eleccion_uids):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.coste_pagado is None or m.controlador!=j):
        return False
    c=g._buscar_instancia(m.uid)
    if impresion(g,c)!=("dracula","1012") or c.identidad_copia!=m.identidad_copia:
        return False
    efectivos=g._pasos_previstos(m)
    if len(efectivos)!=1 or efectivos[0].get("v")!="mirar":
        return False
    q=efectivos[0].get("params") or {}
    lado=q.get("de")
    if lado not in {"propio","rival"} or q!={"n":3,"zona":"castillo","de":lado,
            "destinos":["mano_o_destierro"]*3}:
        return False
    dueno=j if lado=="propio" else 1-j
    visto=next((e for e in reversed(g.log.events)
                if e.tipo=="mirar_resuelto" and e.jugador==j),None)
    if (visto is None or visto.destinatarios_privados!=(j,) or visto.datos.get("dueno_zona")!=dueno
            or visto.datos.get("zona")!="castillo"):
        return False
    uids=tuple(visto.datos.get("uids",()))
    miradas=[inst for inst in g.state.jugadores[dueno].castillo if puede_interactuar(inst)][:3]
    if (not 1<=len(uids)<=3 or tuple(x.uid for x in miradas)!=uids or len(set(uids))!=len(uids)
            or len(uids)!=visto.datos.get("cantidad") or any(x.def_id<0 for x in miradas)):
        return False
    def ficha(inst):
        imp=g.db.get(inst.def_id)
        return {"ref":f"rn{uids.index(inst.uid)+1}","nombre":imp.nombre,
                "tipo":imp.tipo.value,"numero":imp.numero,
                "edicion":g.db.ediciones.get(imp.edicion_id,{}).get("slug"),
                "coste_impreso":imp.coste_oro,"texto_impreso":texto_impreso_efectivo(g,imp)[:680]}
    ctx={"tipo":"repartir_mirada_renfield","castillo_publico":lado}
    if p.tipo.value=="cartas" and p.parametro=="mirar_mano_o_destierro":
        inde=next((i for i in range(3) if p.clave==f"mirar_destino:{j}:{i}:mano_o_destierro"),None)
        cant=set(p.candidatos)
        if (inde is None or len(uids)-inde!=len(cant) or len(cant)!=len(p.candidatos)
                or not cant or not cant<=set(uids) or len(acciones)!=len(cant)
                or any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in cant
                       for a in acciones)):
            return False
        fichas={ins.uid:ficha(ins) for ins in miradas if ins.uid in cant}
        ctx.update(paso="elegir_carta",candidatas=list(fichas.values()),minimo=1,maximo=1)
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_carta_mirada","carta_mirada":fichas[a.uids[0]]["ref"]}))
    elif p.tipo.value=="opcion" and p.parametro=="mirar_destino_compuesto":
        cap=(p.contexto_paso_pendiente or {}).get("captura_destino_mirado",())
        if (len(cap)!=4 or cap[0] not in uids or cap[2]!=dueno or type(cap[3]) is not int
                or not 0<=cap[3]<len(uids) or p.clave!=f"mirar_destino_compuesto:{j}:{cap[3]}"
                or tuple(p.opciones)!=("mano","destierro")
                or len(acciones)!=2 or {a.eleccion for a in acciones}!={"mano","destierro"}
                or any(a.tipo is not A.ELEGIR_OPCION for a in acciones)):
            return False
        inst=next(x for x in miradas if x.uid==cap[0])
        if type(cap[1]) is not int or inst.identidad_copia!=cap[1]:
            return False
        chica=ficha(inst)
        ctx.update(paso="elegir_destino",candidatas=[chica],minimo=1,maximo=1)
        for a in acciones:
            d.menu.append(d.emitir(a,{"tipo":"elegir_destino_mirada",
                                     "carta_mirada":chica["ref"],"destino":a.eleccion}))
    else:
        return False
    d.extra["eleccion"]=ctx
    d.alcance="laboratorio_estricto_renfield_1012"
    return True


def _mirada_karakorum_revelaciones(g,j,p,d,acciones):
    """Solo reparto Mano autorizado de #1177 y #1228, en su E actual."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
            or not p.privada or p.tipo.value!="cartas" or p.parametro!="mirar_mano"
            or p.minimo!=1 or p.maximo!=1 or p.n!=1 or p.eleccion_uids
            or p.candidatos_etiquetas or p.orden_etiquetas or d.menu
            or not acciones or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or len(m.programa)!=1
            or g._marco_por_id(m.id) is not m):
        return False
    f=g._buscar_instancia(m.fuente)
    if (f is None or f.identidad_copia!=m.identidad or f.jugador_de_juego!=j
            or f.uid not in d.vista.por_uid):
        return False
    imp=impresion(g,f)
    if (imp==("dracula","1177") and m.tipo=="activada"
            and m.clave=="activada:karakorum_mirar_tantas_como_aliados"
            and f.zona is Z.LINEA_APOYO):
        etiqueta="karakorum_1177"
        efecto={"v":"mirar","params":{"n":{"tipo":"conteo","filtro":"aliado","a":"propio"},
                "zona":"castillo","de":"propio","destinos":["mano","mano"],"barajar_resto":True}}
        if m.programa[0]!=efecto:
            return False
        ranuras=2
    elif (imp==("dracula","1228") and m.tipo=="disparada"
            and m.clave=="etb:mirar3_mano_barajar_resto"
            and f.zona is Z.RESERVA_ORO):
        etiqueta="revelaciones_1228"
        efecto={"v":"mirar","params":{"n":3,"zona":"castillo","de":"propio",
                "destinos":["mano"],"barajar_resto":True}}
        prog=m.programa[0]
        if (prog.get("clave")!=m.clave or prog.get("evento")!="etb" or
                prog.get("op")!="secuencia" or prog.get("pasos")!=[efecto]):
            return False
        ranuras=1
    else:
        return False
    indice=next((i for i in range(ranuras)
                 if p.clave==f"mirar_destino:{j}:{i}:mano"),None)
    if indice is None:
        return False
    # Current authorization is a contiguous private receipt. For slot 1
    # exactly one preceding completed choice must belong to this inspection.
    # No past look, other seat or unrelated continuation can reopen it.
    eventos=g.log.events
    pos=next((i for i in range(len(eventos)-1,-1,-1)
              if eventos[i].tipo=="mirar_resuelto"),None)
    if pos is None:
        return False
    visto=eventos[pos]
    if (visto.jugador!=j or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids",()))
    if (len(uids)<2+indice or len(set(uids))!=len(uids)
            or visto.datos.get("cantidad")!=len(uids)
            or (ranuras==1 and len(uids)>3) or pos<len(uids)):
        return False
    for i,ev in enumerate(eventos[pos-len(uids):pos]):
        if (ev.tipo!="mirar_carta" or ev.jugador!=j or ev.destinatarios_privados!=(j,)
                or ev.datos.get("uid")!=uids[i] or ev.datos.get("dueno_zona")!=j
                or ev.datos.get("zona_origen")!=Z.CASTILLO.value or ev.datos.get("posicion")!=i):
            return False
    anteriores=eventos[pos+1:]
    from myl.engine.actions import Action
    # El árbitro conserva un par privado acción/resolución por ranura.
    if len(anteriores)!=2*indice:
        return False
    usados=set()
    for i in range(indice):
        accion,ev=anteriores[2*i:2*i+2]
        eleccion=ev.datos.get("eleccion",())
        if (ev.tipo!="eleccion_resuelta" or ev.jugador!=j or ev.destinatarios_privados!=(j,)
                or ev.datos.get("clave")!=f"mirar_destino:{j}:{i}:mano"
                or len(eleccion)!=1 or eleccion[0] not in uids or eleccion[0] in usados
                or accion.tipo!="accion" or accion.jugador!=j or accion.destinatarios_privados!=(j,)
                or accion.datos.get("acc")!=str(Action.elegir_cartas(tuple(eleccion)))):
            return False
        usados.add(eleccion[0])
    # All moves are deferred by _continuar_destinos_mirados until resolution;
    # compare the complete authorized prefix, not any later deck cards.
    miradas=[c for c in g.state.jugadores[j].castillo if puede_interactuar(c)][:len(uids)]
    if (tuple(c.uid for c in miradas)!=uids
            or any(c.zona is not Z.CASTILLO or c.owner!=j or c.def_id<0 for c in miradas)):
        return False
    candidatas=tuple(p.candidatos)
    if candidatas!=tuple(u for u in uids if u not in usados):
        return False
    if (len(acciones)!=len(candidatas) or
            any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 for a in acciones)):
        return False
    filas={a.uids[0]:a for a in acciones}
    if set(filas)!=set(candidatas):
        return False
    # Only current eligible cards, no public order or cards of prior slots.
    # Sort printed identity; opaque local refs live only for this Decision.
    cartas=[x for x in miradas if x.uid in filas]
    cartas.sort(key=lambda x:(g.db.get(x.def_id).nombre.casefold(),
                  str(g.db.get(x.def_id).numero),x.uid))
    refs={x.uid:f"mr41_{i}" for i,x in enumerate(cartas,1)}
    if set(refs)&set(d.vista.por_uid) or set(refs.values())&set(d.vista.por_ref):
        return False
    fichas=[]
    for x in cartas:
        c=g.db.get(x.def_id)
        fichas.append({"ref":refs[x.uid],"nombre":c.nombre,"tipo":c.tipo.value,
                "numero":c.numero,"edicion":g.db.ediciones.get(c.edicion_id,{}).get("slug"),
                "texto_impreso":texto_impreso_efectivo(g,c)[:680],"coste_impreso":c.coste_oro,
                "fuerza_impresa":c.fuerza})
    # Local reverse mapping supports exact action proposals only during
    # this decision. No modification to proyectar_asiento or base view.
    d.vista.por_uid.update(refs)
    d.vista.por_ref.update({r:u for u,r in refs.items()})
    d.extra["eleccion"]={"tipo":f"mirada_{etiqueta}","fuente":d.vista.por_uid[f.uid],
        "ranura":indice+1,"destino":"mano","candidatas":fichas,
        "minimo":1,"maximo":1,"orden":"sin orden indicado; baraja el resto"}
    for x in cartas:
        d.menu.append(d.emitir(filas[x.uid],{"tipo":"elegir_carta_mirada",
                 "carta_mirada":refs[x.uid],"destino":"mano"}))
    d.alcance=f"laboratorio_estricto_mirada_{etiqueta}"
    return True


def _mirada_murcielagos_caos_1118(g,j,p,d,acciones):
    """Strict E only: two own looked cards to hand, order remaining to top."""
    from itertools import islice
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoJugada
    from myl.engine.actions import Action
    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or g.quien_decide()!=j
            or p.candidatos_etiquetas or p.orden_etiquetas or d.menu
            or not acciones or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.coste_pagado is None or m.controlador!=j
            or g._marco_por_id(m.id) is not m):
        return False
    f=g._buscar_instancia(m.uid)
    if (f is None or impresion(g,f)!=("dracula","1118")
            or f.identidad_copia!=m.identidad_copia or f.uid not in d.vista.por_uid):
        return False
    efecto={"v":"mirar","params":{"n":6,"zona":"castillo","de":"propio",
            "destinos":["mano","mano"],"barajar_resto":False}}
    if g._pasos_previstos(m)!=[efecto]:
        return False
    orden=(p.tipo.value=="orden" and p.clave==f"mirar_orden_resto:{j}:{j}"
           and p.parametro=="orden_mirado")
    indice=next((i for i in range(2) if p.clave==f"mirar_destino:{j}:{i}:mano"),None)
    if not orden and (indice is None or p.tipo.value!="cartas" or not p.privada
            or p.parametro!="mirar_mano" or p.minimo!=1 or p.maximo!=1
            or p.n!=1 or p.eleccion_uids):
        return False
    # Last receipt, own actor and exact prefix. Read only allowed top six.
    evs=g.log.events
    pos=next((i for i in range(len(evs)-1,-1,-1) if evs[i].tipo=="mirar_resuelto"),None)
    if pos is None:return False
    visto=evs[pos]
    if (visto.jugador!=j or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids",()))
    miradas=tuple(islice((x for x in g.state.jugadores[j].castillo if puede_interactuar(x)),6))
    if (not 1<=len(uids)<=6 or len(set(uids))!=len(uids)
            or visto.datos.get("cantidad")!=len(uids) or pos<len(uids)
            or tuple(x.uid for x in miradas)!=uids
            or any(x.zona is not Z.CASTILLO or x.owner!=j or x.def_id<0 for x in miradas)):
        return False
    for i,ev in enumerate(evs[pos-len(uids):pos]):
        if (ev.tipo!="mirar_carta" or ev.jugador!=j or ev.destinatarios_privados!=(j,)
                or ev.datos.get("uid")!=uids[i] or ev.datos.get("dueno_zona")!=j
                or ev.datos.get("zona_origen")!=Z.CASTILLO.value or ev.datos.get("posicion")!=i):
            return False
    # Private contiguous transcript: exactly one pair per completed hand
    # slot, plus each partial ordering choice. No unrelated look can reopen.
    nmano=2 if orden else indice
    parc=tuple(p.eleccion_uids) if orden else ()
    resto0=tuple(p.candidatos)
    siguientes=evs[pos+1:]
    if len(siguientes)!=2*(nmano+len(parc)):
        return False
    usados=set()
    def privado(ev):
        return ev.jugador==j and ev.destinatarios_privados==(j,)
    for i in range(nmano):
        accion,ev=siguientes[2*i:2*i+2]
        elegidos=ev.datos.get("eleccion",())
        if (not privado(accion) or not privado(ev) or accion.tipo!="accion"
                or ev.tipo!="eleccion_resuelta" or ev.datos.get("clave")!=f"mirar_destino:{j}:{i}:mano"
                or len(elegidos)!=1 or elegidos[0] not in uids or elegidos[0] in usados
                or accion.datos.get("acc")!=str(Action.elegir_cartas(tuple(elegidos)))):
            return False
        usados.add(elegidos[0])
    if resto0!=tuple(u for u in uids if u not in usados):
        return False
    if orden:
        if (len(resto0)<2 or p.minimo!=p.maximo or p.maximo!=len(resto0)
                or p.n!=len(resto0) or len(parc)>=len(resto0)
                or len(set(parc))!=len(parc) or not set(parc)<=set(resto0)):
            return False
        for i,uid in enumerate(parc):
            a,e=siguientes[2*(nmano+i):2*(nmano+i)+2]
            if (not privado(a) or not privado(e) or a.tipo!="accion"
                    or a.datos.get("acc")!=str(Action.elegir_orden(uid))
                    or e.tipo!="eleccion_parcial" or e.datos.get("clave")!=p.clave
                    or tuple(e.datos.get("elegidas",()))!=parc[:i+1]
                    or e.datos.get("faltan")!=len(resto0)-i-1):
                return False
    restante=set(resto0)-set(parc)
    if len(acciones)!=len(restante):return False
    if orden:
        if any(a.tipo is not A.ELEGIR_ORDEN or a.uid not in restante for a in acciones):return False
        filas={a.uid:a for a in acciones}
    else:
        if any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
               or a.uids[0] not in restante for a in acciones):return False
        filas={a.uids[0]:a for a in acciones}
    if set(filas)!=restante:return False
    # References exist in this Decision only. Already assigned hand slots
    # are omitted; partial ordering selections retained for actor feedback.
    cartas=[x for x in miradas if x.uid in resto0]
    refs={x.uid:f"mc1118_{i}" for i,x in enumerate(cartas,1)}
    if set(refs)&set(d.vista.por_uid) or set(refs.values())&set(d.vista.por_ref):
        return False
    fichas=[]
    for x in cartas:
        defn=g.db.get(x.def_id)
        fichas.append({"ref":refs[x.uid],"nombre":defn.nombre,"tipo":defn.tipo.value,
             "numero":defn.numero,"edicion":g.db.ediciones.get(defn.edicion_id,{}).get("slug"),
             "texto_impreso":texto_impreso_efectivo(g,defn)[:680],"coste_impreso":defn.coste_oro,
             "fuerza_impresa":defn.fuerza})
    d.vista.por_uid.update(refs)
    d.vista.por_ref.update({r:u for u,r in refs.items()})
    destino="tope" if orden else "mano"
    d.extra["eleccion"]={"tipo":"mirada_murcielagos_caos_1118",
        "fuente":d.vista.por_uid[f.uid],"destino":destino,"candidatas":fichas,
        "seleccionadas":[refs[u] for u in parc],"minimo":p.minimo,"maximo":p.maximo}
    if orden:
        d.extra["eleccion"]["sentido_tope"]="la primera sera la proxima en robar"
    else:
        d.extra["eleccion"]["ranura"]=indice+1
    for u in resto0:
        if u in filas:
            d.menu.append(d.emitir(filas[u],{"tipo":"ordenar_carta_mirada" if orden else "elegir_carta_mirada",
                                          "carta_mirada":refs[u],"destino":destino}))
    d.alcance="laboratorio_estricto_mirada_murcielagos_caos_1118"
    return True


def _mirada_ianthe_1216(g,j,p,d,acciones):
    """Solo seleccion y orden privados de la activada #1216 durante E."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or p.jugador_programa not in (None,j)
            or not g.elecciones or g.elecciones[0] is not p or d.menu
            or p.candidatos_etiquetas or p.orden_etiquetas or not acciones or not g.en_curso):
        return False
    marco=g.en_curso[-1]
    if (not isinstance(marco,MarcoHabilidad) or not marco.en_e or marco.cancelada
            or marco.tipo!="activada" or marco.controlador!=j or len(marco.programa)!=1):
        return False
    clave=marco.clave
    fuente=g._buscar_instancia(marco.fuente)
    if (fuente is None or fuente.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)
            or fuente.jugador_de_juego!=j or fuente.identidad_copia!=marco.identidad
            or fuente.uid not in d.vista.por_uid):
        return False
    imp=impresion(g,fuente)
    if clave!="activada:ianthe_mirar_tres_y_ordenar" or imp!=("dracula","1216"):
        return False
    extremo, etiqueta="tope","ianthe_1216"
    if not p.privada and not (p.tipo.value=="orden"
                and p.clave==f"mirar_orden_resto:{j}:{j}" and p.parametro=="orden_mirado"):
        return False
    efecto={"v":"mirar","params":{"n":3,"zona":"castillo","de":"propio",
            "destinos":["mano"],"barajar_resto":False}}
    if marco.programa[0]!=efecto:
        return False
    visto=next((e for e in reversed(g.log.events)
                if e.tipo=="mirar_resuelto" and e.jugador==j),None)
    if (visto is None or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids",()))
    disponibles=[c for c in g.state.jugadores[j].castillo if puede_interactuar(c)]
    miradas=disponibles[:3]
    if (not 1<=len(uids)<=3 or tuple(c.uid for c in miradas)!=uids
            or len(set(uids))!=len(uids) or visto.datos.get("cantidad")!=len(uids)
            or any(c.zona is not Z.CASTILLO or c.def_id<0 for c in miradas)):
        return False
    candidatos=tuple(p.candidatos)
    elegidos=tuple(p.eleccion_uids)
    if (not candidatos or len(candidatos)!=len(set(candidatos))
            or not set(candidatos)<=set(uids) or not set(elegidos)<=set(candidatos)):
        return False
    reglas={
        ("cartas",f"mirar_destino:{j}:0:mano","mirar_mano"):("mano",len(uids)),
        ("orden",f"mirar_orden_resto:{j}:{j}","orden_mirado"):(extremo,len(uids)-1),
    }
    reg=reglas.get((p.tipo.value,p.clave,p.parametro))
    if reg is None or reg[1]!=len(candidatos):
        return False
    destino,_=reg
    resto=set(candidatos)-set(elegidos)
    orden=destino==extremo
    if orden:
        if p.minimo!=p.maximo or p.maximo!=len(candidatos) or len(resto)!=len(acciones):
            return False
        if any(a.tipo is not A.ELEGIR_ORDEN or a.uid not in resto for a in acciones):
            return False
    else:
        if p.minimo!=1 or p.maximo!=1 or elegidos or len(candidatos)!=len(acciones):
            return False
        if any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in resto for a in acciones):
            return False
    refs={u:f"m{i}" for i,u in enumerate(uids,1)}
    fichas=[]
    for c in miradas:
        if c.uid not in candidatos:
            continue
        ficha=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":ficha.nombre,"tipo":ficha.tipo.value,
           "numero":ficha.numero,"edicion":g.db.ediciones.get(ficha.edicion_id,{}).get("slug"),
           "texto_impreso":texto_impreso_efectivo(g,ficha)[:680],"coste_impreso":ficha.coste_oro,"fuerza_impresa":ficha.fuerza})
    filas={a.uid if orden else a.uids[0]:a for a in acciones}
    if set(filas)!=resto:
        return False
    d.extra["eleccion"]={"tipo":f"mirada_{etiqueta}","fuente":d.vista.por_uid[fuente.uid],
        "destino":destino,"candidatas":fichas,"seleccionadas":[refs[u] for u in elegidos],
        "minimo":p.minimo,"maximo":p.maximo}
    d.extra["eleccion"]["sentido_tope"]="la primera sera la proxima en robar"
    for u in uids:
        if u in filas:
            f={"tipo":f"{'ordenar' if orden else 'asignar'}_mirada_{etiqueta}",
               "carta_mirada":refs[u],"destino":destino}
            d.menu.append(d.emitir(filas[u],f))
    d.alcance=f"laboratorio_estricto_mirada_{etiqueta}"
    return True



def _mirada_sarcofago_impio(g,j,p,d,acciones):
    """Emite exclusivamente dos impresiones autorizadas con mirada de Castillo propio."""
    from myl.engine.cards import puede_interactuar
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or d.menu
            or p.candidatos_etiquetas or p.orden_etiquetas or not acciones or not g.en_curso):
        return False
    marco=g.en_curso[-1]
    if (not isinstance(marco,MarcoHabilidad) or not marco.en_e or marco.cancelada
            or marco.tipo!="disparada" or marco.controlador!=j or len(marco.programa)!=1):
        return False
    clave=marco.clave
    fuente=g._buscar_instancia(marco.fuente)
    if (fuente is None or fuente.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)
            or fuente.jugador_de_juego!=j or fuente.identidad_copia!=marco.identidad
            or fuente.uid not in d.vista.por_uid):
        return False
    imp=impresion(g,fuente)
    if clave=="etb:sarcofago_mira_fondo" and imp==("dracula","1034"):
        extremo, etiqueta="fondo","sarcofago_impio"
        extra={"devolver_resto_al_fondo":True,"motivo":etiqueta}
    elif clave=="etb:signo_amarillo_mirar_cuatro" and imp in _TITANES_SIGNO_AMARILLO:
        extremo, etiqueta="tope","signo_amarillo"
        extra={"barajar_resto":False,"motivo":etiqueta}
    else:
        return False
    # El selector de orden al tope usa privada=False en el motor. Aquí toda
    # identidad mirada sigue privada por asiento, incluso al ordenar.
    if not p.privada and not (etiqueta=="signo_amarillo" and p.tipo.value=="orden"
                and p.clave==f"mirar_orden_resto:{j}:{j}" and p.parametro=="orden_mirado"):
        return False
    prog=marco.programa[0]
    efecto={"v":"mirar","params":{"n":4,"zona":"castillo","de":"propio",
            "destinos":["mano","cementerio"],"extremo":extremo,**extra}}
    if (prog.get("clave")!=clave or prog.get("evento")!="etb" or prog.get("op")!="secuencia"
            or prog.get("pasos")!=[efecto]):
        return False
    visto=next((e for e in reversed(g.log.events)
                if e.tipo=="mirar_resuelto" and e.jugador==j),None)
    if (visto is None or visto.destinatarios_privados!=(j,)
            or visto.datos.get("zona")!="castillo" or visto.datos.get("dueno_zona")!=j):
        return False
    uids=tuple(visto.datos.get("uids",()))
    disponibles=[c for c in g.state.jugadores[j].castillo if puede_interactuar(c)]
    miradas=disponibles[-4:] if extremo=="fondo" else disponibles[:4]
    minimo_mirada=2 if etiqueta=="sarcofago_impio" else 1
    if (not minimo_mirada<=len(uids)<=4 or tuple(c.uid for c in miradas)!=uids
            or len(set(uids))!=len(uids) or visto.datos.get("cantidad")!=len(uids)
            or any(c.zona is not Z.CASTILLO or c.def_id<0 for c in miradas)):
        return False
    candidatos=tuple(p.candidatos)
    elegidos=tuple(p.eleccion_uids)
    if (not candidatos or len(candidatos)!=len(set(candidatos))
            or not set(candidatos)<=set(uids) or not set(elegidos)<=set(candidatos)):
        return False
    reglas={
        ("cartas",f"mirar_destino:{j}:0:mano","mirar_mano"):("mano",len(uids)),
        ("cartas",f"mirar_destino:{j}:1:cementerio","mirar_cementerio"):("cementerio",len(uids)-1),
        ("orden",f"mirar_orden_resto:{j}:{j}","orden_mirado"):(extremo,len(uids)-2),
    }
    reg=reglas.get((p.tipo.value,p.clave,p.parametro))
    if reg is None or reg[1]!=len(candidatos):
        return False
    destino,_=reg
    resto=set(candidatos)-set(elegidos)
    orden=destino==extremo
    if orden:
        if p.minimo!=p.maximo or p.maximo!=len(candidatos) or len(resto)!=len(acciones):
            return False
        if any(a.tipo is not A.ELEGIR_ORDEN or a.uid not in resto for a in acciones):
            return False
    else:
        if p.minimo!=1 or p.maximo!=1 or elegidos or len(candidatos)!=len(acciones):
            return False
        if any(a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in resto for a in acciones):
            return False
    refs={u:f"m{i}" for i,u in enumerate(uids,1)}
    fichas=[]
    for c in miradas:
        if c.uid not in candidatos:
            continue
        ficha=g.db.get(c.def_id)
        fichas.append({"ref":refs[c.uid],"nombre":ficha.nombre,"tipo":ficha.tipo.value,
           "numero":ficha.numero,"edicion":g.db.ediciones.get(ficha.edicion_id,{}).get("slug"),
           "texto_impreso":texto_impreso_efectivo(g,ficha)[:680],"coste_impreso":ficha.coste_oro,"fuerza_impresa":ficha.fuerza})
    filas={a.uid if orden else a.uids[0]:a for a in acciones}
    if set(filas)!=resto:
        return False
    d.extra["eleccion"]={"tipo":f"mirada_{etiqueta}","fuente":d.vista.por_uid[fuente.uid],
        "destino":destino,"candidatas":fichas,"seleccionadas":[refs[u] for u in elegidos],
        "minimo":p.minimo,"maximo":p.maximo}
    if extremo=="fondo":
        d.extra["eleccion"]["sentido_fondo"]="de mas cerca del tope a mas al fondo"
    else:
        d.extra["eleccion"]["sentido_tope"]="la primera sera la proxima en robar"
    for u in uids:
        if u in filas:
            f={"tipo":f"{'ordenar' if orden else 'asignar'}_mirada_{etiqueta}",
               "carta_mirada":refs[u],"destino":destino}
            d.menu.append(d.emitir(filas[u],f))
    d.alcance=f"laboratorio_estricto_mirada_{etiqueta}"
    return True


def _selector_chakram_mano(g,j,p,d,acciones):
    """Solo el asiento que resuelve #2248 recibe los blancos del veto."""
    from myl.engine.cards import CardType
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or not p.privada or d.menu or not acciones
            or p.tipo.value!="cartas" or p.parametro!="seleccion"
            or p.clave!=f"prohibir_mano_rival:{j}" or p.minimo!=1 or p.maximo!=1
            or p.eleccion_uids or p.candidatos_etiquetas or p.orden_etiquetas or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.tipo!="activada"
            or m.clave!="activada:chakram_prohibe_carta_oponente" or len(m.programa)!=2):
        return False
    pri,seg=m.programa
    parametros=pri.get("params") or {}
    if (pri.get("v")!="prohibir_jugar_de_mano_rival" or parametros.get("n")!=1
            or parametros.get("filtro")!="no_oro"
            or parametros.get("duracion") not in ("turno","proximo_turno_propio")
            or seg.get("v")!="robar" or (seg.get("params") or {}).get("n")!=1):
        return False
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or fuente.uid not in d.vista.por_uid or fuente.identidad_copia!=m.identidad
            or impresion(g,fuente)!=("libertadores","2248") or fuente.zona is not Z.LINEA_APOYO
            or fuente.jugador_de_juego!=j):
        return False
    rival=1-j
    if (not g.mano_publica_de(rival) and g.prohibicion_mirar(j,rival,"mano") is not None):
        return False
    fichas={}
    for c in g.state.jugadores[rival].mano:
        if c.owner!=rival or c.zona is not Z.MANO or c.def_id<0 or not c.puede_interactuar():
            continue
        base=g.db.get(c.def_id)
        if base.tipo is CardType.ORO:
            continue
        fichas[c.uid]={"nombre":base.nombre,"tipo":base.tipo.value,"numero":base.numero,
            "edicion":g.db.ediciones.get(base.edicion_id,{}).get("slug"),"texto_impreso":texto_impreso_efectivo(g,base)[:680],
            "coste_impreso":base.coste_oro}
    if not fichas or len(fichas)!=len(p.candidatos) or set(fichas)!=set(p.candidatos):
        return False
    por_uid={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1 or a.uids[0] not in fichas
                or a.uids[0] in por_uid):
            return False
        por_uid[a.uids[0]]=a
    if set(por_uid)!=set(fichas):
        return False
    orden=sorted(fichas,key=lambda u:(fichas[u]["nombre"].casefold(),str(fichas[u]["edicion"]),
        str(fichas[u]["numero"]),u))
    refs={u:f"ch{i}" for i,u in enumerate(orden,1)}
    d.extra["eleccion"]={"tipo":"chakram_nombrar_veto","fuente":d.vista.por_uid[fuente.uid],
        "minimo":1,"maximo":1,"candidatas":[{"ref":refs[u],**fichas[u]} for u in orden],
        "operacion":"vetar_por_nombre_una_carta_no_oro"}
    for u in orden:
        d.menu.append(d.emitir(por_uid[u],{"tipo":"elegir_carta_veto_chakram","cartas":[refs[u]]}))
    d.alcance="laboratorio_estricto_chakram_2248"
    return True


def _busqueda_mordida_castillo_rival_e(g,j,p,d,acciones):
    """Mordida #1015: only the actor's authorized copy-search in E."""
    from myl.engine.marcos import MarcoJugada
    from myl.engine.filtros import clave_nombre
    if (p is None or p.tipo.value!="cartas" or not p.privada
            or p.jugador!=j or p.jugador_programa!=j or g.quien_decide()!=j
            or p.parametro!="seleccion" or p.clave!=f"buscar:{j}:castillo_rival"
            or p.dueno_castillo!=1-j or p.destino!="destierro"
            or p.candidatos_etiquetas or p.orden_etiquetas or p.reparto_castillo_lab is not None
            or not p.revelar_busqueda_filtrada or not p.barajar_castillo_despues
            or (p.minimo,p.n,p.maximo)!=(0,1,1)
            or p.paso_pendiente is not None or p.al_resolver is None
            or d.menu or not acciones or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None):
        return False
    c=g._buscar_instancia(m.uid)
    if (c is None or impresion(g,c)!=("dracula","1015") or c.zona is not Z.DESTIERRO
            or c.uid not in d.vista.por_uid or c.identidad_copia!=m.identidad_copia):
        return False
    pasos=g._pasos_previstos(m)
    # Exact single prior effect and named copy search, not any other lookup.
    claves={f"mordida_blanco_{verbo}_{lado}":verbo for verbo in ("barajar","desterrar")
             for lado in ("propio","rival")}
    if len(m.objetivos)!=1:return False
    capt=m.objetivos[0];ref=capt.get("ref");uid=capt.get("uid")
    if ref not in claves or type(uid) is not int:return False
    k="mordida_carta"
    buscas=[]
    for i,x in enumerate(pasos):
        if x.get("v")=="buscar":buscas.append(i)
    if len(buscas)!=1 or buscas[0]<3:return False
    i=buscas[0];a,verbo,b=pasos[i-3:i];q=pasos[i].get("params") or {}
    if (a!={"op":"registro_pasos","accion":"abrir","clave":k}
            or b!={"op":"registro_pasos","accion":"cerrar","clave":k}
            or verbo.get("v")!=claves[ref]
            or ((verbo.get("params") or {}).get("carta") or {}).get("ref")!=ref
            or q.get("n")!=1 or q.get("destino")!="destierro"
            or list(q.get("origenes") or ())!=["castillo_propio","castillo_rival"]
            or q.get("nombre_de_paso")!={"paso":k} or q.get("filtro") is not None):
        return False
    registro=g._registros_pasos.get((c.uid,k))
    if not isinstance(registro,dict) or registro.get("abierto") is not False:return False
    movs=registro.get("movs") or []
    if not movs or movs[0].get("uid")!=uid:return False
    # Prior target was public in A, registered as actually moved by this spell.
    # It may be hidden NOW; never serialize its UID or current location/handle.
    blanco=g._buscar_instancia(uid)
    if blanco is None or blanco.def_id<0 or not Z(movs[0]["de"]).en_juego:return False
    nombre=clave_nombre(g.state.nombre_de(blanco));lado=1-j
    castillo=g.state.jugadores[lado].castillo
    if len(p.origenes)!=1 or p.origenes[0] is not castillo:return False
    # Validate only candidates the arbiter permits; do not enumerate other cards
    # or inspect an unauthorized hand/deck. Emitter's opaque refs are unordered.
    candidatas=set(p.candidatos)
    for u in candidatas:
        x=g._buscar_instancia(u)
        if (x is None or x.uid==uid or x.def_id<0 or x.owner!=lado
                or x.zona is not Z.CASTILLO or not any(x is y for y in castillo)
                or clave_nombre(g.db.get(x.def_id).nombre)!=nombre):return False
    if not candidatas:return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,
        prefijo="mv",alcance="laboratorio_estricto_mordida_castillo_rival_1015",
        contexto={"tipo":"buscar_copia_mordida_castillo_rival","fuente":d.vista.por_uid[c.uid],
                  "castillo_publico":"rival","operacion":"buscar_y_desterrar",
                  "destino_indicado":"Destierro de su propietario"})


def _modo_abadia_salida_e_1048(g,j,p,d,a):
    """Only the authorized live E choice after Abadia's exit draw."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or p.tipo.value!="opcion" or p.parametro!="elige" or p.privada
            or p.clave!="abadia_carfax_baraja_o_desterrar" or p.candidatos
            or p.opciones!=("barajar","desterrar") or a.tipo is not A.ELEGIR_OPCION
            or a.eleccion not in p.opciones or not g.en_curso):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j or m.clave!="salida:abadia_carfax_roba_y_baraja"):
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None or impresion(g,c)!=("dracula","1048"):
        return None
    paso=p.paso_pendiente or {}
    if (paso.get("op")!="elegir_entre" or paso.get("clave")!=p.clave
            or [x.get("clave") for x in paso.get("opciones",[])]!=["barajar","desterrar"]
            or [x.get("pasos") for x in paso.get("opciones",[])]!=[
                [{"v":"barajar","params":{"n":1,"objetivo":"mano","quien_elige":"dueno"}}],
                [{"v":"desterrar","params":{"n":1,"zonas":["mano"],"a":"controlador"}}]]):
        return None
    d.extra.setdefault("eleccion",{"tipo":"modo_abadia_salida_en_e"})
    return {"tipo":"elegir_opcion","operacion":a.eleccion,
            "descripcion":("Baraja" if a.eleccion=="barajar" else "Destierra")+" una carta de tu Mano."}



def _ballesta_orp3178_busca_marco(g,j,p,d):
    # Right to inspect is granted only by THIS resolved, live ability and the
    # exact mode. A card name, loose key or arbitrary Buscar does not suffice.
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.jugador!=j or p.jugador_programa!=j
            or not p.privada or g.quien_decide()!=j
            or not g.elecciones or g.elecciones[0] is not p or not g.en_curso):
        return None
    m=g.en_curso[-1]
    clave="dano_combate:ballesta_abismal_modal"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or not m.en_e
            or m.cancelada or m.controlador!=j or m.clave!=clave):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("onyria","3178")
            or c.uid not in d.vista.por_uid or not c.zona.en_juego
            or c.jugador_de_juego!=j or c.identidad_copia!=m.identidad):
        return None
    if _ony_menu27_raiz(g,c,clave) is None:
        return None
    pasos=g._pasos_previstos(m)
    esperado=[{"v":"buscar","params":{"n":3,"destino":"destierro",
              "origenes":["castillo_propio","castillo_rival"]}}]
    if pasos!=esperado:return None
    return c


def _modo_ballesta_orp3178_origen(g,j,p,d,a):
    c=_ballesta_orp3178_busca_marco(g,j,p,d)
    etiquetas={"castillo_propio":"propio","castillo_rival":"rival"}
    if (c is None or p.tipo.value!="opcion" or p.parametro!="origen"
            or p.clave!=f"buscar_origen:{j}" or p.candidatos
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not p.opciones or not set(p.opciones)<=etiquetas.keys()):
        return None
    paso=p.paso_pendiente or {}
    q=paso.get("params") or {}
    cantidad=q.get("n")
    if (paso.get("v")!="buscar" or q.get("fuente") is not c
            or type(cantidad) is not int or not 1<=cantidad<=3
            or q.get("destino")!="destierro" or q.get("filtro") is not None):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elige_castillo_ballesta_en_e",
                                   "fuente":ref,"cantidad_maxima":cantidad})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"Busca hasta "+str(cantidad)+" cartas en el Castillo "
                          +etiquetas[a.eleccion]+" y Destierralas; puedes fallar la busqueda."}


def _busqueda_ballesta_orp3178_e(g,j,p,d,acciones):
    c=_ballesta_orp3178_busca_marco(g,j,p,d)
    if (c is None or p.tipo.value!="cartas" or p.parametro!="seleccion"
            or p.destino!="destierro" or p.candidatos_etiquetas or p.orden_etiquetas
            or p.reparto_castillo_lab is not None or p.revelar_busqueda_filtrada
            or not p.barajar_castillo_despues or p.minimo!=0
            or not 1<=p.n==p.maximo<=3 or p.paso_pendiente is not None
            or p.al_resolver is None or d.menu or not acciones):
        return False
    lados={f"buscar:{j}:castillo_propio":j,f"buscar:{j}:castillo_rival":1-j}
    if p.clave not in lados:return False
    lado=lados[p.clave]
    castillo=g.state.jugadores[lado].castillo
    if p.dueno_castillo!=lado or len(p.origenes)!=1 or p.origenes[0] is not castillo:
        return False
    # Never enumerate the deck beyond the already legal candidate set. The
    # shared emitter covers mark/confirm/zero and emits only actionable refs,
    # with no deck order. Verify every candidate belongs to this exact zone.
    candidatas=set(p.candidatos)
    if not candidatas:return False
    for uid in candidatas:
        x=g._buscar_instancia(uid)
        if (x is None or x.def_id<0 or x.owner!=lado or x.zona is not Z.CASTILLO
                or not any(x is y for y in castillo)):
            return False
    return _emitir_busqueda_castillo_privada(g,p,d,acciones,lado,castillo,
        prefijo="bal",alcance="laboratorio_estricto_ballesta_3178",
        contexto={"tipo":"buscar_ballesta_castillo","fuente":d.vista.por_uid[c.uid],
                  "castillo_publico":"propio" if lado==j else "rival",
                  "operacion":"buscar_y_desterrar",
                  "destino_indicado":"Destierro del propietario; Castillo elegido se baraja."})


def _modo_mordida_castillo_e(g,j,p,d,a):
    """Etiquetas de zonas del Buscador autorizado, nunca cartas del Castillo."""
    from myl.engine.marcos import MarcoJugada

    etiquetas={"castillo_propio":"propio","castillo_rival":"rival"}
    if (p is None or p.tipo.value!="opcion" or p.jugador!=j
            or p.jugador_programa!=j or not p.privada
            or p.clave!=f"buscar_origen:{j}" or p.parametro!="origen"
            or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso or a.tipo is not A.ELEGIR_OPCION
            or not p.opciones or not set(p.opciones)<=etiquetas.keys()
            or a.eleccion not in p.opciones):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada
            or m.sin_efecto or m.controlador!=j or m.coste_pagado is None):
        return None
    c=g._buscar_instancia(m.uid)
    if (impresion(g,c)!=("dracula","1015") or c.identidad_copia!=m.identidad_copia
            or c.zona is not Z.DESTIERRO or c.uid not in d.vista.por_uid):
        return None
    paso=p.paso_pendiente or {}
    q=paso.get("params",{})
    if (paso.get("v")!="buscar" or q.get("fuente") is not c
            or q.get("n")!=1 or q.get("destino")!="destierro"):
        return None
    lado=etiquetas[a.eleccion]
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elige_castillo_mordida_en_e","fuente":ref})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"Busca una copia en el Castillo "+lado+" y Destiérrala."}


def _modo_libertadores_h2_continuacion(g,j,p,d,a):
    """Only offered public zone labels and authorized amounts; no hidden candidate."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or p.jugador!=j or g.quien_decide()!=j or p.tipo.value!="opcion"
            or p.jugador_programa not in (None,j) or not g.en_curso
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or not m.en_e
            or m.cancelada or m.controlador!=j):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or c.identidad_copia!=m.identidad or c.uid not in d.vista.por_uid
            or c.jugador_de_juego!=j or not c.zona.en_juego):
        return None
    imp=impresion(g,c)
    if (imp in {("libertadores","2009"),("libertadores","2175")}
            and m.clave=="activada:trauco_busca_aliado_y_oro"
            and p.clave==f"buscar_origen:{j}" and p.parametro=="origen"
            and p.opciones and set(p.opciones)<={"castillo_propio","cementerio_propio"}):
        paso=p.paso_pendiente or {};q=paso.get("params",{})
        if paso.get("v")=="buscar" and q.get("n")==1 and q.get("destino")=="mano" and q.get("filtro")=="aliado":
            txt={"castillo_propio":"Castillo propio","cementerio_propio":"Cementerio propio"}[a.eleccion]
            return {"tipo":"elegir_origen_busqueda_propia","opcion":a.eleccion,"descripcion":txt}
    if imp==("libertadores","2107") and m.clave=="activada:javiera_vigilia_destierra_tres_y_roba":
        if (p.clave=="javiera_cementerio" and not p.privada
                and p.opciones and set(p.opciones)<={"propio","rival"}):
            return {"tipo":"elegir_modo","modo":a.eleccion,
                    "descripcion":"Cementerio "+a.eleccion}
        paso=p.paso_pendiente or {};q=paso.get("params",{})
        if (p.clave=="hasta" and p.parametro=="elige" and not p.privada
                and p.opciones and set(p.opciones)<={"0","1","2","3"}
                and paso.get("op")=="hasta" and paso.get("v")=="desterrar" and paso.get("n")==3
                and q.get("zonas")==["cementerio"] and q.get("a") in {"propio","rival"}):
            return {"tipo":"elegir_opcion","cantidad":int(a.eleccion),"operacion":"desterrar_cementerio"}
    return None


def _modo_flint_cementerio(g,j,p,d,a):
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=p.jugador_programa or p.jugador!=j
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:{_FLINT_MOSTRADA}"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not p.opciones or not set(p.opciones)<={"propio","rival"}):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params",{})
    uid=q.get("fuente_uid");c=g._buscar_instancia(uid) if type(uid) is int else None
    if (paso.get("op")!="declarar_objetivos_habilidad" or q.get("clave")!=_FLINT_MOSTRADA
            or c is None or c.uid not in d.vista.por_uid or _flint_publicado(g,c,j) is None):
        return None
    modos=q.get("modos") or []
    roots=[x for x in (g.habilidades.get(c.def_id,{}) or {}).get("programa",())
           if x.get("clave")==_FLINT_MOSTRADA]
    if (len(roots)!=1 or modos!=g._modos_de_disparada(roots[0])
            or len(modos)!=2 or {m.get("id") for m in modos}!={"propio","rival"}
            or not all(any(m.get("id")==o and g._modo_ofrecible(j,c,m)[0] for m in modos)
                       for o in p.opciones)):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"Destierra dos cartas del Cementerio "+a.eleccion+
                          "; selecciona los blancos antes de responder."}


def _modo_sumpall_cementerio(g,j,p,d,a):
    """Public Cemetery side only; candidates and captures belong to next A selector."""
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=p.jugador_programa or p.jugador!=j
            or p.privada or p.tipo.value!="opcion" or p.parametro!="modo"
            or p.clave!=f"habilidad_modo:{j}:sumpall_cementerio"
            or a.tipo is not A.ELEGIR_OPCION or a.eleccion not in p.opciones
            or not p.opciones or not set(p.opciones)<={"propio","rival"}):
        return None
    paso=p.paso_pendiente or {};q=paso.get("params",{})
    uid=q.get("fuente_uid");c=g._buscar_instancia(uid) if type(uid) is int else None
    if (paso.get("op")!="declarar_objetivos_habilidad" or q.get("clave")!="sumpall_cementerio"
            or c is None or impresion(g,c)!=("libertadores","2140")
            or c.uid not in d.vista.por_uid or not c.zona.en_juego or c.jugador_de_juego!=j):
        return None
    modos=q.get("modos") or []
    if ({m.get("id") for m in modos}!={"propio","rival"}
            or not all(any(m.get("id")==o and g._modo_ofrecible(j,c,m)[0] for m in modos) for o in p.opciones)):
        return None
    ref=d.vista.por_uid[c.uid]
    d.extra.setdefault("eleccion",{"tipo":"elegir_modo","fuente":ref,"minimo":1,"maximo":1})
    return {"tipo":"elegir_modo","carta":ref,"modo":a.eleccion,
            "descripcion":"Destierra cartas del Cementerio "+a.eleccion+"; selecciona los blancos legales antes de responder."}


def _modo_kuchiku_origen(g,j,p,d,a):
    """Etiqueta de zona propia de #4041; no abre ni muestra un Castillo."""
    from myl.engine.marcos import MarcoHabilidad

    if (p is None or p.jugador!=j or p.tipo.value!="opcion"
            or p.clave!=f"buscar_origen:{j}" or p.parametro!="origen"
            or not g.elecciones or g.elecciones[0] is not p
            or not g.en_curso or a.tipo is not A.ELEGIR_OPCION):
        return None
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.tipo!="disparada" or m.controlador!=j
            or m.clave!="etb:kuchiku_kan_buscar_y_bono_fuerza"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("titanes","4041") or c.uid not in d.vista.por_uid
            or c.identidad_copia!=m.identidad or c.jugador_de_juego!=j
            or c.zona not in (Z.LINEA_DEFENSA,Z.LINEA_ATAQUE)):
        return None
    literal={"castillo_propio":"Castillo propio","cementerio_propio":"Cementerio propio"}
    if a.eleccion not in literal:
        return None
    return {"tipo":"elegir_origen_busqueda_propia","opcion":a.eleccion,
            "descripcion":literal[a.eleccion]}


def _contexto_amo_en_d(g,j,p):
    """Solo Amo #1063 ya declarado: no muestra busqueda ni otra Mano."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or not g.elecciones or g.elecciones[0] is not p):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!="buscar:amo_cadenas_juega_desde_mano"):
        return None
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or impresion(g,fuente)!=("dracula","1063")
            or fuente.zona is not Z.MANO or fuente.owner!=m.controlador
            or fuente.identidad_copia!=m.identidad):
        return None
    return {"tipo":"habilidad_declarada","asiento":m.controlador,
            "nombre":"Amo de las Cadenas","numero":"1063","edicion":"dracula",
            "origen_declarado":"Mano","motivo_publico":"busqueda_de_aliado",
            "descripcion":"Puede jugar esta carta desde su Mano sin pagar su coste.",
            "objetivos_publicos":[]}


def _contexto_escarapela_en_d(g,j,p):
    """Acredita solo la fuente de Mano ya declarada (DAR 7.3 A y 7.6)."""
    from myl.engine.marcos import MarcoHabilidad
    if (p is None or p.tipo.value!="respuesta" or p.jugador!=j
            or not g.elecciones or g.elecciones[0] is not p
            or g.state.tp.name!="PONER_ORO"):
        return None
    m=g._marco_por_id(p.marco)
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.cancelada or m.clave!="comienzo_vigilia:escarapela_poner_en_juego"
            or g.state.turno_de!=1-m.controlador):
        return None
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or impresion(g,fuente)!=("libertadores","2014")
            or fuente.zona is not Z.MANO or fuente.owner!=m.controlador
            or fuente.identidad_copia!=m.identidad):
        return None
    return {"tipo":"habilidad_declarada","asiento":m.controlador,
            "nombre":"Escarapela Nacional","numero":"2014","edicion":"libertadores",
            "origen_declarado":"Mano","motivo_publico":"comienzo_vigilia_oponente",
            "descripcion":"Si no controla mas Oros, su controlador puede poner esta carta en juego como Oro de Vigilia y no puede poner Oros en su proximo turno.",
            "objetivos_publicos":[]}


def _recordar_mano_carcosa(g,j,*,interno=False):
    """Recuerda solo una Mirada realmente autorizada; nunca lee la Mano viva.

    El histórico es una observación de ese momento, no permiso permanente
    para volver a mirar. No emitir índice, UID, orden ni dato crudo del log.
    """
    punto=getattr(g,"_carcosa_ultimas_miradas",{}).get(j)
    if type(punto) is not int or not 0<=punto<len(g.log.events):
        return None
    e0=g.log.events[punto]
    if e0.destinatarios_privados!=(j,) or e0.tipo!="mirar_resuelto":
        return None
    # Verificar el destinatario ANTES de materializar los datos de cartas.
    intervalo=punto-e0.datos.get("cantidad",0)
    if not 0<=intervalo<punto:
        return None
    segmento=g.log.events[intervalo:punto+1]
    if any(ev.destinatarios_privados!=(j,) for ev in segmento):
        return None
    eventos=[ev.to_dict() for ev in segmento]
    def es_privado(e):
        return (e.get("jugador")==j and e.get("publica") is False
                and tuple(e.get("destinatarios") or ())==(j,))
    for i in range(len(eventos)-1,-1,-1):
        e=eventos[i]
        turno=e.get("turno")
        if (e.get("tipo")!="mirar_resuelto" or e.get("zona")!="mano"
                or e.get("dueno_zona")!=1-j or not es_privado(e)
                or type(turno) is not int or not g.state.turno-1<=turno<=g.state.turno):
            continue
        n=e.get("cantidad")
        if type(n) is not int or not 1<=n<=i:
            continue
        bloque=eventos[i-n:i]
        if (any(x.get("tipo")!="mirar_carta" or not es_privado(x)
                or x.get("zona_origen")!=Z.MANO.value or x.get("dueno_zona")!=1-j
                or x.get("turno")!=turno for x in bloque)
                or [x.get("uid") for x in bloque]!=list(e.get("uids") or ())):
            continue
        fichas=[]
        for x in bloque:
            nombre=x.get("nombre")
            tipo=x.get("tipo_carta")
            numero=x.get("numero")
            if type(nombre) is not str or type(tipo) is not str or type(numero) is not str:
                break
            coste=x.get("coste_oro")
            fichas.append({"nombre":nombre[:115],"tipo":tipo[:25],"numero":numero[:12],
                           "coste_impreso":coste if type(coste) is int else None})
        if len(fichas)==n:
            nota={"tipo":"carcosa_mano_observada","asiento_observado":1-j,"turno_observado":turno,
                  "aviso":"Mano vista cuando resolvio Carcosa; no es el contenido actual.",
                  "cartas":sorted(fichas,key=lambda x:(x["nombre"].casefold(),x["numero"]))}
            if interno:
                return nota,{x["uid"]:f for x,f in zip(bloque,fichas)}
            return nota
    return None


def _selector_tablon_mano_c52(g,j,p,d,acciones):
    """INMDRAC-042: mira toda Mano rival en E y elige una no Oro."""
    from myl.engine.marcos import MarcoJugada
    from myl.engine.cards import puede_interactuar
    if (p is None or not g.elecciones or g.elecciones[0] is not p
            or g.quien_decide()!=j or p.jugador!=j or p.jugador_programa not in (None,j)
            or not p.privada or p.tipo.value!="cartas"
            or p.clave!=f"desterrar:{j}" or p.parametro!="seleccion"
            or p.destino!="destierro" or (p.minimo,p.maximo,p.n)!=(1,1,1)
            or p.eleccion_uids or d.menu or not acciones or not g.en_curso
            or p.candidatos_etiquetas or p.orden_etiquetas or len(p.origenes)!=1
            or p.origenes[0] is not g.state.jugadores[1-j].mano
            or g.mano_publica_de(1-j) or g.prohibicion_mirar(j,1-j,"mano") is not None):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or type(m.coste_pagado) is not int or m.coste_pagado<0
            or m.destierro_al_declarar or m.objetivos
            or g._marco_por_id(m.id) is not m):
        return False
    fuente=g._buscar_instancia(m.uid)
    if (fuente is None or impresion(g,fuente)!=("dracula","1170")
            or fuente.zona is not Z.MANO or fuente.owner!=j or not fuente.jugandose
            or fuente.identidad_copia!=m.identidad_copia or fuente.uid not in d.vista.por_uid):
        return False
    if g._pasos_previstos(m)!=[
            {"v":"mirar","params":{"zona":"mano","de":"rival","todas":True}},
            {"v":"desterrar","params":{"n":1,"a":"rival","zonas":["mano"],
                                       "filtro":"no_oro","quien_elige":"controlador"}}]:
        return False
    eventos=g.log.events
    i=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="mirar_resuelto"),None)
    if i is None:
        return False
    e=eventos[i]
    turno=g.state.turno
    if (e.jugador!=j or e.destinatarios_privados!=(j,) or e.datos.get("turno")!=turno
            or e.datos.get("zona")!="mano" or e.datos.get("dueno_zona")!=1-j):
        return False
    decl=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="jugada_declarada"
            and eventos[n].datos.get("carta")==fuente.uid
            and eventos[n].jugador==j and eventos[n].datos.get("turno")==turno
            and eventos[n].destinatarios_privados is None),None)
    uids=tuple(e.datos.get("uids",()))
    if (decl is None or decl>=i or not uids or len(set(uids))!=len(uids)
            or len(uids)!=e.datos.get("cantidad") or i-len(uids)<=decl):
        return False
    if any(x.tipo in {"mirar_carta","mirar_resuelto","jugada_declarada",
                     "habilidad_activada","mover","descarte","eleccion_resuelta"}
           for x in eventos[i+1:]):
        return False
    actuales={c.uid:c for c in g.state.jugadores[1-j].mano if puede_interactuar(c)}
    if set(actuales)!=set(uids):
        return False
    registros={}
    for u,x in zip(uids,eventos[i-len(uids):i]):
        a=actuales[u]
        if (x.tipo!="mirar_carta" or x.jugador!=j or x.destinatarios_privados!=(j,)
                or x.datos.get("turno")!=turno or x.datos.get("uid")!=u
                or x.datos.get("zona_origen")!=Z.MANO.value
                or x.datos.get("dueno_zona")!=1-j
                or a.owner!=1-j or a.zona is not Z.MANO
                or a.def_id<0 or a.def_id!=x.datos.get("def_id")
                or type(x.datos.get("nombre")) is not str
                or type(x.datos.get("numero")) is not str):
            return False
        registros[u]=x.datos
    cand=set(p.candidatos)
    if (len(cand)<2 or len(cand)!=len(p.candidatos) or not cand<=set(registros)
            or any(g.state.tipo_efectivo(actuales[u]) is CardType.ORO for u in cand)):
        return False
    jugadas={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
                or a.uids[0] not in cand or a.uids[0] in jugadas):
            return False
        jugadas[a.uids[0]]=a
    if set(jugadas)!=cand:
        return False
    # Whole receipt is inspectable, but only legal non-Gold candidates
    # get decision aliases/actions. Noneligible looked cards are context,
    # not extra selectable targets. No entire hand order disclosed.
    orden=sorted(registros,key=lambda u:(registros[u]["nombre"].casefold(),registros[u]["numero"],u))
    refs={u:f"tablon_mirada_{i}" for i,u in enumerate(orden,1) if u in cand}
    if set(refs)&set(d.vista.por_uid) or set(refs.values())&set(d.vista.por_ref):
        return False
    fichas=[];contexto=[]
    for u in orden:
        rr=registros[u];c=g.db.get(actuales[u].def_id)
        ficha={"nombre":rr["nombre"][:115],"tipo":rr["tipo_carta"],
               "numero":rr["numero"][:12],"coste_impreso":rr["coste_oro"],
               "edicion":g.db.ediciones.get(c.edicion_id,{}).get("slug"),
               "texto_impreso":texto_impreso_efectivo(g,c)[:680]}
        if u in cand:fichas.append({"ref":refs[u],**ficha})
        else:contexto.append(ficha)
    d.vista.por_uid.update(refs)
    d.vista.por_ref.update({r:u for u,r in refs.items()})
    for u in orden:
        if u in cand:
            d.menu.append(d.emitir(jugadas[u],{"tipo":"elegir_cartas","cartas":[refs[u]]}))
    d.extra["eleccion"]={"tipo":"tablon_desterrar_mirada",
        "fuente":d.vista.por_uid[fuente.uid],"minimo":1,"maximo":1,
        "operacion":"desterrar_una_carta_no_oro_de_la_mano_mirada",
        "candidatas":fichas,"miradas_no_seleccionables":contexto}
    d.alcance="laboratorio_estricto_tablon_1170"
    return True


def _selector_mala_flecha_mano(g,j,p,d,acciones):
    """INMDRAC-043: solo blanco de descarte ya autorizado tras Mirar en E."""
    from myl.engine.marcos import MarcoJugada
    if (p is None or p.jugador!=j or p.jugador_programa!=j
            or p.tipo.value!="cartas" or not p.privada
            or p.clave!=f"descartar:{1-j}" or p.parametro!="seleccion"
            or p.destino!="cementerio" or (p.minimo,p.maximo)!=(1,1)
            or p.eleccion_uids or p.candidatos_etiquetas or p.orden_etiquetas
            or d.menu or not acciones or not g.en_curso
            or len(p.origenes)!=1 or p.origenes[0] is not g.state.jugadores[1-j].mano):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoJugada) or not m.en_e or m.anulada or m.sin_efecto
            or m.controlador!=j or m.coste_pagado is None
            or not m.destierro_al_declarar or m.objetivos):
        return False
    fuente=g._buscar_instancia(m.uid)
    if (fuente is None or impresion(g,fuente)!=("dracula","1171")
            or fuente.zona is not Z.DESTIERRO or fuente.identidad_copia!=m.identidad_copia
            or fuente.uid not in d.vista.por_uid):
        return False
    programa=g._pasos_previstos(m)
    if (len(programa)!=2 or [paso.get("v") for paso in programa]!=["mirar","descartar"]
            or programa[0].get("params")!={"zona":"mano","de":"rival","todas":True}
            or programa[1].get("params")!={"n":1,"a":"rival",
                "filtro":"coste_1_o_menos","quien_elige":"controlador"}):
        return False
    eventos=g.log.events
    i=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="mirar_resuelto"),None)
    if i is None:
        return False
    e=eventos[i]
    turno=g.state.turno
    if (e.jugador!=j or e.destinatarios_privados!=(j,) or e.datos.get("turno")!=turno
            or e.datos.get("zona")!="mano" or e.datos.get("dueno_zona")!=1-j):
        return False
    # La mirada debe ser posterior a la declaracion de ESTA fuente, no
    # permite reciclar el registro privado de otra carta ni otro turno.
    decl=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="jugada_declarada"
            and eventos[n].datos.get("carta")==fuente.uid
            and eventos[n].jugador==j and eventos[n].datos.get("turno")==turno
            and eventos[n].destinatarios_privados is None),None)
    if decl is None or decl>=i:
        return False
    uids=tuple(e.datos.get("uids",()))
    if (not uids or len(set(uids))!=len(uids) or len(uids)!=e.datos.get("cantidad")
            or i-len(uids)<=decl):
        return False
    # El arbitro solo abre este selector como siguiente paso. No conferir
    # permiso si hubo otro movimiento/accion o mirada tras el registro.
    if any(x.tipo in {"mirar_carta","mirar_resuelto","jugada_declarada",
                     "habilidad_activada","mover","descarte"}
           for x in eventos[i+1:]):
        return False
    registros={}
    for u,x in zip(uids,eventos[i-len(uids):i]):
        if (x.tipo!="mirar_carta" or x.jugador!=j or x.destinatarios_privados!=(j,)
                or x.datos.get("turno")!=turno or x.datos.get("uid")!=u
                or x.datos.get("zona_origen")!=Z.MANO.value
                or x.datos.get("dueno_zona")!=1-j):
            return False
        registros[u]=x.datos
    cand=set(p.candidatos)
    if len(cand)<2 or len(cand)!=len(p.candidatos) or not cand<=set(registros):
        return False
    jugadas={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
                or a.uids[0] not in cand or a.uids[0] in jugadas):
            return False
        u=a.uids[0]
        cr=g._buscar_instancia(u)
        rr=registros[u]
        coste=rr.get("coste_oro")
        if (cr is None or cr.zona is not Z.MANO or cr.owner!=1-j
                or not cr.puede_interactuar() or cr.def_id!=rr.get("def_id")
                or type(coste) is not int or not 0<=coste<=1
                or type(rr.get("nombre")) is not str or type(rr.get("numero")) is not str):
            return False
        jugadas[u]=a
    if set(jugadas)!=cand:
        return False
    fichas=[]
    for n,u in enumerate(sorted(jugadas,key=lambda u:(
            registros[u]["nombre"].casefold(),registros[u]["numero"],u)),1):
        rr=registros[u]
        ref=f"mala_flecha_mirada_{n}"
        fichas.append({"ref":ref,"nombre":rr["nombre"][:115],"tipo":rr["tipo_carta"],
                       "numero":rr["numero"][:12],"coste_impreso":rr["coste_oro"]})
        d.menu.append(d.emitir(jugadas[u],{"tipo":"elegir_cartas","cartas":[ref]}))
    d.extra["eleccion"]={"tipo":"mala_flecha_descartar_mirada",
        "fuente":d.vista.por_uid[fuente.uid],"minimo":1,"maximo":1,
        "operacion":"descartar_una_carta_coste_1_o_menos","candidatas":fichas}
    d.alcance="laboratorio_estricto_mala_flecha_1171"
    return True


def _selector_abismo_mano(g,j,p,d,acciones):
    """DRAC 034 P: el selector de E usa solo cartas que el actor miro.
    No incorpora UIDs de Mano ajena a la vista general.
    """
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.cards import CardType
    if (p is None or p.jugador!=j or p.tipo.value!="cartas" or not p.privada
            or p.clave!=f"barajar:{j}:mano_rival" or p.parametro!="seleccion"
            or p.destino!="castillo" or (p.minimo,p.maximo)!=(1,1)
            or p.eleccion_uids or p.candidatos_etiquetas or p.orden_etiquetas
            or d.menu or not acciones or not g.en_curso
            or len(p.origenes)!=1 or p.origenes[0] is not g.state.jugadores[1-j].mano):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada
            or m.controlador!=j or m.tipo!="activada"
            or m.clave!="activada:mirar_mano_y_barajar"):
        return False
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or impresion(g,fuente)!=("dracula","1211")
            or fuente.zona is not Z.LINEA_APOYO or fuente.identidad_copia!=m.identidad
            or fuente.uid not in d.vista.por_uid):
        return False
    programa=g._pasos_previstos(m)
    if (len(programa)!=2 or [p.get("v") for p in programa]!=["mirar","barajar"]
            or programa[0].get("params")!={"zona":"mano","de":"rival","todas":True}
            or programa[1].get("params")!={"n":1,"objetivo":"mano_rival",
                "filtro":"no_aliado_coste_2_o_menos","revelar_seleccion_filtrada":False}):
        return False
    # La ultima mirada real debe pertenecer al actor, turno, Mano rival,
    # y ser inmediatamente la que alimenta este selector. No consulta
    # una Mano viva por nombre ni usa vistas de una activacion anterior.
    eventos=g.log.events
    i=next((n for n in range(len(eventos)-1,-1,-1)
            if eventos[n].tipo=="mirar_resuelto"),None)
    if i is None:
        return False
    e=eventos[i]
    if (e.jugador!=j or e.destinatarios_privados!=(j,) or e.datos.get("turno")!=g.state.turno
            or e.datos.get("zona")!="mano" or e.datos.get("dueno_zona")!=1-j):
        return False
    uids=tuple(e.datos.get("uids",()))
    if (not uids or len(set(uids))!=len(uids)
            or e.datos.get("cantidad")!=len(uids) or i<len(uids)):
        return False
    # Sin nuevo movimiento/efecto entre Mirar y crear el selector. Los
    # eventos de diagnostico del motor no confieren permisos adicionales.
    posteriores=eventos[i+1:]
    if (not posteriores or not any(ev.tipo=="barajar_pendiente" and ev.jugador==j
                    and ev.datos.get("origen")=="mano_rival" and ev.datos.get("solicitado")==1
                    for ev in posteriores)
            or any(ev.tipo in {"mirar_carta","mirar_resuelto","activada","barajar_castillo"}
                   for ev in posteriores)):
        return False
    bloque=eventos[i-len(uids):i]
    registros={}
    for u,ev in zip(uids,bloque):
        if (ev.tipo!="mirar_carta" or ev.jugador!=j or ev.destinatarios_privados!=(j,)
                or ev.datos.get("turno")!=e.datos.get("turno") or ev.datos.get("uid")!=u
                or ev.datos.get("zona_origen")!=Z.MANO.value
                or ev.datos.get("dueno_zona")!=1-j):
            return False
        registros[u]=ev.datos
    candidatos=set(p.candidatos)
    if len(candidatos)<2 or len(candidatos)!=len(p.candidatos) or not candidatos<=set(registros):
        return False
    jugadas={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
                or a.uids[0] not in candidatos or a.uids[0] in jugadas):
            return False
        u=a.uids[0]
        cr=g._buscar_instancia(u)
        r=registros[u]
        coste=r.get("coste_oro")
        if (cr is None or cr.zona is not Z.MANO or cr.owner!=1-j
                or not cr.puede_interactuar() or cr.def_id!=r.get("def_id")
                or r.get("tipo_carta")==CardType.ALIADO.value
                or type(coste) is not int or not 0<=coste<=2
                or type(r.get("nombre")) is not str or type(r.get("numero")) is not str):
            return False
        jugadas[u]=a
    if set(jugadas)!=candidatos:
        return False
    # Ref exclusiva de la decision, sin UID, indice de Mano ni orden
    # de la mirada. La identidad visible procede del registro privado.
    fichas=[]
    for n,u in enumerate(sorted(jugadas,key=lambda u:(
            registros[u]["nombre"].casefold(),registros[u]["numero"],u)),1):
        r=registros[u]
        ref=f"abismo_mirada_{n}"
        fichas.append({"ref":ref,"nombre":r["nombre"][:115],
            "tipo":r["tipo_carta"],"numero":r["numero"][:12],
            "coste_impreso":r["coste_oro"]})
        d.menu.append(d.emitir(jugadas[u],{"tipo":"elegir_cartas","cartas":[ref]}))
    d.extra["eleccion"]={"tipo":"abismo_barajar_mirada","fuente":d.vista.por_uid[fuente.uid],
        "minimo":1,"maximo":1,"operacion":"barajar_una_no_aliado_coste_2_o_menos",
        "candidatas":fichas}
    d.alcance="laboratorio_estricto_abismo_1211"
    return True


def _selector_carcosa_mano(g,j,p,d,acciones):
    """Autoriza el blanco después de Mirar y solo cuando el árbitro lo ofrece."""
    from myl.engine.marcos import MarcoHabilidad
    from myl.engine.cards import CardType
    if (p is None or p.jugador!=j or p.tipo.value!="cartas" or not p.privada
            or p.clave!=f"desterrar:{j}" or p.parametro!="seleccion" or p.destino!="destierro"
            or (p.minimo,p.maximo)!=(1,1) or p.eleccion_uids or d.menu or not acciones
            or p.candidatos_etiquetas or p.orden_etiquetas or not g.en_curso
            or len(p.origenes)!=1 or p.origenes[0] is not g.state.jugadores[1-j].mano):
        return False
    m=g.en_curso[-1]
    if (not isinstance(m,MarcoHabilidad) or not m.en_e or m.cancelada or m.controlador!=j
            or m.tipo!="disparada" or m.clave not in {"etb:carcosa_destierra_y_roba",
                                                    "comienzo_turno:carcosa_destierra_y_roba"}):
        return False
    c=g._buscar_instancia(m.fuente)
    if (impresion(g,c)!=("libertadores","2245") or c.zona is not Z.LINEA_APOYO
            or c.identidad_copia!=m.identidad or c.uid not in d.vista.por_uid):
        return False
    permitido=_recordar_mano_carcosa(g,j,interno=True)
    if permitido is None:
        return False
    nota,por_uid=permitido
    if nota["turno_observado"]!=g.state.turno or not set(p.candidatos)<=set(por_uid):
        return False
    jugadas={}
    for a in acciones:
        if (a.tipo is not A.ELEGIR_CARTAS or len(a.uids)!=1
                or a.uids[0] not in p.candidatos or a.uids[0] in jugadas):
            return False
        u=a.uids[0]
        x=g._buscar_instancia(u)
        if (x is None or x.zona is not Z.MANO or x.owner!=1-j
                or not x.puede_interactuar() or g.state.tipo_efectivo(x) is not CardType.TALISMAN
                or por_uid[u].get("tipo")!=CardType.TALISMAN.value):
            return False
        jugadas[u]=a
    if set(jugadas)!=set(p.candidatos):
        return False
    orden=sorted(jugadas,key=lambda u:(por_uid[u]["nombre"].casefold(),por_uid[u]["numero"],u))
    fichas=[]
    for i,u in enumerate(orden,1):
        ref=f"talismán_mirado_{i}"
        fichas.append({"ref":ref,**por_uid[u]})
        d.menu.append(d.emitir(jugadas[u],{"tipo":"elegir_cartas","cartas":[ref]}))
    d.extra["eleccion"]={"tipo":"carcosa_talisman_mirado","fuente":d.vista.por_uid[c.uid],
        "minimo":1,"maximo":1,"operacion":"desterrar_un_talisman_de_la_mano_mirada",
        "candidatas":fichas}
    d.alcance="laboratorio_estricto_carcosa_2245"
    return True


def _novias_contexto_en_d(g,j,p,v,m):
    """Expone el disparo ya declarado, no las cartas del Castillo."""
    from myl.engine.marcos import MarcoHabilidad
    if (p.jugador!=j or p.tipo.value!="respuesta" or not isinstance(m,MarcoHabilidad)
            or m.tipo!="disparada" or m.en_e):
        return None
    clave=m.clave
    if clave not in {"etb:novias_destierra_fondo","etb:novias_busca_dracula_y_juega","ataque:novias_destierra_fondo"}:
        return None
    fuente=g._buscar_instancia(m.fuente)
    if (fuente is None or impresion(g,fuente)!=("dracula","1071") or not fuente.zona.en_juego
            or fuente.identidad_copia!=m.identidad or fuente.uid not in v.por_uid):
        return None
    pasos=p.programa_restante
    base=contexto_respuesta_laboratorio(g,j,v)
    if not base or base.get("tipo")!="habilidad_publica" or base.get("fuente")!=v.por_uid[fuente.uid]:
        return None
    if clave in {"etb:novias_destierra_fondo","ataque:novias_destierra_fondo"}:
        declarado=g._pasos_previstos(m)
        if len(declarado)==1 and declarado[0].get("v")=="desterrar":
            dest=declarado[0]
        elif len(pasos)>=2 and pasos[0].get("op")=="disparada_paso_e":
            dest=pasos[1]
        else:
            return None
        q=dest.get("params") or {}
        if (dest.get("v")!="desterrar" or q.get("n")!=1 or q.get("zonas")!=["fondo_castillo"]
                or q.get("a") not in {"controlador","rival"}):
            return None
        return {**base,"modo":"novias_desterrar_fondo",
                "asiento_castillo":m.controlador if q["a"]=="controlador" else 1-m.controlador}
    if len(pasos)<4 or pasos[0].get("op")!="disparada_paso_e":
        return None
    inicio,busca,fin=pasos[1:4]
    q=busca.get("params") or {}
    if (inicio.get("op")!="registro_pasos" or inicio.get("accion")!="abrir"
            or inicio.get("clave")!="novias_buscada"
            or fin.get("op")!="registro_pasos" or fin.get("accion")!="cerrar"
            or fin.get("clave")!="novias_buscada"
            or busca.get("v")!="buscar" or q.get("n")!=1 or q.get("origen")!="castillo_propio"
            or q.get("destino")!="mano" or q.get("filtro")!="nombre_dracula"):
        return None
    return {**base,"modo":"novias_buscar_dracula","asiento_castillo":m.controlador}


def _colmillo_reparto_en_d(g,j,v,m):
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="disparada" or m.en_e
            or m.clave!="comienzo_vigilia:colmillo_reparte_y_roba"):
        return None
    f=g._buscar_instancia(m.fuente)
    if (impresion(g,f)!=("titanes","4291") or f.uid not in v.por_uid
            or f.zona not in (Z.RESERVA_ORO,Z.ORO_PAGADO)):
        return None
    evento=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="objetivos_declarados"
                 and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
                 and e.get("carta")==m.fuente and e.get("clave")==m.clave),{})
    if not evento:
        return None
    reparto={}
    for verbo in ("barajar","desterrar"):
        objetivos=[x for x in m.objetivos if x.get("ref")==f"colmillo_{verbo}"]
        reparto[verbo]=objetivos_publicos_capturados(g,v,objetivos,evento)
    todos=[*reparto["barajar"],*reparto["desterrar"]]
    return {"tipo":"habilidad_publica","asiento":m.controlador,
            "nombre":"Colmillo de Vampiro","edicion":"titanes","numero":"4291",
            "fuente":v.por_uid[f.uid],"motivo_publico":"comienzo_de_vigilia",
            "modo":"repartir_hasta_dos","objetivos_publicos":todos,
            "reparto_publico":reparto,"objetivos_publicos_vencidos":len(m.objetivos)-len(todos)}


def _cristo_antu_publica_D(g,j,v,m):
    """Exact declared public target; never infer a replacement or private identity."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    if not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e or len(m.objetivos)!=1:
        return None
    c=g._buscar_instancia(m.fuente)
    if c is None or c.uid not in v.por_uid:return None
    tabla={
        ("libertadores","2236"): ("activada:cristo_mayo_pagar_convertir_barajar","cristo_baraja",Z.ORO_PAGADO,"pagar","cristo_mayo_barajar_no_oro"),
        ("libertadores","2055"): ("activada:antu_desterrar_sube_aliado","antu_aliado_cem",Z.DESTIERRO,"desterrar","antu_recupera_aliado"),
    }
    imp=impresion(g,c);f=tabla.get(imp)
    if f is None or m.clave!=f[0] or c.zona is not f[2] or m.objetivos[0].get("ref")!=f[1]:return None
    if (c.jugador_de_juego if c.zona.en_juego else c.owner)!=m.controlador:return None
    ev=next((e for e in reversed(g.eventos_publicos())
        if e.get("tipo")=="objetivos_declarados" and e.get("turno")==g.state.turno
        and e.get("jugador")==m.controlador and e.get("carta")==c.uid and e.get("clave")==m.clave),None)
    if ev is None:return None
    if not any(q.get("uid")==m.objetivos[0].get("uid") and q.get("zona")==m.objetivos[0].get("zona") for q in ev.get("objetivos",()) if type(q) is dict):return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,ev)
    return {"tipo":"habilidad_publica","asiento":m.controlador,"nombre":g.db.get(c.def_id).nombre,
            "edicion":imp[0],"numero":imp[1],"fuente":v.por_uid[c.uid],"modo":f[4],
            "motivo_publico":"activada_con_objetivo_declarado","coste_publico_pagado":{"accion":f[3],"n":1},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def _carcancho_fuente_pagada_publica_d(g,j,v,m):
    """Self sacrifice already committed: exact public source and captured target."""
    from myl.engine.marcos import MarcoHabilidad
    from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
    clave="activada:carcancho_sacrificar_para_destruir"
    if (not isinstance(m,MarcoHabilidad) or m.tipo!="activada" or m.en_e
            or m.cancelada or m.clave!=clave or len(m.objetivos)!=1
            or m.objetivos[0].get("ref")!="carcancho_blanco_2045"):
        return None
    c=g._buscar_instancia(m.fuente)
    if (c is None or impresion(g,c)!=("libertadores","2045") or c.zona is not Z.CEMENTERIO
            or c.uid not in v.por_uid):
        return None
    ev=list(g.eventos_publicos())
    i=next((i for i in range(len(ev)-1,-1,-1) if ev[i].get("tipo")=="habilidad_activada"
            and ev[i].get("clave")==clave and ev[i].get("carta")==c.uid
            and ev[i].get("jugador")==m.controlador and ev[i].get("turno")==g.state.turno
            and ev[i].get("opcion")=="destruir"),None)
    if i is None:return None
    pay=next((k for k in range(i-1,-1,-1) if ev[k].get("tipo")=="coste_accion"
              and ev[k].get("cartas")==[c.uid] and ev[k].get("accion")=="destruir"
              and ev[k].get("jugador")==m.controlador and ev[k].get("turno")==g.state.turno),None)
    if pay is None or not any(x.get("tipo")=="mover" and x.get("carta")==c.uid
            and x.get("identidad_publica") is True and x.get("razon")=="coste_destruir"
            and x.get("de") in (Z.LINEA_DEFENSA.value,Z.LINEA_ATAQUE.value)
            and x.get("a")==Z.CEMENTERIO.value and x.get("controlador_previo")==m.controlador
            for x in ev[pay+1:i]):
        return None
    decl=next((x for x in ev[i+1:] if x.get("tipo")=="objetivos_declarados"
               and x.get("carta")==c.uid and x.get("clave")==clave
               and x.get("jugador")==m.controlador and x.get("turno")==g.state.turno),None)
    if decl is None:return None
    refs=objetivos_publicos_capturados(g,v,m.objetivos,decl)
    return {"tipo":"habilidad_publica","nombre":"Carcancho","edicion":"libertadores","numero":"2045",
            "fuente":v.por_uid[c.uid],"asiento":m.controlador,"modo":"carcancho_destruir",
            "zona_fuente":Z.CEMENTERIO.value,"motivo_publico":"activada_con_fuente_destruida",
            "coste_publico_pagado":{"accion":"destruir","n":1,"fuente_publica":"Carcancho"},
            "objetivos_publicos":refs,"objetivos_publicos_vencidos":len(m.objetivos)-len(refs)}


def completar_superficie(g,j,d,acciones):
    """Amplía d.menu y d.extra in situ. No muta game ni fabrica Actions."""
    from myl.engine.marcos import MarcoHabilidad, MarcoJugada
    p=g.elecciones[0] if g.elecciones and g.elecciones[0].jugador==j else None
    v=d.vista
    mirada=_recordar_mano_carcosa(g,j)
    if mirada is not None:
        v.documento["mano_rival_observada_por_carcosa"]=mirada
    if p is not None and p.tipo.value=="respuesta":
        escarapela=_contexto_escarapela_en_d(g,j,p) or _contexto_amo_en_d(g,j,p)
        if escarapela is not None:
            d.extra.setdefault("responde_a",escarapela)
        m=g._marco_por_id(p.marco)
        cristo_antu=_cristo_antu_publica_D(g,j,v,m)
        if cristo_antu is not None:
            d.extra["responde_a"]=cristo_antu
        escarapela_modo=_escarapela_modo_publico_d(g,j,v,m)
        if escarapela_modo is not None:
            d.extra["responde_a"]=escarapela_modo
        indibi=_indibi_pagado_en_d(g,j,v,m)
        if indibi is not None:
            d.extra["responde_a"]=indibi
        huitzilin_pago=_huitzilin_publica_pagada_en_d(g,j,v,m)
        if huitzilin_pago is not None:
            d.extra["responde_a"]=huitzilin_pago
        akari_pago=_akari_publica_pagada_en_d(g,j,v,m)
        if akari_pago is not None:
            d.extra["responde_a"]=akari_pago
        acabar=_acabar_envidia_en_d(g,j,v,m)
        if acabar is not None:
            d.extra["responde_a"]=acabar
        prisma=_prisma_modo_publico_en_d(g,j,v,m,d.extra.get("responde_a"))
        if prisma is not None:
            d.extra["responde_a"]=prisma
        talpub=_talpub_contexto_D(g,j,v,m,d.extra.get("responde_a"))
        if talpub is not None:
            d.extra["responde_a"]=talpub
        modo_s34=_modo_talisman_s34_publico_en_d(g,j,v,m,d.extra.get("responde_a"))
        if modo_s34 is not None:
            d.extra["responde_a"]=modo_s34
        ony27x=_ony_menu27x_contexto_D(g,j,p,v,m,d.extra.get("responde_a"))
        if ony27x is not None:
            d.extra["responde_a"]=ony27x
        duo_s42=_duo_titanes_s42_en_d(g,j,v,m)
        if duo_s42 is not None:
            d.extra["responde_a"]=duo_s42
        fision=_fision_publica_en_d(g,j,v,m)
        if fision is not None:
            d.extra["responde_a"]=fision
        hanta=_hanta_cementerio_en_d(g,j,v,m)
        if hanta is not None:
            d.extra["responde_a"]=hanta
        colmillo=_colmillo_reparto_en_d(g,j,v,m)
        if colmillo is not None:
            d.extra["responde_a"]=colmillo
        ctx_f26=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
        monjes_etb=_monjes_1069_contexto_D(g,j,v,m)
        if monjes_etb is not None:
            d.extra["responde_a"]=monjes_etb
        craneo=_craneo_1127_contexto_D(g,j,v,m)
        if craneo is not None:
            d.extra["responde_a"]=craneo
        hidromiel=_hidromiel_1148_contexto_D(g,j,v,m)
        if hidromiel is not None:
            d.extra["responde_a"]=hidromiel
        dr_cem_f26=_dr_cem_f26_contexto_D(g,j,v,m,ctx_f26)
        if dr_cem_f26 is not None:
            d.extra["responde_a"]=dr_cem_f26
        sumi=_sumi_contexto_en_d(g,j,v,m)
        if sumi is not None:
            d.extra["responde_a"]=sumi
        van_f41=_van_helsing_f41_en_d(g,j,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if van_f41 is not None:
            d.extra["responde_a"]=van_f41
        if (isinstance(m,MarcoHabilidad) and m.tipo=="disparada" and not m.en_e
                and not m.cancelada and m.clave=="dano_aliado:urias_baraja_y_convierte"):
            ctx_urias=contexto_respuesta_laboratorio(g,j,v)
            if (ctx_urias is not None and ctx_urias.get("numero")=="1064"
                    and ctx_urias.get("edicion")=="dracula"
                    and ctx_urias.get("motivo_publico")=="daño_de_aliado"):
                d.extra["responde_a"]=ctx_urias
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e and not m.cancelada
                and m.clave=="activada:maldicion_vudu_desterrarse_barajar_o_desterrar"):
            ctx_vudu=contexto_respuesta_laboratorio(g,j,v)
            x=g._buscar_instancia(m.fuente)
            if (ctx_vudu is not None and ctx_vudu.get("numero")=="1232"
                    and ctx_vudu.get("edicion")=="dracula" and x is not None
                    and x.zona is Z.DESTIERRO and x.owner==m.controlador):
                modos={"vudu_"+op+"_1232":op for op in
                       ("barajar_propio","barajar_rival","desterrar_propio","desterrar_rival")}
                opciones={modos[o.get("ref")] for o in m.objetivos if o.get("ref") in modos}
                if len(opciones)==1:
                    d.extra["responde_a"]={**ctx_vudu,"modo":next(iter(opciones)),
                                          "coste_publico":{"accion":"desterrar_fuente"}}
        if (isinstance(m,MarcoHabilidad) and not m.en_e and not m.cancelada
                and m.clave=="activada:mortaja_mano_fondo_sube"):
            # El contexto certifica el acto publico ya declarado sin exponer
            # un identificador de la fuente en Castillo ni contenidos ocultos.
            ctx_mortaja=contexto_respuesta_laboratorio(g,j,v)
            if ctx_mortaja is not None and ctx_mortaja.get("modo")=="subir_no_talismanes":
                d.extra["responde_a"]=ctx_mortaja
        if isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e and not m.cancelada:
            c=g._buscar_instancia(m.fuente)
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if ctx is not None and ctx.get("tipo")=="habilidad_publica" and c is not None:
                candidatas=[a for a in g._activadas_de(c) if a.get("clave")==m.clave]
                fichas=[(_modo_titanes_declarado_s37(g,c,a),a) for a in candidatas]
                modos={x[0] for x,_ in fichas if x is not None}
                if len(modos)>1:
                    # Estela/Tenshi comparten la misma clave y contador; el
                    # verbo efectivo distingue su modo sin leer zonas privadas.
                    pasos=g._pasos_previstos(m)
                    if len(pasos)==1:
                        modos={x[0] for x,a in fichas if x is not None
                               and len(a.get("programa") or ())==1
                               and a["programa"][0].get("v")==pasos[0].get("v")}
                if len(modos)==1:
                    d.extra["responde_a"]={**ctx,"modo":next(iter(modos))}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and not m.cancelada and m.clave==_MURCIELAGO_CLAVE):
            c=g._buscar_instancia(m.fuente)
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            lado=_murcielago_lado_pasos(g._pasos_previstos(m))
            if (impresion(g,c)==("dracula","1035") and ctx
                    and ctx.get("tipo")=="habilidad_publica" and lado is not None):
                d.extra["responde_a"]={**ctx,"modo":"murcielago_"+lado,
                    "castillo_asiento":m.controlador if lado=="propio" else 1-m.controlador}
        # Mocha: el jugador del Castillo se declaró antes de D, y es público.
        # No se proyectan la referencia de coste, Fuerza privada ni cartas.
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and not m.cancelada and m.clave=="mocha_dick_que_hacer"
                and g.quien_decide()==j and m.controlador in (0,1)):
            fuente_mocha=g._buscar_instancia(m.fuente)
            imp_mocha=impresion(g,fuente_mocha)
            ctx_mocha=contexto_respuesta_laboratorio(g,j,v)
            if (imp_mocha in {("libertadores","2001"),("libertadores","2167")}
                    and fuente_mocha.uid in v.por_uid and fuente_mocha.zona in _PUBLICAS
                    and ctx_mocha and ctx_mocha.get("tipo")=="habilidad_publica"
                    and ctx_mocha.get("asiento")==m.controlador
                    and ctx_mocha.get("edicion")==imp_mocha[0]
                    and ctx_mocha.get("numero")==imp_mocha[1]):
                pasos=g._pasos_previstos(m)
                if len(pasos)==2 and pasos[0].get("v")=="botar":
                    lado=(pasos[0].get("params") or {}).get("a")
                    n=(pasos[0].get("params") or {}).get("n")
                    if (lado in ("propio","rival") and type(n) is int and n>=0
                            and pasos==[{"v":"botar","params":{"n":n,"a":lado}},
                                        {"v":"robar","params":{"n":3}}]):
                        d.extra["responde_a"]={**ctx_mocha,"modo":"mocha_dick_botar_"+lado,
                            "castillo_asiento":m.controlador if lado=="propio" else 1-m.controlador}
        castillo_dr=_dr_castillo_contexto_D(g,j,p,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if castillo_dr is not None:
            d.extra["responde_a"]=castillo_dr
        castillo_horla=_horla_contexto_d(g,j,p,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if castillo_horla is not None:
            d.extra["responde_a"]=castillo_horla
        peace=_peacemaker_contexto_D(g,j,p,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if peace is not None:
            d.extra["responde_a"]=peace
        ony_menu27=_ony_menu27_contexto_D(g,j,p,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if ony_menu27 is not None:
            d.extra["responde_a"]=ony_menu27
        blajini=_blajini_contexto_focal_D(g,j,p,v,m,d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v))
        if blajini is not None:
            d.extra["responde_a"]=blajini
        red=_red_en_d(g,j,p,v,m)
        if red is not None:
            d.extra["responde_a"]=red
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="activada:sarcofago_descarta_baraja_y_sube"
                and impresion(g,g._buscar_instancia(m.fuente))==("dracula","1014")):
            base=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if base and base.get("tipo")=="habilidad_publica":
                from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
                evento=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="objetivos_declarados"
                    and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
                    and e.get("carta")==m.fuente and e.get("clave")==m.clave),{})
                reparto={k:objetivos_publicos_capturados(g,v,
                    [o for o in m.objetivos if o.get("ref")==ref],evento)
                    for k,ref in (("barajar","sarcofago_baraja_cem"),("subir","sarcofago_sube_aliado"))}
                if sum(map(len,reparto.values()))==len(m.objetivos):
                    d.extra["responde_a"]={**base,"modo":"sarcofago_barajar_y_subir","reparto_publico":reparto}
        if (isinstance(m,MarcoHabilidad) and not m.en_e
                and m.clave=="fase_final:muma_sube_aliado_jugado"
                and impresion(g,g._buscar_instancia(m.fuente)) in {("dracula","1005"),("dracula","1024")}):
            pasos=g._pasos_previstos(m)
            if len(pasos)==1 and pasos[0].get("v")=="subir":
                target=(pasos[0].get("params") or {}).get("carta")
                if isinstance(target,dict) and target.get("ref")=="aliado_de_muma":
                    caps=target.get("_objetivos") or ()
                    if len(caps)==1:
                        cap=caps[0]
                        obj=g._buscar_instancia(cap.get("uid"))
                        vigente=(obj is not None and obj.zona.en_juego
                                 and obj.identidad_copia==cap.get("identidad_copia")
                                 and obj.uid in v.por_uid)
                        ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
                        if ctx is not None or vigente:
                            d.extra["responde_a"]={**(ctx or {"tipo":"efecto_publico","asiento":m.controlador}),
                                "modo":"regreso_diferido_muma", "objetivos_publicos":
                                    [v.por_uid[obj.uid]] if vigente else [],
                                "objetivos_publicos_vencidos":0 if vigente else 1}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="activada:muma_juega_aliado_coste_1"
                and impresion(g,g._buscar_instancia(m.fuente)) in {("dracula","1005"),("dracula","1024")}):
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            objetivos=[o for o in m.objetivos if o.get("ref")=="aliado_de_cementerio"]
            if ctx is not None:
                vistos=[]
                for o in objetivos:
                    obj=g._buscar_instancia(o.get("uid"))
                    if (obj is not None and obj.zona is Z.CEMENTERIO
                            and obj.identidad_copia==o.get("identidad_copia") and obj.uid in v.por_uid):
                        vistos.append(v.por_uid[obj.uid])
                d.extra["responde_a"]={**ctx,"origen_declarado":"Cementerio" if objetivos else "Mano",
                    "objetivos_publicos":vistos,"objetivos_publicos_vencidos":len(objetivos)-len(vistos)}
        novias=_novias_contexto_en_d(g,j,p,v,m)
        if novias is not None:
            d.extra["responde_a"]=novias
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave in {"activada:signo_amarillo_cancelar_fuera_o_oro",
                                "activada:dracula_previene_cancelacion_o_anulacion"}):
            signo=g._buscar_instancia(m.fuente)
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            impresiones=(_TITANES_SIGNO_AMARILLO if m.clave=="activada:signo_amarillo_cancelar_fuera_o_oro"
                         else _TITANES_DRACULA)
            if (ctx and impresion(g,signo) in impresiones and signo.uid in v.por_uid
                    and signo.zona in (Z.RESERVA_ORO,Z.ORO_PAGADO)
                    and signo.identidad_copia==m.identidad and signo.conversion
                    and signo.conversion.habilidad=="sin_habilidad"):
                pago=next((e for e in reversed(g.eventos_publicos()) if e.get("tipo")=="coste_accion"
                    and e.get("accion")=="convertir_oro_sin_habilidad" and e.get("cartas")==[signo.uid]
                    and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador),None)
                if pago is not None:
                    d.extra["responde_a"]={**ctx,"coste_publico_pagado":{
                        "accion":"convertir_oro_sin_habilidad","carta":v.por_uid[signo.uid],
                        "oro":pago.get("oro",0)}}
        carcosa_bota=_carcosa_inicio_bota_en_d(g,j,v,m)
        if carcosa_bota is not None:
            d.extra["responde_a"]=carcosa_bota
        mina=_mina_contexto_en_d(g,j,v,m)
        if mina is not None:
            d.extra["responde_a"]=mina
        if (isinstance(m,MarcoHabilidad) and not m.en_e and m.tipo=="disparada"
                and m.clave in _IGNIS_DISPARADAS
                and impresion(g,g._buscar_instancia(m.fuente)) in _IGNIS_TITANES):
            kctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if kctx is not None:
                # El modo es público; ningún contenido del Castillo lo es.
                if any(o.get("ref")=="ignis_juega_cementerio" for o in m.objetivos):
                    zona="Cementerio"
                elif any(a.get("evento")=="buscar" for a in g.acciones_previstas(m)):
                    zona="Castillo"
                else:
                    zona=None
                if zona:
                    d.extra["responde_a"]={**kctx,"origen_declarado":zona,
                        "efecto":"ignis_desterrar_y_buscar_jugar"}
        urbana=_urbana_concedida_en_d(g,j,v,m)
        if urbana is not None:
            d.extra["responde_a"]=urbana
        if (isinstance(m,MarcoHabilidad) and not m.en_e and m.tipo=="activada"
                and m.clave=="activada:fortaleza_destierra_por_totem"
                and impresion(g,g._buscar_instancia(m.fuente)) in {("titanes","4003"),("titanes","4033")}):
            fs=g._pasos_previstos(m)
            if len(fs)==1 and fs[0].get("v")=="desterrar":
                pars=fs[0].get("params",{})
                lado={"controlador":"propio","rival":"rival"}.get(pars.get("a"))
                if lado is not None and pars.get("zonas")==["tope_castillo"]:
                    q=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
                    if isinstance(q,dict):
                        d.extra["responde_a"]={**q,"modo":"fortaleza_"+lado,"castillo_declarado":lado}
        mina_ony=_mina_harker_ony_cementerio_en_d(g,j,v,m)
        if mina_ony is not None:
            d.extra["responde_a"]=mina_ony
        lujuria=_cementerio_fuente_desterrada_en_d(g,j,v,m)
        if lujuria is not None:
            d.extra["responde_a"]=lujuria
        carcancho_fuera=_carcancho_fuente_pagada_publica_d(g,j,v,m)
        if carcancho_fuera is not None:
            d.extra["responde_a"]=carcancho_fuera
        flint=_flint_mostrado_objetivos_en_d(g,j,v,m)
        if flint is not None:
            d.extra["responde_a"]=flint
        lib_fuera=_lib_fuentes_exiliadas_objetivos_en_d(g,j,v,m)
        if lib_fuera is not None:
            d.extra["responde_a"]=lib_fuera
        karl=_karl_pago_publico_en_d(g,j,v,m,d.extra.get("responde_a"))
        if karl is not None:
            d.extra["responde_a"]=karl
        ira=_ira_cementerio_en_d(g,j,v,m)
        if ira is not None:
            d.extra["responde_a"]=ira
        misiles=_misiles_cementerio_en_d(g,j,v,m)
        if misiles is not None:
            d.extra["responde_a"]=misiles
        tenshi_prisma=_tenshi_prisma_cementerio_en_d(g,j,v,m)
        if tenshi_prisma is not None:
            d.extra["responde_a"]=tenshi_prisma
        samael=_samael_contexto_en_d(g,j,v,m)
        if samael is not None:
            d.extra["responde_a"]=samael
        renfield=_renfield_contexto_en_d(g,j,v,m)
        if renfield is not None:
            d.extra["responde_a"]=renfield
        ahu=_ahu_contexto_en_d(g,j,v,m)
        if ahu is not None:
            d.extra["responde_a"]=ahu
        akuma=_akuma_contexto_en_d(g,j,p,v,m)
        if akuma is not None:
            d.extra["responde_a"]=akuma
        if (isinstance(m,MarcoHabilidad) and m.tipo=="disparada" and not m.en_e
                and m.clave in {"etb:carcosa_destierra_y_roba",
                                "comienzo_turno:carcosa_destierra_y_roba"}
                and not m.objetivos):
            fuente=g._buscar_instancia(m.fuente)
            pasos=p.programa_restante
            if (impresion(g,fuente)==("libertadores","2245")
                    and fuente.zona is Z.LINEA_APOYO and fuente.uid in v.por_uid
                    and fuente.identidad_copia==m.identidad
                    and len(pasos)>=3 and pasos[0].get("op")=="disparada_paso_e"):
                mirar,dest=pasos[1:3]
                q=mirar.get("params") or {}
                r=dest.get("params") or {}
                if (mirar.get("v")=="mirar" and q.get("zona")=="mano" and q.get("de")=="rival"
                        and q.get("todas") is True and q.get("fuente") is fuente
                        and dest.get("v")=="desterrar" and r.get("a")=="rival"
                        and r.get("zonas")==["mano"] and r.get("filtro")=="talisman"
                        and r.get("quien_elige")=="controlador"
                        and all(x.get("clave_disparador")==m.clave for x in (q,r))):
                    ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
                    if ctx is None:
                        etipo=("etb_dispara" if m.clave.startswith("etb:") else "comienzo_turno_dispara")
                        registrado=any(e.get("tipo")==etipo and e.get("carta")==fuente.uid
                            and e.get("turno")==g.state.turno and e.get("jugador")==m.controlador
                            and not e.get("suprimida") and m.clave in e.get("habilidades",())
                            for e in g.eventos_publicos())
                        if registrado:
                            imp=g.db.get(fuente.def_id)
                            ctx={"tipo":"habilidad_publica","asiento":m.controlador,
                                 "fuente":v.por_uid[fuente.uid],"nombre":imp.nombre,
                                 "numero":"2245","edicion":"libertadores","objetivos_publicos":[],
                                 "motivo_publico":"entrada_en_juego" if etipo=="etb_dispara" else "comienzo_turno_oponente"}
                    if ctx is not None:
                        d.extra["responde_a"]={**ctx,"modo":"carcosa_mirar_mano"}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="act:akuma_terrible_cem_o_robar"
                and impresion(g,g._buscar_instancia(m.fuente))==("titanes","4260")):
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if ctx is not None and ctx.get("tipo")=="habilidad_publica" and len(m.programa)==1:
                x=m.programa[0]
                if x=={"v":"robar","params":{"n":1}} and not m.objetivos:
                    d.extra["responde_a"]={**ctx,"modo":"akuma_robar_1"}
                elif (x.get("v")=="desterrar" and set((x.get("params") or {}))=={"carta"}
                        and len(m.objetivos)<=2
                        and all(type(o) is dict and o.get("ref")=="akuma_cementerios" for o in m.objetivos)
                        and len(ctx.get("objetivos_publicos",()))==len(m.objetivos)):
                    d.extra["responde_a"]={**ctx,"modo":"akuma_dest_cem"}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="activada:alucard_juega_destierro_rival"
                and impresion(g,g._buscar_instancia(m.fuente))==("dracula","1010")
                and len(m.programa)==1 and m.programa[0].get("v")=="jugar"
                and len(m.objetivos)==1 and m.objetivos[0].get("ref")=="carta"):
            base=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if base and base.get("tipo")=="habilidad_publica" and len(base.get("objetivos_publicos",()))==1:
                d.extra["responde_a"]={**base,"modo":"alucard_juega_destierro_rival",
                                         "reduccion_oro":1,"minimo_oro":1}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="activada:alucard_destierra_tope_o_dos"
                and impresion(g,g._buscar_instancia(m.fuente))==("dracula","1010")):
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if ctx is not None and ctx.get("tipo")=="habilidad_publica" and len(m.programa)==1:
                x=m.programa[0]
                q=x.get("params",{})
                modo=None
                if x.get("v")=="desterrar" and q=={"n":5,"zonas":["tope_castillo"],"a":"rival","afecta_jugador":True}:
                    modo="alucard_tope_rival"
                if (x.get("v")=="desterrar" and set(q)=={"carta"}
                        and all(type(o) is dict and o.get("ref")=="cartas" for o in m.objetivos)
                        and len(ctx.get("objetivos_publicos",()))==len(m.objetivos)):
                    modo="alucard_dos_en_juego"
                if modo is not None:
                    d.extra["responde_a"]={**ctx,"modo":modo}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave==_CONDE_CRUCE_CLAVE
                and impresion(g,g._buscar_instancia(m.fuente)) in _CONDE_CRUCE_IMPRESIONES):
            zona=_conde_modal_publico(m.programa,capturado=True)
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if zona is not None and ctx is not None and ctx.get("tipo")=="habilidad_publica":
                conde_ctx={**ctx,"modo":"conde_"+"_".join(zona),
                           "castillo_declarado":zona[1]}
                if zona[0]=="anular" and len(m.objetivos)==1:
                    cap=m.objetivos[0]
                    mm=g._marco_por_id(cap.get("marco")) if cap.get("ref")=="jugada" else None
                    obj=g._buscar_instancia(mm.uid) if isinstance(mm,MarcoJugada) else None
                    if (obj is not None and obj.uid==cap.get("uid")
                            and obj.identidad_copia==cap.get("identidad_copia")
                            and obj.def_id>=0 and obj.jugandose
                            and not mm.anulada and mm.id==m.responde_a):
                        cd=g.db.get(obj.def_id)
                        declarada=any(
                            ev.get("tipo")=="jugada_declarada" and ev.get("carta")==obj.uid
                            and ev.get("jugador")==mm.controlador and ev.get("nombre")==cd.nombre
                            and ev.get("turno")==g.state.turno
                            for ev in g.eventos_publicos())
                        if declarada:
                            imp=impresion(g,obj)
                            conde_ctx["jugada_objetivo_publica"]={"asiento":mm.controlador,
                                "edicion":imp[0],"numero":imp[1],"nombre":cd.nombre}
                d.extra["responde_a"]=conde_ctx
        from myl.engine.cards import CardType
        from myl.engine.marcos import MarcoJugada
        if isinstance(m,MarcoJugada) and not m.anulada and type(m.portador) is int:
            arma=g._buscar_instancia(m.uid)
            obj=g._buscar_instancia(m.portador)
            if (impresion(g,arma) in {("libertadores","2012"),("libertadores","2178"),
                                      ("ayd_vigilantes","235")}
                    and obj is not None and obj.zona in {Z.LINEA_DEFENSA,Z.LINEA_ATAQUE}
                    and g.state.tipo_efectivo(obj) is CardType.ALIADO and obj.uid in v.por_uid):
                eventos=g.eventos_publicos()
                indice=next((i for i in range(len(eventos)-1,-1,-1)
                           if eventos[i].get("tipo")=="jugada_declarada"
                           and eventos[i].get("jugador")==m.controlador
                           and eventos[i].get("turno")==g.state.turno
                           and eventos[i].get("carta")==m.uid),None)
                if indice is not None and not any(
                        (e.get("tipo")=="mover" and e.get("carta",e.get("uid"))==obj.uid)
                        for e in eventos[indice+1:]):
                    ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
                    if ctx is not None and ctx.get("tipo")=="jugada_publica":
                        d.extra["responde_a"]={**ctx,"portador_publico":v.por_uid[obj.uid]}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="activada" and not m.en_e
                and m.clave=="activada:espada_ohiggins_baraja_o_busca_oro"
                and impresion(g,g._buscar_instancia(m.fuente)) in
                    {("libertadores","2012"),("libertadores","2178")}
                and len(m.programa)==1 and m.programa[0].get("v")=="barajar"
                and any(type(o) is dict and o.get("ref")=="espada_barajar_no_oro" for o in m.objetivos)):
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if ctx is not None:
                d.extra["responde_a"]={**ctx,"modo":"barajar_no_oro"}
        if (isinstance(m,MarcoHabilidad) and m.tipo=="disparada" and not m.en_e
                and m.clave in {"etb:carcosa_destierra_y_roba",
                                "comienzo_turno:carcosa_destierra_y_roba"}
                and len(m.programa)==2 and m.programa[0].get("v")=="desterrar"
                and m.programa[0].get("params",{}).get("carta",{}).get("ref")=="carcosa_no_oro"
                and impresion(g,g._buscar_instancia(m.fuente))==("libertadores","2245")):
            ctx=d.extra.get("responde_a") or contexto_respuesta_laboratorio(g,j,v)
            if ctx is None and m.clave=="comienzo_turno:carcosa_destierra_y_roba":
                from .perfil_elecciones_laboratorio import objetivos_publicos_capturados
                fuente=g._buscar_instancia(m.fuente)
                if (fuente is not None and fuente.zona in _PUBLICAS
                        and fuente.uid in v.por_uid and fuente.identidad_copia==m.identidad):
                    ev=[e for e in g.eventos_publicos() if e.get("turno")==g.state.turno
                        and e.get("jugador")==m.controlador and e.get("carta")==fuente.uid]
                    inicio=next((i for i in range(len(ev)-1,-1,-1)
                        if ev[i].get("tipo")=="comienzo_turno_dispara" and not ev[i].get("suprimida")
                        and m.clave in ev[i].get("habilidades",())),None)
                    if inicio is not None:
                        constancia=next((e for e in ev[inicio+1:]
                            if e.get("tipo")=="objetivos_declarados" and e.get("clave")==m.clave),{})
                        imp=g.db.get(fuente.def_id)
                        ctx={"tipo":"habilidad_publica","asiento":m.controlador,
                            "fuente":v.por_uid[fuente.uid],"nombre":imp.nombre,
                            "edicion":"libertadores","numero":imp.numero,
                            "motivo_publico":"comienzo_turno_oponente","texto_impreso":texto_impreso_efectivo(g,imp)[:680],
                            "objetivos_publicos":objetivos_publicos_capturados(g,v,m.objetivos,constancia)}
            if ctx is not None:
                d.extra["responde_a"]={**ctx,"modo":"carcosa_desterrar_no_oro"}
    if (_mirada_tesoro_lib_2035(g,j,p,d,acciones) or _mirada_karakorum_revelaciones(g,j,p,d,acciones)
            or _mirada_murcielagos_caos_1118(g,j,p,d,acciones)
            or _mirada_ianthe_1216(g,j,p,d,acciones)
            or _mirada_carro_szgany(g,j,p,d,acciones) or _mirada_pachamama_lib_2021(g,j,p,d,acciones) or _mirada_patria_vieja(g,j,p,d,acciones) or _mirada_sarcofago_impio(g,j,p,d,acciones)
            or _mirada_piedra_iglesia_lib_2162(g,j,p,d,acciones) or _mirada_destinos_renfield(g,j,p,d,acciones)):
        return
    if _selector_peaje_carfax(g,j,p,d,acciones):
        return
    if _selector_escudo_vlad_mostradas(g,j,p,d,acciones):
        return
    if _selector_chakram_mano(g,j,p,d,acciones):
        return
    if _selector_tablon_mano_c52(g,j,p,d,acciones):
        return
    if _selector_mala_flecha_mano(g,j,p,d,acciones):
        return
    if _selector_abismo_mano(g,j,p,d,acciones):
        return
    if _selector_carcosa_mano(g,j,p,d,acciones):
        return
    if _nombrar_paladin_harker_c68(g,j,p,d,acciones):
        return
    if _nombrar_zapatillas_3344(g,j,p,d,acciones):
        return
    if _nombrar_flechero_3347(g,j,p,d,acciones):
        return
    if _nombrar_lady_mina_c48(g,j,p,d,acciones):
        return
    if _nombrar_carmilla_1200(g,j,p,d,acciones) or _selector_carmilla_1200(g,j,p,d,acciones):
        return
    if _nombrar_tripulacion(g,j,p,d,acciones):
        return
    if (_busqueda_akuma(g,j,p,d,acciones) or _busqueda_saltar_defensa(g,j,p,d,acciones)
            or _busqueda_hijos_noche(g,j,p,d,acciones)
            or _busqueda_hacha_rival_1175(g,j,p,d,acciones)
            or _busqueda_estaca_propia_c134(g,j,p,d,acciones)
            or _busqueda_ballesta_orp3178_e(g,j,p,d,acciones)
            or _busqueda_mordida_castillo_rival_e(g,j,p,d,acciones)
            or _buscar_cupo_ruthven(g,j,p,d,acciones)
            or _busqueda_reparto_ruthven(g,j,p,d,acciones)
            or _busqueda_perugia_rival(g,j,p,d,acciones)
            or _busqueda_strigoi_e(g,j,p,d,acciones)):
        return
    if _talpub_busqueda_E(g,j,p,d,acciones):
        return
    if _horla_busqueda_e(g,j,p,d,acciones):
        return
    if _busqueda_egipcio(g,j,p,d,acciones):
        return
    paso_disparos=(p is not None and (
        p.tipo.value=="cartas" and p.parametro=="declaracion_disparadores"
        or p.tipo.value=="orden" and p.orden_etiquetas))
    dt=_disparos(g,j,d,p) if paso_disparos else None
    if dt is not None:
        ctx=d.extra.setdefault("eleccion",{})
        ctx.update(tipo="ordenar_disparos" if p.tipo.value=="orden" else "declarar_disparos",
                   candidatas=list(dt.values()),minimo=p.minimo,maximo=p.maximo,
                   seleccionadas=[dt[x]["ref"] for x in p.eleccion_uids])
    elif p is not None and p.tipo.value in ("cartas","orden") and not p.candidatos_etiquetas and not p.orden_etiquetas and all(x in v.por_uid for x in (*p.candidatos,*p.eleccion_uids)):
        ctx=d.extra.setdefault("eleccion",{})
        ctx.setdefault("tipo","elegir_orden" if p.tipo.value=="orden" else "elegir_cartas")
        ctx.setdefault("operacion",_operacion_cartas(p))
        if (p.parametro=="cartas_peaje_jugar" and p.privada and p.jugador==p.jugador_programa==j
                and p.clave.startswith(f"peaje_jugar:{j}:")):
            datos=p.contexto_paso_pendiente
            if datos.get("peaje") in ("barajar","desterrar") and datos.get("n")==p.n:
                ctx.update(verbo=datos["peaje"],cantidad=p.n,origen="Mano propia",etapa="antes_de_respuesta")
        if p.clave.startswith("jugar_alfa_reduccion:") and p.jugador==p.jugador_programa==j:
            num=p.clave.split(":")[1]
            f=g._buscar_instancia(int(num)) if num.isdecimal() else None
            if impresion(g,f) in {("titanes","4100"),("titanes","4160")} and f.uid in v.por_uid:
                ctx.update(operacion="reducir_alfa_hembra", fuente=v.por_uid[f.uid], reduccion_oro=2,
                           candidatas_coste=[{"ref":v.por_uid[u],"verbo":"descartar"
                                             if g._buscar_instancia(u).zona is Z.MANO else "destruir"}
                                             for u in p.candidatos])
        if (p.jugador==p.jugador_programa==j and not p.privada and p.minimo==p.maximo==1
                and p.clave==f"habilidad_objetivo:{j}:{_TENSHI_CEM_CLAVE}:carta"):
            # Los candidatos del selector bruto aún pueden incluir una carta
            # protegida (p.ej. Terminal en Reserva). La decisión solo anuncia
            # los blancos que el árbitro autoriza por acción exacta.
            legales={a.uids[0] for a in acciones if a.tipo is A.ELEGIR_CARTAS and len(a.uids)==1}
            ctx["candidatas_ref"]=[v.por_uid[u] for u in p.candidatos if u in legales]
            ctx["operacion"]="tenshi_declara_carta_que_puede_perder_habilidad"
        prisma=re.fullmatch(r"coste_disparador_descartar:([0-9]+):comienzo_vigilia:escudo_prisma_subir:[0-9]+",p.clave)
        if (prisma is not None and p.jugador==p.jugador_programa==j and p.minimo==p.maximo==1
                and g.state.turno_de==j and g.state.tp.name=="PONER_ORO"):
            uid=int(prisma[1])
            c=g._buscar_instancia(uid)
            if (c is not None and c.owner==j and c.zona is Z.CEMENTERIO and uid in v.por_uid
                    and impresion(g,c) in _PRISMA_TITANES
                    and all((x:=g._buscar_instancia(u)) is not None and x.uid!=uid
                            and x.owner==j and x.zona is Z.CEMENTERIO
                            for u in (*p.candidatos,*p.eleccion_uids))):
                ctx["operacion"]="prisma_desterrar_otra_propia_como_coste"
                ctx["fuente"]=v.por_uid[uid]
        if (p.jugador==p.jugador_programa==j and not p.privada
                and p.clave==f"habilidad_objetivo:{j}:batalla:nugalahad_prime_armas:nugalahad_armas"):
            ctx["operacion"]="nugalahad_declara_solo_las_armas_que_convertira"
        if p.jugador==p.jugador_programa==j and not p.privada:
            for ru,tt in (("ignis_destierra","ignis_declara_un_aliado_oponente_de_coste3_o_menos"),
                          ("ignis_juega_cementerio","ignis_declara_una_carta_ignis_o_titan_de_cementerio_propio")):
                if p.clave in {f"habilidad_objetivo:{j}:{k}:{ru}" for k in _IGNIS_DISPARADAS}:
                    ctx["operacion"]=tt
        if (p.jugador==p.jugador_programa==j and not p.privada
                and p.clave in {f"habilidad_objetivo:{j}:{evento}:valquiria_kwan_bloquea_aliado_3_turnos:rival_aliado"
                                for evento in ("salida","movida")}):
            ctx["operacion"]="valquiria_declara_aliado_rival_para_deshabilitar_tres_turnos"
        if (p.clave in {f"habilidad_objetivo:{j}:salida:lanza_argenta_baraja_con_otras_dos:lanza_otras_{z}" for z in ("propio","rival")}
                and not p.privada and p.jugador_programa==j):
            ctx["operacion"]="barajar_otras_cartas_del_mismo_cementerio_en_declaracion"
        if (p.jugador==p.jugador_programa==j and not p.privada
                and p.clave in {f"habilidad_objetivo:{j}:comienzo_vigilia:colmillo_reparte_y_roba:{k}"
                                for k in ("colmillo_barajar","colmillo_desterrar")}):
            ctx["operacion"] = ("colmillo_baraja_hasta_dos" if p.clave.endswith(":colmillo_barajar")
                                else "colmillo_destierra_hasta_completar_dos")
        if (p.jugador==p.jugador_programa==j and not p.privada
                and p.clave in {f"habilidad_objetivo:{j}:ff:daikaiju_renacido_reparte_cementerios:{k}"
                                for k in ("daikaiju_barajar","daikaiju_desterrar")}):
            ctx["operacion"] = ("barajar_cementerios_en_declaracion"
                                if p.clave.endswith(":daikaiju_barajar")
                                else "desterrar_cementerios_en_declaracion")
        if p.jugador==p.jugador_programa==j and not p.privada:
            if p.clave in {
                f"habilidad_objetivo:{j}:activada:perla_sangre_convertir_cementerios_y_robar:perla_barajar",
                f"habilidad_objetivo:{j}:activada:perla_sangre_convertir_cementerios_y_robar:perla_desterrar",
            }:
                ctx["operacion"]=("perla_baraja_cementerios" if p.clave.endswith(":perla_barajar")
                                  else "perla_destierra_cementerios")
            if p.clave==f"habilidad_objetivo:{j}:activada:megumi_baraja_tres_y_roba:megumi_barajar":
                ctx["operacion"]="megumi_baraja_hasta_tres_cementerio_propio"
            elif p.clave==f"habilidad_objetivo:{j}:fase_final:megumi_destierra_hasta_dos:megumi_desterrar":
                ctx["operacion"]="megumi_destierra_hasta_dos_cementerios_en_declaracion"
        if (p.clave==f"habilidad_objetivo:{j}:fase_final:tamales_baraja_tres_cementerios:tamales_cementerios"
                and not p.privada and p.jugador_programa==j):
            ctx["operacion"]="barajar_cementerios_en_declaracion"
        if (p.clave==f"habilidad_objetivo:{j}:etb:rafael_baraja_o_roba:rafael_carta_en_juego"
                and not p.privada and p.jugador_programa==j):
            ctx["operacion"]="barajar_en_declaracion"
        if (p.clave==f"habilidad_objetivo:{j}:ataque:metropolitan_convierte_f5_c5:metropolitan_otro_nombre"
                and not p.privada and p.jugador_programa==j):
            ctx["operacion"]="metropolitan_declara_aliado_de_otro_nombre_F5_coste5"
        if p.clave.startswith(f"habilidad_objetivo:{j}:activada:ereshkigal_reparte_dos_cementerios:eresh_"):
            ctx["operacion"]=("barajar_en_declaracion" if ":eresh_barajar_" in p.clave
                              else "desterrar_en_declaracion")
        if (p.clave==f"habilidad_objetivo:{j}:activada:alucard_juega_destierro_rival:carta"
                and not p.privada and p.jugador_programa==j and p.minimo==p.maximo==1
                and all(g._buscar_instancia(u).zona is Z.DESTIERRO and
                        g._buscar_instancia(u).owner==1-j for u in p.candidatos)):
            from myl.engine.cards import CardType
            if all(g.state.tipo_efectivo(g._buscar_instancia(u)) is not CardType.TALISMAN
                   for u in p.candidatos):
                ctx["operacion"]="jugar_destierro_rival_declarar_alucard"
                ctx["cotizacion_previa_reduccion_1_minimo_1"]={
                    v.por_uid[u]:g.coste_efectivo(g._buscar_instancia(u),jugador=j,
                                                 reduccion_efecto=(1,1)) for u in p.candidatos}
        if (p.jugador==j and not p.privada and p.parametro=="objetivo"
                and p.clave.startswith(f"habilidad_objetivo:{j}:{_SAMAEL_CLAVE}:")):
            ref=p.clave.rsplit(":",1)[-1]
            suf={"samael_mesa":"desterrar_hasta_un_coste_1_en_mesa",
                 "samael_cem_propio":"desterrar_hasta_dos_de_cementerio_propio",
                 "samael_cem_rival":"desterrar_hasta_dos_de_cementerio_rival"}.get(ref)
            if suf:
                ctx["operacion"]="samael_"+suf
        if (p.jugador_programa==j and not p.privada and
                p.clave in {f"habilidad_objetivo:{j}:activada:sarcofago_descarta_baraja_y_sube:{r}"
                            for r in ("sarcofago_baraja_cem","sarcofago_sube_aliado")}):
            if p.clave.endswith("sarcofago_baraja_cem"):
                ctx["operacion"]="sarcofago_barajar_cementerios_antes_del_descartar"
            else:
                ctx["operacion"]="sarcofago_subir_aliado_propio_antes_del_descartar"
                prev=(p.contexto_paso_pendiente or {}).get("sarcofago_objetivos_ya_declarados",[])
                refs=[]
                for c0 in prev:
                    ob=g._buscar_instancia(c0.get("uid"))
                    if (c0.get("ref")!="sarcofago_baraja_cem" or ob is None
                            or ob.zona is not Z.CEMENTERIO or ob.uid not in v.por_uid
                            or ob.identidad_copia!=c0.get("identidad_copia")):
                        break
                    refs.append(v.por_uid[ob.uid])
                else:
                    ctx["barajar_ya_declarado"]=refs
        if p.jugador==j and not p.privada and p.parametro=="renfield_empate_dano":
            u=(p.contexto_paso_pendiente or {}).get("fuente_renfield")
            c=g._buscar_instancia(u) if type(u) is int and u in v.por_uid else None
            if (impresion(g,c)==("dracula","1072") and c.zona.en_juego
                    and c.jugador_de_juego==j and p.clave==f"renfield_empate_dano:{j}:{u}"
                    and p.minimo==p.maximo==1):
                ctx["operacion"]="renfield_elige_un_aliado_empatado_para_dano_al_destierro"
                ctx["fuente"]=v.por_uid[u]
        if p.jugador==j and not p.privada:
            if p.clave==f"habilidad_objetivo:{j}:activada:misiles_rastreo_cementerio:misiles_barajar_cementerios":
                ctx["operacion"]="misiles_declara_hasta_cuatro_cementerios_antes_de_pagar"
            if p.parametro=="misiles_oro_fisico":
                u=(p.contexto_paso_pendiente or {}).get("fuente_misiles")
                c=g._buscar_instancia(u) if isinstance(u,int) and u in v.por_uid else None
                if (impresion(g,c)==("titanes","4082") and c.zona is Z.CEMENTERIO
                        and c.owner==j and p.clave==f"misiles_oro_fisico:{j}:{u}"):
                    ctx["operacion"]="misiles_elige_un_oro_de_reserva"
                    ctx["fuente"]=v.por_uid[u]
        if (p.jugador==j and not p.privada and p.clave in
                {f"habilidad_objetivo:{j}:{k}:objetivo" for k in _MINA_CLAVES}):
            ctx["operacion"]="mina_declara_aliado_o_totem_propio_o_rival"
        if (p.jugador==p.jugador_programa==j and not p.privada
                and p.parametro=="objetivo" and p.minimo==p.maximo==1
                and p.clave==f"habilidad_objetivo:{j}:activada:aho_destierra_y_castillo:obj"):
            legales={a.uids[0] for a in acciones if a.tipo is A.ELEGIR_CARTAS and len(a.uids)==1}
            ctx["operacion"]="aho_declara_aliado_o_totem_a_desterrar"
            ctx["candidatas_ref"]=[v.por_uid[u] for u in p.candidatos if u in legales]
        ctx.setdefault("minimo",p.minimo)
        ctx.setdefault("maximo",p.maximo)
        # Las listas privadas de candidatas documentadas ya se ordenan para no exponer el Castillo.
        if not (p.privada and ctx.get("tipo") in ("buscar_castillo_propio","elegir_destino_busqueda")):
            ctx.setdefault("candidatas_ref",[v.por_uid[x] for x in p.candidatos])
        ctx.setdefault("seleccionadas",[v.por_uid[x] for x in p.eleccion_uids])
    fichas={x.get("id"):x for x in d.menu}
    for a in acciones:
        tok=d.por_accion.get(a.key())
        viejo=fichas.get(tok) if tok is not None else None
        if viejo is not None and a.tipo not in (A.JUGAR_CARTA,A.ELEGIR_CARTAS):
            continue
        if a.tipo is A.JUGAR_CARTA:
            f=_ficha_jugada(g,j,d,a)
        elif a.tipo is A.INTENTAR_JUGAR_TOPE:
            f={"tipo":"intentar_jugar_tope","descripcion":"Intenta jugar la carta del tope de tu Castillo sin mirarla antes."}
        elif a.tipo is A.ELEGIR_OPCION:
            f=(_cantidad_angel2098(g,j,p,d,a) or _modo_tope_ciego_play(g,j,p,d,a) or _modo_reparto_previo_eresh(g,j,p,d,a) or _modo_oro(g,j,p,d,a) or _modo_transformacion_aho_lib(g,j,p,d,a) or _modo_tempilcahue(g,j,p,d,a)
               or _modo_escarapela_declarado(g,j,p,d,a) or _modo_escarapela(g,j,p,d,a) or _modo_tamaya_dinosaurio(g,j,p,d,a) or _modo_libertadores_h2_continuacion(g,j,p,d,a) or _modo_flint_cementerio(g,j,p,d,a) or _modo_sumpall_cementerio(g,j,p,d,a) or _modo_kuchiku_origen(g,j,p,d,a) or _modo_abadia_salida_e_1048(g,j,p,d,a) or _modo_ballesta_orp3178_origen(g,j,p,d,a) or _modo_mordida_castillo_e(g,j,p,d,a)
               or _modo_carmilla_origen_e(g,j,p,d,a)
               or _modo_ignis_desatado(g,j,p,d,a) or _modo_rafael_entrada(g,j,p,d,a) or _modo_templo_entrada(g,j,p,d,a) or _modo_cochero_dano(g,j,p,d,a) or _modo_daga_ritual(g,j,p,d,a) or _modo_paso_camahueto_lib(g,j,p,d,a) or _modo_ataque_bandido(g,j,p,d,a)
               or _modo_senal_bestia_c47(g,j,p,d,a) or _modo_plaga_origen_c23(g,j,p,d,a)
               or _modo_patrulla_origen_c40(g,j,p,d,a)
               or _poe_3330_cantidad_A(g,j,p,d,a)
               or _talpub_castillo_ony_modo_A(g,j,p,d,a)
               or _talpub_espejo_keyword_E(g,j,p,d,a)
               or _modo_ony_dhampir_A(g,j,p,d,a)
               or _modo_ony_menu23(g,j,p,d,a)
               or _modo_ony_menu27_A(g,j,p,d,a)
               or _modo_ony_menuhist_resto_A(g,j,p,d,a)
               or _modo_ony_nominal_A(g,j,p,d,a)
               or _modo_flechero_3347(g,j,p,d,a)
               or _modo_horla_castillo_a(g,j,p,d,a)
              or _modo_hawkins_c68(g,j,p,d,a)
               or _modo_lobos_etb(g,j,p,d,a)
               or _modo_carruaje_final_c66(g,j,p,d,a)
               or _modo_manuel_lib_audit(g,j,p,d,a)
               or _modo_espada_juicio_castillo_c31(g,j,p,d,a)
               or _modo_vukodlak_1189_a(g,j,p,d,a)
               or _modo_orden_dragon_tipo_e(g,j,p,d,a)
               or _modo_craneo_origen_e(g,j,p,d,a)
               or _modo_talisman_titanes_s34(g,j,p,d,a)
               or _modo_prisma_jugado(g,j,p,d,a) or _modo_golpe_solar(g,j,p,d,a)
               or _modo_upir_castillo_en_e(g,j,p,d,a)
               or _modo_hacha_reparto_e_1175(g,j,p,d,a)
               or _cantidad_repartir_murcielago_1035(g,j,p,d,a)
               or _cantidad_descartar_blajini_exhumar_1052(g,j,p,d,a) or _cantidad_descartar_golpe_solar(g,j,p,d,a) or _cantidad_robar_dracula(g,j,p,d,a) or _modo_strigoi_castillo_e(g,j,p,d,a) or _modo_hijos_en_e(g,j,p,d,a) or _modo_hy_brasil_cementerio_f69(g,j,p,d,a) or _modo_cementerio_maldito_tipo_c36(g,j,p,d,a) or _modo_rayo_penetrante(g,j,p,d,a) or _modo_aniquilar_titanes(g,j,p,d,a)
               or _modo_reciclaje_lanza(g,j,p,d,a) or _modo_novias_castillo(g,j,p,d,a)
               or _modo_blajini_castillo_focal(g,j,p,d,a)
               or _modo_dr_castillo_disparada(g,j,p,d,a)
               or _modo_hanta_cementerio(g,j,p,d,a) or _modo_fision_fase_final(g,j,p,d,a)
               or _modo_duo_titanes_s42(g,j,p,d,a)
               or _monjes_1069_modo_A(g,j,p,d,a)
               or _craneo_1127_modo_A(g,j,p,d,a)
               or _hidromiel_1148_modo(g,j,p,d,a)
               or _modo_lib_shoki_cementerio_A(g,j,p,d,a)
               or _modo_dr_cem_f26(g,j,p,d,a)
               or _modo_sumi(g,j,p,d,a) or _modo_peacemaker_ony(g,j,p,d,a) or _modo_calficura_2062(g,j,p,d,a) or _modo_van_helsing_f41(g,j,p,d,a) or _modo_akuma(g,j,p,d,a) or _modo_renfield(g,j,p,d,a) or _modo_samael(g,j,p,d,a) or _modo_mina(g,j,p,d,a))
        elif a.tipo is A.ACTIVAR_HABILIDAD:
            f=_ficha_activada(g,j,d,a,p)
        elif dt is not None:
            f=_ficha_disparos(p,d,a,dt)
        elif a.tipo is A.ELEGIR_CARTAS:
            f=_ficha_cartas(p,v,a)
        elif a.tipo is A.ELEGIR_ORDEN and p is not None and p.tipo.value=="orden" and not p.orden_etiquetas and a.uid in p.candidatos and all(x in v.por_uid for x in (*p.candidatos,*p.eleccion_uids)):
            f={"tipo":"elegir_orden","siguiente":v.por_uid[a.uid]}
        else:
            f=None
        if f is None:
            continue
        if viejo is None:
            descriptor=d.emitir(a,f)
            d.menu.append(descriptor)
            fichas[descriptor["id"]]=descriptor
        else:
            for key,val in f.items():
                viejo.setdefault(key,val)
    if d.menu and d.alcance=="no_proyectada":
        d.alcance="laboratorio_estricto_superficie"
